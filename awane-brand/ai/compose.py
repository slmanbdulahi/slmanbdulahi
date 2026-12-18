#!/usr/bin/env python3
"""Place the A+B artworks into the AI photo scenes (raw/ -> branded/).

Scenes come from FLUX.1-schnell (open model, free Hugging Face Space). The model never draws
the brand: surfaces are generated blank, then printed here with tools/place_print.py.
"""
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from place_print import load, save, recolour, print_flat, print_cylinder

TERRA, CREAM = "#A65A3F", "#F3EEE7"
RAW, OUT, TEX = os.path.join(HERE, "raw"), os.path.join(HERE, "branded"), os.path.join(ROOT, "tex-ab")
os.makedirs(OUT, exist_ok=True)
art = lambda n: Image.open(os.path.join(TEX, n + ".png")).convert("RGBA")


def apron():
    im = load(f"{RAW}/apron.webp")
    for poly in ([(330, 355), (712, 355), (712, 1225), (330, 1225)], [(398, 300), (447, 300), (447, 372), (398, 372)],
                 [(578, 300), (628, 300), (628, 372), (578, 372)]):
        im = recolour(im, poly, "#C0683F", hue_range=(8, 45), min_sat=0.45)
    im = print_flat(im, [(452, 412), (598, 412), (598, 562), (452, 562)], art("chest_cream"), shade=1.0, texture=0.5, opacity=0.95)
    save(im, f"{OUT}/apron.jpg")


def tshirt():
    im = load(f"{RAW}/tshirt.webp")
    im = print_flat(im, [(410, 430), (615, 430), (615, 635), (410, 635)], art("chest_cream"), shade=0.9, texture=0.6, opacity=0.93)
    save(im, f"{OUT}/tshirt.jpg")


def book():
    im = load(f"{RAW}/book.webp")
    im = recolour(im, [(292, 298), (750, 298), (750, 800), (292, 800)], TERRA, hue_range=(5, 40), min_sat=0.35)
    a = art("book_cover_photo")
    im = print_flat(im, [(333, 304), (743, 304), (743, 794), (333, 794)], a, shade=1.0, texture=0.4, fit="stretch")
    save(im, f"{OUT}/book.jpg")


def cup():
    im = load(f"{RAW}/cup.webp")
    im = print_cylinder(im, [(352, 628), (672, 628), (648, 872), (377, 872)], art("sleeve_front"), shade=1.45, texture=0.5, opacity=0.97)
    save(im, f"{OUT}/cup.jpg")


def pen():
    im = load(f"{RAW}/pen.webp")
    strip = art("pen_imprint").crop((0, 0, 1000, 200))
    im = print_flat(im, [(522, 344), (634, 334), (634, 358), (522, 368)], strip, shade=1.0, texture=0.3, opacity=0.9)
    save(im, f"{OUT}/pen.jpg")


def menu():
    # local FLUX scene (stable-diffusion.cpp); printed inside the four mounting bolts
    im = load(f"{RAW}/menu.png")
    im = print_flat(im, [(102, 202), (678, 202), (678, 650), (102, 650)], art("menu_board_wide"), shade=1.0, texture=0.35, opacity=0.97, fit="cover")
    save(im, f"{OUT}/menu.jpg")


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for f in (apron, tshirt, book, cup, pen, menu):
        if only and f.__name__ not in only:
            continue
        f(); print("composed", f.__name__)
