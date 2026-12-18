# Phase 5: Statistical Analysis Report (`2020–2025` Clean Dataset)

> **Scope & Caveat**: Computed directly from `data/layoffs_clean.csv` (`813` records across `486` companies in `2020–2025`, after excluding `87` `Not Disclosed` / `Unknown` records). Because `2020–2025` records are synthetic, statistics describe modeled associations rather than causal real-world effects.

---

## 1. Descriptive Statistics (Numeric Measures)

| Metric | Count | Mean | Median | Mode | Std Dev | IQR | Skewness | Kurtosis | Min | P10 | Q1 (25%) | Q3 (75%) | P90 | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Workforce_Before_Layoffs | 813 | 16277.71 | 3047.0 | 136.00 | 31731.65 | 19684.0 | 3.12 | 10.33 | 44.0 | 188.4 | 385.0 | 20069.0 | 42771.2 | 190711.0 |
| Employees_Laid_Off | 813 | 1688.66 | 395.0 | 86.00 | 3527.09 | 1342.0 | 4.32 | 23.72 | 8.0 | 50.2 | 117.0 | 1459.0 | 4774.6 | 31376.0 |
| Layoff_Percentage | 813 | 19.44 | 15.32 | 8.32 | 14.41 | 16.2 | 1.78 | 4.34 | 1.59 | 5.78 | 9.61 | 25.81 | 37.31 | 92.65 |
| Log_Laid_Off | 813 | 2.64 | 2.6 | 1.93 | 0.74 | 1.1 | 0.17 | -0.62 | 0.9 | 1.7 | 2.07 | 3.16 | 3.68 | 4.5 |

## 2. Categorical Modes (Most Frequent Values)

| Column | Mode | Count | Share (%) |
| --- | --- | --- | --- |
| Year | 2023 | 240 | 29.5 |
| Country | United States | 358 | 44.0 |
| Industry | Software / SaaS | 196 | 24.1 |
| Department | Engineering | 135 | 16.6 |
| Job_Role | Sales Development Representative | 34 | 4.2 |
| Age_Group | 26–35 | 326 | 40.1 |
| Primary_Layoff_Reason | Cost Cutting | 169 | 20.8 |
| Company_Financial_Status | Revenue Declining | 237 | 29.2 |
| Company_Size | Mid-size | 299 | 36.8 |
| Potential_Mitigation | Gradual Cost Optimization | 153 | 18.8 |

---

## 3. Group Comparisons on `Layoff_Percentage` (Kruskal-Wallis + Holm-Adjusted Mann-Whitney)

| Factor | Groups (k) | Kruskal H | p-value | Epsilon² (Effect Size) |
| --- | --- | --- | --- | --- |
| Company_Size | 3 | 421.268 | 3.333e-92 | 0.5176 |
| Company_Financial_Status | 5 | 104.25 | 1.224e-21 | 0.1241 |
| Primary_Layoff_Reason | 12 | 77.21 | 5.096e-12 | 0.0827 |
| Industry | 11 | 9.38 | 4.965e-01 | 0.0 |
| Year | 6 | 35.049 | 1.471e-06 | 0.0372 |

### Pairwise Post-Hoc: `Company_Size` (Holm-Corrected)
| Group A | Group B | Median A (%) | Median B (%) | U-stat | Rank-Biserial r | p (raw) | p (Holm) | Significant (α=0.05) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Startup | Large Enterprise | 30.65 | 8.69 | 62984.5 | -0.924 | 8.708973029620691e-73 | 2.6126919088862073e-72 | True |
| Startup | Mid-size | 30.65 | 15.61 | 58374.0 | -0.676 | 7.706790827587483e-41 | 1.5413581655174967e-40 | True |
| Mid-size | Large Enterprise | 15.61 | 8.69 | 66874.0 | -0.592 | 6.418115120572866e-35 | 6.418115120572866e-35 | True |

### Pairwise Post-Hoc: `Company_Financial_Status` (Holm-Corrected)
| Group A | Group B | Median A (%) | Median B (%) | U-stat | Rank-Biserial r | p (raw) | p (Holm) | Significant (α=0.05) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Loss-making | Profitable | 18.96 | 10.78 | 29019.0 | -0.43 | 8.22847792664166e-14 | 8.22847792664166e-13 | True |
| Profitable | Revenue Declining | 10.78 | 17.87 | 14290.0 | 0.388 | 3.414189184667575e-12 | 3.072770266200817e-11 | True |
| Financially Unstable | Profitable | 19.92 | 10.78 | 11718.5 | -0.506 | 5.1089483560827376e-11 | 4.08715868486619e-10 | True |
| Loss-making | Revenue Growing | 18.96 | 11.64 | 13926.0 | -0.438 | 1.1372917095057082e-09 | 7.961041966539956e-09 | True |
| Financially Unstable | Revenue Growing | 19.92 | 11.64 | 5598.5 | -0.508 | 9.220088383130668e-09 | 5.532053029878401e-08 | True |
| Revenue Declining | Revenue Growing | 17.87 | 11.64 | 15505.5 | -0.392 | 2.679395125261549e-08 | 1.3396975626307744e-07 | True |
| Financially Unstable | Revenue Declining | 19.92 | 17.87 | 10697.0 | -0.143 | 0.057662245141293596 | 0.23064898056517438 | False |
| Loss-making | Revenue Declining | 18.96 | 17.87 | 26188.5 | -0.073 | 0.18611972435004642 | 0.5583591730501393 | False |
| Financially Unstable | Loss-making | 19.92 | 18.96 | 8746.0 | -0.075 | 0.3285391712057556 | 0.6570783424115112 | False |
| Profitable | Revenue Growing | 10.78 | 11.64 | 9263.5 | -0.0 | 0.9952455483725268 | 0.9952455483725268 | False |

---

## 4. Categorical Associations (Chi-Square & Cramér's V)

| pair | chi2 | dof | p | cramers_v |
| --- | --- | --- | --- | --- |
| Primary_Layoff_Reason × Company_Financial_Status | 381.07 | 44 | 2.972e-55 | 0.342 |
| Company_Size × Layoff_Severity | 445.03 | 6 | 5.770e-93 | 0.523 |
| Company_Financial_Status × Layoff_Severity | 123.35 | 12 | 1.327e-20 | 0.225 |
| Department × Age_Group | 51.98 | 48 | 3.218e-01 | 0.126 |
| Industry × Primary_Layoff_Reason | 87.91 | 110 | 9.403e-01 | 0.104 |

---

## 5. Spearman Rank Correlations

| Variable 1 | Variable 2 | Spearman rho | p-value |
| --- | --- | --- | --- |
| Year | Workforce_Before_Layoffs | 0.023 | 5.166e-01 |
| Year | Employees_Laid_Off | -0.022 | 5.375e-01 |
| Year | Layoff_Percentage | -0.13 | 1.919e-04 |
| Year | Log_Laid_Off | -0.022 | 5.375e-01 |
| Workforce_Before_Layoffs | Employees_Laid_Off | 0.95 | 0.000e+00 |
| Workforce_Before_Layoffs | Layoff_Percentage | -0.675 | 3.602e-109 |
| Workforce_Before_Layoffs | Log_Laid_Off | 0.95 | 0.000e+00 |
| Employees_Laid_Off | Layoff_Percentage | -0.446 | 5.268e-41 |
| Employees_Laid_Off | Log_Laid_Off | 1.0 | 0.000e+00 |
| Layoff_Percentage | Log_Laid_Off | -0.446 | 5.268e-41 |

> **Methodological Note**: The strong negative correlation between `Workforce_Before_Layoffs` and `Layoff_Percentage` (`rho = -0.675`) is partly structural because `Layoff_Percentage` is computed directly from `Workforce_Before_Layoffs`, alongside smaller startups taking higher proportional cuts.

---

## 6. Logit Regression on Layoff Proportion (Company-Clustered Robust SEs)

Model: `logit(Layoff_Percentage / 100) ~ Year_centered + Company_Size + Financial_Status` (Reference levels: `Large Enterprise`, `Profitable`; `R² = 0.561`, `Adj. R² = 0.557`, `N = 813`, clustered across `486` companies).

| Term | Coef (Logit) | Clustered SE | 95% CI Low | 95% CI High | p-value |
| --- | --- | --- | --- | --- | --- |
| const | -2.766 | 0.058 | -2.879 | -2.653 | 0.000e+00 |
| Year_centered | -0.023 | 0.018 | -0.057 | 0.012 | 1.931e-01 |
| Company_Size_Mid-size | 0.724 | 0.054 | 0.618 | 0.831 | 1.718e-40 |
| Company_Size_Startup | 1.563 | 0.058 | 1.449 | 1.677 | 2.314e-158 |
| Financial_Status_Financially Unstable | 0.852 | 0.107 | 0.642 | 1.063 | 2.137e-15 |
| Financial_Status_Loss-making | 0.69 | 0.06 | 0.573 | 0.808 | 1.435e-30 |
| Financial_Status_Revenue Declining | 0.53 | 0.05 | 0.432 | 0.627 | 1.187e-26 |
| Financial_Status_Revenue Growing | 0.061 | 0.061 | -0.058 | 0.18 | 3.137e-01 |
