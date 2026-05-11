"""
실제 잠만보 GIF가 없을 때 사용할 플레이스홀더 이미지를 생성하는 스크립트.
resources/snorlax.png 를 만들어 둔다.
"""
import os

try:
    from PIL import Image, ImageDraw, ImageFont
    USE_PIL = True
except ImportError:
    USE_PIL = False

RESOURCE_DIR = os.path.join(os.path.dirname(__file__), "resources")
os.makedirs(RESOURCE_DIR, exist_ok=True)
OUT = os.path.join(RESOURCE_DIR, "snorlax.png")

if USE_PIL:
    img = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # body
    draw.ellipse([10, 30, 110, 110], fill=(100, 140, 200, 230))
    # head
    draw.ellipse([25, 5, 95, 60], fill=(100, 140, 200, 230))
    # eyes (closed, sleeping)
    draw.arc([35, 25, 55, 40], 0, 180, fill=(50, 50, 50, 255), width=3)
    draw.arc([65, 25, 85, 40], 0, 180, fill=(50, 50, 50, 255), width=3)
    # mouth
    draw.arc([45, 38, 75, 55], 0, 180, fill=(50, 50, 50, 255), width=2)
    # ears
    draw.ellipse([20, 2, 38, 18], fill=(130, 170, 220, 230))
    draw.ellipse([82, 2, 100, 18], fill=(130, 170, 220, 230))
    # feet
    draw.ellipse([18, 95, 50, 118], fill=(130, 170, 220, 230))
    draw.ellipse([70, 95, 102, 118], fill=(130, 170, 220, 230))
    img.save(OUT)
    print(f"Saved: {OUT}")
else:
    # PIL 없으면 1×1 투명 PNG (base64 인라인)
    import base64
    PNG_1X1 = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk"
        "YPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    )
    with open(OUT, "wb") as f:
        f.write(PNG_1X1)
    print(f"Saved minimal placeholder: {OUT}")
    print("Install Pillow for a proper placeholder: pip install Pillow")
