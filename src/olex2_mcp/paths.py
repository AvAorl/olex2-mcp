"""State is private to the local Windows account, outside the package."""

import json
import os
from pathlib import Path


def state():
    base = Path(
        os.environ.get("OLEX2_MCP_HOME")
        or Path(os.getenv("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        / "olex2-mcp"
    )
    if (
        not base.is_absolute()
        or not base.drive.endswith(":")
        or base.resolve() != base
        or base == Path(base.anchor)
    ):
        raise ValueError("Choose a direct local state directory")
    for name in ("ipc", "work", "plans", "history"):
        folder = base / name
        folder.mkdir(parents=True, exist_ok=True)
        if folder.resolve() != folder or folder.is_junction() or folder.is_symlink():
            raise ValueError("Linked state")
    cfg = base / "settings.json"
    if not cfg.exists():
        with cfg.open("x", encoding="utf8") as f:
            json.dump(dict(projects={}, automatic=[]), f)
    return base


def installation():
    override = os.getenv("OLEX2_DIR")
    if override:
        p = Path(override)
        if not p.is_absolute() or not p.drive.endswith(":"):
            raise ValueError("Local absolute OLEX2_DIR required")
        return p
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion"
    ) as reg:
        parent = Path(winreg.QueryValueEx(reg, "ProgramFilesDir")[0])
    return next(
        (
            p
            for p in sorted(parent.glob("Olex2*"), reverse=True)
            if (p / "olex2.exe").is_file()
        ),
        parent / "Olex2",
    )
