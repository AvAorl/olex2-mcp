"""Manage only a new Olex2 user hook. Never replace an existing script."""

import hashlib
import json
import os
import sys
from pathlib import Path

import olex2_mcp
from olex2_mcp.paths import state

receipt = Path(sys.prefix) / ".hook.json"


def install(site):
    sites = (
        [Path(site)]
        if site
        else list((Path(os.environ["APPDATA"]) / "Olex2Data").glob("*/site-packages"))
    )
    if len(sites) != 1 or not sites[0].is_dir() or sites[0].name != "site-packages":
        raise ValueError("Specify one existing Olex2 user site-packages with -Site")
    target = sites[0].resolve() / "customScripts.py"
    bridge = Path(olex2_mcp.__file__).with_name("bridge.py")
    code = f"""# Managed by olex2-mcp
import example
import runpy
runpy.run_path({ascii(str(bridge))}, init_globals={{'MCP_STATE': {ascii(str(state()))}}})
""".encode("ascii")
    with target.open("xb") as f:
        f.write(code)
    receipt.write_text(json.dumps([str(target), hashlib.sha256(code).hexdigest()]))


def remove():
    path, digest = json.loads(receipt.read_text())
    target = Path(path)
    if (
        target.name != "customScripts.py"
        or target.is_symlink()
        or hashlib.sha256(target.read_bytes()).hexdigest() != digest
        or not target.read_bytes().startswith(b"# Managed by olex2-mcp")
    ):
        raise ValueError("Hook changed. Review manually.")
    target.unlink()
    receipt.unlink()


if __name__ == "__main__":
    if sys.argv[1] == "install":
        install(sys.argv[2] if len(sys.argv) > 2 else "")
    else:
        remove()
