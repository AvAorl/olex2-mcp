import json
import os
import re
import time
import traceback
from pathlib import Path

import olex
import olx
from olexFunctions import OlexFunctions

OVm = OlexFunctions()
base = Path(globals()["MCP_STATE"])  # Injected by the local customScripts hook.
ipc = base / "ipc"
actions = dict(
    q_off="showq a false",
    q_on="showq a true",
    h_off="showh a false",
    h_on="showh a true",
    labels="labels",
    cell="cell",
    ellipsoids="telp",
    white="grad 16777215 16777215 16777215 16777215",
    view_a="matr 100",
    view_b="matr 010",
    view_c="matr 001",
    expand="pack 0 1 0 1 0 1",
    asymmetric="fuse",
)
actions.update(
    balls="pers",
    wire="proj",
    spacefill="sfil",
    tubes="tubes",
    thin="brad 0.08",
    normal_bonds="brad 0.1",
    small="azoom 75",
    normal_atoms="azoom 100",
    polyhedra="mask atoms 37",
    refresh="refresh",
)
previous = {}
pending = []


def respond(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf8")
    tmp.replace(path)


def checkview(p):
    if not Path(p).drive.endswith(":"):
        raise ValueError("Local viewer only")
    p = Path(p).resolve()
    if (
        p.parent.parent != base / "work"
        or not re.fullmatch(r"v[0-9a-f]{16}", p.parent.name)
        or p.name != "model.res"
    ):
        raise ValueError("Only isolated viewer copies")
    return p


def mcptick():
    try:
        if re.search(r"[^\w :./\\-]", str(base)):
            raise ValueError("Unsafe state path for Olex2")
        current = olx.FileFull()
        while pending:
            reply, obj, before, material = pending.pop()
            after = olx.GetMaterial(obj)
            respond(
                reply,
                dict(
                    result="1" if material == after else "0",
                    before=before,
                    after=after,
                    file=current,
                ),
            )
        roots = json.loads((base / "settings.json").read_text(encoding="utf-8-sig"))[
            "projects"
        ].values()
        if current and Path(current).parent not in [Path(r) for r in roots]:
            try:
                checkview(current)
            except ValueError:
                return
        info = dict(pid=os.getpid(), time=time.time(), file=current)
        respond(ipc / ("live-%s.json" % os.getpid()), info)
        for req in ipc.glob("*.ask"):
            if not re.fullmatch("[a-f0-9]{32}", req.stem):
                continue
            try:
                job = json.loads(req.read_text(encoding="utf8"))
                if abs(time.time() - job["time"]) > 12 or job["pid"] != os.getpid():
                    continue
                req.unlink()
                key = job["action"]
                if key == "open":
                    target = checkview(job["file"])
                    if current and Path(current).resolve() != target:
                        checkview(current)
                    cmd = 'reap "' + target.as_posix() + '"'
                else:
                    checkview(current)
                    if current != job["file"]:
                        raise ValueError("Structure changed")
                    if key == "colour":
                        element = job["element"]
                        if element not in ("Eu", "C", "N", "O", "H", "F"):
                            raise ValueError("element")
                        obj = element + ".Sphere"
                        colour = job["colour"]
                        before = olx.GetMaterial(obj)
                        if not before or ";" not in before:
                            raise ValueError("no material")
                        previous.setdefault(obj, before)
                        material = previous[obj]
                        if colour != "restore":
                            if not re.fullmatch("[0-9a-fA-F]{6}", colour):
                                raise ValueError("RGB")
                            fields = material.split(";")
                            rgb = int.from_bytes(bytes.fromhex(colour), "little")
                            for j in (1, 2):
                                if j < len(fields) and fields[j].isdigit():
                                    fields[j] = str((int(fields[j]) & 0xFF000000) | rgb)
                            material = ";".join(fields)
                        if not re.fullmatch("[0-9;,. -]+", material):
                            raise ValueError("Unexpected material")
                        olx.SetMaterial(obj, material)
                        pending.append(
                            (req.with_suffix(".reply"), obj, before, material)
                        )
                        continue
                    elif key in ("image", "hd"):
                        cmd = (
                            'pict -pq "'
                            + (ipc / (req.stem + ".png")).as_posix()
                            + '" '
                            + ("3" if key == "hd" else "1")
                        )
                    else:
                        cmd = actions[key]
                r = olex.m(cmd)
                result = dict(command=cmd, result=str(r), file=olx.FileFull())
            except Exception:
                result = dict(error=traceback.format_exc())
            respond(req.with_suffix(".reply"), result)
    except Exception:
        (ipc / "error.txt").write_text(traceback.format_exc(), encoding="utf8")
    finally:
        olx.Schedule(1, "spy.mcptick()", g=True)


OVm.registerFunction(mcptick)
mcptick()
