"""Local interactive authorization. Deliberately not exposed over MCP."""

import json
import os
import re
from pathlib import Path

from .paths import state

base = state()
settings = base / "settings.json"


def register(alias, directory, mode):
    data = json.loads(settings.read_text("utf-8-sig"))
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_-]{0,39}", alias) or re.fullmatch(
        "[wvr][0-9a-f]{16}", alias
    ):
        raise ValueError("Invalid or reserved alias")
    if mode not in ["read", "auto", "remove"]:
        raise ValueError("Invalid mode")
    if alias in data["automatic"]:
        data["automatic"].remove(alias)
    if mode == "remove":
        del data["projects"][alias]
    else:
        path = Path(str(directory).strip('"'))
        if (
            not path.is_absolute()
            or not path.drive.endswith(":")
            or path.resolve(strict=True) != path
        ):
            raise ValueError("Use a direct local directory")
        if (
            not path.is_dir()
            or path == Path(path.anchor)
            or path.is_relative_to(base)
            or base.is_relative_to(path)
            or not path.drive.endswith(":")
        ):
            raise ValueError("Choose a dedicated local directory")
        if not any(
            p.suffix.lower() in (".res", ".ins", ".cif") for p in path.iterdir()
        ):
            raise ValueError("No structure file")
        if alias in data["projects"] and Path(data["projects"][alias]) != path:
            raise ValueError("Alias in use")
        data["projects"][alias] = str(path)
        if mode == "auto":
            data["automatic"].append(alias)
    tmp = settings.with_suffix(".new")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf8")
    os.replace(tmp, settings)


if __name__ == "__main__":
    print("Authorize one trusted folder only. First read backs up ALL subfolders.")
    alias = input("Alias e.g. sample > ").strip()
    mode = (
        input("Mode [read], auto (unchanged refinement) or remove > ").strip() or "read"
    )
    directory = (
        input("Absolute project directory > ").strip() if mode != "remove" else ""
    )
    if input(f"{alias}  {mode}  {directory}  Type YES to confirm > ") == "YES":
        register(alias, directory, mode)
        print("Updated. Check get_olex2_status.")
