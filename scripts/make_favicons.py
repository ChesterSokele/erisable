from PIL import Image
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "images", "icon.png")
IMG_DIR = os.path.join(ROOT, "images")

im = Image.open(SRC).convert("RGBA")
bbox = im.getbbox()
cropped = im.crop(bbox)

# Pad to a square canvas (transparent) so the circle isn't stretched/cropped
w, h = cropped.size
side = max(w, h)
square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
square.paste(cropped, ((side - w) // 2, (side - h) // 2), cropped)

def save_png(size, path):
    img = square.resize((size, size), Image.LANCZOS)
    img.save(path)

save_png(16, os.path.join(IMG_DIR, "favicon-16x16.png"))
save_png(32, os.path.join(IMG_DIR, "favicon-32x32.png"))
save_png(48, os.path.join(IMG_DIR, "favicon-48x48.png"))
save_png(192, os.path.join(IMG_DIR, "android-chrome-192x192.png"))
save_png(512, os.path.join(IMG_DIR, "android-chrome-512x512.png"))

# Apple touch icon: flatten onto the brand green background (no transparency on iOS)
brand_green = (46, 139, 87, 255)  # #2E8B57, matches --green in styles.css
apple = Image.new("RGBA", (side, side), brand_green)
apple.paste(square, (0, 0), square)
apple = apple.convert("RGB").resize((180, 180), Image.LANCZOS)
apple.save(os.path.join(IMG_DIR, "apple-touch-icon.png"))

# Multi-resolution favicon.ico at the site root
ico_path = os.path.join(ROOT, "favicon.ico")
square.resize((256, 256), Image.LANCZOS).save(
    ico_path,
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)

print("done", square.size)
