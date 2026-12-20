"""Ekspor desain canvas (website/Main.dc.html) jadi website statis mandiri di website/dist/.

Jalankan dari root repo:
    python scripts/export_website.py            # index.html + runtime + foto + data
    python scripts/export_website.py --no-data  # lewati build data (pakai data yang sudah ada)

Hasilnya bisa langsung di-deploy ke hosting statis (Vercel, Netlify, GitHub Pages):
  website/dist/index.html    halaman, template, dan script komponen
  website/dist/runtime.js    runtime kecil pengganti runtime canvas (pakai Preact)
  website/dist/assistant.js  asisten masak (jalan di browser, tanpa API eksternal)
  website/dist/img/          foto makanan & logo
  website/dist/ds/           CSS design system
  website/dist/data/         data 14.684 resep (dari scripts/build_web_data.py)
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "website" / "Main.dc.html"
DIST = ROOT / "website" / "dist"
PREACT = "https://cdn.jsdelivr.net/npm/preact@10.24.3/dist/preact.umd.js"

# Aset yang di canvas disimpan sebagai /_blob/<id>.
BLOBS = {
    "f9d88929b0a0cf278f5a24c3e033a334": "nasi-goreng.webp",
    "5af88f6479cfad99672b8e4356b258ed": "bahan-mentah.webp",
    "c28b79cb926184fded0189341a0208db": "tempe-wajan.webp",
    "6869f6b36ba03870558ebfccec13e91f": "telur-balado.webp",
    "dea0ebbc5cdaeb43734e50cef6b0e678": "ayam-geprek.webp",
    "6740c1ef51ad5fbec4872956918a2829": "udang-mentega.webp",
    "f577805440198a7df872748f5611c1fc": "logo-mark.webp",
}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class TreeParser(HTMLParser):
    """Ubah markup jadi pohon [tag, {attr}, [anak]]; nama tag/atribut dikembalikan ke huruf aslinya."""

    def __init__(self, case_map: dict[str, str]) -> None:
        super().__init__(convert_charrefs=True)
        self.case = case_map
        self.root: list = []
        self.stack: list[list] = [["#root", {}, self.root]]

    def _node(self, tag, attrs):
        return [self.case.get(tag, tag), {self.case.get(k, k): (v if v is not None else "") for k, v in attrs}, []]

    def handle_starttag(self, tag, attrs):
        node = self._node(tag, attrs)
        self.stack[-1][2].append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1][2].append(self._node(tag, attrs))

    def handle_endtag(self, tag):
        name = self.case.get(tag, tag)
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i][0] == name:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if data:
            self.stack[-1][2].append(data)


def between(text: str, start: str, end: str) -> str:
    i = text.index(start) + len(start)
    return text[i:text.index(end, i)]


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    for blob, name in BLOBS.items():
        src = src.replace(f"/_blob/{blob}", f"img/{name}")
    if "/_blob/" in src:
        raise SystemExit("Masih ada /_blob/ yang belum dipetakan di BLOBS")

    helmet = between(src, "<helmet>", "</helmet>")
    body = between(src, "</helmet>", "</x-dc>")
    script = re.search(r"<script[^>]*data-dc-script[^>]*>(.*?)</script>", src, re.S).group(1)
    title = between(src, "<title>", "</title>")
    desc = re.search(r'<meta name="description" content="([^"]*)"', src).group(1)

    names = set(re.findall(r"<([A-Za-z][\w-]*)", body)) | set(re.findall(r"\s([A-Za-z][\w:-]*)=", body))
    case_map = {n.lower(): n for n in names if n != n.lower()}
    parser = TreeParser(case_map)
    parser.feed(body)
    parser.close()
    tree_json = json.dumps(parser.root, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    page = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="theme-color" content="#FDF3E7">
<link rel="icon" href="img/logo-mark.webp">
<link rel="stylesheet" href="ds/recipify/components/bundle.css">
{helmet.strip()}
</head>
<body>
<div id="app"></div>
<script type="application/json" id="dc-tpl">{tree_json}</script>
<script src="{PREACT}"></script>
<script src="runtime.js"></script>
<script src="assistant.js"></script>
<script>
{script.strip()}
mountDC(Component, JSON.parse(document.getElementById('dc-tpl').textContent), document.getElementById('app'));
</script>
</body>
</html>
"""
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "index.html").write_text(page, encoding="utf-8")
    for name in ("runtime.js", "assistant.js"):
        shutil.copy(ROOT / "website" / "standalone" / name, DIST / name)
    shutil.copytree(ROOT / "website" / "standalone" / "img", DIST / "img", dirs_exist_ok=True)
    shutil.copytree(ROOT / "website" / "ds", DIST / "ds", dirs_exist_ok=True)
    print(f"index.html {len(page) / 1e3:.0f} KB, template {len(tree_json) / 1e3:.0f} KB")

    if "--no-data" not in sys.argv:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_web_data.py"), str(DIST / "data")], check=True)


if __name__ == "__main__":
    main()
