"""Render the Power BI 'Export to PDF' pages to PNG screenshots, cropped to the report canvas.

Usage: python -I export_screenshots.py <dashboard.pdf> <out_dir>
"""
import os, sys
import pymupdf
from PIL import Image

PDF, OUT = sys.argv[1], sys.argv[2]
NAMES = ["01_Executive_Overview.png", "02_Delivery_Performance.png", "03_Sales_Performance.png", "04_Customer_Insights.png"]
TARGET_W = 2560  # crisp on retina/GitHub while staying light enough for a README

os.makedirs(OUT, exist_ok=True)
doc = pymupdf.open(PDF)
assert doc.page_count == 4, doc.page_count
for page, name in zip(doc, NAMES):
    pix = page.get_pixmap(matrix=pymupdf.Matrix(3, 3), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    # the canvas is the region that is not pure-white page margin (page background is #F1F4F8, header navy)
    gray = img.convert("L").point(lambda v: 0 if v >= 253 else 255)
    bbox = gray.getbbox()
    canvas = img.crop(bbox)
    ratio = canvas.width / canvas.height
    assert abs(ratio - 16 / 9) < 0.02, (name, canvas.size, ratio)  # must be the full 1920x1080 canvas
    canvas = canvas.resize((TARGET_W, round(TARGET_W * 9 / 16)), Image.LANCZOS)
    canvas.save(os.path.join(OUT, name), optimize=True)
    print(name, "crop", bbox, "->", canvas.size)
