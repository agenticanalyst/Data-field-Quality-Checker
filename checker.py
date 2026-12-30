import numpy as np
import pandas as pd


def distance_m(
    lat1: pd.Series,
    lon1: pd.Series,
    lat2: pd.Series,
    lon2: pd.Series,
) -> pd.Series:
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return pd.Series(
        2 * 6371000 * np.arcsin(np.sqrt(a)),
        index=lat1.index,
    )


def check(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["dup_photo"] = result["photo_hash"].duplicated(keep=False)
    result["far_gps"] = (
        distance_m(
            result["shop_lat"],
            result["shop_lon"],
            result["submit_lat"],
            result["submit_lon"],
        )
        > 200
    )
    result["too_fast"] = result["duration_sec"] < 60
    result["dup_phone"] = (
        result.groupby("phone")["shop_name"].transform("nunique") > 1
    )
    result["risk_score"] = (
        40 * result["dup_photo"]
        + 25 * result["far_gps"]
        + 20 * result["too_fast"]
        + 15 * result["dup_phone"]
    )
    return result
