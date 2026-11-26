"""Erzeugt das Vorschaubild (imgs/hero.png) für die README aus main.pdf.

Aufruf aus dem Projektverzeichnis:
    python imgs/make_hero.py

Benötigt pdftoppm (poppler) und Pillow (pip install Pillow).
Die Seitennummern beziehen sich auf die physischen Seiten im PDF.
"""

import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "main.pdf"
OUT = ROOT / "imgs" / "hero.png"
OUT_WIDTH = 1600  # Breite des fertigen Bildes in Pixeln

# Seiten (Seite, Drehwinkel in Grad, positiv = gegen den Uhrzeigersinn).
# Hintere Reihe von links nach rechts, nach außen gedreht.
BACK = [(7, 7), (9, 2.5), (13, -2.5), (15, -7)]
# Vordere Reihe (links, Mitte, rechts); die Mitte ist die Titelseite.
FRONT = [(11, 4), (1, 0), (23, -4)]

PAGE_H = 760  # Seitenhöhe beim Zusammensetzen
GAP_X = 0.92  # horizontaler Abstand in Seitenbreiten
GAP_Y = 0.52  # vertikaler Versatz der vorderen Reihe in Seitenhöhen


def render_page(page: int, tmp: Path) -> Image.Image:
    prefix = tmp / f"p{page}"
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile",
         "-f", str(page), "-l", str(page), str(PDF), str(prefix)],
        check=True,
    )
    return Image.open(f"{prefix}.png").convert("RGBA")


def with_shadow(img: Image.Image, blur=16, offset=(0, 10), alpha=110) -> Image.Image:
    w, h = img.size
    pad = blur * 3
    canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    canvas.paste(Image.new("RGBA", (w, h), (0, 0, 0, alpha)),
                 (pad + offset[0], pad + offset[1]))
    canvas = canvas.filter(ImageFilter.GaussianBlur(blur))
    img = img.copy()
    ImageDraw.Draw(img).rectangle([0, 0, w - 1, h - 1], outline=(200, 200, 200, 255))
    canvas.alpha_composite(img, (pad, pad))
    return canvas


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        pages = {n: render_page(n, Path(tmp)) for n, _ in BACK + FRONT}

    first = next(iter(pages.values()))
    page_w = round(PAGE_H * first.width / first.height)
    sx, sy = page_w * GAP_X, PAGE_H * GAP_Y

    # (Seite, Winkel, dx, dy) relativ zur Bildmitte; äußere Seiten etwas tiefer.
    layout = [(n, a, (i - 1.5) * sx, 40 if i in (0, 3) else 0) for i, (n, a) in enumerate(BACK)]
    layout += [(n, a, (i - 1) * sx, sy + (25 if i != 1 else 0)) for i, (n, a) in enumerate(FRONT)]
    # Titelseite (Mitte der vorderen Reihe) zuletzt zeichnen, damit sie vorne liegt.
    layout = layout[:4] + [layout[4], layout[6], layout[5]]

    canvas = Image.new("RGBA", (4000, 2400), (0, 0, 0, 0))
    cx, cy = 2000, 800
    for n, angle, dx, dy in layout:
        page = pages[n].resize((page_w, PAGE_H), Image.LANCZOS)
        page = with_shadow(page).rotate(angle, resample=Image.BICUBIC, expand=True)
        canvas.alpha_composite(page, (int(cx + dx - page.width / 2),
                                      int(cy + dy - page.height / 2)))

    canvas = canvas.crop(canvas.getbbox())
    canvas = canvas.resize((OUT_WIDTH, round(canvas.height * OUT_WIDTH / canvas.width)),
                           Image.LANCZOS)
    canvas.save(OUT, optimize=True)
    print(f"Gespeichert: {OUT.relative_to(ROOT)} ({canvas.width}x{canvas.height})")


if __name__ == "__main__":
    main()
