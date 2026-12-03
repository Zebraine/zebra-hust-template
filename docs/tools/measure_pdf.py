"""Measure two horizontal text lines on one PDF page using Poppler."""

import argparse
import json
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET


def find_line(page, anchor):
    matches = []
    needle = "".join(anchor.split())
    if not needle:
        raise ValueError("行定位文字不能为空")
    for line in page.findall(".//{*}line"):
        text = " ".join(word.text or "" for word in line.findall("{*}word"))
        if needle in "".join(text.split()):
            box = {key: float(line.attrib[key]) for key in ("xMin", "xMax", "yMin", "yMax")}
            matches.append(dict(text=text, **box))
    if len(matches) != 1:
        raise ValueError(f"本页匹配到 {len(matches)} 行含有 {anchor!r} 的文本，请换用唯一的连续片段")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description="在一页 PDF 上定位两行，按 pt 输出边界与间距。")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--page", required=True, type=int, help="从 1 开始的物理页序号")
    parser.add_argument("--first", required=True, help="第一行中的唯一文本")
    parser.add_argument("--second", required=True, help="第二行中的唯一文本")
    args = parser.parse_args()
    if args.page < 1:
        parser.error("页序号至少为 1")
    try:
        n = str(args.page)
        proc = subprocess.run(["pdftotext", "-f", n, "-l", n, "-bbox-layout", "-enc", "UTF-8",
                               str(args.pdf.resolve()), "-"], capture_output=True, check=True)
        page = ET.fromstring(proc.stdout).find(".//{*}page")
        if page is None:
            raise ValueError("未找到该页")
        first = find_line(page, args.first)
        second = find_line(page, args.second)
        if first == second:
            raise ValueError("两段文字匹配到了同一行")
    except subprocess.CalledProcessError as error:
        parser.exit(1, error.stderr.decode(errors="replace"))
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(1, f"无法测量：{error}\n")
    print(json.dumps({
        "page": args.page, "unit": "pt",
        "width": float(page.attrib["width"]), "height": float(page.attrib["height"]),
        "first": first, "second": second,
        "left_delta": round(second["xMin"] - first["xMin"], 4),
        "top_delta": round(second["yMin"] - first["yMin"], 4),
        "vertical_gap": round(second["yMin"] - first["yMax"], 4),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
