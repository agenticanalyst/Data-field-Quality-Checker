from streamlit.testing.v1 import AppTest
from pathlib import Path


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
