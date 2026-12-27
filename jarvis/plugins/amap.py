"""Weather, places and routes from AMap (高德) Web services.

The key lives only in ~/.jarvis/config.json on this computer: {"amap": {"key": "..."}}.
Saved places (home, work, ...) are in ~/.jarvis/places.json. Location is never tracked:
routes start from home unless the user names another start, and the city comes from
the home address or, without one, from this computer's public IP."""
import json, re, ssl, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

from ..paths import CONFIG, DATA
PLACES = DATA / "places.json"
BASE = "https://restapi.amap.com"
MODES = {"car": "driving", "transit": "transit", "walk": "walking", "bike": "bicycling"}
TRAFFIC = {"畅通": 0, "缓行": 1, "拥堵": 2, "严重拥堵": 3}
TRAFFIC_NAME = {0: "畅通", 1: "缓行", 2: "拥堵", 3: "严重拥堵"}
_cache = {}
LAST_ROUTE = None        # the route last asked for, picked up by the service to show on the HUD
LAST_WEATHER = None      # the weather last asked for, picked up by the service to update the HUD
PLACES_DIRTY = False     # set when save_place runs so the service refreshes default weather/commute


def key():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8")).get("amap", {}).get("key", "")
    except Exception:
        return ""


def _config_city():
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        return _s((cfg.get("amap") or {}).get("city"))
    except Exception:
        return ""


_DIRECT_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _urlopen_json(url, timeout=10):
    """Fetch JSON from AMap, bypassing the system proxy first (domestic API; proxies often return
    overseas IPs with empty adcodes or drop TLS with SSL EOF). Retries once on transient errors."""
    last_err = None
    for opener in (_DIRECT_OPENER, urllib.request.build_opener(), _DIRECT_OPENER):
        try:
            with opener.open(url, timeout=timeout) as r:
                return json.load(r)
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as e:
            last_err = e
            time.sleep(0.2)
    raise last_err


def get(path, **params):
    k = key()
    if not k:
        raise RuntimeError("no AMap key in ~/.jarvis/config.json")
    url = f"{BASE}{path}?" + urllib.parse.urlencode({**params, "key": k, "output": "json"})
    data = _urlopen_json(url, timeout=10)
    ok = data.get("status") == "1" or data.get("errcode") == 0
    if not ok:
        raise RuntimeError(f"AMap {path}: {data.get('info') or data.get('errmsg')} ({data.get('infocode') or data.get('errcode')})")
    return data


def cached(name, ttl, fn):
    hit = _cache.get(name)
    if hit and time.time() - hit[0] < ttl:
        return hit[1]
    val = fn()
    _cache[name] = (time.time(), val)
    return val


# -- places ---------------------------------------------------------------
def places():
    try:
        return json.loads(PLACES.read_text(encoding="utf-8"))
    except Exception:
        return {}


def find(query, city=""):
    """Address or place name -> {name, address, location 'lng,lat', city, adcode}."""
    try:
        r = get("/v3/place/text", keywords=query, city=city, citylimit="false", offset=1, page=1)
        if r.get("pois"):
            p = r["pois"][0]
            return _fill({"name": p.get("name") or query, "address": _s(p.get("address")), "location": p["location"],
                          "city": _s(p.get("cityname")), "adcode": _s(p.get("adcode"))})
    except Exception as e:
        print(f"amap place search: {e}", flush=True)
    r = get("/v3/geocode/geo", address=query, city=city)
    if not r.get("geocodes"):
        raise RuntimeError(f"could not find {query}")
    g = r["geocodes"][0]
    return _fill({"name": query, "address": _s(g.get("formatted_address")), "location": g["location"],
                  "city": _s(g.get("city")) or _s(g.get("province")), "adcode": _s(g.get("adcode"))})


def _s(v):
    return v if isinstance(v, str) else ""        # AMap sends [] for empty fields


def regeo(location):
    """'lng,lat' -> {city, district, adcode} (place search sometimes leaves the adcode empty)."""
    def fetch():
        a = get("/v3/geocode/regeo", location=location)["regeocode"]["addressComponent"]
        return {"city": _s(a.get("city")) or _s(a.get("province")), "district": _s(a.get("district")), "adcode": _s(a.get("adcode"))}
    return cached("rg" + location, 86400 * 30, fetch)


def _fill(p):
    if p.get("location") and not p.get("adcode"):
        try:
            g = regeo(p["location"])
            p = {**p, "adcode": g["adcode"], "city": p.get("city") or g["city"], "district": g["district"]}
        except Exception as e:
            print(f"amap regeo: {e}", flush=True)
    return p


def save_place(label, address, mode=""):
    global PLACES_DIRTY
    found = find(address, _here_adcode() if label != "home" else "")
    ps = places()
    lab = {"家": "home", "home": "home", "公司": "work", "单位": "work", "work": "work", "office": "work"}.get(label.strip().lower(), label.strip())
    ps[lab] = {**found, "query": address, **({"mode": mode} if mode in MODES else {})}
    PLACES.parent.mkdir(parents=True, exist_ok=True)
    PLACES.write_text(json.dumps(ps, ensure_ascii=False, indent=1), encoding="utf-8")
    _cache.clear()
    if lab in ("home", "work"):
        PLACES_DIRTY = True
    return {"ok": True, "label": lab, **ps[lab]}


def _here_adcode():
    """Best-effort current adcode; returns '' instead of failing when IP lookup is unavailable."""
    try:
        return here().get("adcode", "")
    except Exception:
        return ""


def _find_city(city):
    """Resolve a city/district name to its best adcode (avoids picking a random POI). Resolved names
    are remembered, so asking the weather for the same city again skips a whole AMap round trip."""
    q = (city or "").strip()
    if not q:
        return {"city": "", "adcode": ""}
    if q.isdigit() and len(q) == 6:
        return {"city": q, "adcode": q}
    hit = _cache.get("city:" + q)
    if hit and time.time() - hit[0] < 7 * 86400:
        return hit[1]
    val = _find_city_live(q)
    if val.get("adcode"):
        _cache["city:" + q] = (time.time(), val)
    return val


def _find_city_live(q):
    try:
        r = get("/v3/config/district", keywords=q, subdistrict=0, extensions="base")
        ds = r.get("districts") or []
        if ds:
            best = ds[0]
            return {"city": _s(best.get("name")) or q, "adcode": _s(best.get("adcode"))}
    except Exception:
        pass
    try:
        r = get("/v3/geocode/geo", address=q)
        gs = r.get("geocodes") or []
        if gs:
            g = gs[0]
            return {"city": _s(g.get("city")) or _s(g.get("district")) or _s(g.get("province")) or q, "adcode": _s(g.get("adcode"))}
    except Exception:
        pass
    f = find(q, _here_adcode())
    return {"city": f.get("city") or q, "adcode": f.get("adcode", "")}


def here():
    """The user's city: from the home address if saved, else optional amap.city in config.json,
    else from the public IP (cached for a day only when an adcode is actually returned)."""
    h = places().get("home")
    if h and h.get("location") and not h.get("adcode"):
        h = _fill(h)                                   # older saves had no adcode, which sent weather to the IP's city
    if h and h.get("adcode"):
        return {"city": h.get("city", ""), "adcode": h["adcode"], "location": h["location"], "from": "home"}
    cfg_city = _config_city()
    if cfg_city:
        hit = _cache.get("cfg_city:" + cfg_city)
        if hit and time.time() - hit[0] < 86400:
            return hit[1]
        c = _find_city(cfg_city)
        if c.get("adcode"):
            val = {"city": c["city"], "adcode": c["adcode"], "location": "", "from": "config"}
            _cache["cfg_city:" + cfg_city] = (time.time(), val)
            return val
    hit = _cache.get("ip")
    if hit:
        ts, val = hit
        ttl = 86400 if val.get("adcode") else 60       # don't cache an empty IP result for 24 h
        if time.time() - ts < ttl:
            return val
    r = get("/v3/ip")
    rect = _s(r.get("rectangle"))
    loc = ""
    if rect and ";" in rect:
        (a, b), (c, d) = [map(float, p.split(",")) for p in rect.split(";")]
        loc = f"{(a + c) / 2:.6f},{(b + d) / 2:.6f}"
    val = {"city": _s(r.get("city")), "adcode": _s(r.get("adcode")), "location": loc, "from": "ip"}
    _cache["ip"] = (time.time(), val)
    return val


# -- weather --------------------------------------------------------------
def weather(city="", record=False):
    global LAST_WEATHER
    if city:
        try:
            c = _find_city(city)
            adcode = c["adcode"] or city
        except Exception:
            adcode = city
    else:
        adcode = here().get("adcode", "")
        if not adcode:
            raise RuntimeError(
                "Could not determine your current city from IP and no home address is saved. "
                "Ask the user which city they want the weather for, or ask for their home city so you can call save_place."
            )
    def fetch():
        lives = get("/v3/weather/weatherInfo", city=adcode, extensions="base").get("lives") or []
        fcs = get("/v3/weather/weatherInfo", city=adcode, extensions="all").get("forecasts") or []
        if not lives:
            raise RuntimeError(f"AMap returned no live weather for city={adcode!r}")
        live = lives[0]
        casts = fcs[0].get("casts", []) if fcs else []
        days = [{"date": c["date"], "week": c["week"], "day": c["dayweather"], "night": c["nightweather"],
                 "high": c["daytemp"], "low": c["nighttemp"],
                 "day_wind": f'{_s(c.get("daywind"))}风 {_s(c.get("daypower"))}级'.strip()} for c in casts]
        return {"ok": True, "city": _s(live.get("city")), "province": _s(live.get("province")),
                "adcode": _s(live.get("adcode")) or adcode,
                "now": _s(live.get("weather")), "temp": _s(live.get("temperature")),
                "humidity": _s(live.get("humidity")),
                "wind": f'{_s(live.get("winddirection"))}风 {_s(live.get("windpower"))}级',
                "report_time": _s(live.get("reporttime")), "days": days}
    res = cached(f"wx{adcode}", 1200, fetch)
    if record:
        LAST_WEATHER = {**res, "focus": True}
    return res


def search_place(query, near="", city="", limit=5):
    """Search POIs by keyword (optionally around a named place or within a city)."""
    n = max(1, min(int(limit or 5), 10))
    if near:
        anchor = _place(near, None)
        r = get("/v3/place/around", keywords=query, location=anchor["location"], radius=3000, offset=n, page=1, sortrule="distance")
    else:
        c = city or _here_adcode()
        r = get("/v3/place/text", keywords=query, city=c, citylimit="false", offset=n, page=1)
    out = []
    for p in (r.get("pois") or [])[:n]:
        item = {"name": _s(p.get("name")), "address": _s(p.get("address")), "type": _s(p.get("type")).split(";")[-1],
                "city": _s(p.get("cityname")), "district": _s(p.get("adname")), "location": _s(p.get("location"))}
        dist = _s(p.get("distance"))
        if dist and dist.isdigit():
            item["distance_m"] = int(dist)
        out.append(item)
    return {"ok": True, "query": query, "near": near, "count": len(out), "places": out}


# -- routes ---------------------------------------------------------------
def _place(q, default):
    ps = places()
    if not q:
        return default
    lab = {"家": "home", "home": "home", "公司": "work", "单位": "work", "work": "work", "office": "work"}.get(q.strip().lower(), q)
    return ps.get(lab) or find(q, _here_adcode())


def _summarize_traffic(traffic):
    """Count distance-weighted (or segment-weighted) traffic statuses for driving."""
    counts = {0: 0, 1: 0, 2: 0, 3: 0}
    for _, st in traffic:
        if st in counts:
            counts[st] += 1
    total = sum(counts.values())
    if not total:
        return ""
    jammed = counts[2] + counts[3]
    if counts[3] >= max(1, total * 0.1):
        return "严重拥堵"
    if jammed >= max(2, total * 0.2):
        return "部分拥堵"
    if jammed > 0 or counts[1] >= max(2, total * 0.25):
        return "局部缓行"
    return "路况畅通"


def _compute_route(start, end, mode, destination):
    o, d = start["location"], end["location"]
    poly, dist, secs, line = [], 0, 0, ""
    traffic = []                                   # (polyline, status) pieces, driving only
    extra = {}
    if mode == "car":
        p = get("/v3/direction/driving", origin=o, destination=d, strategy=10, extensions="all")["route"]["paths"][0]
        dist, secs = int(p["distance"]), int(p["duration"])
        poly = [s["polyline"] for s in p["steps"]]
        roads = []
        for st in p["steps"]:
            rd = _s(st.get("road"))
            if rd and rd not in roads:
                roads.append(rd)
            tm = st.get("tmcs") or []
            if isinstance(tm, list) and tm:
                traffic += [(t.get("polyline", ""), TRAFFIC.get(t.get("status"), -1)) for t in tm if isinstance(t, dict)]
            else:
                traffic.append((st["polyline"], -1))
        ts = _summarize_traffic(traffic)
        if ts:
            extra["traffic"] = ts
        tolls = int(float(p.get("tolls") or 0))
        if tolls:
            extra["tolls_yuan"] = tolls
        lights = int(p.get("traffic_lights") or 0)
        if lights:
            extra["traffic_lights"] = lights
        if roads:
            extra["via"] = " → ".join(roads[:4])
    elif mode == "walk":
        p = get("/v3/direction/walking", origin=o, destination=d)["route"]["paths"][0]
        dist, secs = int(p["distance"]), int(p["duration"])
        poly = [s["polyline"] for s in p["steps"]]
    elif mode == "bike":
        p = get("/v4/direction/bicycling", origin=o, destination=d)["data"]["paths"][0]
        dist, secs = int(p["distance"]), int(p["duration"])
        poly = [s["polyline"] for s in p["steps"]]
    else:
        city = start.get("adcode") or _here_adcode()
        if not city:
            raise RuntimeError("Could not determine the city code for transit routing. Ask the user for the city or origin address.")
        r = get("/v3/direction/transit/integrated", origin=o, destination=d, city=city,
                cityd=end.get("adcode") or city, strategy=0)["route"]
        if not r.get("transits"):
            raise RuntimeError("no public transport route found")
        t = r["transits"][0]
        dist, secs = int(r.get("distance") or 0), int(t["duration"])
        names = []
        for seg in t["segments"]:
            bls = (seg.get("bus") or {}).get("buslines") or []
            if bls:
                bl = bls[0]
                names.append(bl["name"].split("(")[0])
                poly.append(bl.get("polyline", ""))
            rw = seg.get("railway") or {}
            if rw.get("name"):
                names.append(rw["name"].split("(")[0])
            w = seg.get("walking") or {}
            for st in w.get("steps") or []:
                poly.append(st.get("polyline", ""))
        line = " → ".join(names)
        cost = _s(t.get("cost"))
        if cost:
            try:
                extra["cost_yuan"] = round(float(cost), 1)
            except ValueError:
                pass
        walk_m = int(t.get("walking_distance") or 0)
        if walk_m:
            extra["walk_m"] = walk_m
        if len(names) > 1:
            extra["transfers"] = len(names) - 1
    eta = (datetime.now() + timedelta(seconds=secs)).strftime("%H:%M")
    nav_mode = {"car": "car", "transit": "bus", "walk": "walk", "bike": "ride"}[mode]
    nav = "https://uri.amap.com/navigation?" + urllib.parse.urlencode({
        "from": f'{o},{start.get("name", "")}', "to": f'{d},{end.get("name", destination)}',
        "mode": nav_mode, "policy": 1, "src": "jarvis", "coordinate": "gaode", "callnative": 1})
    return {"ok": True, "from": start.get("name", ""), "to": end.get("name", destination), "to_address": end.get("address", ""),
            "mode": mode, "minutes": round(secs / 60), "km": round(dist / 1000, 1), "eta": eta, "line": line,
            **extra, "nav_url": nav, "path": _shape(";".join(x for x in poly if x)),
            "holo": _holo(traffic or [(x, -1) for x in poly if x])}


def route(destination, origin="", mode="", compare=False):
    ps = places()
    if origin or "home" in ps:
        start = _place(origin, ps.get("home"))
    else:
        h = here()
        if not h.get("location"):
            raise RuntimeError("Could not determine your starting location from IP and no home address is saved. Ask the user for an origin or their home address.")
        start = {"name": "当前城市", "location": h["location"], "adcode": h.get("adcode", "")}
    end = _place(destination, None)
    chosen = mode if mode in MODES else (end.get("mode") or "car")
    if compare or not mode:
        alt_mode = "transit" if chosen == "car" else "car"
        with ThreadPoolExecutor(max_workers=2) as pool:
            fp = pool.submit(_compute_route, start, end, chosen, destination)
            fa = pool.submit(_compute_route, start, end, alt_mode, destination)
            primary = fp.result()
            try:
                alt = fa.result()
                primary["alternative"] = {
                    k: alt[k] for k in ("mode", "minutes", "km", "eta", "line", "traffic", "cost_yuan", "tolls_yuan")
                    if k in alt and alt[k] != ""
                }
            except Exception:
                pass
        return primary
    return _compute_route(start, end, chosen, destination)


def _holo(pieces, budget=700):
    """Route pieces -> {"segs": [{"p": [[x, y]...], "s": status}]} in -1..1 (x east, y north), same scale on
    both axes, for the 3D particle map. status: 0 clear, 1 slow, 2 jammed, 3 very jammed, -1 unknown."""
    import math
    segs = []
    for pl, st in pieces:
        pts = [tuple(map(float, q.split(","))) for q in (pl or "").split(";") if "," in q]
        if len(pts) >= 2:
            segs.append((pts, st))
    allp = [q for ps, _ in segs for q in ps]
    if len(allp) < 2:
        return None
    k = math.cos(math.radians(sum(q[1] for q in allp) / len(allp)))
    xs, ys = [q[0] * k for q in allp], [q[1] for q in allp]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    half = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 or 1e-9
    step = max(1, len(allp) // budget)
    out, prev = [], None
    for ps, st in segs:
        keep = ps[::step] + [ps[-1]]
        pts = [[round((q[0] * k - cx) / half * 0.9, 4), round((q[1] - cy) / half * 0.9, 4)] for q in keep]
        if prev is not None and prev["s"] == st:
            prev["p"] += pts[1:]                    # merge runs of the same status
        else:
            prev = {"p": pts, "s": st}
            out.append(prev)
    return {"segs": out, "km_per_unit": round(half / 0.9 * 111.0, 3),
            "geo": {"lng": round(cx / k, 6), "lat": round(cy, 6), "half": half, "k": k}}


TILE_CACHE = DATA / "map-tiles"


def _tile_px(lng, lat, z):
    """WGS84 lng/lat -> pixel position at zoom z (256 px tiles, Web Mercator)."""
    import math
    n = 2 ** z
    x = (lng + 180.0) / 360.0 * n * 256.0
    y = (1.0 - math.log(math.tan(math.radians(lat)) + 1.0 / math.cos(math.radians(lat))) / math.pi) / 2.0 * n * 256.0
    return x, y


_TILE_MEM = {}


def tile_bytes(x, y, z):
    """Public tile accessor for the HUD's interactive 2D map (also used by the launcher's local
    /__tile/z/x/y.png endpoint). Returns PNG bytes or None; small in-memory LRU on top of the disk cache."""
    k = (int(z), int(x), int(y))
    if k in _TILE_MEM:
        return _TILE_MEM[k]
    data = _tile_bytes(k[1], k[2], k[0])
    if data:
        if len(_TILE_MEM) > 600:
            _TILE_MEM.pop(next(iter(_TILE_MEM)))
        _TILE_MEM[k] = data
    return data


def _tile_bytes(x, y, z):
    """One AMap raster road-map tile (cached on disk; tried over a few CDN hosts)."""
    import urllib.request
    fp = TILE_CACHE / str(z) / str(x) / f"{y}.png"
    try:
        if fp.exists() and fp.stat().st_size > 300:
            return fp.read_bytes()
    except OSError:
        pass
    for attempt in range(3):
        host = f"webrd0{1 + (attempt + x + y) % 4}"
        url = (f"https://{host}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8"
               f"&x={x}&y={y}&z={z}")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=8) as r:
                data = r.read()
            if len(data) > 300 and data[:4] == b"\x89PNG":
                try:
                    fp.parent.mkdir(parents=True, exist_ok=True)
                    fp.write_bytes(data)
                except OSError:
                    pass
                return data
        except Exception:
            time.sleep(0.15)
    return None


def _hd_map(holo, max_px=4352, surround=1.14):
    """Crisp street map for the hologram, stitched from AMap raster tiles one zoom level higher than the
    static-map API can return (which is capped at 2048 px). Falls back by raising when tiles are missing."""
    import base64, io, math
    import concurrent.futures as cf
    from PIL import Image
    g = holo["geo"]
    segs = holo.get("segs") or []
    R = max([math.hypot(p[0], p[1]) for sg in segs for p in sg.get("p", [])] or [0.9])
    R = max(0.95, min(1.30, R * surround))
    px_base = 256.0 / 360.0 * (g["half"] / (0.9 * g["k"]))      # px per hologram unit at zoom 0
    z = 13
    for zz in (17, 16, 15, 14, 13):
        if 2 * R * px_base * (2 ** zz) <= max_px:
            z = zz
            break
    pxu = px_base * (2 ** z)                                    # px per hologram unit at this zoom
    need = int(round(2 * R * pxu))
    xf, yf = _tile_px(g["lng"], g["lat"], z)
    x0, y0 = xf - need / 2.0, yf - need / 2.0
    tx0, ty0 = int(x0 // 256), int(y0 // 256)
    tx1, ty1 = int((x0 + need) // 256), int((y0 + need) // 256)
    tiles = [(x, y) for y in range(ty0, ty1 + 1) for x in range(tx0, tx1 + 1)]
    if len(tiles) > 400:
        raise RuntimeError("too many tiles")
    got = {}

    def fetch(xy):
        return xy, _tile_bytes(xy[0], xy[1], z)

    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        for xy, data in ex.map(fetch, tiles):
            if data:
                got[xy] = data
    if len(got) < len(tiles) * 0.85:                             # CDN refused/blocked -> caller falls back
        raise RuntimeError(f"tiles unavailable ({len(got)}/{len(tiles)})")
    W, H = (tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256
    canvas = Image.new("RGB", (W, H), (248, 248, 240))
    for (x, y), data in got.items():
        try:
            canvas.paste(Image.open(io.BytesIO(data)).convert("RGB"), ((x - tx0) * 256, (y - ty0) * 256))
        except Exception:
            pass
    cx, cy = xf - tx0 * 256, yf - ty0 * 256
    left = max(0, min(W - need, int(round(cx - need / 2.0))))
    top = max(0, min(H - need, int(round(cy - need / 2.0))))
    out = canvas.crop((left, top, left + need, top + need))
    buf = io.BytesIO()
    out.convert("P", palette=Image.ADAPTIVE, colors=256).save(buf, "PNG", optimize=True)
    return {"img": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(),
            "half": round((need / 2.0) / pxu, 4), "zoom": z, "px": need}


def static_map(holo, size=1024):
    """A real AMap street map under the hologram: PNG (data URL) centred on the route, north up, and its
    half-width in hologram units so the HUD can lay it exactly under the route. Uses high-resolution
    stitched tiles when possible and the static-map API as a fallback."""
    try:
        return _hd_map(holo)
    except Exception as e:
        print(f"hd map fallback: {type(e).__name__}: {e}", flush=True)
    return _static_map_rest(holo, size)


def _static_map_rest(holo, size=1024):
    """A real AMap street map under the hologram: PNG (data URL) centred on the route, north up, and its
    half-width in hologram units so the HUD can lay it exactly under the route."""
    import base64, math
    g = holo["geo"]
    z = max(3, min(17, math.floor(math.log2(g["k"] * 720 * size / 1024 / (g["half"] * 1.45)))))
    url = f"{BASE}/v3/staticmap?" + urllib.parse.urlencode({
        "location": f'{g["lng"]:.6f},{g["lat"]:.6f}', "zoom": z, "size": f"{size}*{size}", "scale": 2, "key": key()})
    last_err = None
    for opener in (_DIRECT_OPENER, urllib.request.build_opener()):
        try:
            with opener.open(url, timeout=10) as r:
                kind, data = r.headers.get("Content-Type", ""), r.read()
            break
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as e:
            last_err = e
            time.sleep(0.2)
    else:
        raise last_err
    if not kind.startswith("image"):
        raise RuntimeError(f"AMap staticmap: {data[:200]!r}")
    half_deg = g["k"] * 360 * size / 2 / (256 * 2 ** z)          # image half-width, in the same units as _holo
    return {"img": f"data:{kind.split(';')[0]};base64," + base64.b64encode(data).decode(), "half": round(half_deg / g["half"] * 0.9, 4), "zoom": z}


def _shape(polyline, n=16, aspect=3.4):
    """AMap polyline -> up to n points in 0..1 (y down), keeping the map's proportions inside a
    box `aspect` times wider than tall (the HUD's route strip)."""
    import math
    pts = [tuple(map(float, p.split(","))) for p in polyline.split(";") if "," in p]
    if len(pts) < 2:
        return []
    step = max(1, len(pts) // n)
    pts = pts[::step] + [pts[-1]]
    k = math.cos(math.radians(sum(p[1] for p in pts) / len(pts)))      # shrink longitude to metres
    xs, ys = [p[0] * k for p in pts], [p[1] for p in pts]
    dx, dy = (max(xs) - min(xs)) or 1e-9, (max(ys) - min(ys)) or 1e-9
    sc = min(0.9 * aspect / dx, 0.8 / dy)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return [[round(0.5 + (x - cx) * sc / aspect, 4), round(0.5 - (y - cy) * sc, 4)] for x, y in zip(xs, ys)]


# -- tools for the language model ------------------------------------------
def tools():
    if not key():
        return []
    return [
        {"type": "function", "function": {
            "name": "get_weather",
            "description": "Real-time weather and 4-day forecast from AMap (updates the HUD weather card). Without a city: the user's saved home city or IP city.",
            "parameters": {"type": "object", "properties": {"city": {"type": "string", "description": "city or district name in Chinese, optional"}}}}},
        {"type": "function", "function": {
            "name": "plan_route",
            "description": "Plan a route with travel time, distance, arrival time, live driving traffic, tolls/fare, main roads or transit lines, "
                           "plus an alternative mode comparison when mode is omitted. Starts from home unless origin is given. "
                           "Displays a 3D hologram map and a phone navigation QR code on screen. Use Chinese place names.",
            "parameters": {"type": "object", "properties": {
                "destination": {"type": "string", "description": "place name or address in Chinese, or 'work' / 'home'"},
                "origin": {"type": "string", "description": "optional start in Chinese; default home"},
                "mode": {"type": "string", "enum": list(MODES), "description": "optional: car, transit, walk, or bike"},
                "compare": {"type": "boolean", "description": "if true, also include an alternative mode comparison"}},
                "required": ["destination"]}}},
        {"type": "function", "function": {
            "name": "search_place",
            "description": "Search places or nearby POIs on AMap (e.g. subway stations, restaurants, coffee shops, gas stations, hospitals, addresses).",
            "parameters": {"type": "object", "properties": {
                "query": {"type": "string", "description": "what to search for, in Chinese"},
                "near": {"type": "string", "description": "optional place/address to search within 3 km of, in Chinese"},
                "city": {"type": "string", "description": "optional city name in Chinese"}},
                "required": ["query"]}}},
        {"type": "function", "function": {
            "name": "save_place",
            "description": "Remember the user's home or work address (or another named place) for default weather, routes, and the morning commute.",
            "parameters": {"type": "object", "properties": {
                "label": {"type": "string", "description": "home, work, or a short name"},
                "address": {"type": "string", "description": "address or place name, in Chinese as the user said it"},
                "mode": {"type": "string", "enum": list(MODES), "description": "how they usually travel there"}},
                "required": ["label", "address"]}}},
    ]


def run(name, args):
    if name == "get_weather":
        return weather(args.get("city", ""), record=True)
    if name == "plan_route":
        global LAST_ROUTE
        r = LAST_ROUTE = route(args["destination"], args.get("origin", ""), args.get("mode", ""), bool(args.get("compare")))
        return {k: v for k, v in r.items() if k not in ("path", "nav_url", "holo")}   # the model doesn't need those
    if name == "search_place":
        return search_place(args["query"], args.get("near", ""), args.get("city", ""))
    if name == "save_place":
        return save_place(args["label"], args["address"], args.get("mode", ""))


HINT = (" For weather use get_weather; if it says the current city could not be determined, ask the user which city "
        "they want and offer to save it as their home city with save_place(label='home', address=...). "
        "For getting somewhere or planning a trip use plan_route (it starts from home; mention live traffic, "
        "tolls/fare, transit lines, and the alternative mode when returned; also mention that the 3D route map and a "
        "QR code for AMap phone navigation are on screen). For finding a location or nearby places use search_place. "
        "When the user tells you their home or work address, call save_place. If home is not saved yet and they ask "
        "for a route, give the answer and then ask for their home address once.")


_ROUTE_TEXT = re.compile(
    r"路线|导航|怎么走|怎么去|怎么到|如何去|怎样去|多远|堵不堵|堵车|过路费|"
    r"(多久|多长时间|几分钟|几小时).{0,6}(到|能到|到达|开车|走)|"
    r"(开车|驾车|自驾|骑行|骑车|步行|坐公交|坐地铁|乘地铁|打车).{0,8}(怎么|多久|多远|多长时间|路线|吗|[?？])|"
    r"(从|由).{1,24}(到|去|至).{1,24}(怎么|多久|多远|多长|几分钟|几小时|多少公里|开车|驾车|走|路线|吗|[?？])|"
    r"route|directions|navigate|drive (to|from)|driving to|how (do|can) i get|how to get|"
    r"how long.{0,16}(drive|walk|ride|get to)|walk(ing)? to|bike to|transit to|subway to|bus to|taxi to")
_WEATHER_TEXT = re.compile(
    r"天气|气温|温度|下雨|下雪|冷不冷|热不热|带伞|风大|几度|多少度|空气质量|雾霾|"
    r"weather|forecast|temperature|how (cold|hot) is it")
# a clear "plan a route / how do I get there" request must really run plan_route (the model otherwise
# sometimes answers from memory and the HUD never receives a trip map); same for a weather question
def wants(text):
    t = (text or "").strip().lower()
    if not t or not key():
        return None
    if _ROUTE_TEXT.search(t):
        return "plan_route"
    if _WEATHER_TEXT.search(t):
        return "get_weather"
    return None


def provide():
    return [(t, (lambda n: lambda **a: run(n, a))(t["function"]["name"])) for t in tools()], HINT
