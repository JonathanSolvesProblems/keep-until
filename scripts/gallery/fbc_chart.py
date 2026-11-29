"""Crops Food Banks Canada's own chart, page 8, for the gallery: the row labels and the CANNED FOODS
column (the row the app files soups and broth under), with the page's footer underneath.

Every pixel of the document is the published PDF's ("Guidelines for Food Shelf Life", July 2018, the
copy cited in devpost/sources.md). The row labels and the right-hand columns are shown side by side at
the same scale, with a dashed break where the middle columns are left out; the columns beside CANNED
FOODS are dimmed and it is outlined.

    python scripts/gallery/fbc_chart.py   # devpost/gallery/src/fbc-chart-p8.png (needs PyMuPDF)
"""
import pathlib
import urllib.request

import fitz  # PyMuPDF
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://www.harvestmanitoba.ca/wp-content/uploads/2021/01/FBC-Food-Shelf-Life-En.pdf"
PDF = ROOT / "tmp" / "research" / "fbc-shelf-life.pdf"
OUT = ROOT / "devpost" / "gallery" / "src" / "fbc-chart-p8.png"
ACCENT, DIM, S = (37, 83, 198), (255, 255, 255, 150), 4.6

if not PDF.exists():
    PDF.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": "keep-until-gallery/1.0"})
    PDF.write_bytes(urllib.request.urlopen(req, timeout=60).read())

page = fitz.open(PDF)[7]  # page 8, "Prepared & deli foods"
assert "Mixed commercially" in page.get_text(), "page 8 is not the prepared foods page"


def clip(x0, y0, x1, y1, scale=S):
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=fitz.Rect(x0, y0, x1, y1))
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


Y0, Y1 = 79, 210  # header, product descriptions, room temperature (its empty lower part left out)
X0, CAN0, CAN1 = 611, 652, 725  # sauce mixes | CANNED FOODS | vinegar, in PDF points
labels, right = clip(0, Y0, 72, Y1), clip(X0, Y0, 792, Y1)
over = Image.new("RGBA", right.size, (0, 0, 0, 0))
d = ImageDraw.Draw(over)
cx0, cx1 = int((CAN0 - X0) * S), int((CAN1 - X0) * S)
d.rectangle([0, 0, cx0, right.height], fill=DIM)
d.rectangle([cx1, 0, right.width, right.height], fill=DIM)
right = Image.alpha_composite(right.convert("RGBA"), over).convert("RGB")
footer = clip(15, 579, 512, 593, scale=2.4)  # narrower than the table, so none of it is cut off
assert footer.width < labels.width + 46 + right.width, "footer wider than the table"

GAP, PAD = 46, 40
card = Image.new("RGB", (labels.width + GAP + right.width + 2 * PAD, labels.height + footer.height + 3 * PAD), "white")
card.paste(labels, (PAD, PAD))
gx = PAD + labels.width
cd = ImageDraw.Draw(card)
for y in range(PAD, PAD + labels.height, 22):  # the break: middle columns left out
    cd.line([(gx + GAP // 2, y), (gx + GAP // 2, y + 10)], fill=(150, 150, 150), width=3)
card.paste(right, (gx + GAP, PAD))
rx = gx + GAP
cd.rectangle([rx + cx0 - 4, PAD - 4, rx + cx1 + 4, PAD + 4 + labels.height], outline=ACCENT, width=8)
card.paste(footer, ((card.width - footer.width) // 2, PAD + labels.height + PAD))
OUT.parent.mkdir(parents=True, exist_ok=True)
card.save(OUT)
print(OUT.relative_to(ROOT), card.size)
