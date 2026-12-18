# Phase 1 Data Quality Note

## Source & Output
- **Master Source**: `Global_Tech_Layoffs_2020_2025_Final.xlsx (sheet: Tech_Layoffs_Data, XML reader)` (verified exact shape match with `Global_Tech_Layoffs_2020_2025_Final.csv`)
- **Clean Output**: `data/layoffs_clean.csv` (`813` rows × `18` columns)
- **Filter Applied**: Removed `87` of `900` records with `Age_Group = "Not Disclosed"` or `Company_Financial_Status = "Unknown"` (including all 23 `2026` records)
- **Derived Columns Added**: `Record_ID`, `Record_Group`, `Log_Laid_Off`, `Layoff_Severity`

## Validation Checks
| Check | Result |
|---|---|
| Total records retained | 813 |
| Records removed (`Not Disclosed` / `Unknown`) | 87 |
| Total employees laid off | 1,372,880 |
| Unique companies | 486 |
| Missing values across all columns | 0 |
| Duplicate rows (excluding `Record_ID`) | 0 |
| Max `Layoff_Percentage` deviation from `(Laid_Off / Workforce) × 100` | 0.000000 |
| `Workforce_Before_Layoffs` min / max | 44 / 190,711 |
| `Employees_Laid_Off` min / max | 8 / 31,376 |

## Record_Group Breakdown
- **`2020–2025`**: `813` records, `1,372,880` employees laid off, `486` unique companies, median layoff = `15.32%`
- **`2026`**: `0` records (all 23 removed by the `Not Disclosed` / `Unknown` filter)

## Logical Category Distributions
### `Layoff_Severity`
- `<10%`: 218
- `10–25%`: 379
- `25–50%`: 183
- `>50%`: 33

### `Company_Size`
- `Startup`: 233
- `Mid-size`: 299
- `Large Enterprise`: 281

### `Age_Group`
- `18–25`: 115
- `26–35`: 326
- `36–45`: 237
- `46–55`: 87
- `Above 55`: 48

## Known Data Caveats (Flagged, Not Edited)
1. **Multi-Size Companies**: `Lattice Technologies` appear in multiple years across different `Company_Size` tiers because their workforce crossed the `500` or `5,000` threshold between events.
2. **Single-Tag Attribution**: Each record attributes all `Employees_Laid_Off` to a single `Department`, `Job_Role`, and `Age_Group`. Interpret as *"layoffs in records tagged `<Department>`"* rather than exact headcount per role.
3. **Heavy Right Skew**: `Workforce_Before_Layoffs` ranges from `44` to `1,550,000` (retained max `190,711`); use `Log_Laid_Off`, medians, and IQRs alongside sums.
