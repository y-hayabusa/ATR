#!/usr/bin/env python

import numpy as np
import matplotlib.pyplot as plt
import cv2
from skimage.morphology import medial_axis

# ======== 1. OccupancyGridの例データ ========
# -1: 未知、0: 空き、100: 障害物
occupancy_grid = np.array([
    [100,   0,   0,   0, 100,   0],
    [100,   0,   0,   0, 100,   0],
    [100,   0,   0,   0, 100, 100],
    [100,   0,   0,   0, 100,   0],
    [100,   0,   0,   0, 100,   0],
])

# ======== 2. 二値化（障害物=1, 空き=0, 未知=1にして障害物扱い） ========
binary_map = np.where(occupancy_grid >= 50, 1, 0)  # 障害物
binary_map[occupancy_grid == -1] = 1               # 未知領域も障害物扱い

# ======== 3. 距離変換（自由空間→障害物までの距離） ========
# OpenCVは自由空間を255に、障害物を0にする必要がある
binary_inv = (1 - binary_map).astype(np.uint8) * 255
dist_transform = cv2.distanceTransform(binary_inv, cv2.DIST_L2, 5)

# ======== 4. メディアルアクシス変換（骨格化） ========
skeleton, dist_on_skel = medial_axis(binary_map == 0, return_distance=True)

print(skeleton)

# ======== 5. 結果表示 ========
fig, axes = plt.subplots(1, 4, figsize=(14, 4))

axes[0].imshow(occupancy_grid, cmap='gray', interpolation='nearest')
axes[0].set_title("OccupancyGrid")

axes[1].imshow(binary_map, cmap='gray')
axes[1].set_title("Binary Map (obstacles=white)")

axes[2].imshow(dist_transform, cmap='hot')
axes[2].set_title("Distance Transform")

axes[3].imshow(binary_map == 0, cmap='gray')
axes[3].contour(skeleton, [0.5], colors='red')  # 赤線でボロノイ線表示
axes[3].set_title("Voronoi (Medial Axis)")

for ax in axes:
    ax.axis('off')

plt.tight_layout()
plt.show()

plt.savefig("vg.png")