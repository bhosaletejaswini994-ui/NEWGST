"""Generate the macOS app icon for GST Billing.

Run with the build virtualenv:  python build/make_icon.py
Creates build/AppIcon.icns from a generated 1024x1024 PNG.
"""

import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SIZE = 1024
ICON_PNG = os.path.join(BASE_DIR, "AppIcon.png")
ICONSET_DIR = os.path.join(BASE_DIR, "AppIcon.iconset")
ICNS_PATH = os.path.join(BASE_DIR, "AppIcon.icns")
ICO_PATH = os.path.join(BASE_DIR, "AppIcon.ico")

FONT_CANDIDATES_BOLD = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_CANDIDATES_REGULAR = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def rounded_gradient():
    """Blue rounded-square background with a soft vertical gradient."""
    top = (0x2E, 0x86, 0xAB)
    bottom = (0x17, 0x4F, 0x70)

    gradient = Image.new("RGB", (SIZE, SIZE))
    draw = ImageDraw.Draw(gradient)
    for y in range(SIZE):
        t = y / (SIZE - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line([(0, y), (SIZE, y)], fill=color)

    mask = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [36, 36, SIZE - 36, SIZE - 36], radius=210, fill=255
    )

    icon = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    icon.paste(gradient, (0, 0), mask)

    # Subtle inner highlight around the edge
    edge = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    ImageDraw.Draw(edge).rounded_rectangle(
        [36, 36, SIZE - 36, SIZE - 36],
        radius=210,
        outline=(255, 255, 255, 60),
        width=5,
    )
    return Image.alpha_composite(icon, edge)


def draw_text(icon):
    draw = ImageDraw.Draw(icon)
    big = _load_font(FONT_CANDIDATES_BOLD, 330)
    small = _load_font(FONT_CANDIDATES_REGULAR, 86)

    # "GST" centred
    text = "GST"
    box = draw.textbbox((0, 0), text, font=big)
    w, h = box[2] - box[0], box[3] - box[1]
    draw.text(
        ((SIZE - w) / 2 - box[0], 340 - box[1]),
        text,
        font=big,
        fill="white",
    )

    # Divider
    draw.rounded_rectangle([300, 700, 724, 712], radius=6, fill=(255, 255, 255, 220))

    # "BILLING"
    text = "BILLING"
    box = draw.textbbox((0, 0), text, font=small)
    w = box[2] - box[0]
    draw.text(
        ((SIZE - w) / 2 - box[0], 742 - box[1]),
        text,
        font=small,
        fill=(235, 247, 252, 255),
    )


def build_iconset():
    if os.path.isdir(ICONSET_DIR):
        for name in os.listdir(ICONSET_DIR):
            os.remove(os.path.join(ICONSET_DIR, name))
    else:
        os.makedirs(ICONSET_DIR)

    sizes = {
        "icon_16x16.png": 16,
        "icon_16x16@2x.png": 32,
        "icon_32x32.png": 32,
        "icon_32x32@2x.png": 64,
        "icon_128x128.png": 128,
        "icon_128x128@2x.png": 256,
        "icon_256x256.png": 256,
        "icon_256x256@2x.png": 512,
        "icon_512x512.png": 512,
        "icon_512x512@2x.png": 1024,
    }
    for filename, size in sizes.items():
        subprocess.run(
            ["sips", "-z", str(size), str(size), ICON_PNG, "--out",
             os.path.join(ICONSET_DIR, filename)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    subprocess.run(
        ["iconutil", "-c", "icns", ICONSET_DIR, "-o", ICNS_PATH],
        check=True,
    )


def build_ico(icon):
    """Windows icon (also used by the GitHub Actions Windows build)."""
    icon.save(
        ICO_PATH,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
               (64, 64), (128, 128), (256, 256)],
    )


def main():
    icon = rounded_gradient()
    draw_text(icon)
    icon.save(ICON_PNG)
    build_ico(icon)
    print(f"Icon created: {ICON_PNG}")
    print(f"Windows icon: {ICO_PATH}")

    if sys.platform == "darwin":
        build_iconset()
        print(f"macOS icon: {ICNS_PATH}")
    else:
        print("Skipping macOS .icns (not running on macOS)")


if __name__ == "__main__":
    main()
