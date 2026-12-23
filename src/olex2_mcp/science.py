import itertools
import math
import re

import gemmi as g
import numpy as np


def content(p):
    return p.read_bytes().decode("utf-8-sig", "replace")


def statistics(p):
    s = content(p)

    def last(rx, cast=float):
        v = re.findall(rx, s, re.IGNORECASE | re.M)
        return cast(v[-1]) if v else None

    n = last(r"for all\s+(\d+)\s+data", int)
    k = last(r"(?:/|REM)\s*(\d+) parameters", int)
    return dict(
        R1_gt=last(r"R1\s*=\s*([\d.]+) for\s+\d+ Fo"),
        R1_all=last(r"and\s+([\d.]+) for all\s+\d+ data"),
        wR2=last(r"wR2\s*=\s*([\d.]+),\s*GooF") or last(r"wR_ref\s*=\s*([\d.]+)"),
        GooF=last(r"(?:,\s*GooF\s*=\s*S\s*=|REM GOOF =)\s*([\d.]+)"),
        Rint=last(r"R(?:\(int\)|int)\s*=\s*([\d.]+)"),
        peak=last(r"Highest (?:difference )?peak\s+([-+.\d]+)"),
        hole=last(r"deepest hole\s+([-+.\d]+)"),
        max_shift_esd=last(r"Mean shift/esd.*?Maximum\s*=\s*([-+.\d]+)"),
        parameters=k,
        independent=last(r"^\s*(\d+)\s+Unique reflections,", int),
        data=n,
        data_per_parameter=round(n / k, 3) if n and k else None,
        warnings=[
            x.strip()
            for x in s.splitlines()
            if re.search(
                r"warning|error:|non.positive|cannot be|may be split and\s+[1-9]|^\s*\*\* [A-Za-z]|badly inconsistent",
                x,
                re.IGNORECASE,
            )
        ][:80],
    )


def parse(p):
    atoms = []
    if p.suffix.lower() == ".cif":
        doc = g.cif.read_string(content(p))
        block = next(b for b in doc if b.find_value("_cell_length_a"))
        st = g.make_small_structure_from_block(block)
        for a in st.sites:
            atoms.append(
                dict(
                    label=a.label,
                    element=a.element.name,
                    xyz=list(a.fract),
                    occupancy=a.occ,
                    u_iso=a.u_iso,
                    part=a.disorder_group,
                )
            )
        return dict(
            cell=st.cell.parameters,
            group=st.spacegroup_hm,
            Z=block.find_value("_cell_formula_units_Z"),
            formula=block.find_value("_chemical_formula_sum"),
            atoms=atoms,
        )
    if p.suffix.lower() not in (".ins", ".res"):
        raise ValueError("INS/RES/CIF only")
    # Join continued SHELX cards before interpreting atom and occupancy fields.
    cards = {}
    part = 0
    sf = []
    fv = []
    ops = [g.Op("x,y,z")]
    for line in re.sub(r"=\s*\r?\n\s*", " ", content(p)).splitlines():
        t = line.split("!")[0].split()
        if not t:
            continue
        key = t[0].upper()
        if key == "SYMM":
            ops.append(g.Op("".join(t[1:])))
        if key == "SFAC":
            sf.extend(t[1:2] if len(t) > 2 and re.search(r"\d", t[2]) else t[1:])
        if key == "FVAR":
            fv.extend(map(float, t[1:]))
        if key == "PART":
            part = int(t[1])
        if key in ("LATT", "CELL", "ZERR", "UNIT", "HKLF"):
            cards[key] = t[1:]
        if (
            key
            in "TITL REM CELL UNIT SFAC ZERR SYMM FVAR LATT WGHT SHEL BASF TWIN PLAN L.S. HKLF PART AFIX HFIX DEFS SIZE TEMP SUMP SADI DFIX DANG SIMU FLAT RIGU DELU ISOR SAME EADP EXYZ EQIV BOND CONF DISP FRAG RTAB HTAB BIND SWAT MPLA OMIT MERG".split()
        ):
            continue
        if (
            len(t) < 7
            or not t[1].isdigit()
            or not re.fullmatch("[A-Za-z][A-Za-z0-9_'-]*", key)
        ):
            continue
        try:
            x, y, z, f, *u = map(float, t[2:])
        except ValueError:
            continue
        q = bool(re.fullmatch("Q[0-9]+", key))
        i = int(t[1]) - 1
        if not q and not 0 <= i < len(sf):
            continue
        j = int(abs(f) // 10)
        w = abs(f) - 10 * j
        occ = (
            f
            if j == 0
            else w
            if j == 1
            else None
            if j > len(fv)
            else w * (fv[j - 1] if f > 0 else 1 - fv[j - 1])
        )
        a = dict(
            label=t[0],
            xyz=[x, y, z],
            element="Q" if q else sf[i].title(),
            sof=f,
            site_factor=occ,
            part=part,
            U=u[:6] if not q else u[:1],
        )
        if q:
            a["peak"] = u[-1] if len(u) > 1 else None
        if len(u) == 6:
            u11, m, n, r, s, b = u
            a["U_card_eigenvalues"] = np.linalg.eigvalsh(
                [[u11, b, s], [b, m, r], [s, r, n]]
            ).tolist()
        atoms.append(a)
    lat = int(cards.get("LATT", ["1"])[0])
    if not 1 <= abs(lat) <= 7:
        raise ValueError("LATT")
    cent = (
        g.find_spacegroup_by_name(
            ["", "P 1", "I 2 2 2", "R 3:H", "F 2 2 2", "A 1 2 1", "B 1 1 2", "C 1 2 1"][
                abs(lat)
            ]
        )
        .operations()
        .cen_ops
    )
    if lat > 0:
        ops += [g.Op("-x,-y,-z") * op for op in ops[:]]
    group = g.GroupOps([op.translated(v) for op in ops for v in cent])
    sg = g.find_spacegroup_by_ops(group)
    return dict(
        cell=list(map(float, cards["CELL"][1:7])),
        group=sg.xhm() if sg else None,
        ops=[o.triplet() for o in group],
        Z=cards.get("ZERR", [None])[0],
        sfac=sf,
        unit=cards.get("UNIT"),
        fvar=fv,
        atoms=atoms,
        hklf=cards.get("HKLF"),
    )


def geometry(d, label=None, cutoff=3.2):
    cell = g.UnitCell(*d["cell"])
    ops = (
        [g.Op(s) for s in d["ops"]]
        if "ops" in d
        else list(g.find_spacegroup_by_name(d["group"]).operations())
    )
    xyz = np.array([a["xyz"] for a in d["atoms"]])
    if not len(xyz):
        return []
    mat = np.array(cell.orth.mat)
    images = np.array([[op.apply_to_xyz(x) for x in xyz] for op in ops])
    out = []
    reach = np.linalg.norm(np.array(cell.frac.mat), axis=1) * cutoff
    if not np.all(np.isfinite(reach)) or max(reach) > 171:
        raise ValueError("Invalid cell")
    if math.prod(2 * int(v + 0.5) + 1 for v in reach) > 343:
        raise ValueError("Cutoff too large for cell")
    offsets = list(
        itertools.product(*(range(-int(v + 0.5), int(v + 0.5) + 1) for v in reach))
    )
    for i, a in enumerate(d["atoms"]):
        if label and a["label"].upper() != label.upper():
            continue
        delta = images - xyz[i]
        shifts = -np.rint(delta).astype(int)
        near = []
        seen = set()
        multi = 0
        for offset in offsets:
            v = (delta + shifts + offset) @ mat.T
            lengths = np.linalg.norm(v, axis=-1)
            multi += int(np.sum(lengths[:, i] < 0.01))
            for op, j in zip(*np.where((lengths < cutoff) & (lengths > 0.01))):
                key = (j, *v[op, j].round(4))
                if key in seen:
                    continue
                seen.add(key)
                b = d["atoms"][j]
                near.append(
                    dict(
                        atom=b["label"],
                        element=b["element"],
                        part=b["part"],
                        distance=round(float(lengths[op, j]), 4),
                        sym=ops[op].triplet(),
                        shift=(shifts[op, j] + offset).tolist(),
                        vector=v[op, j].round(5).tolist(),
                    )
                )
        near.sort(key=lambda n: n["distance"])
        out.append(
            dict(
                label=a["label"],
                element=a["element"],
                site_order=multi,
                occupancy=a.get("occupancy")
                if "occupancy" in a
                else None
                if a["site_factor"] is None
                else multi * a["site_factor"],
                neighbors=near,
            )
        )
    return out


def absences(d, hkl):
    if d.get("hklf") != ["4"]:
        raise ValueError("Only plain SHELX HKLF 4")
    strong = []
    allh = []
    for line in content(hkl).splitlines():
        if not line.strip():
            continue
        h = [int(line[i : i + 4]) for i in (0, 4, 8)]
        if not any(h):
            break
        intensity, s = float(line[12:20]), float(line[20:28])
        allh.append(h)
        if s > 0 and intensity > 3 * s:
            strong.append(h)
    if not strong:
        raise ValueError("No I > 3 sigma")
    arr = np.array(strong, dtype=np.int32)
    group = g.GroupOps([g.Op(s) for s in d["ops"]])
    cell = g.UnitCell(*d["cell"])
    hits = arr[group.systematic_absences(arr)]
    candidates = [
        sg.xhm()
        for sg in g.spacegroup_table()
        if cell.is_compatible_with_spacegroup(sg, 0.01)
        and not sg.operations().systematic_absences(arr).any()
    ]
    return dict(
        measured=len(allh),
        strong=len(arr),
        expected_absent=int(
            group.systematic_absences(np.array(allh, dtype=np.int32)).sum()
        ),
        violations=len(hits),
        examples=hits[:20].tolist(),
        metric_and_absence_candidates=candidates[:60],
        note="按原始观测计数，未合并。仅筛选当前轴设定，不能据此确定空间群，须核对等价反射、强度统计与低对称模型。",
    )


def diagnose(d, st):
    findings = []

    def add(
        issue,
        evidence,
        cause,
        test,
        command,
        watch="R1、wR2、GooF、差峰、ADP、shift/esd",
    ):
        findings.append(
            dict(
                issue=issue,
                evidence=evidence,
                possible=cause,
                verify=test,
                instruction=command,
                monitor=watch,
            )
        )

    if (st.get("R1_gt") or 0) > 0.08 or (st.get("wR2") or 0) > 0.20:
        add(
            "拟合偏差较高",
            st,
            "吸收校正、指认、无序、遗漏对称或孪晶",
            "先核对 Rint、系统消光、差图，再独立验证孪晶律",
            "FMAP 2；TWIN/BASF 仅供确认后评估",
        )
    if max(abs(st.get(k) or 0) for k in ["peak", "hole"]) > 1:
        add(
            "差图极值需核对",
            [st.get("peak"), st.get("hole")],
            "重原子截断效应、吸收或缺失组分",
            "看峰与 Eu 距离、正负成对情况和孔道重复性",
            "PLAN 20",
        )
    if abs(st.get("max_shift_esd") or 0) > 0.01:
        add(
            "收敛需检查",
            st["max_shift_esd"],
            "参数相关或振荡",
            "检查最大位移对应的参数",
            "L.S. 4",
        )
    for a in d["atoms"]:
        ev = a.get("U_card_eigenvalues")
        if ev and (ev[0] <= 0 or ev[-1] > 6 * ev[0]):
            add(
                "NPD" if ev[0] <= 0 else "U 分量矩阵高度各向异性候选",
                a,
                "无序或元素不符",
                "转正交坐标核对主轴、邻原子与差图",
                "telp；验证后才考虑 RIGU",
            )
    geo = geometry(d)
    totals = {}
    if st.get("warnings"):
        add(
            "精修日志提示",
            st["warnings"],
            "可能涉及绝对结构、模型或程序计时",
            "回看原始 LST 上下文，区分计算提示和结构问题",
            "只读检查 LST",
        )
    for a in geo:
        n = [b for b in a["neighbors"] if b["element"] != "Q"]
        if a["element"] == "Q":
            cluster = [
                b["atom"]
                for b in a["neighbors"]
                if b["element"] == "Q" and b["distance"] < 1.6
            ]
            if len(cluster) >= 2:
                add(
                    "邻近差峰群",
                    [a["label"], cluster],
                    "重原子旁波纹或未解析组分",
                    "核对差峰高度、Eu 距离及连续性",
                    "showq a true",
                )
            if not n or n[0]["distance"] > 1.2:
                add(
                    "孤立差峰",
                    a["label"],
                    "客体或未建模无序",
                    "检查邻峰组合、峰高、氢键及对称重复，不按预期成分指认",
                    "showq a true",
                )
            continue
        if a["occupancy"] is None or not 0 < a["occupancy"] <= 1.01:
            add(
                "占有率需复核",
                a["label"],
                "自由变量或特殊位置",
                "核算等价倍数、PART 和互补占有",
                "FVAR / PART",
            )
        elif "ops" in d:
            totals[a["element"]] = (
                totals.get(a["element"], 0)
                + a["occupancy"] * len(d["ops"]) / a["site_order"]
            )
        if a["element"] in ("C", "N", "O"):
            short = [
                b
                for b in n
                if b["element"] in ("C", "N", "O", "F")
                and b["distance"] < 1.75
                and not b["part"]
            ]
            if (
                a["element"] == "C"
                and not short
                and not any(b["distance"] < 2 for b in n)
            ):
                add(
                    "孤立碳位点",
                    a["label"],
                    "可能缺失配体片段或错误指认",
                    "先检查对称生成、氢和邻峰",
                    "pack 0 1 0 1 0 1",
                )
            for u, v in itertools.combinations(short[:6], 2):
                x, y = np.array(u["vector"]), np.array(v["vector"])
                ang = round(
                    float(
                        np.degrees(
                            np.arccos(
                                np.clip(
                                    x @ y / np.linalg.norm(x) / np.linalg.norm(y), -1, 1
                                )
                            )
                        )
                    ),
                    1,
                )
                if ang < 75:
                    add(
                        "有机片段小键角候选",
                        [u["atom"], a["label"], v["atom"], ang],
                        "小环或重叠位置",
                        "核查化学拓扑与互斥占位，不能自动拉直",
                        "telp",
                    )
        if n and n[0]["distance"] < (
            0.65 if "H" in (a["element"], n[0]["element"]) else 1.05
        ):
            add(
                "短接触",
                [a["label"], n[0]],
                "互斥组分或重复原子",
                "核对 PART 和对称关系",
                "PART",
            )
        if a["element"] == "Eu":
            lig = [b for b in n if b["element"] in ("O", "N") and b["distance"] < 3]
            add(
                "Eu 配位核查",
                [a["label"], lig],
                "距离筛选可能包含互斥位置或遗漏其他供体",
                "按 PART 分组，核对羧基桥连、Eu 附近差峰、U 与电荷平衡",
                "telp / showq a true",
                "配位数、距离分布、SOF、ADP、残差",
            )
    if d.get("unit") and len(d["unit"]) == len(d["sfac"]):
        for e, num in zip(d["sfac"], d["unit"]):
            if abs(totals.get(e.title(), 0) - float(num)) > 0.1:
                add(
                    "UNIT 与模型计数不符",
                    [e, num, totals.get(e.title(), 0)],
                    "缺失原子、溶剂或占位编码",
                    "核查 Z、单位晶胞组成与特殊位置，不据此强加元素",
                    "UNIT / FVAR / PART",
                )
    return dict(
        statistics=st,
        calculated_cell_contents=totals,
        findings=findings[:60],
        special=[a["label"] for a in geo if a["site_order"] > 1],
        coverage="经验筛查，非结构认定。未自动验证孪晶律、配体身份、孔道连通或遗漏对称。",
    )
