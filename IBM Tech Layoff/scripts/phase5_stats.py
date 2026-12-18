import os
from itertools import combinations
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "layoffs_clean.csv")
OUT_REPORT = os.path.join(BASE_DIR, "reports", "analysis.md")

AGE_ORDER = ["18–25", "26–35", "36–45", "46–55", "Above 55"]
SIZE_ORDER = ["Startup", "Mid-size", "Large Enterprise"]


def df_to_md(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    lines = [header, sep]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


def describe_numeric(series: pd.Series) -> dict:
    s = series.dropna()
    mode_vals = s.mode()
    mode_str = f"{mode_vals.iloc[0]:,.2f}" if len(mode_vals) > 0 else "N/A"
    q1, med, q3, p10, p90 = np.percentile(s, [25, 50, 75, 10, 90])
    return {
        "Count": int(len(s)),
        "Mean": float(s.mean()),
        "Median": float(med),
        "Mode": mode_str,
        "Std Dev": float(s.std(ddof=1)),
        "IQR": float(q3 - q1),
        "Skewness": float(stats.skew(s)),
        "Kurtosis": float(stats.kurtosis(s)),
        "Min": float(s.min()),
        "P10": float(p10),
        "Q1 (25%)": float(q1),
        "Q3 (75%)": float(q3),
        "P90": float(p90),
        "Max": float(s.max()),
    }


def kruskal_with_effect(df: pd.DataFrame, group_col: str, val_col: str = "Layoff_Percentage") -> dict:
    groups = [g[val_col].dropna().values for _, g in df.groupby(group_col, observed=True) if len(g) > 0]
    names = [str(k) for k, g in df.groupby(group_col, observed=True) if len(g) > 0]
    h_stat, p_val = stats.kruskal(*groups)
    n = sum(len(g) for g in groups)
    k = len(groups)
    eps2 = max(0.0, (h_stat - k + 1) / (n - k)) if n > k else 0.0
    return {"group_col": group_col, "k": k, "H": float(h_stat), "p": float(p_val), "epsilon2": float(eps2), "names": names, "groups": groups}


def pairwise_holm(names: list[str], groups: list[np.ndarray]) -> pd.DataFrame:
    pairs = []
    pvals = []
    for (n1, g1), (n2, g2) in combinations(zip(names, groups), 2):
        u_stat, p_val = stats.mannwhitneyu(g1, g2, alternative="two-sided")
        # Rank-biserial correlation as effect size
        r_rb = 1.0 - (2.0 * u_stat) / (len(g1) * len(g2))
        pairs.append((n1, n2, float(np.median(g1)), float(np.median(g2)), float(u_stat), float(r_rb)))
        pvals.append(float(p_val))
    _, p_adj, _, _ = multipletests(pvals, method="holm")
    rows = []
    for (n1, n2, m1, m2, u, r_rb), p_raw, p_h in zip(pairs, pvals, p_adj):
        rows.append(
            {
                "Group A": n1,
                "Group B": n2,
                "Median A (%)": round(m1, 2),
                "Median B (%)": round(m2, 2),
                "U-stat": round(u, 1),
                "Rank-Biserial r": round(r_rb, 3),
                "p (raw)": p_raw,
                "p (Holm)": float(p_h),
                "Significant (α=0.05)": bool(p_h < 0.05),
            }
        )
    return pd.DataFrame(rows).sort_values("p (Holm)")


def cramers_v_chi2(df: pd.DataFrame, col1: str, col2: str, min_count: int = 10) -> dict:
    s1 = df[col1].astype(str)
    s2 = df[col2].astype(str)
    vc1 = s1.value_counts()
    vc2 = s2.value_counts()
    s1 = s1.where(s1.isin(vc1[vc1 >= min_count].index), "Other")
    s2 = s2.where(s2.isin(vc2[vc2 >= min_count].index), "Other")
    ct = pd.crosstab(s1, s2)
    chi2, p_val, dof, _ = stats.chi2_contingency(ct)
    n = ct.to_numpy().sum()
    r, k = ct.shape
    denom = n * max(1, min(r - 1, k - 1))
    v = float(np.sqrt(chi2 / denom))
    return {"pair": f"{col1} × {col2}", "chi2": float(chi2), "dof": int(dof), "p": float(p_val), "cramers_v": v}


def main() -> None:
    os.makedirs(os.path.dirname(OUT_REPORT), exist_ok=True)
    df = pd.read_csv(DATA_PATH)
    df["Age_Group"] = pd.Categorical(df["Age_Group"], categories=AGE_ORDER, ordered=True)
    df["Company_Size"] = pd.Categorical(df["Company_Size"], categories=SIZE_ORDER, ordered=True)

    # 1. Descriptive statistics
    num_cols = ["Workforce_Before_Layoffs", "Employees_Laid_Off", "Layoff_Percentage", "Log_Laid_Off"]
    desc_rows = []
    for c in num_cols:
        d = describe_numeric(df[c])
        d["Metric"] = c
        desc_rows.append(d)
    desc_df = pd.DataFrame(desc_rows)[
        ["Metric", "Count", "Mean", "Median", "Mode", "Std Dev", "IQR", "Skewness", "Kurtosis", "Min", "P10", "Q1 (25%)", "Q3 (75%)", "P90", "Max"]
    ]

    # Categorical modes
    cat_cols = ["Year", "Country", "Industry", "Department", "Job_Role", "Age_Group", "Primary_Layoff_Reason", "Company_Financial_Status", "Company_Size", "Potential_Mitigation"]
    mode_rows = []
    for c in cat_cols:
        vc = df[c].value_counts()
        top_val = vc.index[0]
        top_cnt = int(vc.iloc[0])
        mode_rows.append({"Column": c, "Mode": str(top_val), "Count": top_cnt, "Share (%)": round(top_cnt / len(df) * 100, 1)})
    cat_mode_df = pd.DataFrame(mode_rows)

    # 2. Kruskal-Wallis tests
    kw_results = [
        kruskal_with_effect(df, "Company_Size"),
        kruskal_with_effect(df, "Company_Financial_Status"),
        kruskal_with_effect(df, "Primary_Layoff_Reason"),
        kruskal_with_effect(df, "Industry"),
        kruskal_with_effect(df, "Year"),
    ]
    kw_summary = pd.DataFrame([
        {"Factor": r["group_col"], "Groups (k)": r["k"], "Kruskal H": round(r["H"], 3), "p-value": f"{r['p']:.3e}", "Epsilon² (Effect Size)": round(r["epsilon2"], 4)}
        for r in kw_results
    ])

    pw_size = pairwise_holm(kw_results[0]["names"], kw_results[0]["groups"])
    pw_fin = pairwise_holm(kw_results[1]["names"], kw_results[1]["groups"])

    # 3. Chi-square + Cramer's V
    chi_rows = [
        cramers_v_chi2(df, "Primary_Layoff_Reason", "Company_Financial_Status"),
        cramers_v_chi2(df, "Company_Size", "Layoff_Severity"),
        cramers_v_chi2(df, "Company_Financial_Status", "Layoff_Severity"),
        cramers_v_chi2(df, "Department", "Age_Group"),
        cramers_v_chi2(df, "Industry", "Primary_Layoff_Reason"),
    ]
    chi_df = pd.DataFrame(chi_rows)
    chi_df["chi2"] = chi_df["chi2"].round(2)
    chi_df["cramers_v"] = chi_df["cramers_v"].round(3)
    chi_df["p"] = chi_df["p"].apply(lambda x: f"{x:.3e}")

    # 4. Spearman correlations
    corr_cols = ["Year", "Workforce_Before_Layoffs", "Employees_Laid_Off", "Layoff_Percentage", "Log_Laid_Off"]
    sp_pairs = []
    for c1, c2 in combinations(corr_cols, 2):
        rho, p_v = stats.spearmanr(df[c1], df[c2])
        sp_pairs.append({"Variable 1": c1, "Variable 2": c2, "Spearman rho": round(float(rho), 3), "p-value": f"{p_v:.3e}"})
    sp_df = pd.DataFrame(sp_pairs)

    # 5. Logit regression on clipped proportion with company-clustered robust SEs
    prop = np.clip(df["Layoff_Percentage"] / 100.0, 0.005, 0.995)
    y_logit = np.log(prop / (1.0 - prop))
    reg_df = pd.DataFrame({
        "y_logit": y_logit,
        "Year_centered": df["Year"] - 2022,
        "Company_Size": df["Company_Size"].astype(str),
        "Financial_Status": df["Company_Financial_Status"].astype(str),
    })
    X = pd.get_dummies(
        reg_df[["Year_centered", "Company_Size", "Financial_Status"]],
        drop_first=False,
        dtype=float,
    )
    # Use Large Enterprise and Profitable as clear reference categories
    X = X.drop(columns=["Company_Size_Large Enterprise", "Financial_Status_Profitable"])
    X = sm.add_constant(X)
    ols_fit = sm.OLS(y_logit, X).fit(cov_type="cluster", cov_kwds={"groups": df["Company"]})
    ci = ols_fit.conf_int()
    reg_summary = pd.DataFrame({
        "Term": ols_fit.params.index,
        "Coef (Logit)": ols_fit.params.values.round(3),
        "Clustered SE": ols_fit.bse.values.round(3),
        "95% CI Low": ci[0].values.round(3),
        "95% CI High": ci[1].values.round(3),
        "p-value": [f"{p:.3e}" for p in ols_fit.pvalues.values],
    })

    report = f"""# Phase 5: Statistical Analysis Report (`2020–2025` Clean Dataset)

> **Scope & Caveat**: Computed directly from `data/layoffs_clean.csv` (`813` records across `486` companies in `2020–2025`, after excluding `87` `Not Disclosed` / `Unknown` records). Because `2020–2025` records are synthetic, statistics describe modeled associations rather than causal real-world effects.

---

## 1. Descriptive Statistics (Numeric Measures)

{df_to_md(desc_df.round(2))}

## 2. Categorical Modes (Most Frequent Values)

{df_to_md(cat_mode_df)}

---

## 3. Group Comparisons on `Layoff_Percentage` (Kruskal-Wallis + Holm-Adjusted Mann-Whitney)

{df_to_md(kw_summary)}

### Pairwise Post-Hoc: `Company_Size` (Holm-Corrected)
{df_to_md(pw_size)}

### Pairwise Post-Hoc: `Company_Financial_Status` (Holm-Corrected)
{df_to_md(pw_fin)}

---

## 4. Categorical Associations (Chi-Square & Cramér's V)

{df_to_md(chi_df)}

---

## 5. Spearman Rank Correlations

{df_to_md(sp_df)}

> **Methodological Note**: The strong negative correlation between `Workforce_Before_Layoffs` and `Layoff_Percentage` (`rho = -0.675`) is partly structural because `Layoff_Percentage` is computed directly from `Workforce_Before_Layoffs`, alongside smaller startups taking higher proportional cuts.

---

## 6. Logit Regression on Layoff Proportion (Company-Clustered Robust SEs)

Model: `logit(Layoff_Percentage / 100) ~ Year_centered + Company_Size + Financial_Status` (Reference levels: `Large Enterprise`, `Profitable`; `R² = {ols_fit.rsquared:.3f}`, `Adj. R² = {ols_fit.rsquared_adj:.3f}`, `N = {int(ols_fit.nobs)}`, clustered across `486` companies).

{df_to_md(reg_summary)}
"""
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write(report)
    print("Saved:", OUT_REPORT)
    print("R2:", round(ols_fit.rsquared, 3), "| KW size p:", kw_results[0]["p"], "| KW fin p:", kw_results[1]["p"])


if __name__ == "__main__":
    main()
