# app/core/grobid_parser.py
from pathlib import Path
import xml.etree.ElementTree as ET
import re
from typing import Tuple

TEI_DIR = Path("data/tei")
TXT_DIR = Path("data/txt")
TXT_DIR.mkdir(parents=True, exist_ok=True)

def clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    return s

def parse_tei_file(path: Path) -> Tuple[str,str]:
    """Parse TEI xml, return (doc_id, full_text)"""
    try:
        tree = ET.parse(path)
        root = tree.getroot()
        ns = {"tei": "http://www.tei-c.org/ns/1.0"}
        title_el = root.find(".//tei:title", ns)
        title = title_el.text if title_el is not None else path.stem
        paras = []
        # include section headers and paragraphs
        for node in root.findall(".//tei:text//tei:body//*", ns):
            if node.tag.endswith("p") or node.tag.endswith("head") or node.tag.endswith("div"):
                txt = ET.tostring(node, encoding="unicode", method="text")
                txt = clean_text(txt)
                if txt:
                    paras.append(txt)
        content = "\n\n".join(paras)
        doc_id = re.sub(r"[^\w\- ]", "_", title)[:120]
        return doc_id, content
    except Exception as e:
        return None, None

def run():
    files = list(TEI_DIR.glob("*.xml"))
    if not files:
        print("No TEI xml found in data/tei/. If you want plain text, place .txt in data/txt/")
        return
    for f in files:
        doc_id, content = parse_tei_file(f)
        if not doc_id:
            continue
        out = TXT_DIR / f"{doc_id}.txt"
        out.write_text(content, encoding="utf-8")
        print("Wrote", out)

if __name__ == "__main__":
    run()
