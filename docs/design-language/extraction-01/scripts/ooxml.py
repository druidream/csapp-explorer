"""OOXML helpers for CSAPP slide design-language extraction.

Stdlib only. Resolves theme colors, theme fonts, and the
slide -> layout -> master -> theme inheritance chain.
"""

from __future__ import annotations

import hashlib
import posixpath
import re
import zipfile
from copy import deepcopy
from xml.etree import ElementTree as ET

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
}

REL_NS = NS["pr"]
R_ID = f"{{{NS['r']}}}id"
R_EMBED = f"{{{NS['r']}}}embed"

SCHEME_ALIAS = {
    "bg1": "lt1",
    "tx1": "dk1",
    "bg2": "lt2",
    "tx2": "dk2",
}

PRESET_COLORS = {
    "black": "000000",
    "white": "FFFFFF",
    "red": "FF0000",
    "green": "00FF00",
    "blue": "0000FF",
    "yellow": "FFFF00",
    "cyan": "00FFFF",
    "magenta": "FF00FF",
    "gray": "808080",
    "grey": "808080",
    "dkGray": "404040",
    "ltGray": "C0C0C0",
}


def q(prefix: str, tag: str) -> str:
    return f"{{{NS[prefix]}}}{tag}"


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_xml(data: bytes) -> ET.Element:
    return ET.fromstring(data)


def load_rels(zf: zipfile.ZipFile, part_name: str) -> dict[str, dict[str, str]]:
    directory, filename = posixpath.split(part_name)
    rels_name = posixpath.join(directory, "_rels", filename + ".rels")
    if rels_name not in zf.namelist():
        return {}
    root = parse_xml(zf.read(rels_name))
    rels = {}
    for rel in root:
        rid = rel.get("Id")
        target = rel.get("Target")
        if not rid or not target:
            continue
        if target.startswith("/"):
            resolved = target.lstrip("/")
        else:
            resolved = posixpath.normpath(posixpath.join(directory, target))
        rels[rid] = {
            "type": rel.get("Type", ""),
            "target": resolved,
            "target_mode": rel.get("TargetMode", "Internal"),
        }
    return rels


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = [max(0, min(255, int(round(c)))) for c in rgb]
    return f"{r:02X}{g:02X}{b:02X}"


def rgb_to_hsl(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    r, g, b = [c / 255.0 for c in rgb]
    mx, mn = max(r, g, b), min(r, g, b)
    light = (mx + mn) / 2.0
    if mx == mn:
        return 0.0, 0.0, light
    delta = mx - mn
    sat = delta / (2.0 - mx - mn) if light > 0.5 else delta / (mx + mn)
    if mx == r:
        hue = (g - b) / delta + (6.0 if g < b else 0.0)
    elif mx == g:
        hue = (b - r) / delta + 2.0
    else:
        hue = (r - g) / delta + 4.0
    return hue / 6.0, sat, light


def hsl_to_rgb(hsl: tuple[float, float, float]) -> tuple[int, int, int]:
    hue, sat, light = hsl

    def hue_to_rgb(p: float, q: float, t: float) -> float:
        if t < 0:
            t += 1
        if t > 1:
            t -= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    if sat == 0:
        v = int(round(light * 255))
        return v, v, v
    q = light * (1 + sat) if light < 0.5 else light + sat - light * sat
    p = 2 * light - q
    r = hue_to_rgb(p, q, hue + 1 / 3)
    g = hue_to_rgb(p, q, hue)
    b = hue_to_rgb(p, q, hue - 1 / 3)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def apply_color_transforms(rgb: tuple[int, int, int], node: ET.Element) -> tuple[tuple[int, int, int], list[dict]]:
    applied = []
    r, g, b = rgb
    for child in list(node):
        name = local(child.tag)
        raw = child.get("val")
        if raw is None:
            continue
        val = int(raw)
        pct = val / 100000.0
        if name == "tint":
            r = r * pct + 255 * (1 - pct)
            g = g * pct + 255 * (1 - pct)
            b = b * pct + 255 * (1 - pct)
        elif name == "shade":
            r, g, b = r * pct, g * pct, b * pct
        elif name == "lumMod":
            h, s, l = rgb_to_hsl((r, g, b))
            r, g, b = hsl_to_rgb((h, s, max(0.0, min(1.0, l * pct))))
        elif name == "lumOff":
            h, s, l = rgb_to_hsl((r, g, b))
            r, g, b = hsl_to_rgb((h, s, max(0.0, min(1.0, l + pct))))
        elif name == "satMod":
            h, s, l = rgb_to_hsl((r, g, b))
            r, g, b = hsl_to_rgb((h, s * pct, l))
        elif name == "alpha":
            applied.append({"transform": name, "val": val})
            continue
        else:
            applied.append({"transform": name, "val": val, "unsupported": True})
            continue
        applied.append({"transform": name, "val": val})
        r, g, b = [max(0, min(255, c)) for c in (r, g, b)]
    return (int(round(r)), int(round(g)), int(round(b))), applied


class Theme:
    def __init__(self, name: str, root: ET.Element):
        self.name = name
        self.root = root
        self.colors: dict[str, str] = {}
        self.fonts = {"major": {}, "minor": {}}
        scheme = root.find(".//" + q("a", "clrScheme"))
        if scheme is not None:
            self.scheme_name = scheme.get("name")
            for child in list(scheme):
                key = local(child.tag)
                color = self._read_color_node(child, scheme_lookup=False)
                if color and color.get("hex"):
                    self.colors[key] = color["hex"]
        else:
            self.scheme_name = None
        font_scheme = root.find(".//" + q("a", "fontScheme"))
        self.font_scheme_name = font_scheme.get("name") if font_scheme is not None else None
        if font_scheme is not None:
            for kind, key in (("majorFont", "major"), ("minorFont", "minor")):
                node = font_scheme.find(q("a", kind))
                if node is None:
                    continue
                for script in ("latin", "ea", "cs"):
                    face = node.find(q("a", script))
                    if face is not None:
                        self.fonts[key][script] = face.get("typeface")

    def _read_color_node(self, parent: ET.Element, scheme_lookup: bool = True) -> dict | None:
        for child in list(parent):
            parsed = parse_color_element(child, theme=self if scheme_lookup else None, clr_map=None)
            if parsed:
                return parsed
        return None

    def resolve_scheme(self, token: str, clr_map: dict[str, str] | None) -> str | None:
        mapped = token
        if clr_map and token in clr_map:
            mapped = clr_map[token]
        mapped = SCHEME_ALIAS.get(mapped, mapped)
        mapped = SCHEME_ALIAS.get(token, mapped) if mapped == token else mapped
        if token in SCHEME_ALIAS and (not clr_map or token not in clr_map):
            mapped = SCHEME_ALIAS[token]
        return self.colors.get(mapped) or self.colors.get(token)

    def resolve_typeface(self, typeface: str | None) -> str | None:
        if not typeface:
            return None
        mapping = {
            "+mj-lt": self.fonts["major"].get("latin"),
            "+mn-lt": self.fonts["minor"].get("latin"),
            "+mj-ea": self.fonts["major"].get("ea"),
            "+mn-ea": self.fonts["minor"].get("ea"),
            "+mj-cs": self.fonts["major"].get("cs"),
            "+mn-cs": self.fonts["minor"].get("cs"),
        }
        return mapping.get(typeface, typeface)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "color_scheme": self.scheme_name,
            "colors": self.colors,
            "font_scheme": self.font_scheme_name,
            "fonts": self.fonts,
        }


def parse_color_element(node: ET.Element, theme: Theme | None, clr_map: dict[str, str] | None) -> dict | None:
    name = local(node.tag)
    declared = {"kind": name}
    rgb = None
    if name == "srgbClr":
        declared["val"] = node.get("val")
        rgb = hex_to_rgb(node.get("val", "000000"))
    elif name == "sysClr":
        declared["val"] = node.get("val")
        declared["lastClr"] = node.get("lastClr")
        rgb = hex_to_rgb(node.get("lastClr") or "000000")
    elif name == "schemeClr":
        declared["val"] = node.get("val")
        hex_value = theme.resolve_scheme(node.get("val", ""), clr_map) if theme else None
        declared["resolved_scheme"] = hex_value
        rgb = hex_to_rgb(hex_value) if hex_value else None
    elif name == "prstClr":
        declared["val"] = node.get("val")
        preset = PRESET_COLORS.get(node.get("val", ""), None)
        rgb = hex_to_rgb(preset) if preset else None
    elif name == "scrgbClr":
        declared["r"] = node.get("r")
        declared["g"] = node.get("g")
        declared["b"] = node.get("b")
        rgb = tuple(int(round(int(node.get(c, "0")) / 100000 * 255)) for c in ("r", "g", "b"))
    else:
        return None
    transforms = []
    if rgb is not None:
        rgb, transforms = apply_color_transforms(rgb, node)
    result = {
        "declared": declared,
        "transforms": transforms,
        "hex": rgb_to_hex(rgb) if rgb is not None else None,
    }
    alpha = next((item["val"] for item in transforms if item.get("transform") == "alpha"), None)
    if alpha is not None:
        result["alpha"] = alpha
    return result


def find_solid_fill(parent: ET.Element | None, theme: Theme | None, clr_map: dict[str, str] | None) -> dict | None:
    if parent is None:
        return None
    solid = parent.find(q("a", "solidFill"))
    if solid is None:
        # sometimes the color node is nested differently
        for child in list(parent):
            if local(child.tag) == "solidFill":
                solid = child
                break
    if solid is None:
        if parent.find(q("a", "noFill")) is not None:
            return {"kind": "none", "hex": None}
        grad = parent.find(q("a", "gradFill"))
        if grad is not None:
            stops = []
            for gs in grad.findall(".//" + q("a", "gs")):
                color = None
                for child in list(gs):
                    color = parse_color_element(child, theme, clr_map)
                    if color:
                        break
                stops.append({"pos": gs.get("pos"), "color": color})
            return {"kind": "gradient", "stops": stops, "hex": stops[0]["color"]["hex"] if stops and stops[0]["color"] else None}
        return None
    for child in list(solid):
        color = parse_color_element(child, theme, clr_map)
        if color:
            color["kind"] = "solid"
            return color
    return None


def emu_box(xfrm: ET.Element | None) -> dict | None:
    if xfrm is None:
        return None
    off = xfrm.find(q("a", "off"))
    ext = xfrm.find(q("a", "ext"))
    if off is None or ext is None:
        return None
    return {
        "x": int(off.get("x", "0")),
        "y": int(off.get("y", "0")),
        "cx": int(ext.get("cx", "0")),
        "cy": int(ext.get("cy", "0")),
    }


def hundredths_to_pt(value: str | None) -> float | None:
    if value is None:
        return None
    return int(value) / 100.0


class TextStyle:
    FIELDS = (
        "sz",
        "b",
        "i",
        "u",
        "strike",
        "baseline",
        "spc",
        "kern",
        "cap",
        "latin",
        "ea",
        "cs",
        "sym",
        "color",
        "highlight",
    )

    def __init__(self, **kwargs):
        for field in self.FIELDS:
            setattr(self, field, kwargs.get(field))

    def merge(self, other: "TextStyle | None") -> "TextStyle":
        if other is None:
            return self
        merged = TextStyle(**{field: getattr(self, field) for field in self.FIELDS})
        for field in self.FIELDS:
            value = getattr(other, field)
            if value is not None:
                setattr(merged, field, value)
        return merged

    def to_resolved(self, theme: Theme) -> dict:
        latin = theme.resolve_typeface(self.latin)
        ea = theme.resolve_typeface(self.ea)
        cs = theme.resolve_typeface(self.cs)
        weight = "bold" if self.b in ("1", "true", True) else "regular"
        if latin and re.search(r"bold", latin, re.I):
            weight = "bold"
        italic = self.i in ("1", "true", True) or (latin and re.search(r"italic", latin, re.I))
        return {
            "size_pt": hundredths_to_pt(self.sz) if isinstance(self.sz, str) else self.sz,
            "bold_flag": self.b,
            "italic_flag": self.i,
            "underline": self.u,
            "strike": self.strike,
            "baseline": int(self.baseline) if self.baseline not in (None, "") else None,
            "spacing": self.spc,
            "latin": latin,
            "latin_declared": self.latin,
            "ea": ea,
            "cs": cs,
            "sym": self.sym,
            "weight_appearance": "bold" if weight == "bold" or italic and False else weight,
            "italic_appearance": bool(italic),
            "color": self.color,
            "highlight": self.highlight,
        }


def parse_rpr(rpr: ET.Element | None, theme: Theme, clr_map: dict[str, str] | None) -> TextStyle:
    style = TextStyle()
    if rpr is None:
        return style
    style.sz = rpr.get("sz")
    style.b = rpr.get("b")
    style.i = rpr.get("i")
    style.u = rpr.get("u")
    style.strike = rpr.get("strike")
    style.baseline = rpr.get("baseline")
    style.spc = rpr.get("spc")
    style.kern = rpr.get("kern")
    style.cap = rpr.get("cap")
    latin = rpr.find(q("a", "latin"))
    ea = rpr.find(q("a", "ea"))
    cs = rpr.find(q("a", "cs"))
    sym = rpr.find(q("a", "sym"))
    if latin is not None:
        style.latin = latin.get("typeface")
    if ea is not None:
        style.ea = ea.get("typeface")
    if cs is not None:
        style.cs = cs.get("typeface")
    if sym is not None:
        style.sym = sym.get("typeface")
    fill = find_solid_fill(rpr, theme, clr_map)
    if fill and fill.get("hex"):
        style.color = fill
    highlight = rpr.find(q("a", "highlight"))
    if highlight is not None:
        for child in list(highlight):
            color = parse_color_element(child, theme, clr_map)
            if color:
                style.highlight = color
                break
    return style


def parse_def_rpr_from_ppr(ppr: ET.Element | None, theme: Theme, clr_map) -> TextStyle:
    if ppr is None:
        return TextStyle()
    return parse_rpr(ppr.find(q("a", "defRPr")), theme, clr_map)


def lvl_style_from_lst(lst: ET.Element | None, lvl: int, theme: Theme, clr_map) -> tuple[TextStyle, dict]:
    para = {"lvl": lvl, "algn": None, "marL": None, "indent": None, "bullet": None}
    if lst is None:
        return TextStyle(), para
    node = lst.find(q("a", f"lvl{lvl}pPr"))
    if node is None:
        node = lst.find(q("a", "defPPr"))
    if node is None:
        return TextStyle(), para
    para["algn"] = node.get("algn")
    para["marL"] = node.get("marL")
    para["indent"] = node.get("indent")
    if node.find(q("a", "buNone")) is not None:
        para["bullet"] = {"kind": "none"}
    else:
        bu_font = node.find(q("a", "buFont"))
        bu_char = node.find(q("a", "buChar"))
        bu_auto = node.find(q("a", "buAutoNum"))
        bu_color = None
        bu_clr_node = node.find(q("a", "buClr"))
        if bu_clr_node is not None:
            for child in list(bu_clr_node):
                bu_color = parse_color_element(child, theme, clr_map)
                if bu_color:
                    break
        if bu_char is not None or bu_font is not None or bu_auto is not None or bu_color is not None:
            para["bullet"] = {
                "kind": "auto" if bu_auto is not None else "char",
                "char": bu_char.get("char") if bu_char is not None else None,
                "font": bu_font.get("typeface") if bu_font is not None else None,
                "color": bu_color,
            }
    return parse_rpr(node.find(q("a", "defRPr")), theme, clr_map), para


def placeholder_info(sp: ET.Element) -> dict | None:
    ph = sp.find(".//" + q("p", "ph"))
    if ph is None:
        return None
    return {"type": ph.get("type") or "body", "idx": ph.get("idx")}


def ph_key(info: dict | None) -> tuple | None:
    if not info:
        return None
    return (info.get("type") or "body", info.get("idx"))


def collect_placeholders(root: ET.Element) -> dict[tuple, ET.Element]:
    found = {}
    for sp in root.findall(".//" + q("p", "sp")):
        info = placeholder_info(sp)
        key = ph_key(info)
        if key:
            found[key] = sp
            # title placeholders sometimes omit idx; also index by type only
            found.setdefault((info["type"], None), sp)
    return found


def shape_name(sp: ET.Element) -> dict:
    nv = sp.find(".//" + q("p", "cNvPr"))
    if nv is None:
        return {"id": None, "name": None}
    return {"id": nv.get("id"), "name": nv.get("name")}


def classify_text(text: str) -> dict:
    stripped = text.strip()
    classes = {
        "empty": not stripped,
        "whitespace_only": bool(text) and not stripped,
        "digits_only": bool(re.fullmatch(r"[0-9]+", stripped)),
        "bits_like": bool(re.fullmatch(r"[01\s.…]+", stripped)) and (("0" in stripped) or ("1" in stripped)),
        "hex_like": bool(re.search(r"0x[0-9A-Fa-f]+", stripped)) or bool(re.fullmatch(r"[0-9A-Fa-f\s]+", stripped) and re.search(r"[A-Fa-f]", stripped)),
        "has_c_tokens": bool(re.search(r"\b(int|unsigned|char|short|long|sizeof|return)\b", stripped)),
    }
    if not stripped:
        kind = "empty"
    elif classes["digits_only"]:
        kind = "digits"
    elif classes["bits_like"] and set(stripped) <= set("01 .…"):
        kind = "bits"
    elif classes["hex_like"]:
        kind = "hexish"
    elif classes["has_c_tokens"]:
        kind = "c_like"
    elif re.fullmatch(r"[\W_]+", stripped):
        kind = "symbols"
    else:
        kind = "prose_or_mixed"
    return {"kind": kind, "length": len(text), "flags": classes}


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
