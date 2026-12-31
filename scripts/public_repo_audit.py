#!/usr/bin/env python3
"""Public repository audit.

Scans the repository for things that should never be published:
  * forbidden files (.env, private keys, databases, ...),
  * hardcoded secrets (API keys, tokens, private key blocks),
  * personal data (email addresses) -- reported as a warning.

Exit code 0 = clean, 1 = a blocking problem was found.

The rules live in ``scripts/audit_rules.json`` so this script and its
PowerShell twin stay in sync.
"""

from __future__ import annotations

import fnmatch
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = Path(__file__).resolve().parent / "audit_rules.json"


def load_rules() -> dict:
    with RULES_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def is_excluded_dir(path: Path, exclude_dirs: list[str]) -> bool:
    return any(part in exclude_dirs for part in path.parts)


def rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def iter_files(exclude_dirs: list[str], exclude_files: list[str]):
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if is_excluded_dir(path.relative_to(REPO_ROOT), exclude_dirs):
            continue
        if rel(path) in exclude_files:
            continue
        yield path


def check_forbidden_files(rules: dict) -> list[str]:
    problems: list[str] = []
    patterns = rules.get("forbidden_files", [])
    for path in iter_files(rules.get("exclude_dirs", []), rules.get("exclude_files", [])):
        name = path.name
        relpath = rel(path)
        for pattern in patterns:
            if fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(relpath, pattern):
                problems.append(f"Forbidden file present: {relpath} (matched '{pattern}')")
                break
    return problems


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None  # binary or unreadable -> skip


def scan_contents(rules: dict) -> tuple[list[str], list[str]]:
    secrets: list[str] = []
    pii: list[str] = []

    secret_patterns = [(r["name"], re.compile(r["pattern"])) for r in rules.get("secret_patterns", [])]
    pii_patterns = [(r["name"], re.compile(r["pattern"])) for r in rules.get("pii_patterns", [])]
    allowlist = rules.get("pii_allowlist", [])

    for path in iter_files(rules.get("exclude_dirs", []), rules.get("exclude_files", [])):
        text = read_text(path)
        if text is None:
            continue
        relpath = rel(path)

        for name, rx in secret_patterns:
            for m in rx.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                secrets.append(f"Possible secret ({name}) in {relpath}:{line}")

        for name, rx in pii_patterns:
            for m in rx.finditer(text):
                value = m.group(0)
                if any(allowed in value for allowed in allowlist):
                    continue
                line = text.count("\n", 0, m.start()) + 1
                pii.append(f"Possible personal data ({name}) in {relpath}:{line} -> {value}")

    return secrets, pii


def main() -> int:
    rules = load_rules()

    print("=== Public repo audit ===")
    print(f"Repository: {REPO_ROOT}\n")

    forbidden = check_forbidden_files(rules)
    secrets, pii = scan_contents(rules)

    blocking = forbidden + secrets

    if forbidden:
        print("[FAIL] Forbidden files:")
        for item in forbidden:
            print(f"  - {item}")
        print()

    if secrets:
        print("[FAIL] Hardcoded secrets:")
        for item in secrets:
            print(f"  - {item}")
        print()

    if pii:
        print("[WARN] Personal data (review, not blocking):")
        for item in pii:
            print(f"  - {item}")
        print()

    if blocking:
        print(f"Audit FAILED: {len(blocking)} blocking issue(s) found.")
        return 1

    print("Audit passed: no forbidden files or secrets found.")
    if pii:
        print("(Personal-data warnings above are informational only.)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
