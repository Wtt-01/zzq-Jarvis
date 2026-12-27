"""Launch Jarvis with Microsoft Edge in app mode as the HUD host.

Why: on some Windows setups the pywebview / WebView2 window used by app/window.py fails to finish
loading the HUD ("Main window failed to start"), which makes the voice service exit because no HUD
connects. Edge's --app window hosts the very same local HUD (hud/index.html) and connects to the
voice service over ws://127.0.0.1:8765 exactly like the pywebview window does.

Lifecycle: the voice service runs with JARVIS_STAY_ON=1 (it does NOT exit when the HUD window closes),
and this launcher keeps a small in-process static server for hud/ alive, so closing / reopening the
window just reconnects the page. Everything is detached from the console. Use app/stop.py
(or Jarvis-stop.cmd) to shut the helpers and the window down. Falls back to app/window.py if Edge
is missing.
"""
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jarvis import paths  # noqa: E402

VOICE_PORT = int(os.environ.get("JARVIS_VOICE_PORT", 8765))
DATA = paths.DATA
LOG = DATA / "launcher.log"
VOICE_LOG = DATA / "voice.log"
HTTP_LOG = DATA / "hud-http.log"
PORT_FILE = DATA / "hud.port"

if os.name == "nt":
    DETACHED = (subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
                | getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0x01000000))
else:
    DETACHED = 0


def spawn_detached(args, **kw):
    """Start a helper outside our job/console; fall back if the parent job forbids breakaway."""
    flags = DETACHED
    try:
        return subprocess.Popen(args, creationflags=flags, **kw)
    except OSError:
        flags = subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "DETACHED_PROCESS", 0x00000008) if os.name == "nt" else 0
        return subprocess.Popen(args, creationflags=flags, **kw)


def log(msg):
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except Exception:
        pass


def venv_exe(name):
    py = paths.APP / "venv" / "Scripts" / name
    return str(py) if py.exists() else sys.executable


def tcp_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def http_ok(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/index.html", timeout=1.5) as r:
            return r.status == 200
    except Exception:
        return False


def existing_hud_port():
    """Reuse a HUD server left running by an earlier launch, if any."""
    cands = []
    try:
        cands.append(int(PORT_FILE.read_text().strip()))
    except Exception:
        pass
    cands += [8766, 8767, 8768, 8769]
    for p in cands:
        if p and http_ok(p):
            return p
    return None


def find_edge():
    env = os.environ
    cands = [
        Path(env.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
        Path(env.get("ProgramFiles", r"C:\Program Files")) / "Microsoft/Edge/Application/msedge.exe",
        Path(env.get("LOCALAPPDATA", "")) / "Microsoft/Edge/Application/msedge.exe",
    ]
    for c in cands:
        if c.exists():
            return str(c)
    return shutil.which("msedge")


def rotate_log(path, limit=5_000_000):
    try:
        if path.exists() and path.stat().st_size > limit:
            path.replace(path.with_suffix(".log.old"))
    except Exception:
        pass


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):  # noqa: A003
        pass

    def end_headers(self):
        # HUD files must never be served from the browser cache: the Edge app window keeps a persistent
        # profile, and heuristic caching of an old nav.js/hud.css made UI updates appear not to work.
        if not self.path.startswith("/__tile/"):
            self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def do_GET(self):
        # Local tile endpoint for the HUD's 2D slippy map: /__tile/{z}/{x}/{y}.png -> AMap road tile PNG,
        # cached on disk in ~/.jarvis/map-tiles (same cache the stitched 3D map uses).
        if self.path.startswith("/__tile/"):
            self._serve_tile()
            return
        super().do_GET()

    def _serve_tile(self):
        import re as _re
        m = _re.match(r"^/__tile/(\d{1,2})/(\d{1,8})/(\d{1,8})\.png$", self.path.split("?")[0])
        data = None
        if m:
            z, x, y = map(int, m.groups())
            try:
                from jarvis.plugins import amap
                data = amap.tile_bytes(x, y, z)
            except Exception:
                data = None
        try:
            if data:
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "public, max-age=86400")
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()
        except (BrokenPipeError, ConnectionResetError):
            pass


def start_hud_server():
    """Serve hud/ from this process on the first free localhost port. Returns (port, server) or (None, None)."""
    unknown = partial(QuietHandler, directory=str(ROOT / "hud"))
    for p in range(8766, 8786):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", p), unknown)
        except OSError:
            continue
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        return p, srv
    return None, None


def main():
    paths.ensure()
    edge = find_edge()
    if not edge:
        log("Edge not found, falling back to app/window.py (pywebview)")
        os.execv(venv_exe("python.exe"), [venv_exe("python.exe"), str(ROOT / "app" / "window.py")])

    voice_py = venv_exe("python.exe")
    env = {**os.environ, "PYTHONPATH": str(ROOT), "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8",
           "PYTHONFAULTHANDLER": "1"}

    base_py = Path(sys.executable).with_name("python.exe")
    venv_dir = paths.APP / "venv"
    voice_base_env = {**env, "VIRTUAL_ENV": str(venv_dir),
                      "PYTHONPATH": str(ROOT) + os.pathsep + str(venv_dir / "Lib" / "site-packages")}
    voice_cmd = [str(base_py), "-m", "jarvis"] if base_py.exists() else [voice_py, "-m", "jarvis"]

    def start_voice():
        rotate_log(VOICE_LOG)
        svc_env = {**voice_base_env, "JARVIS_STAY_ON": "1"}
        variants = [
            subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
            | getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0x01000000),
            getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
            0,
        ]
        for i, flags in enumerate(variants):
            logf = open(VOICE_LOG, "a", encoding="utf-8")
            try:
                svc = subprocess.Popen(voice_cmd, cwd=str(ROOT), env=svc_env, stdin=subprocess.DEVNULL,
                                       stdout=logf, stderr=subprocess.STDOUT, creationflags=flags, close_fds=False)
            except OSError as e:
                log(f"voice spawn variant {i} failed to create: {e!r}")
                continue
            time.sleep(1.5)
            if svc.poll() is None:
                log(f"voice service started pid={svc.pid} (persistent, flags={flags:#x})")
                break
            log(f"voice spawn variant {i} exited rc={svc.poll()}, trying next")
        for _ in range(300):
            if tcp_open(VOICE_PORT):
                return True
            time.sleep(0.3)
        log("voice service did not start listening in 90s; see voice.log")
        return False

    # 1. voice service: persistent (STAY_ON) and detached, reused if already listening
    if tcp_open(VOICE_PORT):
        log("voice service already running; reusing it")
    else:
        start_voice()

    # 2. HUD static server, hosted inside this process (no extra child process needed)
    port, server = existing_hud_port(), None
    if port:
        log(f"reusing hud server on 127.0.0.1:{port}")
    else:
        port, server = start_hud_server()
        if server:
            log(f"hud server serving on 127.0.0.1:{port}")
            try:
                PORT_FILE.write_text(str(port))
            except Exception:
                pass

    # 3. open the Edge app window
    profile = paths.APP / "edge-profile"
    url = f"http://127.0.0.1:{port}/index.html?v={int(time.time())}"      # unique URL: never a stale cached HUD
    args = [edge, f"--app={url}", f"--user-data-dir={profile}", "--no-first-run", "--no-default-browser-check",
            "--window-size=1440,900", "--autoplay-policy=no-user-gesture-required"]
    dbg_port = os.environ.get("JARVIS_DEBUG_PORT")
    if dbg_port:                                  # optional local DevTools endpoint for troubleshooting
        args.append(f"--remote-debugging-port={dbg_port}")
    log("opening Edge app window: " + " ".join(args))
    try:
        spawn_detached(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        log(f"Edge failed: {e!r}")
    log("launcher done (services stay running)")

    # 4. if we own the HUD server, stay alive as a supervisor: restart the voice service if it ever stops
    if server:
        while True:
            time.sleep(5)
            if not tcp_open(VOICE_PORT):
                log("voice service not responding; restarting it")
                time.sleep(1.5)
                if not tcp_open(VOICE_PORT):
                    try:
                        start_voice()
                    except Exception as e:
                        import traceback
                        log("restart failed: " + repr(e))
                        try:
                            open(LOG.with_name("launcher-traceback.log"), "a", encoding="utf-8").write(traceback.format_exc())
                        except Exception:
                            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
