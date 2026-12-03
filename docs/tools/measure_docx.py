"""Inspect Word layout declarations without modifying the DOCX. Python 3.9+."""

import argparse
import json
import posixpath
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


W_NS = {
    "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "http://purl.oclc.org/ooxml/wordprocessingml/main",
}
PARAGRAPH = {"spacing", "ind", "jc", "snapToGrid", "contextualSpacing", "numPr"}
CHARACTER = {"rFonts", "sz", "szCs", "lang"}
SECTION = {"pgSz", "pgMar", "docGrid", "cols", "pgNumType", "type", "titlePg"}
TWIPS = {
    "pgSz.w", "pgSz.h", "pgMar.top", "pgMar.bottom", "pgMar.left", "pgMar.right",
    "pgMar.header", "pgMar.footer", "pgMar.gutter", "cols.space", "docGrid.linePitch",
    "ind.left", "ind.right", "ind.start", "ind.end", "ind.firstLine", "ind.hanging",
    "spacing.before", "spacing.after",
}


def word_xml(package, path):
    root = ET.fromstring(package.read(path))
    # Normalize Word names only. DrawingML paragraphs and old revision properties
    # must not appear as current Word paragraphs.
    def name(tag):
        namespace, _, local = tag[1:].partition("}") if tag.startswith("{") else ("", "", tag)
        return local if namespace in W_NS else tag

    for element in root.iter():
        element.tag = name(element.tag)
        element.attrib = {name(k): v for k, v in element.attrib.items()}
    return root


def relationships(package, part=""):
    folder, filename = posixpath.split(part)
    path = posixpath.join(folder, "_rels", filename + ".rels")
    if path not in package.namelist():
        return {}
    result = {}
    for rel in ET.fromstring(package.read(path)):
        if rel.get("TargetMode") != "External":
            target = posixpath.normpath(posixpath.join(folder, rel.attrib["Target"])).lstrip("/")
            result[rel.attrib["Id"]] = (rel.attrib["Type"].rsplit("/", 1)[-1], target)
    return result


def read_properties(parent, tags, source):
    values = {}
    if parent is None:
        return values
    for node in parent:
        if node.tag not in tags:
            continue
        if node.tag == "numPr":
            for field in node:
                if field.tag in {"numId", "ilvl"}:
                    values["numPr." + field.tag] = {"raw": field.get("val"), "source": source}
        else:
            for key, raw in node.attrib.items():
                if not key.startswith("{"):
                    values[node.tag + "." + key] = {"raw": raw, "source": source}
            if not node.attrib and node.tag in {"contextualSpacing", "snapToGrid", "titlePg"}:
                values[node.tag + ".val"] = {"raw": "true", "source": source}
    return values


def measured(values):
    result = {}
    for key, declaration in values.items():
        item = result[key] = declaration.copy()
        try:
            n = int(item["raw"])
        except (ValueError, TypeError):
            continue  # Includes theme tokens and explicit units in Strict files.
        if key == "spacing.line":
            rule = values.get("spacing.lineRule", {}).get("raw", "auto")
            if rule == "auto":
                item["multiple"] = n / 240
            elif rule in {"exact", "atLeast"}:
                item["pt"] = n / 20
        elif key in TWIPS:
            item.update(pt=n / 20, mm=round(n * 25.4 / 1440, 4))
        elif key in {"sz.val", "szCs.val"}:
            item["pt"] = n / 2
        elif key.startswith("ind.") and key.endswith("Chars"):
            item["chars"] = n / 100
        elif key in {"spacing.beforeLines", "spacing.afterLines"}:
            item["lines"] = n / 100
    return result


def val(node, path):
    child = node.find(path)
    return None if child is None else child.get("val")


class Styles:
    def __init__(self, root):
        self.root = root
        self.by_id = {}
        self.default = {}
        for style in root.findall("style"):
            key = style.get("styleId")
            kind = style.get("type")
            self.by_id[kind, key] = style
            if style.get("default") in {"1", "true", "on"}:
                self.default[kind] = key

    def chain(self, kind, key, notes):
        key = key or self.default.get(kind)
        nodes = []
        seen = set()
        while key:
            if key in seen or (kind, key) not in self.by_id:
                notes.add(f"样式链中断 ({kind}, {key})")
                break
            seen.add(key)
            style = self.by_id[kind, key]
            nodes.append((key, style))
            key = val(style, "basedOn")
        return reversed(nodes)


def blocks(node, in_table=False):
    for child in node:
        if child.tag in {"p", "sectPr"}:
            yield child, in_table
        elif child.tag in {"tbl", "tr", "tc", "sdt", "sdtContent", "customXml", "ins", "moveTo"}:
            yield from blocks(child, in_table or child.tag == "tbl")


def runs(node):
    for child in node:
        if child.tag == "r":
            yield child
        elif child.tag in {"hyperlink", "fldSimple", "sdt", "sdtContent", "customXml",
                          "ins", "moveTo", "smartTag"}:
            yield from runs(child)


def run_text(run):
    breaks = {"tab": "\t", "br": "\n", "cr": "\n"}
    return "".join((node.text or "") if node.tag == "t" else breaks.get(node.tag, "") for node in run)


def paragraph_record(node, styles, location, in_table, match):
    fragments = [(run, run_text(run)) for run in runs(node)]
    text = "".join(fragment for _, fragment in fragments)
    if match.casefold() not in text.casefold():
        return None
    notes = set()
    if in_table:
        notes.add("表格内段落，条件表格样式和单元格几何需另行核对")
    props = read_properties(styles.root.find("docDefaults/pPrDefault/pPr"), PARAGRAPH, "docDefaults")
    font = read_properties(styles.root.find("docDefaults/rPrDefault/rPr"), CHARACTER, "docDefaults")
    pstyle = val(node, "pPr/pStyle") or styles.default.get("paragraph")
    for key, style in styles.chain("paragraph", pstyle, notes):
        props.update(read_properties(style.find("pPr"), PARAGRAPH, "pStyle:" + key))
        font.update(read_properties(style.find("rPr"), CHARACTER, "pStyle:" + key))
    props.update(read_properties(node.find("pPr"), PARAGRAPH, "pPr"))
    if "numPr.numId" in props and props["numPr.numId"]["raw"] != "0":
        notes.add("编号段落，编号级别也可能定义缩进和制表位")
    spans = []
    for run, fragment in fragments:
        if not fragment:
            continue
        fmt = font.copy()
        for key, style in styles.chain("character", val(run, "rPr/rStyle"), notes):
            fmt.update(read_properties(style.find("rPr"), CHARACTER, "rStyle:" + key))
        fmt.update(read_properties(run.find("rPr"), CHARACTER, "rPr"))
        spans.append({"text": fragment, "format": measured(fmt)})
    return dict(location, text=text, style=pstyle, paragraph=measured(props), runs=spans,
                notes=sorted(notes))


def inspect(path, match=""):
    sections, paragraphs = [], []
    with ZipFile(path) as package:
        main = next((p for kind, p in relationships(package).values() if kind == "officeDocument"), None)
        if main is None:
            raise ValueError("缺少 officeDocument 关系")
        body = word_xml(package, main).find("body")
        if body is None:
            raise ValueError("主部件不是 Word 正文")
        rels = relationships(package, main)
        styles_path = next((p for kind, p in rels.values() if kind == "styles"), None)
        styles = Styles(word_xml(package, styles_path) if styles_path else ET.Element("styles"))
        section, index = 1, 0
        for node, table in blocks(body):
            if node.tag == "p":
                index += 1
                record = paragraph_record(node, styles, dict(part=main, index=index, section=section), table, match)
                if record is not None:
                    paragraphs.append(record)
                node = node.find("pPr/sectPr")
            if node is not None:
                refs = {}
                for ref in node:
                    if ref.tag in {"headerReference", "footerReference"}:
                        rid = next((v for k, v in ref.attrib.items() if k.endswith("}id")), None)
                        refs[f"{ref.tag}.{ref.get('type')}"] = rels.get(rid, (None, None))[1]
                sections.append({"section": section, "end_paragraph": index, "references": refs,
                                 "page": measured(read_properties(node, SECTION, "sectPr"))})
                section += 1
        if body.find("sectPr") is None:
            sections.append({"section": section, "end_paragraph": index, "references": {}, "page": {}})
        # Shared headers and footers are inspected once by part, not once per page.
        for part in sorted({p for kind, p in rels.values() if kind in {"header", "footer"}}):
            for index, (node, table) in enumerate(blocks(word_xml(package, part)), 1):
                if node.tag == "p":
                    record = paragraph_record(node, styles, dict(part=part, index=index), table, match)
                    if record is not None:
                        paragraphs.append(record)
    return {"sections": sections, "paragraphs": paragraphs}


def main():
    parser = argparse.ArgumentParser(description="读取 DOCX 各节与段落的格式声明，输出带来源和单位的 JSON。")
    parser.add_argument("docx", type=Path)
    parser.add_argument("--text", default="", help="仅输出含此文本的段落；分节信息始终输出")
    args = parser.parse_args()
    try:
        report = inspect(args.docx, args.text)
    except (OSError, BadZipFile, ET.ParseError, KeyError, ValueError) as error:
        parser.exit(1, f"无法读取 {args.docx}：{error}\n")
    json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
