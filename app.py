"""Executive HR Analytics Dashboard - Employee Attrition."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "HR_Analytics.csv"

st.set_page_config(
    page_title="HR Analytics | Employee Attrition",
    page_icon="👥",
    layout="wide",
)


# ---------------------------------------------------------------- data
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)
    return df


def attrition_rate(frame: pd.DataFrame) -> float:
    return frame["AttritionFlag"].mean() * 100 if len(frame) else 0.0


df = load_data(DATA_PATH)

# ------------------------------------------------------------- sidebar
st.sidebar.title("🔎 Filters")

departments = st.sidebar.multiselect(
    "Department",
    sorted(df["Department"].unique()),
    default=sorted(df["Department"].unique()),
)
genders = st.sidebar.multiselect(
    "Gender",
    sorted(df["Gender"].unique()),
    default=sorted(df["Gender"].unique()),
)
age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
age_range = st.sidebar.slider("Age range", age_min, age_max, (age_min, age_max))
overtime = st.sidebar.radio("Overtime", ["All", "Yes", "No"], horizontal=True)

filtered = df[
    df["Department"].isin(departments)
    & df["Gender"].isin(genders)
    & df["Age"].between(*age_range)
]
if overtime != "All":
    filtered = filtered[filtered["OverTime"] == overtime]

# ---------------------------------------------------------------- header
st.title("👥 Executive HR Dashboard — Employee Attrition")
st.caption("Why do employees leave, and where should HR act first?")

# Empty-state handling
if filtered.empty:
    st.warning(
        "No employees match the current filters. "
        "Try selecting more departments/genders or widening the age range."
    )
    st.stop()

# ------------------------------------------------------------------ KPIs
overall_rate = attrition_rate(df)
rate = attrition_rate(filtered)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Employees", f"{len(filtered):,}")
k2.metric(
    "Attrition rate",
    f"{rate:.1f}%",
    delta=f"{rate - overall_rate:+.1f} pts vs overall",
    delta_color="inverse",  # lower attrition = good
)
k3.metric(
    "Avg monthly income",
    f"${filtered['MonthlyIncome'].mean():,.0f}",
    delta=f"{filtered['MonthlyIncome'].mean() - df['MonthlyIncome'].mean():+,.0f}",
)
k4.metric(
    "Avg job satisfaction",
    f"{filtered['JobSatisfaction'].mean():.2f} / 4",
    delta=f"{filtered['JobSatisfaction'].mean() - df['JobSatisfaction'].mean():+.2f}",
)
k5.metric(
    "Avg tenure (yrs)",
    f"{filtered['YearsAtCompany'].mean():.1f}",
    delta=f"{filtered['YearsAtCompany'].mean() - df['YearsAtCompany'].mean():+.1f}",
)

# ------------------------------------------------------- automated insight
def build_insight(frame: pd.DataFrame) -> str:
    by_dept = frame.groupby("Department")["AttritionFlag"].mean() * 100
    worst_dept = by_dept.idxmax()
    parts = [
        f"**{worst_dept}** has the highest attrition in this selection "
        f"(**{by_dept.max():.1f}%**)."
    ]

    ot = frame.groupby("OverTime")["AttritionFlag"].mean() * 100
    if {"Yes", "No"} <= set(ot.index) and ot["No"] > 0:
        parts.append(
            f"Employees working overtime leave **{ot['Yes'] / ot['No']:.1f}x** "
            f"more often ({ot['Yes']:.1f}% vs {ot['No']:.1f}%)."
        )

    left = frame[frame["Attrition"] == "Yes"]["MonthlyIncome"].mean()
    stayed = frame[frame["Attrition"] == "No"]["MonthlyIncome"].mean()
    if pd.notna(left) and pd.notna(stayed):
        parts.append(
            f"Leavers earn on average **${left:,.0f}** vs **${stayed:,.0f}** for stayers."
        )

    low_sat = frame[frame["JobSatisfaction"] <= 2]["AttritionFlag"].mean() * 100
    high_sat = frame[frame["JobSatisfaction"] >= 3]["AttritionFlag"].mean() * 100
    if pd.notna(low_sat) and pd.notna(high_sat):
        parts.append(
            f"Low job satisfaction (1–2) → **{low_sat:.1f}%** attrition "
            f"vs **{high_sat:.1f}%** for satisfied staff (3–4)."
        )
    return " ".join(parts)


st.info("💡 **Automated insight:** " + build_insight(filtered))

# --------------------------------------------------------------- charts
tab_trend, tab_compare, tab_rel, tab_drill = st.tabs(
    ["📈 Trend", "📊 Comparison", "🔗 Relationship", "🌳 Drill-down"]
)

with tab_trend:
    trend = (
        filtered.groupby("YearsAtCompany")["AttritionFlag"].mean().mul(100).reset_index()
    )
    trend.columns = ["YearsAtCompany", "AttritionRate"]
    fig = px.line(
        trend,
        x="YearsAtCompany",
        y="AttritionRate",
        markers=True,
        title="Attrition rate by years at company",
        labels={"YearsAtCompany": "Years at company", "AttritionRate": "Attrition rate (%)"},
    )
    st.plotly_chart(fig, width="stretch")

with tab_compare:
    c1, c2 = st.columns(2)
    dim = c1.selectbox(
        "Compare attrition by",
        ["Department", "JobRole", "MaritalStatus", "BusinessTravel", "EducationField"],
    )
    comp = (
        filtered.groupby(dim)["AttritionFlag"].mean().mul(100).sort_values().reset_index()
    )
    fig = px.bar(
        comp,
        x="AttritionFlag",
        y=dim,
        orientation="h",
        text=comp["AttritionFlag"].round(1),
        title=f"Attrition rate (%) by {dim}",
        labels={"AttritionFlag": "Attrition rate (%)"},
    )
    st.plotly_chart(fig, width="stretch")

with tab_rel:
    heat = (
        filtered.pivot_table(
            index="JobSatisfaction",
            columns="WorkLifeBalance",
            values="AttritionFlag",
            aggfunc="mean",
        )
        * 100
    )
    fig = px.imshow(
        heat.round(1),
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Reds",
        title="Attrition rate (%): Job satisfaction vs Work-life balance",
        labels={"x": "Work-life balance", "y": "Job satisfaction", "color": "Attrition %"},
    )
    st.plotly_chart(fig, width="stretch")

    sample = filtered.sample(min(len(filtered), 3000), random_state=1)
    fig2 = px.box(
        sample,
        x="Attrition",
        y="MonthlyIncome",
        color="Attrition",
        title="Monthly income: leavers vs stayers",
    )
    st.plotly_chart(fig2, width="stretch")

with tab_drill:
    drill = (
        filtered.groupby(["Department", "JobRole"])
        .agg(Employees=("AttritionFlag", "size"), AttritionRate=("AttritionFlag", "mean"))
        .reset_index()
    )
    drill["AttritionRate"] = (drill["AttritionRate"] * 100).round(1)
    fig = px.sunburst(
        drill,
        path=["Department", "JobRole"],
        values="Employees",
        color="AttritionRate",
        color_continuous_scale="Reds",
        title="Click a department to drill into job roles (colour = attrition %)",
    )
    st.plotly_chart(fig, width="stretch")

# --------------------------------------------------------------- download
st.divider()
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=filtered.drop(columns=["AttritionFlag"]).to_csv(index=False).encode("utf-8"),
    file_name="hr_filtered.csv",
    mime="text/csv",
)
st.caption(f"Showing {len(filtered):,} of {len(df):,} employees.")
