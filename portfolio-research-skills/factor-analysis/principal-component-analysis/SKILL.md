# Skill: principal-component-analysis

## Purpose
Run Principal Component Analysis (PCA) on a set of equities to identify the latent risk factors driving co-movement. Quantifies how much variance each principal component explains and which assets load most heavily on each component.

## Workflow

### Step 1 — Gather inputs
Collect from the user:
- `tickers`: list of equity tickers to analyse (minimum 3)
- `lookback_period`: how far back to fetch data (e.g. `"3y"`, `"5y"`, `"10y"`)
- `n_components` (optional, default: `min(5, n_tickers)`): number of principal components to extract
- `return_frequency` (optional, default `"monthly"`): `"daily"` or `"monthly"`

### Step 2 — Run the analysis script
Execute `scripts/run_pca_analysis.py` with the collected inputs. The script:
1. Downloads price history via yfinance for the lookback period.
2. Computes returns at the requested frequency.
3. Standardises the return matrix (zero mean, unit variance per asset).
4. Runs `sklearn.decomposition.PCA` on the standardised return matrix.
5. Extracts:
   - Explained variance ratio per component
   - Component loadings (eigenvector weights per asset)
   - PC return series (project original returns onto each eigenvector)
   - Number of components needed to reach 90% cumulative explained variance
6. Prints JSON to stdout.

### Step 3 — Parse the JSON output
Key output fields:
- `explained_variance_ratio`: list of floats (% variance for each PC)
- `cumulative_explained_variance`: cumulative sum of explained variance ratios
- `component_loadings`: list of `{component_id, loadings_dict}` where loadings_dict maps ticker → signed loading
- `component_return_series`: dict of `{component_id → {date → return}}`
- `n_components_for_90pct_variance`: minimum number of PCs needed to reach 90% explained variance

### Step 4 — Visualise
Produce two charts:

**Chart 1 — Scree Plot:**
- Bar chart: X-axis = PC number, Y-axis = % variance explained
- Overlay a cumulative variance line
- Highlight the number of components needed for 90% cumulative variance

**Chart 2 — Loading Heatmap:**
- Rows = tickers, columns = PC1 … PCn
- Cell colour = loading magnitude (positive = warm, negative = cool)
- Annotate cells with loading values (rounded to 2 decimal places)

### Step 5 — Narrative
Write a plain-language interpretation covering:
1. **PC1 interpretation**: PC1 typically represents broad market beta — does the heatmap confirm this? Which assets dominate PC1?
2. **PC2+ interpretation**: Subsequent PCs represent sector tilts, style factors, or idiosyncratic themes. Describe what each component appears to capture based on the loading pattern.
3. **Dimensionality**: How many PCs are needed for 90% variance? Does this suggest the portfolio is well-diversified or highly correlated?
4. **Concentration risk**: If PC1 explains > 60% of variance, flag high systematic co-movement.
5. **Asset groupings**: Identify clusters of assets that co-move on the same PC.

## Output Format
Return:
- The scree plot
- The loading heatmap
- A table of explained variance ratios
- The narrative

## Error Handling
- If fewer than 3 tickers are requested, abort and ask for more.
- If a ticker cannot be downloaded, exclude it and warn the user.
- If after exclusions fewer than 3 tickers remain, abort.
- If the return matrix has fewer rows than columns (more assets than observations), warn that PCA results may be unreliable.
