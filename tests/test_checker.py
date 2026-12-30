import pandas as pd

from checker import check


def test_check_flags_known_rules():
    df = pd.DataFrame(
        {
            "photo_hash": ["same", "same"],
            "shop_lat": [22.72, 22.72],
            "shop_lon": [75.86, 75.86],
            "submit_lat": [22.73, 22.72],
            "submit_lon": [75.86, 75.86],
            "duration_sec": [30, 90],
            "phone": ["P1", "P2"],
            "shop_name": ["A", "B"],
        }
    )

    result = check(df)

    assert result["dup_photo"].all()
    assert result["far_gps"].iloc[0]
    assert result["too_fast"].iloc[0]
    assert result["risk_score"].iloc[0] > 0
