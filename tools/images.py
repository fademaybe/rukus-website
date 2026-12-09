#!/usr/bin/env python3
"""Prepare images for the RUKUS website.

Every web image ships as AVIF (small) plus progressive JPEG (fallback) at a few
widths, so pages can use <picture> with srcset. Never upscales.

Commands
  python3 tools/images.py photo SOURCE OUT_BASE [--widths 640,1280]
      OUT_BASE is a path without extension, e.g. assets/img/underpark/entrance.
      Writes OUT_BASE-<width>.avif and OUT_BASE-<width>.jpg.
  python3 tools/images.py logo SOURCE_LOGO_PNG
      Writes the light logo (dark letters -> #F2F0E9, red kept) to assets/brand/.
  python3 tools/images.py icons SOURCE_APP_ICON_PNG
      Writes favicon.ico, assets/icons/favicon-32.png and apple-touch-icon.png.
  python3 tools/images.py og KEY_ART_PNG
      Writes assets/og/rukus-og.jpg (1200x630, light logo on the left).

Needs `ffmpeg` and `ffprobe` with the libsvtav1 encoder (resize, flatten, compose,
AVIF) and `cjpeg` (libjpeg-turbo or mozjpeg). Homebrew: `brew install ffmpeg jpeg-turbo`
(Homebrew's ffmpeg includes libsvtav1).
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Each AVIF is a single AV1 image made by ffmpeg's libsvtav1. Don't make them with macOS `sips`:
# it stores anything wider than 512 px as a grid of 512 px tiles, and Waterfox (Gecko, the Firefox
# engine) shows those as broken images.
AVIF_CRF = "24"       # libsvtav1 quality; about 25 KB per 1280 px capture
JPEG_QUALITY = "80"
BACKGROUND = "0x0d0d0c"  # site background, used when flattening transparent images
LOGO_LIGHT = (0xF2, 0xF0, 0xE9)  # the off-white of the logo on the RUKUS app icon


def need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        sys.exit(f"images.py: '{tool}' is not installed (see the docstring for requirements)")
    return path


def run(*args: str) -> None:
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def need_encoder(name: str) -> None:
    encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    if f" {name} " not in encoders:
        sys.exit(f"images.py: this ffmpeg has no '{name}' encoder (see the docstring for requirements)")


def size_of(path: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0:s=x", str(path)],
                         check=True, capture_output=True, text=True).stdout
    width, height = out.split()[0].split("x")
    return int(width), int(height)


def photo(source: Path, out_base: Path, widths: list[int]) -> None:
    for tool in ("ffmpeg", "ffprobe", "cjpeg"):
        need(tool)
    need_encoder("libsvtav1")
    src_w, _ = size_of(source)
    targets = sorted({w for w in widths if w <= src_w} or {src_w})
    out_base.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for w in targets:
            png = Path(tmp) / f"{w}.png"
            ppm = Path(tmp) / f"{w}.ppm"
            # Flatten any transparency onto the page background, then resize with Lanczos.
            flatten = (f"color=c={BACKGROUND}:s=16x16[bg];[bg][0:v]scale2ref[bg2][img];"
                       f"[bg2][img]overlay=format=auto,scale={w}:-2:flags=lanczos,format=rgb24")
            run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
                "-filter_complex", flatten, "-frames:v", "1", str(png))
            run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(png),
                "-f", "image2", "-vcodec", "ppm", str(ppm))
            jpg = out_base.with_name(f"{out_base.name}-{w}.jpg")
            avif = out_base.with_name(f"{out_base.name}-{w}.avif")
            run("cjpeg", "-quality", JPEG_QUALITY, "-progressive", "-optimize", "-outfile", str(jpg), str(ppm))
            # Full-range BT.601 YUV 4:2:0 tagged as sRGB, the usual AVIF settings for photos.
            to_yuv = ("scale=out_color_matrix=bt601:out_range=full,format=yuv420p,"
                      "setparams=color_primaries=bt709:color_trc=iec61966-2-1:colorspace=smpte170m:range=pc")
            run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(png), "-vf", to_yuv,
                "-c:v", "libsvtav1", "-preset", "4", "-crf", AVIF_CRF, "-frames:v", "1", "-f", "avif", str(avif))
            print(f"{jpg.relative_to(ROOT)}  {jpg.stat().st_size // 1024} KB   "
                  f"{avif.relative_to(ROOT)}  {avif.stat().st_size // 1024} KB")


def alpha_bbox(source: Path, pad: int) -> tuple[int, int, int, int]:
    """Bounding box (x, y, w, h) of the visible pixels, so the logo sits on the grid without margins."""
    width, height = size_of(source)
    alpha = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(source),
                            "-vf", "alphaextract,format=gray", "-f", "rawvideo", "-"],
                           check=True, capture_output=True).stdout
    min_x, min_y, max_x, max_y = width, height, -1, -1
    for y in range(height):
        row = alpha[y * width:(y + 1) * width]
        first = next((x for x, v in enumerate(row) if v > 8), None)
        if first is None:
            continue
        last = width - 1 - next(x for x, v in enumerate(reversed(row)) if v > 8)
        min_x, max_x = min(min_x, first), max(max_x, last)
        min_y, max_y = min(min_y, y), max(max_y, y)
    x, y = max(min_x - pad, 0), max(min_y - pad, 0)
    return x, y, min(max_x + pad, width - 1) - x + 1, min(max_y + pad, height - 1) - y + 1


def logo(source: Path) -> None:
    need("ffmpeg")
    out_dir = ROOT / "assets" / "brand"
    out_dir.mkdir(parents=True, exist_ok=True)
    r, g, b = LOGO_LIGHT
    x, y, w_box, h_box = alpha_bbox(source, pad=8)
    # The source logo has two inks: near-black letters (#171819) and the red slash (#F04532).
    # Pixels whose red channel is low are the letters; recolour them and keep alpha as drawn.
    recolour = (f"crop={w_box}:{h_box}:{x}:{y},format=rgba,"
                f"geq=r='if(lt(r(X,Y),128),{r},r(X,Y))':g='if(lt(r(X,Y),128),{g},g(X,Y))':"
                f"b='if(lt(r(X,Y),128),{b},b(X,Y))':a='alpha(X,Y)'")
    for w in (320, 640, 1200):
        out = out_dir / f"rukus-logo-light-{w}.png"
        run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
            "-vf", f"{recolour},scale={w}:-2:flags=lanczos", "-frames:v", "1", str(out))
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB  {size_of(out)}")


def icons(source: Path) -> None:
    need("ffmpeg")
    (ROOT / "assets" / "icons").mkdir(parents=True, exist_ok=True)
    jobs = [(32, ROOT / "assets" / "icons" / "favicon-32.png"),
            (180, ROOT / "apple-touch-icon.png"),
            (32, ROOT / "favicon.ico")]
    for size, out in jobs:
        run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
            "-vf", f"scale={size}:{size}:flags=lanczos", "-frames:v", "1", str(out))
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB")


def og(key_art: Path) -> None:
    for tool in ("ffmpeg", "cjpeg"):
        need(tool)
    logo_png = ROOT / "assets" / "brand" / "rukus-logo-light-1200.png"
    if not logo_png.exists():
        sys.exit("images.py og: run the logo command first")
    out = ROOT / "assets" / "og" / "rukus-og.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    # Dark panel on the left with the logo, key art square on the right.
    graph = (f"color=c={BACKGROUND}:s=1200x630[bg];"
             "[0:v]scale=630:630:flags=lanczos[art];"
             "[1:v]scale=470:-1:flags=lanczos[logo];"
             "[bg][art]overlay=570:0[a];"
             "[a][logo]overlay=50:(H-h)/2,format=rgb24")
    with tempfile.TemporaryDirectory() as tmp:
        ppm = Path(tmp) / "og.ppm"
        run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(key_art), "-i", str(logo_png),
            "-filter_complex", graph, "-frames:v", "1", "-f", "image2", "-vcodec", "ppm", str(ppm))
        run("cjpeg", "-quality", "84", "-progressive", "-optimize", "-outfile", str(out), str(ppm))
    print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("photo")
    p.add_argument("source", type=Path)
    p.add_argument("out_base", type=Path)
    p.add_argument("--widths", default="640,1280")
    sub.add_parser("logo").add_argument("source", type=Path)
    sub.add_parser("icons").add_argument("source", type=Path)
    sub.add_parser("og").add_argument("key_art", type=Path)
    args = parser.parse_args()

    if args.command == "photo":
        out_base = args.out_base if args.out_base.is_absolute() else ROOT / args.out_base
        photo(args.source, out_base, [int(w) for w in args.widths.split(",")])
    elif args.command == "logo":
        logo(args.source)
    elif args.command == "icons":
        icons(args.source)
    elif args.command == "og":
        og(args.key_art)


if __name__ == "__main__":
    main()
