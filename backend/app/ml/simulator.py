import random
from typing import Dict, List, Optional

import numpy as np


SCENARIOS = ("normal", "sudden_fall", "road_accident", "abnormal_movement")


def generate_sensor_sample(scenario: str = "normal", rng: Optional[random.Random] = None) -> Dict[str, float]:
    """Generate physically plausible MPU6050 + MAX30102 telemetry for a given scenario."""
    r = rng or random.Random()
    if scenario == "sudden_fall":
        # High vertical/lateral impact + strong angular tilt
        accel_x = r.uniform(-16.0, 16.0)
        accel_y = r.uniform(-16.0, 16.0)
        accel_z = r.choice([-1, 1]) * r.uniform(18.0, 32.0)
        gyro_x = r.choice([-1, 1]) * r.uniform(140.0, 290.0)
        gyro_y = r.choice([-1, 1]) * r.uniform(120.0, 260.0)
        gyro_z = r.uniform(-110.0, 110.0)
        hr = r.uniform(102.0, 134.0)
        spo2 = r.uniform(94.5, 98.0)
    elif scenario == "road_accident":
        # Extreme multi-axis deceleration and rotational crash impulse
        accel_x = r.choice([-1, 1]) * r.uniform(28.0, 56.0)
        accel_y = r.choice([-1, 1]) * r.uniform(22.0, 48.0)
        accel_z = r.uniform(-18.0, 28.0)
        gyro_x = r.choice([-1, 1]) * r.uniform(210.0, 450.0)
        gyro_y = r.choice([-1, 1]) * r.uniform(190.0, 420.0)
        gyro_z = r.choice([-1, 1]) * r.uniform(180.0, 390.0)
        hr = r.uniform(122.0, 162.0)
        spo2 = r.uniform(91.0, 96.5)
    elif scenario == "abnormal_movement":
        # Erratic staggering, tremor, or seizure-like oscillation
        accel_x = r.choice([-1, 1]) * r.uniform(6.5, 13.5)
        accel_y = r.choice([-1, 1]) * r.uniform(6.5, 13.5)
        accel_z = r.uniform(3.0, 15.5)
        gyro_x = r.choice([-1, 1]) * r.uniform(65.0, 145.0)
        gyro_y = r.choice([-1, 1]) * r.uniform(65.0, 145.0)
        gyro_z = r.choice([-1, 1]) * r.uniform(55.0, 130.0)
        hr = r.uniform(106.0, 138.0)
        spo2 = r.uniform(93.5, 97.5)
    else:
        # Normal standing, walking, or smooth driving
        accel_x = r.gauss(0.0, 0.85)
        accel_y = r.gauss(0.0, 0.85)
        accel_z = r.gauss(9.81, 0.75)
        gyro_x = r.gauss(0.0, 8.5)
        gyro_y = r.gauss(0.0, 8.5)
        gyro_z = r.gauss(0.0, 6.5)
        hr = r.uniform(64.0, 92.0)
        spo2 = r.uniform(96.8, 99.5)

    return {
        "accel_x": round(accel_x, 3),
        "accel_y": round(accel_y, 3),
        "accel_z": round(accel_z, 3),
        "gyro_x": round(gyro_x, 3),
        "gyro_y": round(gyro_y, 3),
        "gyro_z": round(gyro_z, 3),
        "heart_rate_bpm": round(hr, 1),
        "spo2_percent": round(spo2, 1),
        "scenario_hint": scenario,
    }


def generate_training_dataset(samples_per_class: int = 600, seed: int = 42) -> tuple[List[Dict[str, float]], np.ndarray]:
    rng = random.Random(seed)
    rows: List[Dict[str, float]] = []
    labels: List[str] = []
    for scenario in SCENARIOS:
        for _ in range(samples_per_class):
            rows.append(generate_sensor_sample(scenario, rng=rng))
            labels.append(scenario)
    return rows, np.array(labels)
