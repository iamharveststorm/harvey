"""Где камера: в левом глазу, наклонена вниз. Размеры выгружены из CAD (mini_geometry.json, eye_cam). Без OpenCV — им пользуется и симуляция."""
import json
import math
from pathlib import Path

import numpy as np

# камера (OpenCV: x вправо, y вниз, z вперёд) в системе глаза (x вперёд, y влево, z вверх; начало — ось привода глаза):
# столбцы R_EC — оси камеры, CAM_IN_EYE — зрачок объектива, мм. Глаз стоит прямо — оси глаза и корпуса совпадают.
CAM = json.loads((Path(__file__).parent / "mini_geometry.json").read_text(encoding="utf-8"))["eye_cam"]
_a = math.radians(CAM["pitch_deg"])
R_EC = np.array([[math.cos(_a), 0, math.sin(_a)], [0, 1, 0], [-math.sin(_a), 0, math.cos(_a)]]) @ np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], float)
CAM_IN_EYE = np.array(CAM["offset_mm"], float) + R_EC[:, 2] * CAM["pupil_mm"]
CAM_IN_BODY, R_BC = np.array(CAM["pivot_mm"], float) + CAM_IN_EYE, R_EC
