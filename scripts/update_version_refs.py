"""Point the default Minecraft version in the repo at a newly built release."""
from __future__ import annotations

import re
from pathlib import Path

from src.versioned_json import version_key

ROOT = Path(__file__).resolve().parents[1]

# Each pattern's first group is kept and the version following it is replaced
VERSION_REFS = {
    "src/constants.py": [r'(BACKUP_VERSION = ")[\d.]+'],
    "src/config.json": [r'("selected_mc_version": ")[\d.]+', r'("latest_mc_version": ")[\d.]+'],
    "README.md": [r"(\d through )\d+(?:\.\d+)*", r"(\(every release in between\), with )\d+(?:\.\d+)*"],
}


def update_version_refs(version: str, root: Path = ROOT) -> list[str]:
    """Return the files changed. Does nothing if version is older than the current default."""
    constants = (root / "src/constants.py").read_text(encoding="utf-8")
    current = re.search(r'BACKUP_VERSION = "([\d.]+)"', constants).group(1)
    if version_key(version) < version_key(current):
        return []

    updates = {}
    for name, patterns in VERSION_REFS.items():
        path = root / name
        old = text = path.read_bytes().decode("utf-8")
        for pattern in patterns:
            text, count = re.subn(pattern, lambda match: match.group(1) + version, text)
            if count != 1:
                raise ValueError(f"Expected one match for {pattern!r} in {name}, found {count}")
        if text != old:
            updates[name] = text

    # Written only once every pattern has matched, keeping line endings as they were
    for name, text in updates.items():
        (root / name).write_bytes(text.encode("utf-8"))
    return list(updates)
