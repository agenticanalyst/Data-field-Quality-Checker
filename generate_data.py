import numpy as np
import pandas as pd


def generate_entries(row_count: int = 1000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    df = pd.DataFrame(
        {
            "entry_id": range(1, row_count + 1),
            "runner_id": rng.integers(1, 51, row_count),
            "shop_name": [f"Shop {i}" for i in range(1, row_count + 1)],
            "phone": [f"P{i:05d}" for i in range(1, row_count + 1)],
            "shop_lat": 22.72 + rng.uniform(-0.05, 0.05, row_count),
            "shop_lon": 75.86 + rng.uniform(-0.05, 0.05, row_count),
            "duration_sec": rng.integers(90, 400, row_count),
            "photo_hash": [f"IMG{i:05d}" for i in range(1, row_count + 1)],
        }
    )

    df["submit_lat"] = df["shop_lat"] + rng.uniform(-0.0005, 0.0005, row_count)
    df["submit_lon"] = df["shop_lon"] + rng.uniform(-0.0005, 0.0005, row_count)
    df["is_bad"] = False

    bad = rng.choice(np.arange(100, row_count), 80, replace=False)
    good = rng.choice(np.arange(0, 100), 40, replace=False)
    photo, gps, fast, phone = np.split(bad, 4)

    df.loc[photo, "photo_hash"] = df.loc[good[:20], "photo_hash"].values
    df.loc[gps, "submit_lat"] += 0.01
    df.loc[fast, "duration_sec"] = rng.integers(10, 60, 20)
    df.loc[phone, "phone"] = df.loc[good[20:], "phone"].values
    df.loc[bad, "is_bad"] = True
    return df


if __name__ == "__main__":
    generate_entries().to_csv("entries.csv", index=False)
