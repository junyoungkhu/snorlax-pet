"""
잠만보 이미지 배경 제거 후 resources/ 에 저장
- 흰색/단색 배경: threshold 방식
- 복잡한 배경: 코너 플러드필 방식
"""
from PIL import Image
import numpy as np
from collections import deque
import os

RESOURCE_DIR = os.path.join(os.path.dirname(__file__), "resources")
SIZE = 133  # 출력 해상도
os.makedirs(RESOURCE_DIR, exist_ok=True)


def remove_white_background(img: Image.Image, threshold: int = 220, feather: int = 2) -> Image.Image:
    from PIL import ImageFilter
    img = img.convert("RGBA")
    data = np.array(img, dtype=np.uint8)
    r, g, b = data[:,:,0], data[:,:,1], data[:,:,2]
    mask = (r > threshold) & (g > threshold) & (b > threshold)
    data[mask, 3] = 0
    result = Image.fromarray(data)
    # 알파 채널 가장자리 페더링으로 노이즈 제거
    alpha = result.split()[3]
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=feather))
    result.putalpha(alpha)
    return result


def remove_background_floodfill(img: Image.Image, tolerance: int = 35, feather: int = 2) -> Image.Image:
    """코너에서 플러드필로 배경 제거 (복잡한 배경용)"""
    from PIL import ImageFilter
    img = img.convert("RGBA")
    data = np.array(img, dtype=np.uint8)
    h, w = data.shape[:2]
    visited = np.zeros((h, w), dtype=bool)
    transparent = np.zeros((h, w), dtype=bool)

    def color_diff(c1, c2):
        return np.sqrt(np.sum((c1.astype(int) - c2.astype(int)) ** 2))

    def flood(start_y, start_x):
        bg_color = data[start_y, start_x, :3].copy()
        q = deque([(start_y, start_x)])
        while q:
            y, x = q.popleft()
            if y < 0 or y >= h or x < 0 or x >= w:
                continue
            if visited[y, x]:
                continue
            visited[y, x] = True
            if color_diff(data[y, x, :3], bg_color) < tolerance:
                transparent[y, x] = True
                for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
                    q.append((y+dy, x+dx))

    for sy, sx in [(0,0),(0,w-1),(h-1,0),(h-1,w-1)]:
        flood(sy, sx)

    data[transparent, 3] = 0
    result = Image.fromarray(data)
    alpha = result.split()[3]
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=feather))
    result.putalpha(alpha)
    return result


sources = [
    (r"c:\Users\yjy00\Downloads\잠만보1.webp", "snorlax_1.png", "white"),
    (r"c:\Users\yjy00\Downloads\잠만보2.webp", "snorlax_2.png", "white"),
    (r"c:\Users\yjy00\Downloads\잠만보3.jpg",  "snorlax_3.png", "flood"),
    (r"c:\Users\yjy00\Downloads\잠만보4.png",  "snorlax_4.png", "white"),
]

for src, dst_name, mode in sources:
    img = Image.open(src)
    if mode == "white":
        img = remove_white_background(img)
    else:
        img = remove_background_floodfill(img)
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    out_path = os.path.join(RESOURCE_DIR, dst_name)
    img.save(out_path, "PNG")
    print(f"저장 완료: {out_path}")
