import os
from itertools import combinations
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
import streamlit as st

st.set_page_config(
    page_title="Global Tech Layoffs Dashboard (2020–2025)",
    page_icon="📊",
    layout="wide",
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "layoffs_clean.csv")

AGE_ORDER = ["18–25", "26–35", "36–45", "46–55", "Above 55"]
SIZE_ORDER = ["Startup", "Mid-size", "Large Enterprise"]
SEVERITY_ORDER = ["<10%", "10–25%", "25–50%", ">50%"]
SIZE_COLORS = {"Startup": "#2ca02c", "Mid-size": "#ff7f0e", "Large Enterprise": "#1f77b4"}


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["Age_Group"] = pd.Categorical(df["Age_Group"], categories=AGE_ORDER, ordered=True)
    df["Company_Size"] = pd.Categorical(df["Company_Size"], categories=SIZE_ORDER, ordered=True)
    df["Layoff_Severity"] = pd.Categorical(df["Layoff_Severity"], categories=SEVERITY_ORDER, ordered=True)
    return df


df_all = load_data()

# --- Sidebar Global Slicers ---
st.sidebar.header("Global Filters")
years = sorted(df_all["Year"].unique().tolist())
sel_years = st.sidebar.multiselect("Year", years, default=years)

countries = sorted(df_all["Country"].unique().tolist())
sel_countries = st.sidebar.multiselect("Country", countries, default=countries)

industries = sorted(df_all["Industry"].unique().tolist())
sel_industries = st.sidebar.multiselect("Industry", industries, default=industries)

sel_sizes = st.sidebar.multiselect("Company Size", SIZE_ORDER, default=SIZE_ORDER)

fin_statuses = sorted(df_all["Company_Financial_Status"].unique().tolist())
sel_fin = st.sidebar.multiselect("Financial Status", fin_statuses, default=fin_statuses)

fdf = df_all[
    df_all["Year"].isin(sel_years)
    & df_all["Country"].isin(sel_countries)
    & df_all["Industry"].isin(sel_industries)
    & df_all["Company_Size"].isin(sel_sizes)
    & df_all["Company_Financial_Status"].isin(sel_fin)
].copy()

st.title("Global Technology Layoffs Analytics Dashboard (2020–2025)")

if fdf.empty:
    st.warning("No records match the current filter selection. Please adjust the sidebar filters.")
    st.stop()

# --- Core KPI Measures (matching plan.md Section 4) ---
total_laid_off = int(fdf["Employees_Laid_Off"].sum())
total_workforce = int(fdf["Workforce_Before_Layoffs"].sum())
records_cnt = len(fdf)
companies_cnt = int(fdf["Company"].nunique())
median_pct = float(fdf["Layoff_Percentage"].median())
weighted_pct = (total_laid_off / total_workforce * 100.0) if total_workforce > 0 else 0.0
avg_per_record = total_laid_off / records_cnt if records_cnt > 0 else 0.0

yr_totals = fdf.groupby("Year")["Employees_Laid_Off"].sum().sort_index()
if len(yr_totals) >= 2:
    yoy_pct = ((yr_totals.iloc[-1] - yr_totals.iloc[-2]) / yr_totals.iloc[-2]) * 100.0
    yoy_label = f"{yoy_pct:+.1f}% vs {yr_totals.index[-2]}"
else:
    yoy_label = "N/A"

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Laid Off", f"{total_laid_off:,}", yoy_label)
k2.metric("Records", f"{records_cnt:,}", f"Avg {avg_per_record:,.0f} / record")
k3.metric("Unique Companies", f"{companies_cnt:,}")
k4.metric("Median Layoff %", f"{median_pct:.2f}%")
k5.metric("Weighted Layoff %", f"{weighted_pct:.2f}%")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "1. Overview",
    "2. Why (Drivers)",
    "3. Who (Depts & Roles)",
    "4. Companies",
    "5. Insights & Prevention",
    "6. Statistical Analysis",
])

# === PAGE 1: OVERVIEW ===
with tab1:
    yr_df = (
        fdf.groupby("Year")
        .agg(
            Total_Laid_Off=("Employees_Laid_Off", "sum"),
            Records=("Record_ID", "count"),
            Median_Pct=("Layoff_Percentage", "median"),
        )
        .reset_index()
    )
    fig_yr = go.Figure()
    fig_yr.add_trace(
        go.Bar(x=yr_df["Year"], y=yr_df["Total_Laid_Off"], name="Total Laid Off", marker_color="#1f77b4")
    )
    fig_yr.add_trace(
        go.Scatter(
            x=yr_df["Year"],
            y=yr_df["Median_Pct"],
            name="Median Layoff %",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#d62728", width=3),
        )
    )
    fig_yr.update_layout(
        title="Yearly Layoffs Volume vs. Median Layoff %",
        xaxis=dict(dtick=1),
        yaxis=dict(title="Employees Laid Off"),
        yaxis2=dict(title="Median Layoff %", overlaying="y", side="right", rangemode="tozero"),
        legend=dict(orientation="h", y=1.12),
        height=390,
    )
    st.plotly_chart(fig_yr, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        ctry_df = fdf.groupby("Country", as_index=False)["Employees_Laid_Off"].sum().sort_values("Employees_Laid_Off", ascending=False)
        fig_map = px.choropleth(
            ctry_df,
            locations="Country",
            locationmode="country names",
            color="Employees_Laid_Off",
            color_continuous_scale="Blues",
            title="Geographic Layoffs Distribution",
        )
        fig_map.update_layout(height=380, margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_map, use_container_width=True)

    with c2:
        ind_df = fdf.groupby("Industry", as_index=False)["Employees_Laid_Off"].sum().sort_values("Employees_Laid_Off", ascending=True)
        fig_ind = px.bar(
            ind_df,
            x="Employees_Laid_Off",
            y="Industry",
            orientation="h",
            title="Total Employees Laid Off by Industry",
            color="Employees_Laid_Off",
            color_continuous_scale="Teal",
        )
        fig_ind.update_layout(height=380, coloraxis_showscale=False)
        st.plotly_chart(fig_ind, use_container_width=True)

# === PAGE 2: WHY ===
with tab2:
    metric_choice = st.radio("Rank reasons by:", ["Employees Laid Off", "Record Count"], horizontal=True)

    if metric_choice == "Employees Laid Off":
        rsn_df = (
            fdf.groupby("Primary_Layoff_Reason", as_index=False)["Employees_Laid_Off"]
            .sum()
            .sort_values("Employees_Laid_Off", ascending=True)
        )
        fig_rsn = px.bar(
            rsn_df,
            x="Employees_Laid_Off",
            y="Primary_Layoff_Reason",
            orientation="h",
            color="Employees_Laid_Off",
            color_continuous_scale="Blues",
            title="Layoffs by Primary Reason",
        )
    else:
        rsn_df = fdf["Primary_Layoff_Reason"].value_counts().reset_index()
        rsn_df.columns = ["Primary_Layoff_Reason", "Records"]
        rsn_df = rsn_df.sort_values("Records", ascending=True)
        fig_rsn = px.bar(
            rsn_df,
            x="Records",
            y="Primary_Layoff_Reason",
            orientation="h",
            color="Records",
            color_continuous_scale="Blues",
            title="Record Count by Primary Reason",
        )
    fig_rsn.update_layout(height=520, coloraxis_showscale=False, yaxis_title="", margin=dict(l=10, r=20, t=50, b=20))
    st.plotly_chart(fig_rsn, use_container_width=True)

    st.divider()
    avail_reasons = sorted(fdf["Primary_Layoff_Reason"].unique().tolist())
    reason_view_options = ["Top 5 Reasons + Other (Clean View)", "All Reasons"] + avail_reasons
    sel_reason_view = st.selectbox(
        "Filter Annual Layoff Share by Primary Reason:",
        reason_view_options,
        index=0,
        key="tab2_reason_share_select",
    )

    yr_total_map = fdf.groupby("Year")["Employees_Laid_Off"].sum()
    if sel_reason_view == "Top 5 Reasons + Other (Clean View)":
        top5_rsns = fdf.groupby("Primary_Layoff_Reason")["Employees_Laid_Off"].sum().nlargest(5).index.tolist()
        df_ry = fdf.copy()
        df_ry["Reason_Plot"] = np.where(df_ry["Primary_Layoff_Reason"].isin(top5_rsns), df_ry["Primary_Layoff_Reason"], "Other Reasons")
        rsn_yr = df_ry.groupby(["Year", "Reason_Plot"], as_index=False)["Employees_Laid_Off"].sum()
        rsn_yr["Share_%"] = rsn_yr.apply(
            lambda r: (r["Employees_Laid_Off"] / yr_total_map.get(r["Year"], 1)) * 100.0, axis=1
        )
        fig_ry = px.bar(
            rsn_yr,
            x="Year",
            y="Share_%",
            color="Reason_Plot",
            title="Annual Layoff Share by Primary Reason (%) — Top 5 + Other",
            barmode="stack",
            labels={"Reason_Plot": "Primary Reason", "Share_%": "Share of Annual Layoffs (%)"},
        )
        fig_ry.update_layout(
            height=480,
            xaxis=dict(dtick=1),
            legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
            margin=dict(b=90),
        )
    elif sel_reason_view == "All Reasons":
        rsn_yr = fdf.groupby(["Year", "Primary_Layoff_Reason"], as_index=False)["Employees_Laid_Off"].sum()
        rsn_yr["Share_%"] = rsn_yr.apply(
            lambda r: (r["Employees_Laid_Off"] / yr_total_map.get(r["Year"], 1)) * 100.0, axis=1
        )
        fig_ry = px.bar(
            rsn_yr,
            x="Year",
            y="Share_%",
            color="Primary_Layoff_Reason",
            title="Annual Layoff Share by Primary Reason (%) — All Reasons",
            barmode="stack",
            labels={"Primary_Layoff_Reason": "Primary Reason", "Share_%": "Share of Annual Layoffs (%)"},
        )
        fig_ry.update_layout(
            height=500,
            xaxis=dict(dtick=1),
            legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5),
            margin=dict(b=110),
        )
    else:
        sub_rsn = fdf[fdf["Primary_Layoff_Reason"] == sel_reason_view]
        rsn_yr = (
            sub_rsn.groupby("Year", as_index=False)["Employees_Laid_Off"]
            .sum()
            .set_index("Year")
            .reindex(sorted(yr_total_map.index), fill_value=0)
            .reset_index()
        )
        rsn_yr["Share_%"] = rsn_yr.apply(
            lambda r: (r["Employees_Laid_Off"] / yr_total_map.get(r["Year"], 1)) * 100.0, axis=1
        )
        fig_ry = px.bar(
            rsn_yr,
            x="Year",
            y="Share_%",
            text="Share_%",
            hover_data={"Employees_Laid_Off": ":,"},
            title=f"Annual Share of Total Layoffs (%): {sel_reason_view}",
            labels={"Share_%": "Share of Annual Layoffs (%)"},
            color_discrete_sequence=["#1f77b4"],
        )
        fig_ry.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_ry.update_layout(height=440, xaxis=dict(dtick=1), yaxis=dict(range=[0, max(10.0, rsn_yr["Share_%"].max() * 1.2)]))

    st.plotly_chart(fig_ry, use_container_width=True)

    st.divider()
    fin_ct = pd.crosstab(fdf["Primary_Layoff_Reason"], fdf["Company_Financial_Status"])
    fig_hm_rf = px.imshow(
        fin_ct, text_auto=True, aspect="auto", color_continuous_scale="Blues",
        title="Primary Reason × Financial Status (Record Count)"
    )
    fig_hm_rf.update_layout(height=500, xaxis_title="", yaxis_title="")
    st.plotly_chart(fig_hm_rf, use_container_width=True)

# === PAGE 3: WHO ===
with tab3:
    st.info("Note: Each record tags all layoffs under one Department, Job Role, and Age Group (interpret as 'records tagged Engineering', not exclusive role headcounts).")
    c1, c2 = st.columns(2)
    with c1:
        dept_df = fdf.groupby("Department", as_index=False)["Employees_Laid_Off"].sum().sort_values("Employees_Laid_Off", ascending=True)
        fig_dept = px.bar(dept_df, x="Employees_Laid_Off", y="Department", orientation="h", title="Layoffs by Tagged Department")
        fig_dept.update_layout(height=430)
        st.plotly_chart(fig_dept, use_container_width=True)

    with c2:
        role_df = fdf.groupby("Job_Role", as_index=False)["Employees_Laid_Off"].sum().nlargest(15, "Employees_Laid_Off").sort_values("Employees_Laid_Off", ascending=True)
        fig_role = px.bar(role_df, x="Employees_Laid_Off", y="Job_Role", orientation="h", title="Top 15 Tagged Job Roles")
        fig_role.update_layout(height=430)
        st.plotly_chart(fig_role, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        age_df = fdf.groupby("Age_Group", observed=True, as_index=False)["Employees_Laid_Off"].sum()
        fig_age = px.bar(age_df, x="Age_Group", y="Employees_Laid_Off", title="Layoffs by Tagged Age Group", color="Age_Group")
        fig_age.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig_age, use_container_width=True)

    with c4:
        da_ct = pd.crosstab(fdf["Department"], fdf["Age_Group"]).reindex(columns=[a for a in AGE_ORDER if a in fdf["Age_Group"].astype(str).unique()], fill_value=0)
        fig_da = px.imshow(da_ct, text_auto=True, aspect="auto", color_continuous_scale="Purples", title="Department × Age Group (Record Count)")
        fig_da.update_layout(height=380)
        st.plotly_chart(fig_da, use_container_width=True)

# === PAGE 4: COMPANIES ===
with tab4:
    c1, c2 = st.columns(2)
    with c1:
        top_co = fdf.groupby("Company", as_index=False)["Employees_Laid_Off"].sum().nlargest(15, "Employees_Laid_Off").sort_values("Employees_Laid_Off", ascending=True)
        fig_co = px.bar(top_co, x="Employees_Laid_Off", y="Company", orientation="h", title="Top 15 Companies by Total Laid Off")
        fig_co.update_layout(height=430)
        st.plotly_chart(fig_co, use_container_width=True)

    with c2:
        sz_df = fdf.groupby("Company_Size", observed=True).agg(
            Total_Laid_Off=("Employees_Laid_Off", "sum"),
            Median_Pct=("Layoff_Percentage", "median"),
            Records=("Record_ID", "count"),
        ).reset_index()
        fig_sz = px.bar(
            sz_df, x="Company_Size", y="Median_Pct", color="Company_Size",
            color_discrete_map=SIZE_COLORS, text="Median_Pct",
            title="Median Layoff % by Company Size",
        )
        fig_sz.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_sz.update_layout(height=430, showlegend=False, yaxis_title="Median Layoff %")
        st.plotly_chart(fig_sz, use_container_width=True)

    fig_scat = px.scatter(
        fdf,
        x="Workforce_Before_Layoffs",
        y="Layoff_Percentage",
        size="Employees_Laid_Off",
        color="Company_Size",
        color_discrete_map=SIZE_COLORS,
        hover_data=["Company", "Year", "Country", "Industry", "Primary_Layoff_Reason"],
        log_x=True,
        title="Workforce Scale (Log) vs. Layoff % (Bubble Size = Employees Laid Off)",
    )
    fig_scat.update_layout(height=440)
    st.plotly_chart(fig_scat, use_container_width=True)

    st.subheader("Filtered Records Detail Table")
    st.dataframe(
        fdf.drop(columns=["Log_Laid_Off", "Record_Group"]).sort_values("Employees_Laid_Off", ascending=False),
        use_container_width=True,
        height=320,
    )

# === PAGE 5: INSIGHTS & PREVENTION ===
with tab5:
    st.subheader("Mitigation Strategies & Driver Mapping")
    mit_metric = st.radio(
        "Measure mitigations by:",
        ["Employees Laid Off", "Record Count"],
        horizontal=True,
        key="mit_metric_radio",
    )

    if mit_metric == "Employees Laid Off":
        mit_df = (
            fdf.groupby("Potential_Mitigation", as_index=False)["Employees_Laid_Off"]
            .sum()
            .sort_values("Employees_Laid_Off", ascending=True)
        )
        fig_mit = px.bar(
            mit_df,
            x="Employees_Laid_Off",
            y="Potential_Mitigation",
            orientation="h",
            color="Employees_Laid_Off",
            color_continuous_scale="Teal",
            title="Layoffs Associated with Each Mitigation Strategy",
        )
    else:
        mit_df = fdf["Potential_Mitigation"].value_counts().reset_index()
        mit_df.columns = ["Potential_Mitigation", "Records"]
        mit_df = mit_df.sort_values("Records", ascending=True)
        fig_mit = px.bar(
            mit_df,
            x="Records",
            y="Potential_Mitigation",
            orientation="h",
            color="Records",
            color_continuous_scale="Teal",
            title="Frequency of Recommended Mitigation Strategies",
        )
    fig_mit.update_layout(height=500, coloraxis_showscale=False, yaxis_title="", margin=dict(l=10, r=20, t=50, b=20))
    st.plotly_chart(fig_mit, use_container_width=True)

    st.divider()
    rm_ct = pd.crosstab(fdf["Primary_Layoff_Reason"], fdf["Potential_Mitigation"])
    fig_rm = px.imshow(
        rm_ct,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Greens",
        title="Primary Layoff Reason × Potential Mitigation (Record Count)",
    )
    fig_rm.update_layout(
        height=580,
        xaxis_tickangle=-30,
        xaxis_title="",
        yaxis_title="",
        margin=dict(l=10, r=20, t=55, b=100),
    )
    fig_rm.update_traces(textfont_size=12)
    st.plotly_chart(fig_rm, use_container_width=True)

    st.divider()
    st.subheader("Key Data-Backed Findings")
    st.caption("Each card follows Finding → Evidence → Caveat & Suggested Action (dynamically updated with sidebar filters).")

    peak_yr = int(yr_totals.idxmax())
    peak_yr_val = int(yr_totals.max())
    top_country = fdf.groupby("Country")["Employees_Laid_Off"].sum().idxmax()
    top_country_val = int(fdf.groupby("Country")["Employees_Laid_Off"].sum().max())
    top_ind_name = fdf.groupby("Industry")["Employees_Laid_Off"].sum().idxmax()
    top_ind_val = int(fdf.groupby("Industry")["Employees_Laid_Off"].sum().max())
    top_rsn_hc = fdf.groupby("Primary_Layoff_Reason")["Employees_Laid_Off"].sum().idxmax()
    top_rsn_hc_val = int(fdf.groupby("Primary_Layoff_Reason")["Employees_Laid_Off"].sum().max())
    top_rsn_cnt_name = fdf["Primary_Layoff_Reason"].value_counts().idxmax()
    top_rsn_cnt_val = int(fdf["Primary_Layoff_Reason"].value_counts().max())
    top10_n = max(1, int(round(0.10 * len(fdf))))
    top10_share = fdf["Employees_Laid_Off"].nlargest(top10_n).sum() / total_laid_off * 100.0
    startup_med = float(fdf[fdf["Company_Size"] == "Startup"]["Layoff_Percentage"].median()) if (fdf["Company_Size"] == "Startup").any() else 0.0
    ent_med = float(fdf[fdf["Company_Size"] == "Large Enterprise"]["Layoff_Percentage"].median()) if (fdf["Company_Size"] == "Large Enterprise").any() else 0.0
    top_mit_name = fdf["Potential_Mitigation"].value_counts().idxmax()
    top_mit_cnt = int(fdf["Potential_Mitigation"].value_counts().max())

    r1c1, r1c2, r1c3 = st.columns(3, gap="medium")
    with r1c1:
        with st.container(border=True):
            st.markdown(f"#### 1. Peak Year: {peak_yr}")
            st.metric("Peak Annual Layoffs", f"{peak_yr_val:,}")
            st.write(f"**Evidence:** {peak_yr} leads all selected years ({peak_yr_val / total_laid_off * 100:.1f}% of total).")
            st.caption("Caveat: Synthetic annual weights mirror macro tech cycles. Action: Stress-test hiring plans against downturn years.")

    with r1c2:
        with st.container(border=True):
            st.markdown(f"#### 2. Top Region: {top_country}")
            st.metric("Country Share", f"{top_country_val / total_laid_off * 100:.1f}%", f"{top_country_val:,} laid off")
            st.write(f"**Evidence:** {top_country} accounts for {top_country_val:,} of {total_laid_off:,} employees.")
            st.caption("Caveat: Reflects dataset country weighting. Action: Prioritize regional redeployment hubs in major markets.")

    with r1c3:
        with st.container(border=True):
            st.markdown(f"#### 3. Top Sector: {top_ind_name}")
            st.metric("Industry Total", f"{top_ind_val:,}")
            st.write(f"**Evidence:** {top_ind_name} leads headcount impact ({top_ind_val / total_laid_off * 100:.1f}% of total).")
            st.caption("Caveat: Does not mean higher % cut per firm. Action: Track sector-specific overhiring early.")

    r2c1, r2c2, r2c3 = st.columns(3, gap="medium")
    with r2c1:
        with st.container(border=True):
            st.markdown("#### 4. Top Layoff Drivers")
            st.metric("Top Driver (Headcount)", top_rsn_hc, f"{top_rsn_hc_val:,} laid off")
            st.write(f"**By Event Count:** {top_rsn_cnt_name} leads ({top_rsn_cnt_val} records).")
            st.caption("Caveat: Single primary reason tagged per event. Action: Pair cost discipline with gradual attrition.")

    with r2c2:
        with st.container(border=True):
            st.markdown("#### 5. Skew & Scale Contrast")
            st.metric("Top 10% Event Share", f"{top10_share:.1f}%", f"Top {top10_n} events")
            st.write(f"**Median Cut:** Startup `{startup_med:.1f}%` vs. Large Enterprise `{ent_med:.1f}%`.")
            st.caption("Caveat: Company_Size derives from workforce. Action: Evaluate both headcount and median % severity.")

    with r2c3:
        with st.container(border=True):
            st.markdown("#### 6. Top Mitigation Strategy")
            st.metric("Most Recommended", top_mit_name, f"{top_mit_cnt} records")
            st.write(f"**Evidence:** Appears in {top_mit_cnt / records_cnt * 100:.1f}% of selected events.")
            st.caption("Caveat: Potential_Mitigation is a tagged recommendation, not causal proof of prevention.")


# === PAGE 6: STATISTICAL ANALYSIS ===
with tab6:
    st.subheader("Descriptive & Inferential Statistical Analysis")
    st.caption("All statistics below recompute dynamically for the active sidebar filter selection.")

    stat_cols = ["Layoff_Percentage", "Employees_Laid_Off", "Workforce_Before_Layoffs", "Log_Laid_Off"]
    sel_stat_col = st.selectbox("Inspect Distribution & Summary Cards For:", stat_cols, index=0)

    s_vals = fdf[sel_stat_col].dropna()
    s_mean = float(s_vals.mean())
    s_median = float(s_vals.median())
    s_mode_series = s_vals.mode()
    s_mode = float(s_mode_series.iloc[0]) if len(s_mode_series) > 0 else np.nan
    s_std = float(s_vals.std(ddof=1)) if len(s_vals) > 1 else 0.0
    s_iqr = float(np.percentile(s_vals, 75) - np.percentile(s_vals, 25))
    s_skew = float(stats.skew(s_vals)) if len(s_vals) > 2 else 0.0

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Mean", f"{s_mean:,.2f}")
    m2.metric("Median", f"{s_median:,.2f}")
    m3.metric("Mode", f"{s_mode:,.2f}" if not np.isnan(s_mode) else "N/A")
    m4.metric("Std Dev", f"{s_std:,.2f}")
    m5.metric("IQR (Q3 − Q1)", f"{s_iqr:,.2f}")
    m6.metric("Skewness", f"{s_skew:.2f}")

    # Distribution plot with Mean / Median / Mode vertical markers
    fig_dist = px.histogram(
        fdf,
        x=sel_stat_col,
        nbins=30,
        marginal="box",
        title=f"Distribution of {sel_stat_col} (Mean, Median & Mode)",
        color_discrete_sequence=["#2B5B84"],
    )
    fig_dist.add_vline(x=s_mean, line_dash="dash", line_color="#ff7f0e", row=1, col=1, annotation_text=f"Mean: {s_mean:,.2f}", annotation_position="top right")
    fig_dist.add_vline(x=s_median, line_dash="solid", line_color="#2ca02c", row=1, col=1, annotation_text=f"Median: {s_median:,.2f}", annotation_position="top left")
    if not np.isnan(s_mode):
        fig_dist.add_vline(x=s_mode, line_dash="dot", line_color="#d62728", row=1, col=1, annotation_text=f"Mode: {s_mode:,.2f}", annotation_position="bottom left")
    fig_dist.update_layout(height=400)
    st.plotly_chart(fig_dist, use_container_width=True)

    st.markdown("#### Full Numeric Summary Table")
    num_summary_rows = []
    for col in stat_cols:
        ser = fdf[col].dropna()
        modes = ser.mode()
        q1, med, q3, p10, p90 = np.percentile(ser, [25, 50, 75, 10, 90])
        num_summary_rows.append({
            "Metric": col,
            "Count": int(len(ser)),
            "Mean": round(float(ser.mean()), 2),
            "Median": round(float(med), 2),
            "Mode": round(float(modes.iloc[0]), 2) if len(modes) > 0 else np.nan,
            "Std Dev": round(float(ser.std(ddof=1)), 2) if len(ser) > 1 else 0.0,
            "Variance": round(float(ser.var(ddof=1)), 2) if len(ser) > 1 else 0.0,
            "IQR": round(float(q3 - q1), 2),
            "Skewness": round(float(stats.skew(ser)), 2) if len(ser) > 2 else 0.0,
            "Kurtosis": round(float(stats.kurtosis(ser)), 2) if len(ser) > 3 else 0.0,
            "Min": round(float(ser.min()), 2),
            "P10": round(float(p10), 2),
            "Q1 (25%)": round(float(q1), 2),
            "Q3 (75%)": round(float(q3), 2),
            "P90": round(float(p90), 2),
            "Max": round(float(ser.max()), 2),
        })
    st.dataframe(pd.DataFrame(num_summary_rows), use_container_width=True, hide_index=True)

    sc1, sc2 = st.columns(2, gap="large")
    with sc1:
        st.markdown("#### Categorical Modes (Most Frequent)")
        cat_list = ["Year", "Country", "Industry", "Department", "Job_Role", "Age_Group", "Primary_Layoff_Reason", "Company_Financial_Status", "Company_Size", "Potential_Mitigation"]
        cat_mode_rows = []
        for col in cat_list:
            vc = fdf[col].value_counts()
            cat_mode_rows.append({
                "Column": col,
                "Mode": str(vc.index[0]),
                "Count": int(vc.iloc[0]),
                "Share (%)": round(int(vc.iloc[0]) / len(fdf) * 100, 1),
            })
        st.dataframe(pd.DataFrame(cat_mode_rows), use_container_width=True, hide_index=True)

    with sc2:
        st.markdown("#### Spearman Rank Correlations")
        corr_cols = ["Year", "Workforce_Before_Layoffs", "Employees_Laid_Off", "Layoff_Percentage", "Log_Laid_Off"]
        sp_corr = fdf[corr_cols].corr(method="spearman").round(3)
        fig_sp = px.imshow(sp_corr, text_auto=True, zmin=-1, zmax=1, color_continuous_scale="RdBu_r", title="Spearman Correlation Matrix")
        fig_sp.update_layout(height=390)
        st.plotly_chart(fig_sp, use_container_width=True)

    st.divider()
    st.markdown("#### Non-Parametric Hypothesis Tests (`Layoff_Percentage` by Group)")
    kw_rows = []
    for grp_col in ["Company_Size", "Company_Financial_Status", "Primary_Layoff_Reason", "Industry", "Year"]:
        groups = [g["Layoff_Percentage"].dropna().values for _, g in fdf.groupby(grp_col, observed=True) if len(g) > 0]
        if len(groups) >= 2:
            h_stat, p_val = stats.kruskal(*groups)
            n_tot = sum(len(g) for g in groups)
            k_grp = len(groups)
            eps2 = max(0.0, (h_stat - k_grp + 1) / (n_tot - k_grp)) if n_tot > k_grp else 0.0
            kw_rows.append({
                "Grouping Factor": grp_col,
                "Groups (k)": k_grp,
                "Kruskal-Wallis H": round(float(h_stat), 3),
                "p-value": f"{p_val:.3e}",
                "Effect Size (Epsilon²)": round(float(eps2), 4),
                "Significant (α=0.05)": "Yes" if p_val < 0.05 else "No",
            })
    if kw_rows:
        st.dataframe(pd.DataFrame(kw_rows), use_container_width=True, hide_index=True)

    st.markdown("#### Categorical Associations (Chi-Square & Cramér's V)")
    chi_pairs = [
        ("Primary_Layoff_Reason", "Company_Financial_Status"),
        ("Company_Size", "Layoff_Severity"),
        ("Company_Financial_Status", "Layoff_Severity"),
        ("Department", "Age_Group"),
        ("Industry", "Primary_Layoff_Reason"),
    ]
    chi_rows = []
    for c1_name, c2_name in chi_pairs:
        s1 = fdf[c1_name].astype(str)
        s2 = fdf[c2_name].astype(str)
        vc1, vc2 = s1.value_counts(), s2.value_counts()
        s1 = s1.where(s1.isin(vc1[vc1 >= 10].index), "Other")
        s2 = s2.where(s2.isin(vc2[vc2 >= 10].index), "Other")
        ct = pd.crosstab(s1, s2)
        if ct.shape[0] >= 2 and ct.shape[1] >= 2:
            chi2_val, p_val, dof, _ = stats.chi2_contingency(ct)
            n_ct = ct.to_numpy().sum()
            v_val = float(np.sqrt(chi2_val / (n_ct * max(1, min(ct.shape[0] - 1, ct.shape[1] - 1)))))
            chi_rows.append({
                "Variable Pair": f"{c1_name} × {c2_name}",
                "Chi-Square (χ²)": round(float(chi2_val), 2),
                "dof": int(dof),
                "p-value": f"{p_val:.3e}",
                "Cramér's V": round(v_val, 3),
            })
    if chi_rows:
        st.dataframe(pd.DataFrame(chi_rows), use_container_width=True, hide_index=True)

    with st.expander("Logit Regression on Layoff Proportion (Company-Clustered Robust SEs)", expanded=True):
        if len(fdf) >= 30 and fdf["Company_Size"].nunique() >= 2 and fdf["Company_Financial_Status"].nunique() >= 2:
            prop = np.clip(fdf["Layoff_Percentage"] / 100.0, 0.005, 0.995)
            y_logit = np.log(prop / (1.0 - prop))
            reg_in = pd.DataFrame({
                "Year_centered": fdf["Year"] - 2022,
                "Company_Size": fdf["Company_Size"].astype(str),
                "Financial_Status": fdf["Company_Financial_Status"].astype(str),
            })
            X_mat = pd.get_dummies(reg_in, drop_first=True, dtype=float)
            X_mat = sm.add_constant(X_mat)
            fit = sm.OLS(y_logit, X_mat).fit(cov_type="cluster", cov_kwds={"groups": fdf["Company"]})
            ci = fit.conf_int()
            reg_tbl = pd.DataFrame({
                "Term": fit.params.index,
                "Coef (Logit)": fit.params.values.round(3),
                "Clustered SE": fit.bse.values.round(3),
                "95% CI Low": ci[0].values.round(3),
                "95% CI High": ci[1].values.round(3),
                "p-value": [f"{p:.3e}" for p in fit.pvalues.values],
            })
            st.caption(f"Model R² = {fit.rsquared:.3f} | Adj. R² = {fit.rsquared_adj:.3f} | N = {int(fit.nobs)} | Clustered by {fdf['Company'].nunique()} companies")
            st.dataframe(reg_tbl, use_container_width=True, hide_index=True)
        else:
            st.info("Select at least 30 rows with multiple Company Size and Financial Status categories to fit the logit regression.")
