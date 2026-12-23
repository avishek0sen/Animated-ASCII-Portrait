
import cv2
import numpy as np
import time
import math
from PIL import Image

# Original photo
IMAGE_PATH = "friend.jpg"

# Character set
CHARS = "evaishk"

# Image quality
COLS = 100
CELL_W = 11
CELL_H = 15

# Load image
photo = Image.open(IMAGE_PATH).convert("RGB")

rows = int(COLS * photo.height / photo.width * CELL_W / CELL_H)
photo = photo.resize((COLS, rows), Image.Resampling.LANCZOS)

rgb = np.array(photo)
gray = np.array(photo.convert("L"))

# Character selection
density = "ikshave"

# Create particles
particles = []

np.random.seed(10)

for y in range(rows):
    for x in range(COLS):

        brightness = gray[y, x]
        index = min(
            int(brightness / 256 * len(density)),
            len(density) - 1
        )

        char = density[index]

        r, g, b = rgb[y, x]
        color = (int(b), int(g), int(r))

        target_x = x * CELL_W
        target_y = y * CELL_H

        # Random scattering direction
        angle = np.random.uniform(0, 2 * math.pi)
        distance = np.random.uniform(100, 450)

        scatter_x = target_x + math.cos(angle) * distance
        scatter_y = target_y + math.sin(angle) * distance

        particles.append((
            char, color,
            target_x, target_y,
            scatter_x, scatter_y
        ))

# Window
width = COLS * CELL_W + 500
height = rows * CELL_H + 500

cv2.namedWindow("Particle Portrait Animation", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Particle Portrait Animation", 1100, 850)

# Smooth transition
def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)

start = time.time()

while True:

    elapsed = time.time() - start
    cycle = elapsed % 8

    # Animation phases
    if cycle < 2:
        progress = 0       # Portrait visible
    elif cycle < 4:
        progress = smooth((cycle - 2) / 2)
    elif cycle < 5:
        progress = 1       # Particles scattered
    else:
        progress = 1 - smooth((cycle - 5) / 3)

    canvas = np.zeros((height, width, 3), dtype=np.uint8)

    # Center the portrait
    offset_x = (width - COLS * CELL_W) // 2
    offset_y = (height - rows * CELL_H) // 2

    for char, color, tx, ty, sx, sy in particles:

        # Move particles from portrait to scattered position
        x = tx + (sx - tx) * progress
        y = ty + (sy - ty) * progress

        # Small floating movement
        float_x = math.sin(elapsed * 2 + tx * 0.02) * 2
        float_y = math.cos(elapsed * 2 + ty * 0.02) * 2

        px = int(offset_x + x + float_x)
        py = int(offset_y + y + float_y)

        cv2.putText(
            canvas,
            char,
            (px, py + CELL_H),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.38,
            color,
            1,
            cv2.LINE_AA
        )

    cv2.imshow("Particle Portrait Animation", canvas)

    # Press Q to exit
    if cv2.waitKey(20) & 0xFF == ord("q"):
        break

cv2.destroyAllWindows()
