from streamlit.testing.v1 import AppTest
from pathlib import Path


def valid_csv_bytes() -> bytes:
    return (
        "entry_id,runner_id,shop_name,shop_lat,shop_lon,"
        "submit_lat,submit_lon,duration_sec,phone,photo_hash\n"
        "1,10,Shop A,22.72,75.86,22.72,75.86,90,P1,IMG1\n"
    ).encode("utf-8")


def test_app_starts():
    app = AppTest.from_file("../app.py").run()
    assert not app.exception


def test_app_uploads_entries_csv():
    app = AppTest.from_file("../app.py").run()
    csv_path = Path(__file__).parent.parent / "entries.csv"
    csv_bytes = csv_path.read_bytes()
    app.file_uploader[0].upload("entries.csv", csv_bytes).run()

    assert not app.exception
    assert len(app.dataframe) == 1


def test_app_shows_missing_column_error_and_stops():
    app = AppTest.from_file("../app.py").run()
    csv_bytes = b"entry_id,runner_id\n1,10\n"
    app.file_uploader[0].upload("missing.csv", csv_bytes).run()

    assert len(app.error) == 1
    assert "Missing required column" in app.error[0].value
    assert len(app.dataframe) == 0


def test_app_upload_without_is_bad_has_no_evaluation_metrics():
    app = AppTest.from_file("../app.py").run()
    app.file_uploader[0].upload(
        "no_ground_truth.csv",
        valid_csv_bytes(),
    ).run()

    assert not app.exception
    metric_labels = [metric.label for metric in app.metric]
    assert "Known bad entries" not in metric_labels
