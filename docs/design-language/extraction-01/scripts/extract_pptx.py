#!/usr/bin/env python3
"""Extract declared and observed color/typography from a CSAPP PPTX."""

from __future__ import annotations

import argparse
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

from ooxml import (
    NS,
    TextStyle,
    Theme,
    classify_text,
    collect_placeholders,
    emu_box,
    find_solid_fill,
    fingerprint,
    load_rels,
    local,
    parse_color_element,
    parse_def_rpr_from_ppr,
    parse_rpr,
    parse_xml,
    ph_key,
    placeholder_info,
    q,
    sha256_file,
    shape_name,
    lvl_style_from_lst,
)


def json_dump(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


class Package:
    def __init__(self, pptx_path: str):
        self.path = pptx_path
        self.zf = zipfile.ZipFile(pptx_path)
        self.presentation = parse_xml(self.zf.read("ppt/presentation.xml"))
        self.pres_rels = load_rels(self.zf, "ppt/presentation.xml")
        self.themes: dict[str, Theme] = {}
        self.masters = []
        self.layouts = {}
        self.slide_parts = []
        self._load_themes()
        self._load_masters_and_layouts()
        self._load_slides()

    def close(self) -> None:
        self.zf.close()

    def _load_themes(self) -> None:
        for name in self.zf.namelist():
            if name.startswith("ppt/theme/theme") and name.endswith(".xml"):
                self.themes[name] = Theme(name, parse_xml(self.zf.read(name)))

    def _load_masters_and_layouts(self) -> None:
        master_ids = self.presentation.find(q("p", "sldMasterIdLst"))
        for master_id in list(master_ids) if master_ids is not None else []:
            rid = master_id.get(f"{{{NS['r']}}}id")
            part = self.pres_rels[rid]["target"]
            root = parse_xml(self.zf.read(part))
            rels = load_rels(self.zf, part)
            theme_part = next(rel["target"] for rel in rels.values() if rel["type"].endswith("/theme"))
            clr_map_node = root.find(q("p", "clrMap"))
            clr_map = dict(clr_map_node.attrib) if clr_map_node is not None else {}
            master = {
                "part": part,
                "root": root,
                "rels": rels,
                "theme_part": theme_part,
                "theme": self.themes[theme_part],
                "clr_map": clr_map,
                "placeholders": collect_placeholders(root),
            }
            self.masters.append(master)
            for rel in rels.values():
                if rel["type"].endswith("/slideLayout"):
                    layout_part = rel["target"]
                    layout_root = parse_xml(self.zf.read(layout_part))
                    self.layouts[layout_part] = {
                        "part": layout_part,
                        "root": layout_root,
                        "name": layout_root.find(q("p", "cSld")).get("name"),
                        "type": layout_root.get("type"),
                        "master": master,
                        "placeholders": collect_placeholders(layout_root),
                    }

    def _load_slides(self) -> None:
        sld_id_lst = self.presentation.find(q("p", "sldIdLst"))
        for index, sld_id in enumerate(list(sld_id_lst), start=1):
            rid = sld_id.get(f"{{{NS['r']}}}id")
            part = self.pres_rels[rid]["target"]
            rels = load_rels(self.zf, part)
            layout_part = next(rel["target"] for rel in rels.values() if rel["type"].endswith("/slideLayout"))
            self.slide_parts.append(
                {
                    "number": index,
                    "part": part,
                    "rels": rels,
                    "layout_part": layout_part,
                    "root": parse_xml(self.zf.read(part)),
                }
            )


def master_tx_styles(master_root: ET.Element) -> dict[str, ET.Element | None]:
    tx = master_root.find(q("p", "txStyles"))
    if tx is None:
        return {"title": None, "body": None, "other": None}
    return {
        "title": tx.find(q("p", "titleStyle")),
        "body": tx.find(q("p", "bodyStyle")),
        "other": tx.find(q("p", "otherStyle")),
    }


def style_family_for_placeholder(info: dict | None) -> str:
    if not info:
        return "other"
    if info.get("type") in {"title", "ctrTitle"}:
        return "title"
    if info.get("type") in {"body", "subTitle", "obj"}:
        return "body"
    return "other"


def background_of(root: ET.Element, theme: Theme, clr_map) -> dict | None:
    bg = root.find(q("p", "cSld") + "/" + q("p", "bg"))
    if bg is None:
        bg = root.find(".//" + q("p", "bg"))
    if bg is None:
        return None
    bg_pr = bg.find(q("p", "bgPr"))
    if bg_pr is not None:
        fill = find_solid_fill(bg_pr, theme, clr_map)
        if fill:
            return fill
        bg_ref = bg.find(q("p", "bgRef"))
    bg_ref = bg.find(q("p", "bgRef"))
    if bg_ref is not None:
        for child in list(bg_ref):
            color = parse_color_element(child, theme, clr_map)
            if color:
                color["kind"] = "bgRef"
                color["idx"] = bg_ref.get("idx")
                return color
    return {"kind": "present_unparsed"}


def resolve_run_style(
    *,
    theme: Theme,
    clr_map,
    family: str,
    lvl: int,
    master_styles: dict,
    master_ph: ET.Element | None,
    layout_ph: ET.Element | None,
    slide_sp: ET.Element,
    paragraph: ET.Element,
    run: ET.Element | None,
) -> tuple[dict, dict, TextStyle]:
    style = TextStyle()
    para_info = {"lvl": lvl, "algn": None, "bullet": None, "sources": []}

    def absorb_lst(lst, source_name):
        nonlocal style, para_info
        if lst is None:
            return
        lst_style, lst_para = lvl_style_from_lst(lst, lvl + 1, theme, clr_map)
        style = style.merge(lst_style)
        for key in ("algn", "marL", "indent", "bullet"):
            if lst_para.get(key) is not None:
                para_info[key] = lst_para.get(key)
        para_info["sources"].append(source_name)

    family_lst = master_styles.get(family)
    absorb_lst(family_lst, f"master_{family}Style")

    for source_name, ph in (("master_placeholder", master_ph), ("layout_placeholder", layout_ph), ("slide_shape", slide_sp)):
        if ph is None:
            continue
        tx = ph.find(q("p", "txBody"))
        if tx is None:
            continue
        absorb_lst(tx.find(q("a", "lstStyle")), source_name + "_lstStyle")

    ppr = paragraph.find(q("a", "pPr"))
    if ppr is not None:
        if ppr.get("lvl") is not None:
            para_info["lvl"] = int(ppr.get("lvl"))
        if ppr.get("algn") is not None:
            para_info["algn"] = ppr.get("algn")
        style = style.merge(parse_def_rpr_from_ppr(ppr, theme, clr_map))
        # paragraph-level bullet override
        if ppr.find(q("a", "buNone")) is not None:
            para_info["bullet"] = {"kind": "none"}
        else:
            bu_font = ppr.find(q("a", "buFont"))
            bu_char = ppr.find(q("a", "buChar"))
            if bu_font is not None or bu_char is not None:
                bu_color = None
                bu_clr_node = ppr.find(q("a", "buClr"))
                if bu_clr_node is not None:
                    for child in list(bu_clr_node):
                        bu_color = parse_color_element(child, theme, clr_map)
                        if bu_color:
                            break
                para_info["bullet"] = {
                    "kind": "char",
                    "char": bu_char.get("char") if bu_char is not None else (para_info.get("bullet") or {}).get("char"),
                    "font": bu_font.get("typeface") if bu_font is not None else (para_info.get("bullet") or {}).get("font"),
                    "color": bu_color or (para_info.get("bullet") or {}).get("color"),
                }

    if run is not None:
        style = style.merge(parse_rpr(run.find(q("a", "rPr")), theme, clr_map))
    resolved = style.to_resolved(theme)
    if resolved["size_pt"] is None:
        resolved["size_pt"] = 18.0
        resolved["size_fallback"] = "default_18pt"
    if resolved["latin"] is None:
        resolved["latin"] = theme.resolve_typeface("+mn-lt")
        resolved["latin_fallback"] = "+mn-lt"
    hlink = None
    run_has_explicit_fill = False
    if run is not None:
        rpr = run.find(q("a", "rPr"))
        if rpr is not None and rpr.find(q("a", "hlinkClick")) is not None:
            hlink = "hlinkClick"
        if rpr is not None and rpr.find(q("a", "solidFill")) is not None:
            run_has_explicit_fill = True
    if hlink and not run_has_explicit_fill:
        hex_value = theme.resolve_scheme("hlink", clr_map)
        resolved["color"] = {
            "kind": "solid",
            "hex": hex_value,
            "declared": {"kind": "schemeClr", "val": "hlink", "from": "hlinkClick"},
        }
        resolved["color_fallback"] = "hlink"
        if not resolved.get("underline") or resolved.get("underline") in {"none", "None"}:
            resolved["underline"] = "sng"
            resolved["underline_fallback"] = "hlinkClick"
    elif resolved["color"] is None:
        hex_value = theme.resolve_scheme("tx1", clr_map)
        resolved["color"] = {
            "kind": "solid",
            "hex": hex_value,
            "declared": {"kind": "schemeClr", "val": "tx1", "fallback": True},
        }
        resolved["color_fallback"] = "tx1"
    resolved["hlink"] = hlink
    return resolved, para_info, style


def line_info(sp_pr: ET.Element | None, theme: Theme, clr_map) -> dict | None:
    if sp_pr is None:
        return None
    ln = sp_pr.find(q("a", "ln"))
    if ln is None:
        return None
    fill = find_solid_fill(ln, theme, clr_map)
    return {
        "w_emu": int(ln.get("w")) if ln.get("w") else None,
        "fill": fill,
        "noFill": ln.find(q("a", "noFill")) is not None,
    }


def walk_shapes(container: ET.Element):
    sp_tree = container.find(q("p", "cSld") + "/" + q("p", "spTree"))
    if sp_tree is None:
        sp_tree = container.find(".//" + q("p", "spTree"))
    if sp_tree is None:
        return
    yield from _walk_tree(sp_tree, group_path=[])


def _walk_tree(node: ET.Element, group_path: list[str]):
    for child in list(node):
        tag = local(child.tag)
        if tag == "sp":
            yield {"kind": "sp", "node": child, "group_path": list(group_path)}
        elif tag == "pic":
            yield {"kind": "pic", "node": child, "group_path": list(group_path)}
        elif tag == "cxnSp":
            yield {"kind": "cxnSp", "node": child, "group_path": list(group_path)}
        elif tag == "grpSp":
            name = shape_name(child)
            yield {"kind": "grpSp", "node": child, "group_path": list(group_path)}
            yield from _walk_tree(child, group_path + [name.get("name") or name.get("id") or "group"])
        elif tag == "graphicFrame":
            yield {"kind": "graphicFrame", "node": child, "group_path": list(group_path)}


def extract_text_runs(
    *,
    slide_number: int | None,
    source_part: str,
    shape_kind: str,
    sp: ET.Element,
    theme: Theme,
    clr_map,
    family: str,
    master_styles,
    master_ph,
    layout_ph,
    origin: str,
    placeholder: dict | None = None,
) -> list[dict]:
    tx = sp.find(q("p", "txBody"))
    if tx is None:
        tx = sp.find(q("a", "txBody"))
    if tx is None:
        return []
    ident = shape_name(sp)
    rows = []
    for p_index, paragraph in enumerate(tx.findall(q("a", "p"))):
        ppr = paragraph.find(q("a", "pPr"))
        lvl = int(ppr.get("lvl")) if ppr is not None and ppr.get("lvl") else 0
        runs = paragraph.findall(q("a", "r"))
        # also fields such as slide number
        fields = paragraph.findall(q("a", "fld"))
        targets = [("r", run) for run in runs] + [("fld", fld) for fld in fields]
        if not targets:
            # empty paragraph still carries bullet/style
            resolved, para_info, _ = resolve_run_style(
                theme=theme,
                clr_map=clr_map,
                family=family,
                lvl=lvl,
                master_styles=master_styles,
                master_ph=master_ph,
                layout_ph=layout_ph,
                slide_sp=sp,
                paragraph=paragraph,
                run=None,
            )
            rows.append(
                {
                    "slide": slide_number,
                    "source_part": source_part,
                    "origin": origin,
                    "shape_kind": shape_kind,
                    "shape_id": ident["id"],
                    "shape_name": ident["name"],
                    "placeholder": placeholder,
                    "paragraph": p_index,
                    "run": None,
                    "text_len": 0,
                    "text_fp": fingerprint(""),
                    "text_class": classify_text(""),
                    "style": resolved,
                    "paragraph_style": para_info,
                }
            )
            continue
        for r_index, (kind, run) in enumerate(targets):
            text = "".join(t.text or "" for t in run.findall(q("a", "t")))
            resolved, para_info, _ = resolve_run_style(
                theme=theme,
                clr_map=clr_map,
                family=family,
                lvl=lvl,
                master_styles=master_styles,
                master_ph=master_ph,
                layout_ph=layout_ph,
                slide_sp=sp,
                paragraph=paragraph,
                run=run,
            )
            rows.append(
                {
                    "slide": slide_number,
                    "source_part": source_part,
                    "origin": origin,
                    "shape_kind": shape_kind,
                    "shape_id": ident["id"],
                    "shape_name": ident["name"],
                    "placeholder": placeholder,
                    "paragraph": p_index,
                    "run": r_index,
                    "run_kind": kind,
                    "text_len": len(text),
                    "text_fp": fingerprint(text),
                    "text_class": classify_text(text),
                    "style": resolved,
                    "paragraph_style": {
                        "lvl": para_info.get("lvl"),
                        "algn": para_info.get("algn"),
                        "bullet": para_info.get("bullet"),
                    },
                }
            )
    return rows


def extract_table_runs(slide_number, source_part, frame, theme, clr_map, master_styles, origin) -> tuple[list[dict], list[dict]]:
    runs = []
    cells = []
    tbl = frame.find(".//" + q("a", "tbl"))
    if tbl is None:
        return runs, cells
    ident = shape_name(frame)
    for r_idx, tr in enumerate(tbl.findall(q("a", "tr"))):
        for c_idx, tc in enumerate(tr.findall(q("a", "tc"))):
            tc_pr = tc.find(q("a", "tcPr"))
            fill = find_solid_fill(tc_pr, theme, clr_map) if tc_pr is not None else None
            cells.append(
                {
                    "slide": slide_number,
                    "source_part": source_part,
                    "origin": origin,
                    "shape_id": ident["id"],
                    "shape_name": ident["name"],
                    "row": r_idx,
                    "col": c_idx,
                    "fill": fill,
                }
            )
            fake_sp = tc
            # table cells use a:txBody
            tx = tc.find(q("a", "txBody"))
            if tx is None:
                continue
            wrapper = ET.Element(q("p", "sp"))
            nv = ET.SubElement(wrapper, q("p", "nvSpPr"))
            cNvPr = ET.SubElement(nv, q("p", "cNvPr"))
            cNvPr.set("id", f"{ident['id']}:{r_idx}:{c_idx}")
            cNvPr.set("name", f"{ident['name']} r{r_idx}c{c_idx}")
            wrapper.append(tx)
            cell_runs = extract_text_runs(
                slide_number=slide_number,
                source_part=source_part,
                shape_kind="tableCell",
                sp=wrapper,
                theme=theme,
                clr_map=clr_map,
                family="other",
                master_styles=master_styles,
                master_ph=None,
                layout_ph=None,
                origin=origin,
            )
            runs.extend(cell_runs)
    return runs, cells


def declared_master(master: dict) -> dict:
    theme = master["theme"]
    clr_map = master["clr_map"]
    root = master["root"]
    styles = master_tx_styles(root)
    declared_styles = {}
    for family, lst in styles.items():
        levels = []
        if lst is not None:
            for lvl in range(1, 10):
                style, para = lvl_style_from_lst(lst, lvl, theme, clr_map)
                resolved = style.to_resolved(theme)
                if any(resolved.get(k) for k in ("size_pt", "latin", "color")) or para.get("bullet"):
                    levels.append({"lvl": lvl, "style": resolved, "paragraph": para})
        declared_styles[family] = levels
    shapes = []
    runs = []
    for item in walk_shapes(root):
        node = item["node"]
        ident = shape_name(node)
        sp_pr = node.find(q("p", "spPr"))
        if sp_pr is None:
            sp_pr = node.find(q("p", "grpSpPr"))
        record = {
            "kind": item["kind"],
            "id": ident["id"],
            "name": ident["name"],
            "placeholder": placeholder_info(node) if item["kind"] == "sp" else None,
            "box": emu_box(sp_pr.find(q("a", "xfrm")) if sp_pr is not None else None),
            "fill": find_solid_fill(sp_pr, theme, clr_map) if sp_pr is not None else None,
            "line": line_info(sp_pr, theme, clr_map),
        }
        shapes.append(record)
        if item["kind"] == "sp":
            info = placeholder_info(node)
            family = style_family_for_placeholder(info)
            runs.extend(
                extract_text_runs(
                    slide_number=None,
                    source_part=master["part"],
                    shape_kind="sp",
                    sp=node,
                    theme=theme,
                    clr_map=clr_map,
                    family=family,
                    master_styles=styles,
                    master_ph=node if info else None,
                    layout_ph=None,
                    origin="master",
                    placeholder=info,
                )
            )
    return {
        "part": master["part"],
        "theme_part": master["theme_part"],
        "clr_map": clr_map,
        "background": background_of(root, theme, clr_map),
        "tx_styles": declared_styles,
        "shapes": shapes,
        "runs": runs,
    }


def extract_package(pptx_path: str) -> dict:
    pkg = Package(pptx_path)
    try:
        core = parse_xml(pkg.zf.read("docProps/core.xml"))
        app = parse_xml(pkg.zf.read("docProps/app.xml"))
        ns_core = {
            "dc": "http://purl.org/dc/elements/1.1/",
            "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
            "dcterms": "http://purl.org/dc/terms/",
        }
        def core_text(path):
            node = core.find(path, ns_core)
            return node.text if node is not None else None

        sld_sz = pkg.presentation.find(q("p", "sldSz"))
        sources = {
            "pptx": {
                "filename": Path(pptx_path).name,
                "sha256": sha256_file(pptx_path),
                "bytes": Path(pptx_path).stat().st_size,
            },
            "metadata": {
                "title": core_text("dc:title"),
                "creator": core_text("dc:creator"),
                "description": core_text("dc:description"),
                "lastModifiedBy": core_text("cp:lastModifiedBy"),
                "created": core_text("dcterms:created"),
                "modified": core_text("dcterms:modified"),
                "application": app.find("{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}Application").text
                if app.find("{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}Application") is not None
                else None,
            },
            "slide_size": dict(sld_sz.attrib) if sld_sz is not None else None,
            "slide_count": len(pkg.slide_parts),
        }

        declared = {
            "themes": {name: theme.to_dict() for name, theme in pkg.themes.items()},
            "masters": [declared_master(master) for master in pkg.masters],
            "layouts": [],
        }
        for part, layout in pkg.layouts.items():
            declared["layouts"].append(
                {
                    "part": part,
                    "name": layout["name"],
                    "type": layout["type"],
                    "master": layout["master"]["part"],
                    "background": background_of(layout["root"], layout["master"]["theme"], layout["master"]["clr_map"]),
                    "placeholder_count": len(layout["placeholders"]),
                }
            )

        slides = []
        all_runs = []
        all_shapes = []
        all_cells = []
        pictures = []
        oles = []

        # master chrome runs/shapes are applied per slide later
        master_chrome = {}
        for master in pkg.masters:
            styles = master_tx_styles(master["root"])
            chrome_shapes = []
            chrome_runs = []
            for item in walk_shapes(master["root"]):
                node = item["node"]
                if item["kind"] == "sp" and placeholder_info(node):
                    continue
                ident = shape_name(node)
                sp_pr = node.find(q("p", "spPr"))
                chrome_shapes.append(
                    {
                        "kind": item["kind"],
                        "id": ident["id"],
                        "name": ident["name"],
                        "box": emu_box(sp_pr.find(q("a", "xfrm")) if sp_pr is not None else None),
                        "fill": find_solid_fill(sp_pr, master["theme"], master["clr_map"]) if sp_pr is not None else None,
                        "line": line_info(sp_pr, master["theme"], master["clr_map"]),
                    }
                )
                if item["kind"] == "sp":
                    chrome_runs.extend(
                        extract_text_runs(
                            slide_number=None,
                            source_part=master["part"],
                            shape_kind=item["kind"],
                            sp=node,
                            theme=master["theme"],
                            clr_map=master["clr_map"],
                            family="other",
                            master_styles=styles,
                            master_ph=None,
                            layout_ph=None,
                            origin="master_chrome",
                            placeholder=None,
                        )
                    )
            master_chrome[master["part"]] = {
                "background": background_of(master["root"], master["theme"], master["clr_map"]),
                "shapes": chrome_shapes,
                "runs": chrome_runs,
            }

        for slide in pkg.slide_parts:
            layout = pkg.layouts[slide["layout_part"]]
            master = layout["master"]
            theme = master["theme"]
            clr_map = master["clr_map"]
            styles = master_tx_styles(master["root"])
            root = slide["root"]
            show_master = root.get("showMasterSp")
            slide_bg = background_of(root, theme, clr_map) or layout.get("background") or master_chrome[master["part"]]["background"]
            title_fp = None
            slide_runs = []
            slide_shapes = []

            # inherited chrome
            if show_master != "0":
                for run in master_chrome[master["part"]]["runs"]:
                    cloned = dict(run)
                    cloned["slide"] = slide["number"]
                    cloned["inherited_from"] = master["part"]
                    slide_runs.append(cloned)
                for shape in master_chrome[master["part"]]["shapes"]:
                    cloned = dict(shape)
                    cloned["slide"] = slide["number"]
                    cloned["source_part"] = master["part"]
                    cloned["origin"] = "master_chrome"
                    slide_shapes.append(cloned)

            for item in walk_shapes(root):
                node = item["node"]
                ident = shape_name(node)
                sp_pr = node.find(q("p", "spPr"))
                if item["kind"] == "grpSp":
                    sp_pr = node.find(q("p", "grpSpPr"))
                if item["kind"] == "graphicFrame":
                    sp_pr = node.find(q("p", "xfrm"))
                box = None
                if item["kind"] == "graphicFrame":
                    box = emu_box(node.find(q("p", "xfrm")))
                elif sp_pr is not None:
                    box = emu_box(sp_pr.find(q("a", "xfrm")))
                fill = find_solid_fill(sp_pr, theme, clr_map) if sp_pr is not None and item["kind"] != "graphicFrame" else None
                record = {
                    "slide": slide["number"],
                    "source_part": slide["part"],
                    "origin": "slide",
                    "kind": item["kind"],
                    "id": ident["id"],
                    "name": ident["name"],
                    "group_path": item["group_path"],
                    "placeholder": placeholder_info(node) if item["kind"] == "sp" else None,
                    "box": box,
                    "fill": fill,
                    "line": line_info(sp_pr, theme, clr_map) if sp_pr is not None and item["kind"] != "graphicFrame" else None,
                }
                slide_shapes.append(record)

                if item["kind"] == "sp":
                    info = placeholder_info(node)
                    family = style_family_for_placeholder(info)
                    master_ph = master["placeholders"].get(ph_key(info)) if info else None
                    layout_ph = layout["placeholders"].get(ph_key(info)) if info else None
                    runs = extract_text_runs(
                        slide_number=slide["number"],
                        source_part=slide["part"],
                        shape_kind="sp",
                        sp=node,
                        theme=theme,
                        clr_map=clr_map,
                        family=family,
                        master_styles=styles,
                        master_ph=master_ph,
                        layout_ph=layout_ph,
                        origin="slide",
                        placeholder=info,
                    )
                    slide_runs.extend(runs)
                elif item["kind"] == "graphicFrame":
                    if node.find(".//" + q("a", "tbl")) is not None:
                        runs, cells = extract_table_runs(
                            slide["number"], slide["part"], node, theme, clr_map, styles, "slide"
                        )
                        slide_runs.extend(runs)
                        all_cells.extend(cells)
                    ole = node.find(".//" + q("p", "oleObj"))
                    if ole is not None:
                        rid = ole.get(f"{{{NS['r']}}}id")
                        target = slide["rels"].get(rid, {}).get("target")
                        oles.append(
                            {
                                "slide": slide["number"],
                                "source_part": slide["part"],
                                "progId": ole.get("progId"),
                                "name": ole.get("name"),
                                "embed": target,
                            }
                        )
                elif item["kind"] == "pic":
                    blip = node.find(".//" + q("a", "blip"))
                    embed = blip.get(f"{{{NS['r']}}}embed") if blip is not None else None
                    target = slide["rels"].get(embed, {}).get("target") if embed else None
                    pictures.append(
                        {
                            "slide": slide["number"],
                            "source_part": slide["part"],
                            "name": ident["name"],
                            "media": target,
                            "box": box,
                        }
                    )

            slides.append(
                {
                    "slide": slide["number"],
                    "part": slide["part"],
                    "layout": slide["layout_part"],
                    "layout_name": layout["name"],
                    "master": master["part"],
                    "theme": master["theme_part"],
                    "showMasterSp": show_master,
                    "background": slide_bg,
                    "shape_count": len([s for s in slide_shapes if s.get("origin") == "slide"]),
                    "run_count": len([r for r in slide_runs if r.get("origin") == "slide"]),
                    "char_count": sum(r["text_len"] for r in slide_runs if r.get("origin") == "slide"),
                }
            )
            all_runs.extend(slide_runs)
            all_shapes.extend(slide_shapes)

        stats = build_statistics(all_runs, all_shapes, all_cells, slides, pictures, oles)
        return {
            "sources": sources,
            "declared": declared,
            "slides": slides,
            "runs": all_runs,
            "shapes": all_shapes,
            "table_cells": all_cells,
            "pictures": pictures,
            "ole_objects": oles,
            "statistics": stats,
        }
    finally:
        pkg.close()


def _color_hex(style_color) -> str | None:
    if not style_color:
        return None
    if isinstance(style_color, dict):
        return style_color.get("hex")
    return None


def build_statistics(runs, shapes, cells, slides, pictures, oles) -> dict:
    def add(counter_runs, counter_chars, key, nchars):
        counter_runs[key] += 1
        counter_chars[key] += nchars

    text_runs = [r for r in runs if r.get("text_len", 0) > 0]
    slide_text_runs = [r for r in text_runs if r.get("origin") == "slide"]
    chrome_text_runs = [r for r in text_runs if r.get("origin") == "master_chrome"]

    def tally(run_list):
        colors_r, colors_c = Counter(), Counter()
        fonts_r, fonts_c = Counter(), Counter()
        sizes_r, sizes_c = Counter(), Counter()
        weights_r, weights_c = Counter(), Counter()
        combo_c = Counter()
        italic_c = Counter()
        underline_c = Counter()
        baseline_c = Counter()
        class_c = Counter()
        slides_for_color = defaultdict(set)
        slides_for_font = defaultdict(set)
        for run in run_list:
            n = run["text_len"]
            color = _color_hex(run["style"].get("color")) or "UNRESOLVED"
            font = run["style"].get("latin") or "UNRESOLVED"
            size = run["style"].get("size_pt")
            weight = run["style"].get("weight_appearance")
            add(colors_r, colors_c, color, n)
            add(fonts_r, fonts_c, font, n)
            add(sizes_r, sizes_c, str(size), n)
            add(weights_r, weights_c, weight, n)
            combo_c[f"{font} | {size}pt | {weight} | {color}"] += n
            italic_c[str(run["style"].get("italic_appearance"))] += n
            underline_c[str(run["style"].get("underline"))] += n
            baseline_c[str(run["style"].get("baseline"))] += n
            class_c[run["text_class"]["kind"]] += n
            if run.get("slide"):
                slides_for_color[color].add(run["slide"])
                slides_for_font[font].add(run["slide"])
        return {
            "run_count": len(run_list),
            "char_count": sum(r["text_len"] for r in run_list),
            "colors_by_chars": colors_c.most_common(),
            "colors_by_runs": colors_r.most_common(),
            "color_slide_coverage": {k: sorted(v) for k, v in slides_for_color.items()},
            "fonts_by_chars": fonts_c.most_common(),
            "fonts_by_runs": fonts_r.most_common(),
            "font_slide_coverage": {k: sorted(v) for k, v in slides_for_font.items()},
            "sizes_by_chars": sizes_c.most_common(),
            "weights_by_chars": weights_c.most_common(),
            "italic_by_chars": italic_c.most_common(),
            "underline_by_chars": underline_c.most_common(),
            "baseline_by_chars": baseline_c.most_common(),
            "text_class_by_chars": class_c.most_common(),
            "top_combos_by_chars": combo_c.most_common(40),
        }

    fill_counts = Counter()
    fill_area = Counter()
    line_counts = Counter()
    fill_slides = defaultdict(set)
    for shape in shapes:
        fill = shape.get("fill") or {}
        hex_value = fill.get("hex") if isinstance(fill, dict) else None
        if hex_value:
            fill_counts[hex_value] += 1
            box = shape.get("box") or {}
            area = (box.get("cx") or 0) * (box.get("cy") or 0)
            fill_area[hex_value] += area
            if shape.get("slide"):
                fill_slides[hex_value].add(shape["slide"])
        line = shape.get("line") or {}
        line_fill = (line.get("fill") or {}).get("hex") if isinstance(line, dict) else None
        if line_fill:
            line_counts[line_fill] += 1

    cell_fills = Counter()
    cell_fill_slides = defaultdict(set)
    for cell in cells:
        hex_value = (cell.get("fill") or {}).get("hex")
        if hex_value:
            cell_fills[hex_value] += 1
            cell_fill_slides[hex_value].add(cell["slide"])

    # role-oriented slices
    def slice_runs(predicate):
        return tally([r for r in slide_text_runs if predicate(r)])

    bullet_fonts = Counter()
    bullet_colors = Counter()
    bullet_chars = Counter()
    bullet_slides = defaultdict(set)
    seen_paras = set()
    for run in slide_text_runs:
        key = (run.get("slide"), run.get("shape_id"), run.get("paragraph"))
        if key in seen_paras:
            continue
        seen_paras.add(key)
        bullet = (run.get("paragraph_style") or {}).get("bullet") or {}
        if not bullet or bullet.get("kind") in {None, "none"}:
            continue
        bullet_fonts[f"{bullet.get('font')} {bullet.get('char')}"] += 1
        color = (bullet.get("color") or {}).get("hex") if isinstance(bullet.get("color"), dict) else None
        bullet_colors[str(color)] += 1
        bullet_chars[str(bullet.get("char"))] += 1
        if run.get("slide"):
            bullet_slides[str(color)].add(run["slide"])

    roles = {
        "title_placeholder": slice_runs(lambda r: ((r.get("placeholder") or {}).get("type") in {"title", "ctrTitle"})),
        "size_ge_32": slice_runs(lambda r: (r["style"].get("size_pt") or 0) >= 32),
        "monospace": slice_runs(lambda r: (r["style"].get("latin") or "") in {"Courier New", "Courier New Bold", "Courier New Bold Italic", "Monaco", "Courier"}),
        "nonblack_text": slice_runs(lambda r: (_color_hex(r["style"].get("color")) or "") not in {"000000", "UNRESOLVED"}),
    }

    return {
        "slide_count": len(slides),
        "picture_count": len(pictures),
        "ole_count": len(oles),
        "table_cell_count": len(cells),
        "all_text": tally(text_runs),
        "slide_text": tally(slide_text_runs),
        "master_chrome_text": tally(chrome_text_runs),
        "shape_fills_by_count": fill_counts.most_common(),
        "shape_fills_by_area_emu2": fill_area.most_common(),
        "shape_fill_slide_coverage": {k: sorted(v) for k, v in fill_slides.items()},
        "shape_lines_by_count": line_counts.most_common(),
        "table_cell_fills_by_count": cell_fills.most_common(),
        "table_cell_fill_slide_coverage": {k: sorted(v) for k, v in cell_fill_slides.items()},
        "roles": roles,
        "layout_usage": Counter(s["layout_name"] + " / " + s["layout"] for s in slides).most_common(),
        "master_usage": Counter(s["master"] for s in slides).most_common(),
        "bullets": {
            "paragraph_count": sum(bullet_fonts.values()),
            "fonts_and_chars": bullet_fonts.most_common(),
            "colors": bullet_colors.most_common(),
            "chars": bullet_chars.most_common(),
            "color_slide_coverage": {k: sorted(v) for k, v in bullet_slides.items()},
        },
        "hlink_runs": sum(1 for r in slide_text_runs if r["style"].get("hlink")),
        "hlink_chars": sum(r["text_len"] for r in slide_text_runs if r["style"].get("hlink")),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pptx", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = Path(args.out)
    result = extract_package(args.pptx)
    json_dump(out / "pptx_sources.json", result["sources"])
    json_dump(out / "pptx_declared.json", result["declared"])
    json_dump(out / "pptx_slides.json", result["slides"])
    json_dump(out / "pptx_pictures.json", result["pictures"])
    json_dump(out / "pptx_ole.json", result["ole_objects"])
    json_dump(out / "pptx_statistics.json", result["statistics"])
    write_jsonl(out / "pptx_runs.jsonl", result["runs"])
    write_jsonl(out / "pptx_shapes.jsonl", result["shapes"])
    write_jsonl(out / "pptx_table_cells.jsonl", result["table_cells"])
    print(f"slides={result['sources']['slide_count']} runs={len(result['runs'])} shapes={len(result['shapes'])}")


if __name__ == "__main__":
    main()
