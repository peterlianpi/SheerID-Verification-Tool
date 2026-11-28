"""
Document Enhancer - PLATINUM EDITION
Adds photorealistic scan effects: noise, glitch, avatar silhouette
"""

import random
from typing import Tuple

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

from PIL import Image, ImageDraw, ImageFilter


def add_noise(img: Image.Image) -> Image.Image:
    """Add film grain noise to simulate camera photo"""
    if img.mode != 'RGB':
        img = img.convert('RGB')
    if HAS_NUMPY:
        arr = np.array(img).astype(np.float32)
        noise = np.random.normal(0, 4, arr.shape)
        noisy_arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
        return Image.fromarray(noisy_arr)
    else:
        # Fallback noise without numpy
        pixels = img.load()
        for _ in range(img.size[0] * img.size[1] // 50):
            x = random.randint(0, img.size[0] - 1)
            y = random.randint(0, img.size[1] - 1)
            r, g, b = pixels[x, y]
            n = random.randint(-15, 15)
            pixels[x, y] = (
                max(0, min(255, r + n)),
                max(0, min(255, g + n)),
                max(0, min(255, b + n)),
            )
        return img


def add_glitch(img: Image.Image) -> Image.Image:
    """Slight rotation to simulate non-perfect scan"""
    angle = random.uniform(-1.0, 1.0)
    return img.rotate(angle, resample=Image.BICUBIC, expand=False, fillcolor=(255, 255, 255))


def draw_avatar_silhouette(draw: ImageDraw.ImageDraw, box: Tuple[int, int, int, int]) -> None:
    """Draw a realistic avatar silhouette in the photo box"""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    # Outer frame
    draw.rectangle([x1, y1, x2, y2], fill=(215, 215, 220), outline=(180, 180, 180))
    # Silhouette
    sil_color = (80, 80, 85)
    head_size = int(w * 0.45)
    draw.ellipse(
        [
            x1 + w // 2 - head_size // 2,
            y1 + int(h * 0.35) - head_size // 2,
            x1 + w // 2 + head_size // 2,
            y1 + int(h * 0.35) + head_size // 2,
        ],
        fill=sil_color,
    )
    draw.chord(
        [
            x1 + w // 2 - int(w * 0.85) // 2,
            y1 + int(h * 0.85) - int(h * 0.5) // 2,
            x1 + w // 2 + int(w * 0.85) // 2,
            y1 + int(h * 0.85) + int(h * 0.5) // 2,
        ],
        start=180,
        end=0,
        fill=sil_color,
    )
