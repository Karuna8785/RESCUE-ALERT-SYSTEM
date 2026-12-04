import math
from typing import Dict, List, Optional, Sequence

import numpy as np

FEATURE_NAMES: List[str] = [
    "accel_x",
    "accel_y",
    "accel_z",
    "gyro_x",
    "gyro_y",
    "gyro_z",
    "accel_mag",
    "gyro_mag",
    "net_accel_g",
    "xy_planar_mag",
    "tilt_angle_deg",
    "rotational_energy",
    "impact_index",
    "heart_rate_bpm",
    "spo2_percent",
]


def compute_kinematics(
    accel_x: float,
    accel_y: float,
    accel_z: float,
    gyro_x: float,
    gyro_y: float,
    gyro_z: float,
) -> tuple[float, float]:
    accel_mag = math.sqrt(accel_x ** 2 + accel_y ** 2 + accel_z ** 2)
    gyro_mag = math.sqrt(gyro_x ** 2 + gyro_y ** 2 + gyro_z ** 2)
    return round(accel_mag, 4), round(gyro_mag, 4)


def extract_feature_vector(
    accel_x: float,
    accel_y: float,
    accel_z: float,
    gyro_x: float,
    gyro_y: float,
    gyro_z: float,
    heart_rate_bpm: Optional[float] = None,
    spo2_percent: Optional[float] = None,
) -> np.ndarray:
    """Transform raw MPU6050 + optional MAX30102 readings into a 15-feature array."""
    accel_mag, gyro_mag = compute_kinematics(accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z)
    net_accel_g = abs(accel_mag - 9.81) / 9.81
    xy_planar_mag = math.sqrt(accel_x ** 2 + accel_y ** 2)

    denom = max(accel_mag, 1e-6)
    cos_theta = max(-1.0, min(1.0, accel_z / denom))
    tilt_angle_deg = math.degrees(math.acos(cos_theta))

    rotational_energy = 0.5 * ((gyro_x ** 2 + gyro_y ** 2 + gyro_z ** 2) / 1000.0)
    impact_index = (net_accel_g * 0.65) + ((gyro_mag / 180.0) * 0.35)

    hr = float(heart_rate_bpm) if heart_rate_bpm is not None else 76.0
    spo2 = float(spo2_percent) if spo2_percent is not None else 98.0

    return np.array(
        [
            float(accel_x),
            float(accel_y),
            float(accel_z),
            float(gyro_x),
            float(gyro_y),
            float(gyro_z),
            accel_mag,
            gyro_mag,
            net_accel_g,
            xy_planar_mag,
            tilt_angle_deg,
            rotational_energy,
            impact_index,
            hr,
            spo2,
        ],
        dtype=np.float64,
    )


def extract_feature_matrix(readings: Sequence[Dict[str, Optional[float]]]) -> np.ndarray:
    rows = [
        extract_feature_vector(
            accel_x=float(r["accel_x"]),
            accel_y=float(r["accel_y"]),
            accel_z=float(r["accel_z"]),
            gyro_x=float(r["gyro_x"]),
            gyro_y=float(r["gyro_y"]),
            gyro_z=float(r["gyro_z"]),
            heart_rate_bpm=r.get("heart_rate_bpm"),
            spo2_percent=r.get("spo2_percent"),
        )
        for r in readings
    ]
    return np.vstack(rows)
