import os
import nbformat as nbf

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_PATH = os.path.join(BASE_DIR, "notebooks", "eda.ipynb")


def md(text: str):
    return nbf.v4.new_markdown_cell(text)


def code(src: str):
    return nbf.v4.new_code_cell(src.strip())


def main() -> None:
    os.makedirs(os.path.dirname(NB_PATH), exist_ok=True)
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(md("""# Phase 2: Global Tech Layoffs Exploratory Data Analysis (2020–2025)

This notebook builds the Phase 2 Chart Catalogue from `data/layoffs_clean.csv` (`813` records after removing `Not Disclosed` and `Unknown` rows) and saves all figures to `reports/charts/`.

**Sections:**
1. Setup & Data Loading
2. One-Variable Distributions (Charts 01–05)
3. Over-Time Trends (Charts 06–09)
4. Comparing Groups (Charts 10–13)
5. Relationships & Cross-Tabulations (Charts 14–17)
"""))

    cells.append(code("""import os
import tempfile
os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "mplconfig"))
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import squarify
import plotly.graph_objects as go

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 140
plt.rcParams["savefig.dpi"] = 150

BASE_DIR = os.path.abspath(os.path.join(os.getcwd(), "..")) if os.path.basename(os.getcwd()) == "notebooks" else os.getcwd()
DATA_PATH = os.path.join(BASE_DIR, "data", "layoffs_clean.csv")
CHART_DIR = os.path.join(BASE_DIR, "reports", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

AGE_ORDER = ["18–25", "26–35", "36–45", "46–55", "Above 55"]
SIZE_ORDER = ["Startup", "Mid-size", "Large Enterprise"]
SEVERITY_ORDER = ["<10%", "10–25%", "25–50%", ">50%"]

df = pd.read_csv(DATA_PATH)
df["Age_Group"] = pd.Categorical(df["Age_Group"], categories=AGE_ORDER, ordered=True)
df["Company_Size"] = pd.Categorical(df["Company_Size"], categories=SIZE_ORDER, ordered=True)
df["Layoff_Severity"] = pd.Categorical(df["Layoff_Severity"], categories=SEVERITY_ORDER, ordered=True)

print(f"Loaded {len(df)} rows x {df.shape[1]} cols | Total Laid Off: {df['Employees_Laid_Off'].sum():,}")
df.head(3)"""))

    cells.append(md("## 1. One-Variable Distributions (Charts 01–05)"))

    cells.append(code("""# Chart 01: Sorted bar counts for Country, Industry, Primary_Layoff_Reason, Company_Size
fig, axes = plt.subplots(2, 2, figsize=(15, 11))
specs = [
    ("Country", "Records by Country", "#2B5B84"),
    ("Industry", "Records by Industry", "#3B7A57"),
    ("Primary_Layoff_Reason", "Records by Primary Layoff Reason", "#8C4A32"),
    ("Company_Size", "Records by Company Size", "#5B4B8A"),
]
for ax, (col, title, color) in zip(axes.flat, specs):
    if col == "Company_Size":
        vc = df[col].value_counts().reindex(SIZE_ORDER)
    else:
        vc = df[col].value_counts().sort_values(ascending=True)
    vc.plot(kind="barh", ax=ax, color=color, alpha=0.9)
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Number of Records")
    for p in ax.patches:
        ax.annotate(f"{int(p.get_width())}", (p.get_width(), p.get_y() + p.get_height()/2),
                    xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "01_counts_country_industry_reason_size.png"), bbox_inches="tight")
plt.close()
print("Chart 01 top counts:", df["Country"].value_counts().head(3).to_dict(), "|", df["Industry"].value_counts().head(3).to_dict())"""))

    cells.append(code("""# Chart 02: Share of Company_Size (donut <=3 slices), Financial Status & Age_Group (100% horizontal stacked bars)
fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

# Donut for Company_Size (3 slices)
sz = df["Company_Size"].value_counts().reindex(SIZE_ORDER)
axes[0].pie(sz.values, labels=sz.index, autopct="%1.1f%%", startangle=90,
            wedgeprops={"width": 0.45, "edgecolor": "white"}, colors=["#66c2a5", "#fc8d62", "#8da0cb"])
axes[0].set_title("Share by Company Size", fontweight="bold")

# 100% stacked bar for Financial Status (5 categories)
fin_pct = (df["Company_Financial_Status"].value_counts(normalize=True) * 100).sort_values(ascending=False)
left = 0.0
palette_fin = sns.color_palette("Set2", len(fin_pct))
for (name, val), c in zip(fin_pct.items(), palette_fin):
    axes[1].barh([0], [val], left=left, color=c, edgecolor="white", label=f"{name} ({val:.1f}%)")
    if val >= 8:
        axes[1].text(left + val/2, 0, f"{val:.1f}%", ha="center", va="center", fontsize=9, fontweight="bold")
    left += val
axes[1].set_xlim(0, 100)
axes[1].set_yticks([])
axes[1].set_xlabel("Percentage of Records (%)")
axes[1].set_title("Financial Status Share", fontweight="bold")
axes[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=8)

# 100% stacked bar for Age_Group (5 categories)
age_pct = (df["Age_Group"].value_counts(normalize=True).reindex(AGE_ORDER) * 100)
left = 0.0
palette_age = sns.color_palette("viridis", len(age_pct))
for (name, val), c in zip(age_pct.items(), palette_age):
    axes[2].barh([0], [val], left=left, color=c, edgecolor="white", label=f"{name} ({val:.1f}%)")
    if val >= 8:
        axes[2].text(left + val/2, 0, f"{val:.1f}%", ha="center", va="center", fontsize=9, color="white", fontweight="bold")
    left += val
axes[2].set_xlim(0, 100)
axes[2].set_yticks([])
axes[2].set_xlabel("Percentage of Records (%)")
axes[2].set_title("Age Group Share", fontweight="bold")
axes[2].legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, fontsize=8)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "02_share_size_financial_age.png"), bbox_inches="tight")
plt.close()
print("Chart 02 shares:", sz.to_dict(), "|", fin_pct.round(1).to_dict())"""))

    cells.append(code("""# Chart 03: Spread of Layoff_Percentage (Histogram+KDE, Boxplot, ECDF)
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
sns.histplot(df["Layoff_Percentage"], bins=25, kde=True, ax=axes[0], color="#2B5B84")
axes[0].axvline(df["Layoff_Percentage"].median(), color="crimson", linestyle="--", label=f"Median: {df['Layoff_Percentage'].median():.2f}%")
axes[0].set_title("Layoff % Histogram & KDE", fontweight="bold")
axes[0].set_xlabel("Layoff Percentage (%)")
axes[0].legend()

sns.boxplot(x=df["Layoff_Percentage"], ax=axes[1], color="#5B8FA8")
axes[1].set_title("Layoff % Box Plot", fontweight="bold")
axes[1].set_xlabel("Layoff Percentage (%)")

sns.ecdfplot(df["Layoff_Percentage"], ax=axes[2], color="#2B5B84", linewidth=2)
axes[2].axhline(0.5, color="grey", linestyle=":", linewidth=1)
axes[2].axhline(0.8, color="grey", linestyle=":", linewidth=1)
axes[2].set_title("Layoff % ECDF", fontweight="bold")
axes[2].set_xlabel("Layoff Percentage (%)")
axes[2].set_ylabel("Cumulative Proportion")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "03_dist_layoff_percentage.png"), bbox_inches="tight")
plt.close()
print("Chart 03 Layoff_Percentage summary:", df["Layoff_Percentage"].describe().round(2).to_dict())"""))

    cells.append(code("""# Chart 04: Log10 spread of Employees_Laid_Off and Workforce_Before_Layoffs
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
log_wf = np.log10(df["Workforce_Before_Layoffs"])
log_lo = df["Log_Laid_Off"]

sns.histplot(log_lo, bins=24, kde=True, ax=axes[0, 0], color="#C44E52")
axes[0, 0].set_title("Log10(Employees_Laid_Off) Distribution", fontweight="bold")
axes[0, 0].set_xlabel("log10(Employees_Laid_Off)")

sns.boxplot(x=log_lo, ax=axes[0, 1], color="#C44E52")
axes[0, 1].set_title("Log10(Employees_Laid_Off) Box Plot", fontweight="bold")
axes[0, 1].set_xlabel("log10(Employees_Laid_Off)")

sns.histplot(log_wf, bins=24, kde=True, ax=axes[1, 0], color="#4C72B0")
axes[1, 0].set_title("Log10(Workforce_Before_Layoffs) Distribution", fontweight="bold")
axes[1, 0].set_xlabel("log10(Workforce_Before_Layoffs)")

sns.boxplot(x=log_wf, ax=axes[1, 1], color="#4C72B0")
axes[1, 1].set_title("Log10(Workforce_Before_Layoffs) Box Plot", fontweight="bold")
axes[1, 1].set_xlabel("log10(Workforce_Before_Layoffs)")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "04_dist_log_laid_off_workforce.png"), bbox_inches="tight")
plt.close()
print("Chart 04 medians -> Laid Off:", int(df["Employees_Laid_Off"].median()), "| Workforce:", int(df["Workforce_Before_Layoffs"].median()))"""))

    cells.append(code("""# Chart 05: Top 15 Job Roles by Employees_Laid_Off and by Record Count
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
top_roles_headcount = df.groupby("Job_Role")["Employees_Laid_Off"].sum().nlargest(15).sort_values()
top_roles_count = df["Job_Role"].value_counts().nlargest(15).sort_values()

top_roles_headcount.plot(kind="barh", ax=axes[0], color="#2B5B84")
axes[0].set_title("Top 15 Job Roles by Total Laid Off", fontweight="bold")
axes[0].set_xlabel("Employees Laid Off")
axes[0].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))

top_roles_count.plot(kind="barh", ax=axes[1], color="#3B7A57")
axes[1].set_title("Top 15 Job Roles by Record Count", fontweight="bold")
axes[1].set_xlabel("Number of Records")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "05_top15_job_roles.png"), bbox_inches="tight")
plt.close()
print("Chart 05 Top 3 roles (laid off):", top_roles_headcount.tail(3).to_dict())"""))

    cells.append(md("## 2. Over-Time Trends (Charts 06–09)"))

    cells.append(code("""# Chart 06: Yearly trend combo (Total Laid Off bars + Median Layoff % line + Record Count)
yr = df.groupby("Year").agg(
    Total_Laid_Off=("Employees_Laid_Off", "sum"),
    Records=("Record_ID", "count"),
    Median_Pct=("Layoff_Percentage", "median"),
).reset_index()

fig, (ax1, ax3) = plt.subplots(2, 1, figsize=(11, 7.5), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
bars = ax1.bar(yr["Year"], yr["Total_Laid_Off"], color="#2B5B84", alpha=0.85, label="Total Laid Off (left axis)")
ax1.set_ylabel("Total Employees Laid Off", color="#2B5B84", fontweight="bold")
ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
ax1.set_ylim(0, yr["Total_Laid_Off"].max() * 1.15)
for b in bars:
    ax1.text(b.get_x() + b.get_width()/2, b.get_height() * 0.5, f"{int(b.get_height()):,}",
             ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

ax2 = ax1.twinx()
ax2.plot(yr["Year"], yr["Median_Pct"], color="#D95F02", marker="o", linewidth=2.5, label="Median Layoff % (right axis)")
ax2.set_ylabel("Median Layoff %", color="#D95F02", fontweight="bold")
ax2.set_ylim(0, max(yr["Median_Pct"]) * 1.45)
for x, y in zip(yr["Year"], yr["Median_Pct"]):
    ax2.text(x, y + 0.8, f"{y:.1f}%", ha="center", color="#D95F02", fontsize=8.5, fontweight="bold")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")
ax1.set_title("Yearly Layoffs Volume vs. Median Layoff % (2020–2025)", fontweight="bold")

ax3.plot(yr["Year"], yr["Records"], color="#3B7A57", marker="s", linewidth=2)
ax3.fill_between(yr["Year"], yr["Records"], alpha=0.15, color="#3B7A57")
ax3.set_ylabel("Record Count", fontweight="bold")
ax3.set_xlabel("Year")
for x, y in zip(yr["Year"], yr["Records"]):
    ax3.text(x, y + 8, f"{int(y)}", ha="center", fontsize=8)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "06_yearly_trend_combo.png"), bbox_inches="tight")
plt.close()
print(yr.to_string(index=False))"""))

    cells.append(code("""# Chart 07: Primary Layoff Reasons over years (100% stacked bar for top 6 + Other)
top_reasons = df["Primary_Layoff_Reason"].value_counts().nlargest(6).index.tolist()
df_r = df.copy()
df_r["Reason_Group"] = np.where(df_r["Primary_Layoff_Reason"].isin(top_reasons), df_r["Primary_Layoff_Reason"], "Other Reasons")
ct = pd.crosstab(df_r["Year"], df_r["Reason_Group"], values=df_r["Employees_Laid_Off"], aggfunc="sum").fillna(0)
ct_pct = ct.div(ct.sum(axis=1), axis=0) * 100

fig, ax = plt.subplots(figsize=(12, 5.5))
ct_pct.plot(kind="bar", stacked=True, ax=ax, colormap="tab10", edgecolor="white")
ax.set_title("Share of Employees Laid Off by Primary Reason Across Years (%)", fontweight="bold")
ax.set_ylabel("Share of Annual Layoffs (%)")
ax.set_xlabel("Year")
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
ax.legend(title="Primary Reason", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "07_reasons_over_time.png"), bbox_inches="tight")
plt.close()
print("Chart 07 2025 top reasons (%):", ct_pct.loc[2025].round(1).to_dict())"""))

    cells.append(code("""# Chart 08: Industry ranking bump chart + YoY Waterfall chart
ind_yr = df.groupby(["Year", "Industry"])["Employees_Laid_Off"].sum().unstack(fill_value=0)
ranks = ind_yr.rank(axis=1, ascending=False, method="min")
top6_ind = df.groupby("Industry")["Employees_Laid_Off"].sum().nlargest(6).index.tolist()

fig, axes = plt.subplots(1, 2, figsize=(16, 5.8))
for ind in top6_ind:
    axes[0].plot(ranks.index, ranks[ind], marker="o", linewidth=2.2, label=ind)
    axes[0].text(ranks.index[-1] + 0.08, ranks[ind].iloc[-1], ind, va="center", fontsize=8)
axes[0].invert_yaxis()
axes[0].set_yticks(range(1, 12))
axes[0].set_xlim(2019.8, 2026.2)
axes[0].set_title("Top 6 Industries Rank Bump Chart (1 = Highest Layoffs)", fontweight="bold")
axes[0].set_ylabel("Annual Rank")
axes[0].set_xlabel("Year")

# Waterfall chart of YoY change
yr_tot = df.groupby("Year")["Employees_Laid_Off"].sum()
diffs = yr_tot.diff().fillna(yr_tot.iloc[0])
years_str = [str(y) for y in yr_tot.index]
running = 0
for i, (y_lbl, d) in enumerate(zip(years_str, diffs)):
    if i == 0:
        axes[1].bar(y_lbl, d, color="#2B5B84")
        axes[1].text(i, d + 6000, f"{int(d):,}", ha="center", fontsize=8)
        running = d
    else:
        color = "#C44E52" if d > 0 else "#3B7A57"
        bottom = running if d > 0 else running + d
        axes[1].bar(y_lbl, abs(d), bottom=bottom, color=color)
        sign = "+" if d > 0 else ""
        axes[1].text(i, bottom + abs(d) + 6000, f"{sign}{int(d):,}", ha="center", fontsize=8)
        running += d
axes[1].yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
axes[1].set_title("Year-over-Year Change Waterfall (Employees Laid Off)", fontweight="bold")
axes[1].set_ylabel("Employees Laid Off / YoY Delta")
axes[1].set_xlabel("Year (2020 = Base)")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "08_industry_bump_and_yoy_waterfall.png"), bbox_inches="tight")
plt.close()
print("Chart 08 YoY diffs:", diffs.astype(int).to_dict())"""))

    cells.append(code("""# Chart 09: Industry x Year Intensity Heatmap
piv_iy = df.pivot_table(index="Industry", columns="Year", values="Employees_Laid_Off", aggfunc="sum", fill_value=0)
piv_iy = piv_iy.loc[piv_iy.sum(axis=1).sort_values(ascending=False).index]

fig, ax = plt.subplots(figsize=(11, 6.5))
sns.heatmap(piv_iy / 1000.0, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=0.5, ax=ax,
            cbar_kws={"label": "Employees Laid Off (Thousands)"})
ax.set_title("Layoff Intensity Heatmap: Industry x Year (Thousands)", fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "09_industry_year_heatmap.png"), bbox_inches="tight")
plt.close()
print("Chart 09 peak cell (Industry, Year):", piv_iy.stack().idxmax(), int(piv_iy.stack().max()))"""))

    cells.append(md("## 3. Comparing Groups (Charts 10–13)"))

    cells.append(code("""# Chart 10: Country layoffs sorted bar + Pareto concentration chart
fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))
ctry = df.groupby("Country")["Employees_Laid_Off"].sum().sort_values(ascending=True)
ctry.plot(kind="barh", ax=axes[0], color="#2B5B84")
axes[0].set_title("Total Employees Laid Off by Country", fontweight="bold")
axes[0].set_xlabel("Employees Laid Off")
axes[0].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))

sorted_lo = df["Employees_Laid_Off"].sort_values(ascending=False).reset_index(drop=True)
cum_pct = sorted_lo.cumsum() / sorted_lo.sum() * 100
rec_pct = (np.arange(1, len(sorted_lo) + 1) / len(sorted_lo)) * 100
axes[1].plot(rec_pct, cum_pct, color="#C44E52", linewidth=2.5)
axes[1].axvline(10, color="grey", linestyle="--")
idx10 = int(0.10 * len(sorted_lo)) - 1
pct_at_10 = cum_pct.iloc[idx10]
axes[1].scatter([10], [pct_at_10], color="black", zorder=5)
axes[1].annotate(f"Top 10% records = {pct_at_10:.1f}% of layoffs", xy=(10, pct_at_10),
                 xytext=(22, pct_at_10 - 10), arrowprops={"arrowstyle": "->"}, fontsize=9, fontweight="bold")
axes[1].set_title("Pareto Curve: Concentration of Layoffs Across Records", fontweight="bold")
axes[1].set_xlabel("Cumulative % of Records (Sorted Largest to Smallest)")
axes[1].set_ylabel("Cumulative % of Employees Laid Off")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "10_country_layoffs_bar_and_pareto.png"), bbox_inches="tight")
plt.close()
print("Chart 10 top 3 countries:", ctry.tail(3).to_dict(), "| Top 10% share:", round(pct_at_10, 2))"""))

    cells.append(code("""# Chart 11: Industry Treemap (squarify) + Industry x Top Departments Stacked Bar
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
ind_sum = df.groupby("Industry")["Employees_Laid_Off"].sum().sort_values(ascending=False)
labels = [f"{k}\\n{v/1000:.1f}K" for k, v in ind_sum.items()]
colors = sns.color_palette("Spectral", len(ind_sum))
squarify.plot(sizes=ind_sum.values, label=labels, color=colors, alpha=0.88, ax=axes[0], text_kwargs={"fontsize": 8})
axes[0].axis("off")
axes[0].set_title("Industry Share of Total Layoffs (Treemap)", fontweight="bold")

top_depts = df.groupby("Department")["Employees_Laid_Off"].sum().nlargest(6).index.tolist()
df_d = df.copy()
df_d["Dept_Group"] = np.where(df_d["Department"].isin(top_depts), df_d["Department"], "Other Depts")
piv_id = pd.crosstab(df_d["Industry"], df_d["Dept_Group"], values=df_d["Employees_Laid_Off"], aggfunc="sum").fillna(0)
piv_id = piv_id.loc[ind_sum.index[::-1]]
piv_id.plot(kind="barh", stacked=True, ax=axes[1], colormap="tab10")
axes[1].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
axes[1].set_title("Layoffs by Industry & Tagged Department", fontweight="bold")
axes[1].set_xlabel("Employees Laid Off")
axes[1].legend(title="Tagged Dept", bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "11_industry_dept_treemap.png"), bbox_inches="tight")
plt.close()
print("Chart 11 top 3 industries:", ind_sum.head(3).to_dict())"""))

    cells.append(code("""# Chart 12: Layoff_Percentage distribution by Company_Size, Financial_Status, and Top Industries
fig, axes = plt.subplots(1, 3, figsize=(17, 5.5))

sns.violinplot(data=df, x="Company_Size", y="Layoff_Percentage", order=SIZE_ORDER, ax=axes[0], inner="quartile", palette="Set2", hue="Company_Size", legend=False)
axes[0].set_title("Layoff % by Company Size", fontweight="bold")
axes[0].set_ylabel("Layoff Percentage (%)")

fin_order = df.groupby("Company_Financial_Status")["Layoff_Percentage"].median().sort_values(ascending=False).index.tolist()
sns.boxplot(data=df, y="Company_Financial_Status", x="Layoff_Percentage", order=fin_order, ax=axes[1], palette="coolwarm", hue="Company_Financial_Status", legend=False)
axes[1].set_title("Layoff % by Financial Status", fontweight="bold")
axes[1].set_xlabel("Layoff Percentage (%)")

ind_med = df.groupby("Industry")["Layoff_Percentage"].median().sort_values(ascending=True)
axes[2].hlines(y=ind_med.index, xmin=0, xmax=ind_med.values, color="#5B8FA8", linewidth=2)
axes[2].plot(ind_med.values, ind_med.index, "o", color="#2B5B84", markersize=7)
for y_i, val in enumerate(ind_med.values):
    axes[2].text(val + 0.4, y_i, f"{val:.1f}%", va="center", fontsize=8)
axes[2].set_xlim(0, max(ind_med.values) * 1.25)
axes[2].set_title("Median Layoff % by Industry", fontweight="bold")
axes[2].set_xlabel("Median Layoff Percentage (%)")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "12_layoff_pct_by_groups.png"), bbox_inches="tight")
plt.close()
print("Chart 12 median % by size:", df.groupby("Company_Size", observed=True)["Layoff_Percentage"].median().round(2).to_dict())"""))

    cells.append(code("""# Chart 13: Top 15 Companies by Total Employees Laid Off
top15_co = df.groupby("Company")["Employees_Laid_Off"].sum().nlargest(15).sort_values()
fig, ax = plt.subplots(figsize=(10, 6))
top15_co.plot(kind="barh", ax=ax, color="#8C4A32")
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
ax.set_title("Top 15 Companies by Total Employees Laid Off (2020–2025)", fontweight="bold")
ax.set_xlabel("Total Employees Laid Off")
for p in ax.patches:
    ax.annotate(f"{int(p.get_width()):,}", (p.get_width(), p.get_y() + p.get_height()/2),
                xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "13_top15_companies.png"), bbox_inches="tight")
plt.close()
print("Chart 13 top 3 companies:", top15_co.tail(3).to_dict())"""))

    cells.append(md("## 4. Relationships & Cross-Tabulations (Charts 14–17)"))

    cells.append(code("""# Chart 14: Log-Log Scatter (Workforce vs Laid Off) + Bubble Plot (Workforce vs Layoff %)
fig, axes = plt.subplots(1, 2, figsize=(15, 5.8))
palette_sz = {"Startup": "#66c2a5", "Mid-size": "#fc8d62", "Large Enterprise": "#8da0cb"}

sns.scatterplot(data=df, x="Workforce_Before_Layoffs", y="Employees_Laid_Off",
                hue="Company_Size", hue_order=SIZE_ORDER, palette=palette_sz, alpha=0.72, s=45, ax=axes[0])
axes[0].set_xscale("log")
axes[0].set_yscale("log")
axes[0].set_title("Workforce vs. Employees Laid Off (Log-Log)", fontweight="bold")
axes[0].set_xlabel("Workforce Before Layoffs (log scale)")
axes[0].set_ylabel("Employees Laid Off (log scale)")

sizes_bubble = np.sqrt(df["Employees_Laid_Off"]) * 2.2
for sz_name in SIZE_ORDER:
    sub = df[df["Company_Size"] == sz_name]
    axes[1].scatter(sub["Workforce_Before_Layoffs"], sub["Layoff_Percentage"],
                    s=np.sqrt(sub["Employees_Laid_Off"]) * 2.2, alpha=0.55,
                    color=palette_sz[sz_name], edgecolors="white", linewidth=0.5, label=sz_name)
axes[1].set_xscale("log")
axes[1].set_title("Workforce vs. Layoff % (Bubble Size = Laid Off)", fontweight="bold")
axes[1].set_xlabel("Workforce Before Layoffs (log scale)")
axes[1].set_ylabel("Layoff Percentage (%)")
axes[1].legend(title="Company Size")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "14_workforce_vs_laid_off_bubble.png"), bbox_inches="tight")
plt.close()"""))

    cells.append(code("""# Chart 15: Spearman Rank Correlation Heatmap
num_cols = ["Year", "Workforce_Before_Layoffs", "Employees_Laid_Off", "Layoff_Percentage", "Log_Laid_Off"]
corr = df[num_cols].corr(method="spearman")
fig, ax = plt.subplots(figsize=(7.5, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, square=True, ax=ax)
ax.set_title("Spearman Rank Correlation Matrix", fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "15_spearman_corr_heatmap.png"), bbox_inches="tight")
plt.close()
print("Chart 15 Spearman corr (Workforce vs Laid Off):", round(corr.loc["Workforce_Before_Layoffs", "Employees_Laid_Off"], 3),
      "| Workforce vs %:", round(corr.loc["Workforce_Before_Layoffs", "Layoff_Percentage"], 3))"""))

    cells.append(code("""# Chart 16: Categorical Heatmaps (Reason x Financial Status, Reason x Mitigation, Dept x Age_Group)
fig, axes = plt.subplots(1, 3, figsize=(23, 7.8))

ct_rf = pd.crosstab(df["Primary_Layoff_Reason"], df["Company_Financial_Status"])
sns.heatmap(ct_rf, annot=True, fmt="d", cmap="Blues", ax=axes[0], cbar=False)
axes[0].set_title("Reason x Financial Status (Records)", fontweight="bold")
plt.setp(axes[0].get_xticklabels(), rotation=35, ha="right", fontsize=8.5)

ct_rm = pd.crosstab(df["Primary_Layoff_Reason"], df["Potential_Mitigation"])
sns.heatmap(ct_rm, annot=True, fmt="d", cmap="Greens", ax=axes[1], cbar=False)
axes[1].set_title("Reason x Mitigation (Records)", fontweight="bold")
axes[1].set_ylabel("")
plt.setp(axes[1].get_xticklabels(), rotation=40, ha="right", fontsize=8.5)

ct_da = pd.crosstab(df["Department"], df["Age_Group"])[AGE_ORDER]
sns.heatmap(ct_da, annot=True, fmt="d", cmap="Purples", ax=axes[2], cbar=False)
axes[2].set_title("Department x Age Group (Records)", fontweight="bold")
axes[2].set_ylabel("")

plt.tight_layout(w_pad=2.5)
plt.savefig(os.path.join(CHART_DIR, "16_category_heatmaps.png"), bbox_inches="tight")
plt.close()"""))

    cells.append(code("""# Chart 17: Interactive Sankey Diagram (Industry -> Primary_Layoff_Reason -> Potential_Mitigation)
top_ind = df.groupby("Industry")["Employees_Laid_Off"].sum().nlargest(6).index.tolist()
top_rsn = df.groupby("Primary_Layoff_Reason")["Employees_Laid_Off"].sum().nlargest(6).index.tolist()
top_mit = df.groupby("Potential_Mitigation")["Employees_Laid_Off"].sum().nlargest(6).index.tolist()

df_s = df.copy()
df_s["S_Ind"] = np.where(df_s["Industry"].isin(top_ind), df_s["Industry"], "Other Industries")
df_s["S_Rsn"] = np.where(df_s["Primary_Layoff_Reason"].isin(top_rsn), df_s["Primary_Layoff_Reason"], "Other Reasons")
df_s["S_Mit"] = np.where(df_s["Potential_Mitigation"].isin(top_mit), df_s["Potential_Mitigation"], "Other Mitigations")

ind_nodes = sorted(df_s["S_Ind"].unique())
rsn_nodes = [f"Reason: {r}" for r in sorted(df_s["S_Rsn"].unique())]
mit_nodes = [f"Mitigation: {m}" for m in sorted(df_s["S_Mit"].unique())]
all_nodes = ind_nodes + rsn_nodes + mit_nodes
idx_map = {name: i for i, name in enumerate(all_nodes)}

l1 = df_s.groupby(["S_Ind", "S_Rsn"])["Employees_Laid_Off"].sum().reset_index()
l2 = df_s.groupby(["S_Rsn", "S_Mit"])["Employees_Laid_Off"].sum().reset_index()

sources = [idx_map[r["S_Ind"]] for _, r in l1.iterrows()] + [idx_map[f"Reason: {r['S_Rsn']}"] for _, r in l2.iterrows()]
targets = [idx_map[f"Reason: {r['S_Rsn']}"] for _, r in l1.iterrows()] + [idx_map[f"Mitigation: {r['S_Mit']}"] for _, r in l2.iterrows()]
values = l1["Employees_Laid_Off"].tolist() + l2["Employees_Laid_Off"].tolist()

fig_sankey = go.Figure(data=[go.Sankey(
    node=dict(pad=14, thickness=18, label=all_nodes),
    link=dict(source=sources, target=targets, value=values),
)])
fig_sankey.update_layout(title_text="Flow of Employees Laid Off: Industry -> Reason -> Mitigation", font_size=11, height=620)
sankey_html = os.path.join(CHART_DIR, "17_sankey_industry_reason_mitigation.html")
fig_sankey.write_html(sankey_html)
print("Saved interactive Sankey:", sankey_html)"""))

    nb["cells"] = cells
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print("Created notebook:", NB_PATH)


if __name__ == "__main__":
    main()
