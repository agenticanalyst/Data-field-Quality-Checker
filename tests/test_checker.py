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


def test_duplicate_photo_requires_a_repeated_hash():
    df = pd.DataFrame(
        {
            "photo_hash": ["A", "B"],
            "shop_lat": [22.72, 22.72],
            "shop_lon": [75.86, 75.86],
            "submit_lat": [22.72, 22.72],
            "submit_lon": [75.86, 75.86],
            "duration_sec": [90, 90],
            "phone": ["P1", "P2"],
            "shop_name": ["A", "B"],
        }
    )
    assert not check(df)["dup_photo"].any()


def test_gps_distance_rule_uses_200_metres_boundary():
    df = pd.DataFrame(
        {
            "photo_hash": ["A", "B"],
            "shop_lat": [22.72, 22.72],
            "shop_lon": [75.86, 75.86],
            "submit_lat": [22.72, 22.72],
            "submit_lon": [75.86, 75.86 + 0.0018],
            "duration_sec": [90, 90],
            "phone": ["P1", "P2"],
            "shop_name": ["A", "B"],
        }
    )
    result = check(df)
    assert not result["far_gps"].iloc[0]
    assert not result["far_gps"].iloc[1]


def test_short_duration_is_less_than_60_seconds():
    df = pd.DataFrame(
        {
            "photo_hash": ["A", "B", "C"],
            "shop_lat": [22.72, 22.72, 22.72],
            "shop_lon": [75.86, 75.86, 75.86],
            "submit_lat": [22.72, 22.72, 22.72],
            "submit_lon": [75.86, 75.86, 75.86],
            "duration_sec": [59, 60, 61],
            "phone": ["P1", "P2", "P3"],
            "shop_name": ["A", "B", "C"],
        }
    )
    result = check(df)
    assert result["too_fast"].tolist() == [True, False, False]


def test_duplicate_phone_across_different_shop_names():
    df = pd.DataFrame(
        {
            "photo_hash": ["A", "B"],
            "shop_lat": [22.72, 22.72],
            "shop_lon": [75.86, 75.86],
            "submit_lat": [22.72, 22.72],
            "submit_lon": [75.86, 75.86],
            "duration_sec": [90, 90],
            "phone": ["P1", "P1"],
            "shop_name": ["A", "B"],
        }
    )
    assert check(df)["dup_phone"].all()


def test_same_shop_and_phone_is_not_duplicate_phone():
    df = pd.DataFrame(
        {
            "photo_hash": ["A", "B"],
            "shop_lat": [22.72, 22.72],
            "shop_lon": [75.86, 75.86],
            "submit_lat": [22.72, 22.72],
            "submit_lon": [75.86, 75.86],
            "duration_sec": [90, 90],
            "phone": ["P1", "P1"],
            "shop_name": ["A", "A"],
        }
    )
    assert not check(df)["dup_phone"].any()
