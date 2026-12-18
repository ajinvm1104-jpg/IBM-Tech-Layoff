import json
import math
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "layoffs_clean.csv")
OUT_DIR = os.path.join(BASE_DIR, "public", "data")
NUM_PARTS = 5


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    # Remove single monolithic payload if present
    old_payload = os.path.join(OUT_DIR, "dashboard_payload.json")
    if os.path.exists(old_payload):
        os.remove(old_payload)

    df = pd.read_csv(DATA_PATH)
    cols = df.columns.tolist()
    rows = df.values.tolist()
    chunk_size = math.ceil(len(rows) / NUM_PARTS)

    for i in range(NUM_PARTS):
        chunk = rows[i * chunk_size : (i + 1) * chunk_size]
        part_path = os.path.join(OUT_DIR, f"part_{i}.json")
        with open(part_path, "w", encoding="utf-8") as f:
            json.dump({"columns": cols, "rows": chunk}, f, ensure_ascii=False, separators=(",", ":"))
        print(f"part_{i}.json:", os.path.getsize(part_path), "bytes,", len(chunk), "rows")

    # Compute exact Phase 5 Logit Regression table with company-clustered SEs
    prop = np.clip(df["Layoff_Percentage"] / 100.0, 0.005, 0.995)
    y_logit = np.log(prop / (1.0 - prop))
    reg_in = pd.DataFrame({
        "Year_centered": df["Year"] - 2022,
        "Company_Size": df["Company_Size"].astype(str),
        "Financial_Status": df["Company_Financial_Status"].astype(str),
    })
    X_mat = pd.get_dummies(reg_in, drop_first=False, dtype=float)
    X_mat = X_mat.drop(columns=["Company_Size_Large Enterprise", "Financial_Status_Profitable"])
    X_mat = sm.add_constant(X_mat)
    fit = sm.OLS(y_logit, X_mat).fit(cov_type="cluster", cov_kwds={"groups": df["Company"]})
    ci = fit.conf_int()

    reg_rows = []
    for idx, term in enumerate(fit.params.index):
        reg_rows.append({
            "Term": str(term),
            "Coef": round(float(fit.params.iloc[idx]), 3),
            "Clustered_SE": round(float(fit.bse.iloc[idx]), 3),
            "CI_Low": round(float(ci[0].iloc[idx]), 3),
            "CI_High": round(float(ci[1].iloc[idx]), 3),
            "p_value": f"{float(fit.pvalues.iloc[idx]):.3e}",
        })

    reg_path = os.path.join(OUT_DIR, "regression.json")
    with open(reg_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "parts": NUM_PARTS,
                "r2": round(float(fit.rsquared), 3),
                "adj_r2": round(float(fit.rsquared_adj), 3),
                "n": int(fit.nobs),
                "clusters": int(df["Company"].nunique()),
                "reference": "Large Enterprise, Profitable",
                "rows": reg_rows,
            },
            f,
            ensure_ascii=False,
            separators=(",", ":"),
        )
    print("regression.json:", os.path.getsize(reg_path), "bytes")


if __name__ == "__main__":
    main()
