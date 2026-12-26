#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot - writes /output/entry.png (1024x1024)."""
import os, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSET = ROOT / "art" / "entry.png"

def output_path():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    env = os.environ.get("OUTPUT_PATH")
    if env:
        return Path(env)
    if os.path.isdir("/output") or os.access("/", os.W_OK):
        return Path("/output/entry.png")
    return ROOT / "output" / "entry.png"

def polish(dest):
    """Deterministic final polish: gentle warm glow + vignette.
    Falls back to a plain copy when Pillow is unavailable."""
    try:
        from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    except ImportError:
        shutil.copyfile(ASSET, dest)
        return
    im = Image.open(ASSET).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.04)
    im = ImageEnhance.Brightness(im).enhance(1.02)
    # Warm radial glow centred on the chef / lanterns.
    glow = Image.new("L", (256, 256), 0)
    d = ImageDraw.Draw(glow)
    d.ellipse((28, 8, 228, 208), fill=42)
    glow = glow.filter(ImageFilter.GaussianBlur(48)).resize((1024, 1024))
    warm = Image.new("RGB", (1024, 1024), (255, 176, 92))
    im = Image.composite(warm, im, glow.point(lambda v: v // 3))
    # Soft vignette to focus the centre at thumbnail size.
    vig = Image.new("L", (256, 256), 0)
    d = ImageDraw.Draw(vig)
    d.ellipse((-40, -40, 296, 296), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(36)).resize((1024, 1024))
    dark = ImageEnhance.Brightness(im).enhance(0.82)
    im = Image.composite(im, dark, vig)
    # Palette PNG keeps the rich art comfortably under 1 MiB.
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT,
                dither=Image.Dither.FLOYDSTEINBERG).save(dest, optimize=True)

def main():
    dest = output_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    polish(dest)
    assert dest.stat().st_size <= 1024 * 1024, "entry exceeds 1 MiB"
    print(dest)

if __name__ == "__main__":
    main()
