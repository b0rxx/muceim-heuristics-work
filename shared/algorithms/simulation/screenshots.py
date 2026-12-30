"""Screenshot helpers: crop pages exported by Excel (PDF -> PNG) and render captured stdout as a terminal image."""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageChops

from shared.core.plotting import render_console

__all__ = ["crop_margins", "pdf_page_to_png", "render_console"]


def crop_margins(src: Path, dst: Path, pad: int = 12) -> Path:
    """Remove the white page margins around the printed area of a rendered spreadsheet page."""
    img = Image.open(src).convert("RGB")
    bbox = ImageChops.difference(img, Image.new("RGB", img.size, (255, 255, 255))).getbbox()
    if bbox is not None:
        left, top, right, bottom = bbox
        img = img.crop((max(left - pad, 0), max(top - pad, 0), min(right + pad, img.width), min(bottom + pad, img.height)))
    img.save(dst)
    return dst


def pdf_page_to_png(pdf: Path, png: Path, dpi: int = 220) -> Path:
    """Rasterize the first page of a PDF with poppler's pdftoppm and crop its margins."""
    raw = png.with_name(png.stem + "_raw")
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", str(pdf), str(raw)], check=True)
    crop_margins(raw.with_suffix(".png"), png)
    raw.with_suffix(".png").unlink()
    return png
