#!/usr/bin/env python3
"""Repository hygiene / compliance self-check (stdlib only).

Usage:
    python tools/compliance/check_repo.py            # working tree + tracked files
    python tools/compliance/check_repo.py --history  # also scan every Git commit for secrets/identities
    python tools/compliance/check_repo.py --json     # machine-readable output
    python tools/compliance/check_repo.py --root PATH

Exit code 0 = no high-risk findings, 1 = findings that must be fixed before publishing.
This is a hygiene aid, not a legal review; see NOTICE.md for licence restrictions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
EXPECTED_LICENSE_SHA256 = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"

SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "env", "node_modules", "dist", "build",
             ".idea", ".vscode", ".pytest_cache", ".mypy_cache", "models", ".jarvis"}

# (name, regex, severity) -- high-risk secrets that must never be committed
SECRET_PATTERNS = [
    ("api-key/sk-", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "high"),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "high"),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "high"),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), "high"),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b"), "high"),
    ("private-key-block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "high"),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}\b"), "high"),
    ("inline-amap-key", re.compile(r"(?:amap|gaode|高德)[^\n]{0,60}?\b[0-9a-f]{32}\b", re.I), "high"),
    ("password-assignment", re.compile(
        r"(?i)(?:api[_-]?key|apikey|secret[_-]?key|access[_-]?token|password|passwd)[ \t]*[:=][ \t]*[\"']([^\"'\s]{10,})[\"']"), "high"),
]
PLACEHOLDER_RE = re.compile(r"your|example|placeholder|change[_-]?me|xxx|dummy|fake|test[-_]?key|^<.*>$|^\.\.\.$|^sk-\.\.\.$", re.I)

# Personal absolute paths (username / home dir)
PERSONAL_PATH_PATTERNS = [
    ("windows-user-path", re.compile(r"[A-Za-z]:\\+Users\\+([^\\\s\"'<>|/:]+)"), "high"),
    ("unix-user-path", re.compile(r"/(?:Users|home)/([A-Za-z0-9._-]+)/"), "high"),
]

FORBIDDEN_BASENAMES = {
    ".env", "config.json", "mihome.json", "credentials.json", "secrets.json", ".netrc",
    ".pypirc", ".npmrc", "id_rsa", "id_ed25519", "known_hosts", "schedule.json",
}
FORBIDDEN_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".kdbx", ".sqlite", ".sqlite3",
                      ".db", ".log", ".pyc", ".pyo", ".orig", ".bak", ".orig-backup", ".part")
REQUIRED_FILES = [
    "LICENSE", "README.md", "NOTICE.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md",
    ".gitignore", "requirements.txt", "config.example.json", "app/models.json",
    "LICENSES/README.md", "tools/compliance/check_repo.py",
]
REQUIRED_LICENCE_FILES = [
    "hud/vendor/three/LICENSE", "jarvis/plugins/mihome/LICENSE.token_extractor",
    "LICENSES/OFL-1.1/Saira.txt", "LICENSES/OFL-1.1/Michroma.txt", "LICENSES/OFL-1.1/JetBrainsMono.txt",
    "LICENSES/OFL-1.1/Orbitron.txt", "LICENSES/OFL-1.1/Rajdhani.txt",
    "LICENSES/Apache-2.0/Syncopate-LICENSE.txt", "LICENSES/MIT/Silero-VAD.txt",
    "LICENSES/MIT/anatomy-raptor-figure.txt", "models-bundle/silero_vad.LICENSE.txt",
]
GITIGNORE_RULES = {
    ".env": [".env"],
    "config.json": ["config.json"],
    "mihome.json": ["mihome.json"],
    "*.log": ["*.log"],
    "*.key": ["*.key"],
    "*.pem": ["*.pem"],
    "__pycache__/": ["__pycache__/"],
    "*.pyc": ["*.pyc", "*.py[cod]"],
    "/models/": ["/models/"],
}
REQUIRED_README_MARKERS = ["shitoudaidi/GDDXX-Jarvis", "Wtt-01", "GPL-3.0", "NOTICE.md"]
REQUIRED_NOTICE_MARKERS = ["GPL-3.0", "shitoudaidi/GDDXX-Jarvis", "Wtt-01", "MIT", "Apache-2.0", "OFL 1.1"]

TEXT_EXTS = {".py", ".js", ".css", ".html", ".md", ".txt", ".json", ".yml", ".yaml", ".sh", ".ps1",
             ".iss", ".plist", ".cmd", ".bat", ".toml", ".ini", ".cfg", ".csv", ".tsv", ".xml", ".svg"}
MAX_TEXT_BYTES = 4_000_000


def run_git(root: Path, *args: str):
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
        if p.returncode != 0:
            return None
        return p.stdout.decode("utf-8", "replace")
    except Exception:
        return None


def tracked_files(root: Path):
    out = run_git(root, "ls-files", "-z")
    if out is None:
        return None
    return [f for f in out.split("\0") if f]


def walk_files(root: Path):
    files = []
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in fs:
            p = Path(d) / f
            files.append(p.relative_to(root).as_posix())
    return sorted(files)


def is_forbidden_name(rel: str):
    name = rel.rsplit("/", 1)[-1].lower()
    if name == ".env.example" or name.endswith(".env.example"):
        return None
    if name in FORBIDDEN_BASENAMES or name.startswith(".env.") or name == ".env":
        return "forbidden config/secret filename"
    if name.endswith(FORBIDDEN_SUFFIXES):
        return "forbidden file type"
    parts = rel.lower().split("/")
    if any(p in ("__pycache__", "node_modules", ".venv", "venv", ".jarvis") for p in parts[:-1]):
        return "forbidden directory"
    if parts[0] in ("dist", "build", "models", "venv", ".venv", "node_modules"):
        return "forbidden top-level directory"
    return None


def scan_text(rel: str, text: str, findings: list):
    lines = text.splitlines()
    for name, rx, sev in SECRET_PATTERNS:
        for m in rx.finditer(text):
            val = m.group(1) if m.groups() else m.group(0)
            if name == "password-assignment" and PLACEHOLDER_RE.search(val):
                continue
            if name == "api-key/sk-" and val.lower().startswith("sk-..."):
                continue
            line_no = text.count("\n", 0, m.start()) + 1
            snippet = lines[line_no - 1].strip()[:140] if line_no - 1 < len(lines) else ""
            findings.append({"severity": sev, "kind": "secret", "rule": name, "file": rel,
                             "line": line_no, "detail": snippet})
    for name, rx, sev in PERSONAL_PATH_PATTERNS:
        for m in rx.finditer(text):
            user = m.group(1)
            if user.startswith(("<", "%", "$", "*", "{")) or user.lower() in ("user", "username", "name", "yourname"):
                continue
            line_no = text.count("\n", 0, m.start()) + 1
            snippet = lines[line_no - 1].strip()[:140] if line_no - 1 < len(lines) else ""
            findings.append({"severity": sev, "kind": "personal-path", "rule": name, "file": rel,
                             "line": line_no, "detail": snippet})


def check(root: Path, scan_history=False):
    errors, warnings, info = [], [], []
    tracked = tracked_files(root)
    if tracked is None:
        tracked = walk_files(root)
        info.append("Not a Git repository (or git unavailable): scanning working tree.")
    else:
        info.append(f"Git repository: scanning {len(tracked)} tracked files.")

    # tracked / working tree hygiene
    for f in tracked:
        why = is_forbidden_name(f)
        if why:
            errors.append({"severity": "high", "kind": "forbidden-file", "file": f, "detail": why})
        p = root / f
        if not p.is_file():
            warnings.append({"severity": "medium", "kind": "missing-worktree-file", "file": f,
                             "detail": "tracked but missing on disk"})
            continue
        if p.suffix.lower() in TEXT_EXTS and p.stat().st_size <= MAX_TEXT_BYTES:
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            scan_text(f, text, errors)

    # local (possibly ignored) forbidden files
    tracked_set = set(tracked)
    for f in walk_files(root):
        if f in tracked_set:
            continue
        why = is_forbidden_name(f)
        if why and (f.endswith(".env") or "/.env." in "/" + f or f.endswith((".key", ".pem", ".p12", ".pfx"))):
            warnings.append({"severity": "medium", "kind": "local-sensitive-file", "file": f,
                             "detail": "present locally but not tracked; keep ignored, never commit"})

    # required files / docs
    for f in REQUIRED_FILES + REQUIRED_LICENCE_FILES:
        if not (root / f).is_file():
            errors.append({"severity": "high", "kind": "missing-required-file", "file": f, "detail": "required file not found"})
    lic = root / "LICENSE"
    if lic.is_file():
        lic_bytes = lic.read_bytes()
        sha = hashlib.sha256(lic_bytes).hexdigest()
        if sha != EXPECTED_LICENSE_SHA256:
            errors.append({"severity": "high", "kind": "licence-changed", "file": "LICENSE",
                           "detail": f"sha256 {sha} != expected GPL-3.0 text {EXPECTED_LICENSE_SHA256}"})
        if b"GNU GENERAL PUBLIC LICENSE" not in lic_bytes or b"Version 3" not in lic_bytes:
            errors.append({"severity": "high", "kind": "licence-not-gpl3", "file": "LICENSE", "detail": "GPL-3.0 header missing"})
    gi = root / ".gitignore"
    if gi.is_file():
        gtxt = gi.read_text(encoding="utf-8", errors="ignore")
        for tok, alts in GITIGNORE_RULES.items():
            if not any(a in gtxt for a in alts):
                errors.append({"severity": "high", "kind": "gitignore-missing", "file": ".gitignore",
                               "detail": f"missing ignore rule for: {tok}"})
    for rel, markers in (("README.md", REQUIRED_README_MARKERS), ("NOTICE.md", REQUIRED_NOTICE_MARKERS)):
        p = root / rel
        if p.is_file():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for m in markers:
                if m not in txt:
                    warnings.append({"severity": "medium", "kind": "doc-marker-missing", "file": rel,
                                     "detail": f"expected mention: {m}"})

    # large files (informational)
    if tracked:
        for f in tracked:
            p = root / f
            if p.is_file() and p.stat().st_size > 5_000_000:
                warnings.append({"severity": "low", "kind": "large-file", "file": f,
                                 "detail": f"{p.stat().st_size} bytes > 5 MB; confirm it belongs in Git"})
    # config example must stay placeholder-only
    ce = root / "config.example.json"
    if ce.is_file():
        scan_text("config.example.json", ce.read_text(encoding="utf-8", errors="ignore"), errors)

    if scan_history:
        if run_git(root, "rev-parse", "--is-inside-work-tree") is None:
            warnings.append({"severity": "medium", "kind": "history", "file": ".git", "detail": "--history requested but not a git repo"})
        else:
            commits = (run_git(root, "rev-list", "--all") or "").split()
            bad_rx = [rx.pattern for _, rx, _ in SECRET_PATTERNS[:8]]
            bad_rx += [rx.pattern for _, rx, _ in PERSONAL_PATH_PATTERNS]
            comb = "|".join(f"(?:{p})" for p in bad_rx)
            for c in commits:
                out = run_git(root, "grep", "-I", "-n", "-E", comb, c, "--", ".")
                if out:
                    for line in out.splitlines()[:20]:
                        errors.append({"severity": "high", "kind": "history-secret", "file": ".git",
                                       "line": c[:7], "detail": line[:180]})
            ids = sorted(set((run_git(root, "log", "--all", "--format=%an <%ae>") or "").strip().splitlines()))
            for ident in ids:
                if ident:
                    if "noreply" in ident.lower():
                        info.append(f"git author: {ident}")
                    else:
                        warnings.append({"severity": "medium", "kind": "git-author-identity", "file": ".git",
                                         "detail": f"commit author exposes a real-looking identity: {ident}"})
            info.append(f"Git history scanned: {len(commits)} commit(s).")

    return {"errors": errors, "warnings": warnings, "info": info}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(DEFAULT_ROOT), help="repository root (default: project root)")
    ap.add_argument("--history", action="store_true", help="also scan all Git commits for secrets and author emails")
    ap.add_argument("--json", action="store_true", help="print JSON")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    result = check(root, args.history)
    result["root"] = str(root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for line in result["info"]:
            print("[INFO]", line)
        for w in result["warnings"]:
            print(f"[WARN] {w['severity']} {w['kind']}: {w['file']} {w.get('line', '')} {w.get('detail', '')}")
        for e in result["errors"]:
            print(f"[FAIL] {e['severity']} {e['kind']}: {e['file']} {e.get('line', '')} {e.get('detail', '')}")
        print(f"\n{len(result['errors'])} error(s), {len(result['warnings'])} warning(s).")
        print("RESULT:", "PASS" if not result["errors"] else "FAIL")
    sys.exit(0 if not result["errors"] else 1)


if __name__ == "__main__":
    main()
