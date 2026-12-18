# Plan: Global Tech Layoffs Dashboard, Insights & Statistics

## 0. Instructions for the Agent

- Source files: `Global_Tech_Layoffs_2020_2025_Final.xlsx` (sheet `Tech_Layoffs_Data`) and `Global_Tech_Layoffs_2020_2025_Final.csv`. **Never overwrite** these master source files during EDA or dashboarding; write derived outputs to `data/`, `notebooks/`, or `reports/`.
- Work **one phase at a time**. Stop after each phase and show the result.
- Every number in an insight must come from code or a DAX measure, never from memory.
- Back up, or commit to Git, before editing any Power BI project.

---

## 1. Dataset & Baseline Totals

900 rows, 14 columns, 0 missing cells, 0 duplicate rows.

| Type | Columns |
|---|---|
| Time | `Year` (2020–2026) |
| Categories | `Company` (526), `Country` (15), `Industry` (11), `Department` (13), `Job_Role` (68), `Age_Group` (6), `Primary_Layoff_Reason` (12), `Company_Financial_Status` (6), `Company_Size` (3), `Potential_Mitigation` (10) |
| Numbers | `Workforce_Before_Layoffs`, `Employees_Laid_Off`, `Layoff_Percentage` |

### Baseline Totals to Validate Against
- **All Years (2020–2026)**: `900` records, `1,562,783` employees laid off, `526` unique companies
- **2020–2025 (Synthetic)**: `877` records, `1,465,795` employees laid off, `503` unique companies, median layoff = `15.61%`
- **2026 (Real-World Q1, from `layoff_2026.csv`)**: `23` records, `96,988` employees laid off, `23` unique companies, median layoff = `7.14%`

### Issues & Caveats to Handle Before Any Chart

1. **Two kinds of records (`Record_Group`).** Rows in `2020–2025` (877 rows) are synthetic records generated for academic analysis; rows in `2026` (23 rows) are real-world Q1 2026 records from `layoff_2026.csv`. Add `Record_Group` (`2020–2025` vs `2026`) and default dashboard views to `2020–2025`, while transparently comparing `2026` separately. Treat the combined dataset strictly as an academic/practice dataset and do not present synthetic patterns as real-world empirical findings.
2. **2026 has no demographics or profit/loss detail.** All 23 `2026` rows have `Age_Group = "Not Disclosed"` and `Company_Financial_Status = "Unknown"`.
3. **Very skewed numbers.** `Workforce_Before_Layoffs` runs from `44` to `1,550,000`, and the largest 90 records (10%) hold `59.56%` (`930,847 / 1,562,783`) of all layoffs. Prefer **medians**, **IQRs**, and **log scales** alongside totals.
4. **One department/role/age per record.** Each row tags its layoff count under one `Department`, `Job_Role`, and `Age_Group`. Phrase findings accurately: *"layoffs in records tagged Engineering"*, not *"engineers laid off"*.
5. **Derived `Company_Size`.** `Company_Size` is directly thresholded from `Workforce_Before_Layoffs` (`Startup` < 500, `Mid-size` 500–4,999, `Large Enterprise` ≥ 5,000), so it is not independent of workforce.
6. **Size-tier boundary crossings.** Two companies (`Lattice Technologies` and `Valoris Solutions`) appear in two different years with different `Company_Size` tiers due to workforce changes. Flag in the data quality note; do not edit.

---

## 2. Phase 1: Preparation

- Load `Global_Tech_Layoffs_2020_2025_Final.xlsx` (sheet `Tech_Layoffs_Data`), check dtypes, and trim any leading/trailing whitespace.
- Verify `Layoff_Percentage == ROUND((Employees_Laid_Off / Workforce_Before_Layoffs) * 100, 2)` across all 900 rows.
- Add derived columns:
  - `Record_ID` (1–900)
  - `Record_Group` (`2020–2025` vs `2026`)
  - `Log_Laid_Off` (`log10(Employees_Laid_Off)`)
  - `Layoff_Severity` (`<10%`, `10–25%`, `25–50%`, `>50%`)
- Define explicit logical sort orders for `Age_Group` (`18–25`, `26–35`, `36–45`, `46–55`, `Above 55`, `Not Disclosed`), `Company_Size` (`Startup`, `Mid-size`, `Large Enterprise`), and `Layoff_Severity`.
- **Outputs**: `data/layoffs_clean.csv` and `reports/data_quality_note.md`.

---

## 3. Phase 2: Chart Catalogue (`notebooks/eda.ipynb`)

Build exploratory charts in `notebooks/eda.ipynb` first, then select the strongest visuals for the dashboard.

### One Variable
| Question | Chart |
|---|---|
| Records per country, industry, reason, size | Sorted horizontal bar |
| Share of company size or financial status | Donut or 100% stacked bar |
| Spread of `Layoff_Percentage` | Histogram, KDE, box, violin, ECDF |
| Spread of `Employees_Laid_Off` and workforce | Histogram and box plot on log10 scale |
| Most affected job roles (68 values) | Top 15 horizontal bar |

### Over Time
| Question | Chart |
|---|---|
| Layoffs and record count per year | Line, column, combo chart |
| Reasons or industries over years | Stacked area, 100% stacked column, small multiples |
| Ranking changes of industries | Bump chart or slope chart |
| Year-on-year change | Waterfall chart |
| Industry by year intensity | Heatmap |

### Comparing Groups
| Question | Chart |
|---|---|
| Layoffs by country | Sorted bar, filled map, bubble map |
| Industry and department contribution | Treemap (`squarify` / Plotly), sunburst, stacked bar |
| Layoff % by industry, size, reason | Box, violin, strip, dot plot of medians |
| Top companies | Top-N horizontal bar |
| Concentration of layoffs | Pareto chart |

### Relationships
| Question | Chart |
|---|---|
| Workforce vs laid off | Log-log scatter plot |
| Workforce vs layoff % vs laid off | Bubble chart |
| Numeric correlations | Spearman correlation heatmap, pair plot |
| Reason × financial status | Heatmap, grouped bar |
| Reason × mitigation | Heatmap, Sankey |
| Industry → reason → mitigation | Sankey, parallel categories |
| Department × age group | Heatmap, mosaic plot |

*Chart hygiene*: Avoid pie charts with >5 slices, 3D charts, and dual axes without clear labels.

---

## 4. Phase 3: Dashboard (Power BI with Antigravity)

**Why Power BI:** Its project format (`PBIP` with `PBIR`) stores the semantic model and report pages as inspectable files, allowing Antigravity to edit them. Reference: https://docs.sqlbi.com/ai/tools/antigravity

> **Note**: The Antigravity setup for the Power BI report layer relies on external MCP/tooling setup that may change across tool updates.

### Setup
1. Install Power BI Desktop (Windows), Antigravity, Node.js 22+, and Git.
2. Configure the Power BI Authoring MCP server and report authoring skill per the guide above.
3. Load `data/layoffs_clean.csv` in Power BI Desktop and save as a `.pbip` project.
4. Add the `.pbip` folder to the workspace and verify the MCP server connection with `--readonly` before editing.

### Core DAX Measures
```DAX
Records = COUNTROWS(layoffs_clean)
Total Laid Off = SUM(layoffs_clean[Employees_Laid_Off])
Companies = DISTINCTCOUNT(layoffs_clean[Company])
Median Layoff % = MEDIAN(layoffs_clean[Layoff_Percentage])
Weighted Layoff % = DIVIDE([Total Laid Off], SUM(layoffs_clean[Workforce_Before_Layoffs])) * 100
Avg Laid Off per Record = DIVIDE([Total Laid Off], [Records])
YoY Change % =
VAR y = MAX(layoffs_clean[Year])
VAR cur = CALCULATE([Total Laid Off], layoffs_clean[Year] = y)
VAR prev = CALCULATE([Total Laid Off], layoffs_clean[Year] = y - 1)
RETURN DIVIDE(cur - prev, prev)
```

> `Layoff_Percentage` is stored on a `0–100` scale, so format it as a decimal number (`0.00`) or divide by `100` before applying Power BI `%` formatting.

### Report Pages
Global slicers on every page: `Year`, `Country`, `Industry`, `Company_Size`, `Record_Group`.

| Page | Contents |
|---|---|
| 1. Overview | 4 KPI cards (`Total Laid Off`, `Records`, `Companies`, `Median Layoff %`), yearly trend, top countries, top industries |
| 2. Why | Reason bar, reason by year (100% stacked), reason × financial status matrix |
| 3. Who | Department bar, top job roles, age group distribution, department × age matrix |
| 4. Companies | Top companies, log-scale scatter of workforce vs layoff %, detail table |
| 5. Insights & Prevention | Mitigation by reason matrix/Sankey, 5–7 written findings with caveats |

### Step-by-Step Prompts for Execution
1. *"Read plan.md. Do Phase 1 only and show me the data quality note."*
2. *"Do Phase 2. Save each chart and summarize what it shows."*
3. *"Connect to the open Power BI model and create the measures in section 4."*
4. *"Build Page 1 only, validate totals against section 1, and show a screenshot."* (Repeat for Pages 2–5.)

### Alternatives (Excel & Tableau)
- **Tableau**: Connect directly to `data/layoffs_clean.csv` using the same 5-page layout and calculated fields (`MEDIAN([Layoff_Percentage])`, `SUM([Employees_Laid_Off]) / SUM([Workforce_Before_Layoffs])`).
- **Excel**: Build Pivot Tables and PivotCharts in a separate `.xlsx` workbook pointing to `Global_Tech_Layoffs_2020_2025_Final.xlsx` so the source workbook remains untouched.

---

## 5. Phase 4: Insights

Format every insight as: **Finding → Evidence (exact number) → Caveat → Suggested Action**.

Verified starting observations (all 900 rows, 2020–2026 — re-run for `2020–2025` vs `All Years`):
- **2023** has the highest layoff total (`469,377`), followed by **2022** (`326,420`).
- **United States** accounts for `633,223` of `1,562,783` laid off (`40.52%`).
- **Software / SaaS** is the largest affected industry (`414,229` laid off).
- **Economic Downturn** leads by headcount (`312,210`), while **Cost Cutting** leads by event count (`192` records).
- The largest **90 records (10%)** account for `930,847` of `1,562,783` layoffs (`59.56%`).

> **Caveat on `Potential_Mitigation`**: It is a suggested strategy tagged per record, not causal proof that the intervention prevented layoffs.

---

## 6. Phase 5: Statistics & Analysis (Final Step)

| Goal | Method |
|---|---|
| Descriptive summary | Mean, median, IQR, skewness, percentiles (10th, 25th, 50th, 75th, 90th) |
| Layoff % across industry, size, reason | Kruskal-Wallis test, followed by pairwise Mann-Whitney U tests with Holm correction |
| Association between categories | Chi-square test with Cramér's V (merge rare categories first where expected counts < 5) |
| Numeric relationships | Spearman rank correlation |
| Factors associated with higher layoff % | Regression on logit-transformed layoff proportion with company-clustered robust standard errors |
| Grouping similar records (optional) | K-prototypes clustering or hierarchical clustering on Gower distance |

### Statistical Rules
- Report all results for **`2020–2025`** first, then show sensitivity when including **`2026`**.
- Report **effect sizes** and **confidence intervals**, not only p-values.
- Do not treat the inverse link between `Workforce_Before_Layoffs` and `Layoff_Percentage` as an independent discovery (because `Layoff_Percentage` is derived from `Workforce_Before_Layoffs`).
- Do not forecast future layoffs from 6–7 annual data points.
- Describe **associations**, never causal effects.

**Outputs**: `reports/analysis.md`, then update Page 5 written findings in the dashboard to match.

---

## 7. Deliverables & Done Criteria
- [x] Master dataset cleaned & exported (`Global_Tech_Layoffs_2020_2025_Final.xlsx`, `Global_Tech_Layoffs_2020_2025_Final.csv`)
- [ ] Phase 1: `data/layoffs_clean.csv` + `reports/data_quality_note.md`
- [ ] Phase 2: `notebooks/eda.ipynb` + saved charts
- [ ] Phase 3: Power BI `.pbip` (or Tableau/Excel) dashboard matching Section 1 totals
- [ ] Phase 4: Evidence-backed insights with caveats
- [ ] Phase 5: `reports/analysis.md` statistical report
