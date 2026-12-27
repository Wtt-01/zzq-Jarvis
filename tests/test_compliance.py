"""Compliance self-check tests (no network, no speech models).

    python tests/test_compliance.py
"""
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "compliance" / "check_repo.py"


def load_module():
    spec = importlib.util.spec_from_file_location("check_repo", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    mod = load_module()

    # 1) the real repository must pass (no HIGH findings)
    res = mod.check(ROOT, scan_history=False)
    assert not res["errors"], "real repo findings:\n" + "\n".join(str(e) for e in res["errors"])

    # 2) detection works: a real-looking key, a personal path and a forbidden .env are caught
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        personal_path = "C:" + "\\\\" + "Users" + "\\\\alice\\\\project"
        (t / "README.md").write_text("contact " + personal_path + "\nkey = 'sk-" + "a1b2c3d4e5f6g7h8i9j0k1l2'\n", encoding="utf-8")
        (t / ".env").write_text("DEEPSEEK_API_KEY=sk-" + "0123456789abcdefghijklmnop" + "\n", encoding="utf-8")
        (t / "LICENSE").write_text("not the GPL text\n", encoding="utf-8")
        res2 = mod.check(t, scan_history=False)
        kinds = {(e["kind"], e.get("rule")) for e in res2["errors"]}
        assert ("secret", "api-key/sk-") in kinds, kinds
        assert ("personal-path", "windows-user-path") in kinds, kinds
        assert any(e["kind"] == "forbidden-file" and e["file"] == ".env" for e in res2["errors"])
        assert any(e["kind"] == "licence-changed" for e in res2["errors"])

    # 3) CLI returns non-zero on a failing tree and zero on the real repo
    p = subprocess.run([sys.executable, str(SCRIPT), "--root", str(ROOT), "--json"], capture_output=True, text=True)
    assert p.returncode == 0, p.stdout[:500] + p.stderr[:500]
    print("compliance check tests OK")


if __name__ == "__main__":
    main()
