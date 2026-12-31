import pandas as pd
import streamlit as st

from checker import check


@st.cache_data
def load_entries(file) -> pd.DataFrame:
    return pd.read_csv(file)


st.set_page_config(
    page_title="Field Data Quality Checker",
    page_icon=":material/checklist:",
    layout="wide",
)

st.title("Field Data Quality Checker", icon=":material/checklist:")
st.caption("Synthetic field-entry quality review demo")

uploaded_file = st.file_uploader("Upload a CSV file", type="csv")

if uploaded_file is None:
    st.info(
        "Upload a dummy CSV containing the entry fields.",
        title="Start with synthetic data",
    )
    st.stop()

with st.spinner("Checking field entries..."):
    entries = load_entries(uploaded_file)
    required_columns = [
        "entry_id",
        "runner_id",
        "shop_name",
        "shop_lat",
        "shop_lon",
        "submit_lat",
        "submit_lon",
        "duration_sec",
        "phone",
        "photo_hash",
    ]
    missing_columns = [
        column for column in required_columns if column not in entries.columns
    ]
    if missing_columns:
        st.error(
            "Cannot check this CSV. Missing required column"
            + ("s" if len(missing_columns) > 1 else "")
            + ": "
            + ", ".join(missing_columns),
            icon=":material/error:",
        )
        st.stop()

    result = check(entries)

flagged = result[result["risk_score"] > 0].sort_values(
    "risk_score", ascending=False
)

with st.container(horizontal=True):
    st.metric("Total entries", len(result), border=True)
    st.metric("Flagged entries", len(flagged), border=True)
    if "is_bad" in result.columns:
        st.metric("Known bad entries", int(result["is_bad"].sum()), border=True)

if "is_bad" in result.columns:
    true_positives = int(flagged["is_bad"].sum())
    precision = (
        (true_positives / len(flagged) * 100) if len(flagged) else 0
    )
    known_bad = int(result["is_bad"].sum())
    recall = (true_positives / known_bad * 100) if known_bad else 0
    st.caption(
        f"Evaluation on the synthetic labels: "
        f"precision {precision:.1f}% and recall {recall:.1f}%"
    )

runner_counts = flagged["runner_id"].value_counts().sort_index()
chart_data = pd.DataFrame(
    {
        "runner_id": runner_counts.index.astype(str),
        "flagged_entries": runner_counts.values,
    }
)

with st.card("Flagged entries by runner", icon=":material/bar_chart:"):
    st.echarts_chart(
        {
            "tooltip": {"trigger": "axis"},
            "dataset": {"source": chart_data},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value"},
            "series": [{"type": "bar"}],
        },
        alt="Bar chart of flagged dummy entries grouped by runner",
    )

st.subheader("Review queue")
st.dataframe(
    flagged[
        [
            "entry_id",
            "runner_id",
            "duration_sec",
            "dup_photo",
            "far_gps",
            "too_fast",
            "dup_phone",
            "risk_score",
        ]
    ],
    hide_index=True,
    alt="Flagged field entries ordered by risk score",
    column_config={
        "duration_sec": st.column_config.NumberColumn(
            "Duration",
            format="duration",
        ),
        "risk_score": st.column_config.ProgressColumn(
            "Risk score",
            min_value=0,
            max_value=100,
        ),
    },
)

st.download_button(
    "Download flagged CSV",
    flagged.to_csv(index=False),
    "flagged.csv",
    "text/csv",
)
