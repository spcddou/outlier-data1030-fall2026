# Outlier — DATA1030 Group Project, Fall 2026

We study whether a state's recent unemployment history can predict its unemployment rate **three reference months ahead**.

## Repository layout

| Folder / file | Contents |
|---|---|
| `data/` | BLS raw API responses (`raw/`), the state-month panel, EDA pairs, data dictionary |
| `src/` | notebooks and scripts (run from `src/`) |
| `figures/` | all figures, saved at 400 dpi |
| `results/` | score tables, predictions, saved best model |
| `report/` | midterm report (`data1030_report_outlier.pdf`, Word) and final slides (`data1030_slides_outlier.pdf`) |
| `environment.yml` | the course `data1030` environment (identical to the course repo's `data1030.yml`) |
| `requirements.txt` | pip pins of the packages used, same versions |

## The ML pipeline

Run order (from `src/`):

1. `unemployment_linear_regression.ipynb` — **0. data collection, 1. EDA** (midterm). Writes `data/state_month_unemployment.csv`, `data/eda_pairs.csv`.
2. `regenerate_eda_figures.py` — redraws EDA figures 1–4 at 400 dpi with slide-size fonts (same plots as the midterm notebook).
3. `final_pipeline.ipynb` — **the final results**, following the course pipeline:
   - **2. Split:** time-based. Test = last 24 origin months (2022-10 to 2024-09); `TimeSeriesSplit(n_splits=5, gap=3)` on unique months of 2015-01 to 2022-06; 3-month gaps because the target is `t+3`. January–March 2020 origins are kept in training as ordinary rows, with no special handling (lecture 17: "how the model behaves with respect to outliers?"; lecture 10: "the more data the better").
   - **3. Preprocess:** `ColumnTransformer` with `OneHotEncoder` (`state_code`) and a `LagSelector` + `StandardScaler` branch for the lags, inside each pipeline. The lag set (`{0}`, `{0,1,2,3}`, `{0,1,2,3,6}`, `{0,1,2,3,6,12}`) is a hyperparameter tuned in CV for every model (lecture 10); all candidates use the same rows.
   - **4. Metric:** RMSE (also MAE, R²); persistence baseline (`t+3` = `t`).
   - **5. Models:** Ridge, KNN, random forest, XGBoost (early stopping on an inner time split, then refit with that number of trees).
   - **6. Tuning and uncertainty:** for each of 10 random states (`42*i`), grid search → best parameters → refit → test score (10 best models and 10 test scores per model). To keep runtime manageable with the lag-set dimension, the RF grid is `max_depth` {5,10,20,None} × `max_features` {0.5,1.0} and the XGBoost grid is `learning_rate` {0.01,0.03,0.1,0.3,1.0} × `max_depth` {3,6,10,30} (early stopping picks the number of trees).
   - **7. Interpretation:** permutation importance, SHAP (global and local waterfalls), impurity importance; predicted vs. actual.
4. `interpretability.ipynb` — permutation, impurity, XGBoost/Ridge importance, and SHAP on **all 1,224 test rows** (global summaries and local waterfalls); writes the extra interpretation figures used in the talk.

Main outputs: `results/uncertainty_full_pipeline.csv` (one row per model × random state, incl. the chosen lag set), `results/uncertainty_full_pipeline_summary.csv` (mean ± std), `results/test_predictions.csv`, `results/best_model_RandomForest.joblib`, `results/permutation_importance_test.csv`, `results/permutation_importance_n10_rf_xgb.csv`, `results/importance_summary.csv`, `results/local_explanations.csv`, `results/local_explanations_n3.csv`; figures `cv_scores_uncertainty.png`, `cv_scores_zoom.png`, `model_comparison_uncertainty.png`, `global_*.png` (including `global_shap_summary_xgb.png`), `local_shap_waterfall_*.png`, `predicted_vs_actual.png`, `test_rmse_by_month.png`.

Reproducibility: every random step has a fixed `random_state` (models `42*i`, permutation 42); SHAP is computed on all 1,224 test rows; the split is deterministic.

### Environment

The saved results and notebook outputs were produced on macOS 15.6 arm64, in the course environment: Python 3.14.6, numpy 2.4.6, pandas 3.0.3, scikit-learn 1.9.0, xgboost 3.2.0, shap 0.52.0, matplotlib 3.11.0 (`environment.yml`; `tabpfn` and `jupyter-ai` from the course file are not used). A Linux run with the same versions matches Ridge, KNN, and persistence exactly, and the random forest closely, but XGBoost differs slightly because of floating-point and early-stopping differences across platforms.

The saved notebook outputs, results, and figures were regenerated on 2026-12-04 on macOS 15.6 arm64 in this environment: `unemployment_linear_regression.ipynb`, `final_pipeline.ipynb`, then `interpretability.ipynb` were run end to end in that order. The numbers in the slides match this run. The midterm notebook reports 86.1% of test predictions within 0.5 points (5,139 of 5,967 rows, rounding the difference to one decimal); the original midterm report PDF is kept as submitted and says 86.0%.

```bash
conda env create -f environment.yml && conda activate data1030
cd src
python regenerate_eda_figures.py
jupyter nbconvert --to notebook --execute --inplace final_pipeline.ipynb
jupyter nbconvert --to notebook --execute --inplace interpretability.ipynb
```

## What we have done (midterm)

Start with [the main notebook](src/unemployment_linear_regression.ipynb). It includes code, saved results, and four inline EDA plots.

- English midterm report: [PDF](report/data1030_report_outlier.pdf) · [Word](report/data1030_report_outlier.docx)
- Final presentation slides: [PDF](report/data1030_slides_outlier.pdf)
- [Data dictionary](data/data_dictionary.md): column definitions, units, and all 51 area codes for the source panel and EDA pairs.
- [Report figures](figures/): `figure_1`–`figure_4` are the EDA images embedded in the midterm report (now redrawn at 400 dpi by `src/regenerate_eda_figures.py`).

- **Collection:** six BLS Public Data API requests for seasonally adjusted monthly unemployment rates, covering 50 states + DC, January 2014–December 2024 (6,732 state-month observations).
- **Preparation:** check monthly coverage, duplicates, and valid rates; align monthly dates within each state and pair current rates with actual rates three months later (5,967 complete pairs, 5 columns).
- **Scope:** API collection, data checks, and EDA of panel time-series data. No train/test split, model fitting, prediction, or benchmark evaluation is performed in this midterm notebook.
- **EDA:** how rates change over time and across states; how current rates relate to rates three months later; how future-rate distributions differ across calendar periods; and how autocorrelation changes with monthly lag. Figure 4 covers January 2015–December 2024 for all 50 states and DC, showing each area separately and the median across areas at each lag.

BLS historical values are revised. We have not reconstructed original release vintages, and the full 2015–2024 period has already been explored. Month `t` is generally released in the following month. These are descriptive EDA results, not verified real-time forecasts. Future modeling will use time-ordered validation.

## Run with the data1030 environment

1. Clone the repository (or run `git pull` inside an existing clone):

   ```bash
   git clone https://github.com/spcddou/outlier-data1030-fall2026.git
   cd outlier-data1030-fall2026
   ```

2. Use your existing course environment:

   ```bash
   conda activate data1030
   python -c "import sys; print(sys.executable); print(sys.prefix)"
   ```

   Both paths should point to `data1030`. If you do not have the environment yet, create it from the repository root with `conda env create -f environment.yml`, then activate it.

3. Register the kernel if it is not listed:

   ```bash
   python -m ipykernel install --user --name data1030 --display-name "Python (data1030)"
   ```

4. Launch Jupyter **from `src/`**, because the notebook checks its working directory and uses the sibling `data/` folder for input/output:

   ```bash
   cd src
   python -m jupyter notebook unemployment_linear_regression.ipynb
   ```

5. Select **Python (data1030)** and run all cells from top to bottom. In VS Code, open the notebook, select that same kernel, and ensure the working directory is `src/`. The first cell checks the environment and directory.

The midterm notebook was recorded with Python 3.14.6, NumPy 2.4.6, pandas 3.0.3, and matplotlib 3.11.0 — the course environment in `environment.yml`.

### Data and outputs

- No API key is required. The included cache allows offline reruns. If the cache is absent, the notebook needs internet access and sends six requests to the [BLS API](https://www.bls.gov/developers/api_signature.htm).
- The notebook saves responses to `data/raw/batch_01.json` through `batch_06.json` and reuses them on later runs.
- It writes `state_month_unemployment.csv` and `eda_pairs.csv` inside `data/`. Plots display inline with `plt.show()`.
- Raw API responses are included in the repository and reused by the notebook to ensure reproducibility when the BLS API is temporarily unavailable. Generated CSV files may be recreated by running the notebook.

## Join the repository

Anyone can read or clone this public repository. To push changes, teammates need collaborator access:

1. Send your GitHub username to the repository owner, **spcddou**.
2. The owner opens [Settings → Collaborators](https://github.com/spcddou/outlier-data1030-fall2026/settings/access), clicks **Add people**, selects your account, and sends an invitation.
3. Accept the invitation through GitHub or the invitation email. Cloning alone does not grant write access.

See [GitHub's collaborator instructions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).

For contributions, pull the latest `main`, work on your own branch, and open a pull request so teammates can review changes. Coordinate before editing the same notebook, and stage only the files you intend to share.

## Sources and license

- [BLS Local Area Unemployment Statistics](https://www.bls.gov/lau/)
- [BLS API documentation](https://www.bls.gov/developers/api_signature.htm)
- [BLS methods and revisions](https://www.bls.gov/news.release/laus.tn.htm)

OpenAI ChatGPT was used to review and revise portions of the report, including grammar, wording, reasoning, references, and formatting. It was also used to suggest possible next steps for the analysis and troubleshoot HTTP 503 errors encountered while using GitHub and JupyterLab. The relevant AI interaction records are provided in Appendix B of the report.
