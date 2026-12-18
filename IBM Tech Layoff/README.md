# Global Technology Layoffs Analytics (2020–2025)

An end-to-end academic Data Analytics project analyzing global technology sector layoffs across **2020–2025**—covering data cleaning, exploratory data analysis, statistical hypothesis testing, an interactive 6-tab **Streamlit** dashboard, and a live **Vercel** web deployment (`https://global-tech-layoffs-dashboard.vercel.app`).

> **Data Transparency Note**: The `813` records in `data/layoffs_clean.csv` (`2020–2025`) are synthetically modeled for academic analytics after excluding `87` records with `Age_Group = "Not Disclosed"` or `Company_Financial_Status = "Unknown"` from the `900`-row master export. Treat all patterns and regression estimates as modeled associations rather than causal real-world claims.

---

## Project Structure

```text
├── Global_Tech_Layoffs_2020_2025_Final.xlsx   # Master formatted Excel workbook (900 rows × 14 cols)
├── Global_Tech_Layoffs_2020_2025_Final.csv    # Master CSV export (900 rows × 14 cols)
├── data/
│   └── layoffs_clean.csv                      # Filtered analysis dataset (813 rows × 18 cols)
├── dashboard/
│   └── app.py                                 # Interactive 6-tab Streamlit dashboard (local)
├── public/
│   ├── index.html                             # Static 6-tab Plotly.js web dashboard (Vercel)
│   └── data/                                  # Chunked JSON data + regression summary for Vercel
├── notebooks/
│   └── eda.ipynb                              # Phase 2 exploratory chart catalogue notebook
├── reports/
│   ├── data_quality_note.md                   # Phase 1 validation checks & caveats
│   ├── analysis.md                            # Phase 5 inferential statistics & regression report
│   └── charts/                                # 16 saved PNG charts + 1 interactive Sankey HTML
├── scripts/
│   ├── phase1_prepare.py                      # Data cleaning, filtering, and derived columns
│   ├── generate_eda_notebook.py               # Reproducible generator for notebooks/eda.ipynb
│   ├── phase5_stats.py                        # Statistical tests & regression report generator
│   └── build_web_data.py                      # Exports public/data JSON files for Vercel
├── vercel.json                                # Vercel static deployment config
├── plan.md                                    # Full 5-phase project execution plan
├── requirements.txt                           # Python dependencies
└── .gitignore
```

---

## Key Dataset Highlights (`data/layoffs_clean.csv`)

- **Scope**: `813` layoff events across `486` unique companies (`2020–2025`)
- **Total Employees Laid Off**: `1,372,880` (`0` missing values, `0` duplicates)
- **Layoff Severity**: Median `15.32%` (IQR `9.61%–25.81%`), Mean `19.44%`, Mode `8.32%`
- **Peak Year**: `2023` (`449,520` laid off across `240` records), with `Automation / AI Adoption` rising to `39.4%` of layoffs in `2025`
- **Scale vs. Severity**: `Startups` experience steeper median percentage cuts (`30.65%`) than `Mid-size` (`15.61%`) and `Large Enterprise` (`8.69%`) firms (Kruskal-Wallis $H = 421.27$, $p = 3.33 \times 10^{-92}$, $\epsilon^2 = 0.5176$), while large enterprises drive total headcount volume
- **Concentration**: The largest 10% of records account for `59.56%` of total layoffs

---

## Dashboard Pages (`dashboard/app.py`)

Includes global sidebar filters (`Year`, `Country`, `Industry`, `Company Size`, `Financial Status`) and top-level KPI cards (`Total Laid Off`, `Records`, `Unique Companies`, `Median Layoff %`, `Weighted Layoff %`):

1. **Overview**: Yearly volume vs. median layoff % combo chart, geographic choropleth map, and industry bar chart.
2. **Why (Drivers)**: Primary layoff reasons ranking, interactive dropdown-filtered annual reason share (`%`), and `Reason × Financial Status` heatmap.
3. **Who (Depts & Roles)**: Tagged department impact, top 15 job roles, age group distribution, and `Department × Age Group` heatmap.
4. **Companies**: Top 15 companies, median layoff % by company size, log-scale workforce vs. layoff % bubble chart, and searchable detail table.
5. **Insights & Prevention**: Mitigation strategy impact/frequency bar chart, `Reason × Mitigation` heatmap, and 6 dynamic `Finding → Evidence → Caveat & Action` cards.
6. **Statistical Analysis**: Dynamic `Mean`, `Median`, `Mode`, `Std Dev`, `IQR`, `Skewness`, full numeric/quantile table, categorical modes, Spearman rank correlation matrix, Kruskal-Wallis tests, Chi-Square + Cramér's V, and company-clustered logit regression.

---

## Quick Start

```powershell
# 1. Install dependencies (Python 3.11+)
pip install -r requirements.txt

# 2. (Optional) Re-run Phase 1 preparation & Phase 5 statistical report
python scripts/phase1_prepare.py
python scripts/phase5_stats.py

# 3. Launch the interactive Streamlit dashboard
python -m streamlit run dashboard/app.py
```
