"""Stop the persistent Jarvis helpers (launcher + hud server, voice service) and the Edge app window."""
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import psutil  # noqa: E402

PORTS = {int(os.environ.get("JARVIS_VOICE_PORT", 8765)), *range(8766, 8786)}
ROOT_STR = str(ROOT).lower()


def targets():
    pids = set()
    for c in psutil.net_connections(kind="tcp"):
        if c.status == psutil.CONN_LISTEN and c.laddr and c.laddr.port in PORTS and c.pid:
            pids.add(c.pid)
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            name = (p.info["name"] or "").lower()
            cmd = " ".join(p.info["cmdline"] or []).lower()
            if name == "msedge.exe" and "edge-profile" in cmd:
                pids.add(p.info["pid"])
            if name.startswith("python") and ("launch_edge.py" in cmd or "-m jarvis" in cmd):
                pids.add(p.info["pid"])
        except Exception:
            pass
    return pids


def main():
    pids = targets()
    killed = []
    for pid in pids:
        try:
            proc = psutil.Process(pid)
            killed.append(f"{pid} {proc.name()}")
            proc.terminate()
        except Exception:
            pass
    time.sleep(1.5)
    for pid in list(pids):
        try:
            proc = psutil.Process(pid)
            if proc.is_running():
                proc.kill()
        except Exception:
            pass
    print("stopped: " + ", ".join(killed) if killed else "nothing to stop")


if __name__ == "__main__":
    main()
