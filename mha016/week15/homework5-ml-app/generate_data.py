"""Generate a synthetic student-performance dataset for the Homework 5 demo.

The data is generated with a fixed random seed so that running this script again
produces the same CSV file. It is intended for demonstrating a Dockerized
machine-learning app, not for making decisions about real students.
"""

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "student_performance.csv"
ROWS = 600
RANDOM_STATE = 42


def generate() -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_STATE)

    study_hours = np.clip(rng.normal(13.0, 5.0, ROWS), 1, 35)
    attendance = np.clip(rng.normal(84.0, 9.0, ROWS), 40, 100)
    previous_score = np.clip(rng.normal(70.0, 11.0, ROWS), 35, 100)
    assignments = np.clip(rng.normal(80.0, 12.0, ROWS), 20, 100)
    sleep_hours = np.clip(rng.normal(7.1, 1.1, ROWS), 3.5, 10.5)
    extracurricular = np.clip(rng.normal(5.0, 2.5, ROWS), 0, 16)

    # Explainable but deliberately non-linear relationships, so a tree-based
    # model can learn patterns that a straight-line baseline cannot.
    # Study time helps quickly at first and then with diminishing returns.
    study_score = np.where(
        study_hours < 8,
        study_hours * 1.8,
        14.4 + np.log1p(np.maximum(study_hours - 8, 0)) * 8,
    )
    # Sleep close to 7.5 hours is associated with better results.
    sleep_score = np.clip(100 - 8 * np.abs(sleep_hours - 7.5), 55, 100)
    extra_score = np.clip(100 - 5 * extracurricular, 20, 100)
    # A small bonus for very consistent attendance, a penalty for low attendance.
    attendance_bonus = np.where(
        attendance >= 90, 5.0, np.where(attendance < 75, -4.0, 0.0)
    )

    final_score = (
        0.34 * previous_score
        + 0.24 * attendance
        + 0.12 * assignments
        + study_score
        + 0.06 * sleep_score
        + 0.04 * extra_score
        + attendance_bonus
        - 10.0
        + rng.normal(0, 3.0, ROWS)
    )
    final_score = np.clip(final_score, 0, 100)

    return pd.DataFrame(
        {
            "study_hours_per_week": np.round(study_hours, 1),
            "attendance_rate": np.round(attendance, 1),
            "previous_score": np.round(previous_score, 1),
            "assignments_completed": np.round(assignments, 1),
            "sleep_hours_per_night": np.round(sleep_hours, 1),
            "extracurricular_hours_per_week": np.round(extracurricular, 1),
            "final_score": np.round(final_score, 1),
        }
    )


def main() -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    frame = generate()
    frame.to_csv(DATA_PATH, index=False)
    print(f"Wrote {len(frame)} rows to {DATA_PATH}")
    print(frame.describe().round(2).to_string())


if __name__ == "__main__":
    main()
