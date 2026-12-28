"""Generate sb.png + sb.ico (used by the GitHub Actions Windows build,
where binary icon files are not pushed)."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
S = 512
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
for y in range(S):
    t = y / S
    d.line([(0, y), (S, y)], fill=(int(6 + 10 * t), int(18 + 26 * t), int(38 + 52 * t), 255))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([8, 8, S - 8, S - 8], radius=104, fill=255)
img.putalpha(mask)
d = ImageDraw.Draw(img)
d.rounded_rectangle([14, 14, S - 14, S - 14], radius=98, outline=(34, 211, 238, 255), width=14)
d.rounded_rectangle([96, 120, 416, 360], radius=88, fill=(10, 32, 58, 255), outline=(56, 189, 248, 255), width=10)
d.line([(256, 120), (256, 72)], fill=(56, 189, 248, 255), width=12)
d.ellipse([232, 40, 280, 88], fill=(34, 211, 238, 255))
d.ellipse([150, 196, 214, 260], fill=(165, 243, 252, 255))
d.ellipse([298, 196, 362, 260], fill=(165, 243, 252, 255))
d.ellipse([172, 218, 192, 238], fill=(8, 25, 47, 255))
d.ellipse([320, 218, 340, 238], fill=(8, 25, 47, 255))
d.arc([206, 262, 306, 330], start=15, end=165, fill=(125, 211, 252, 255), width=12)
font = None
for path in ("C:/Windows/Fonts/arialbd.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    if os.path.exists(path):
        font = ImageFont.truetype(path, 104)
        break
d.text((256, 392), "SB", font=font or ImageFont.load_default(),
       fill=(255, 255, 255, 255), anchor="ma")
img.save(os.path.join(BASE, "sb.png"))
img.save(os.path.join(BASE, "sb.ico"),
         sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("sb.png + sb.ico written")
