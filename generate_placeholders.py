"""
Generates branded placeholder images for the Bella Cucina catering site.
Each image is sized for its actual slot in the layout and labeled with
what real photo should replace it. Run once locally if you ever want to
regenerate them (requires Pillow: pip install pillow).
"""
from PIL import Image, ImageDraw, ImageFont
import os

OUT_DIR = "images"
os.makedirs(OUT_DIR, exist_ok=True)

# Brand palette (matches styles.css)
PRIMARY = (201, 98, 45)
PRIMARY_DARK = (168, 78, 34)
DARK = (31, 26, 22)
CREAM = (253, 248, 243)

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_placeholder(filename, width, height, label, sublabel, seed_color=PRIMARY):
    img = Image.new("RGB", (width, height), seed_color)
    draw = ImageDraw.Draw(img)

    # Diagonal gradient-ish band for visual interest
    for i in range(0, width + height, 14):
        shade = PRIMARY_DARK if (i // 14) % 2 == 0 else seed_color
        draw.line([(i, 0), (0, i)], fill=shade, width=7)

    # Semi-transparent dark overlay for text legibility
    overlay = Image.new("RGBA", (width, height), (15, 11, 14, 110))
    img = Image.composite(Image.new("RGB", (width, height), DARK), img, overlay.split()[3].point(lambda p: p))
    img = img.convert("RGB")
    draw = ImageDraw.Draw(img)

    # Camera icon (simple drawn shape)
    icon_size = min(width, height) * 0.14
    cx, cy = width / 2, height / 2 - icon_size * 0.6
    draw.rounded_rectangle(
        [cx - icon_size, cy - icon_size * 0.6, cx + icon_size, cy + icon_size * 0.6],
        radius=8, outline=CREAM, width=4
    )
    draw.ellipse(
        [cx - icon_size * 0.35, cy - icon_size * 0.35, cx + icon_size * 0.35, cy + icon_size * 0.35],
        outline=CREAM, width=4
    )

    # Label text, centered, wrapped
    title_font = get_font(max(18, int(min(width, height) * 0.055)))
    sub_font = get_font(max(13, int(min(width, height) * 0.032)))

    def center_text(text, font, y):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        draw.text((width / 2 - tw / 2, y), text, font=font, fill=CREAM)

    center_text(label, title_font, height / 2 + icon_size * 0.8)
    center_text(sublabel, sub_font, height / 2 + icon_size * 0.8 + title_font.size + 10)
    center_text(f"{width} × {height}px", sub_font, height - sub_font.size - 18)

    img.save(os.path.join(OUT_DIR, filename), quality=85)
    print(f"Created {filename} ({width}x{height})")

# Slot definitions: filename, width, height, label, sublabel, color
slots = [
    ("hero-bg.jpg", 1920, 1080, "HERO BACKGROUND", "Wide shot: plated dish or event spread", DARK),
    ("about.jpg", 800, 1000, "ABOUT SECTION", "Chef or team in action", PRIMARY),
    ("og-image.jpg", 1200, 630, "SOCIAL SHARE PREVIEW", "Best single hero shot (for link previews)", PRIMARY_DARK),
    ("favicon-source.png", 512, 512, "LOGO / FAVICON", "Square logo mark", DARK),
]

for filename, w, h, label, sub, color in slots:
    make_placeholder(filename, w, h, label, sub, color)

print("\nAll placeholders generated in /images")
