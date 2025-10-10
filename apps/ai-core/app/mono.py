# Data Science Auto Analysis App (No LLM / No Chat)
# -----------------------------------------------
# Upload a dataset and get instant profiling and interactive charts.

import os
from pathlib import Path
import json
import warnings

import streamlit as st
import pandas as pd
import plotly.express as px
import io

warnings.filterwarnings("ignore", category=DeprecationWarning)

# ---------------------------
# Page Config
# ---------------------------
TITLE = "Data Agent"
st.set_page_config(page_title=TITLE, page_icon="📊", layout="wide")
st.title("📊 " + TITLE)

# --- Session state init for persistence across reruns ---
if "viz" not in st.session_state:
    st.session_state["viz"] = {"fig": None, "params": None}
if "modeling" not in st.session_state:
    st.session_state["modeling"] = None

# st.markdown(
#     """
# Upload a CSV or Excel file to automatically view dataset profiling and
# interactive charts. Use the options panel to customize your visualization.
# """
# )

# ---------------------------
# Helpers
# ---------------------------
def profile_dataframe(df: pd.DataFrame) -> dict:
    """Quickly profile dataset to guide analysis and avoid mistakes."""
    try:
        profile = {
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.astype(str).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "n_unique": {col: int(df[col].nunique(dropna=True)) for col in df.columns},
            "shape": {"rows": int(df.shape[0]), "cols": int(df.shape[1])},
            # Duplicates summary
            "duplicates_rows": int(df.duplicated().sum()),
            "duplicates_pct": float(df.duplicated().mean()),
        }
    except Exception as e:
        profile = {"error": str(e)}
    return profile


def coerce_unhashables(df: pd.DataFrame) -> pd.DataFrame:
    """Coerce dict/list/set cells to strings so groupby/plotting won't fail."""
    def make_hashable_cell(x):
        if isinstance(x, (dict, list, set)):
            try:
                return json.dumps(x, sort_keys=True, default=str)
            except Exception:
                return str(x)
        return x

    df2 = df.copy()
    for col in df2.columns:
        try:
            if df2[col].apply(lambda v: isinstance(v, (dict, list, set))).any():
                df2[col] = df2[col].apply(make_hashable_cell)
        except Exception:
            df2[col] = df2[col].astype(str)
    return df2


def _robust_read_table(uploaded_file) -> pd.DataFrame:
    """Read CSV/TSV/TXT with robust encoding and delimiter detection.
    Tries common encodings; falls back to replacement decode; detects delimiter automatically.
    """
    raw = uploaded_file.getvalue() if hasattr(uploaded_file, "getvalue") else uploaded_file.read()
    # Try a list of encodings first (strict)
    encodings = [
        "utf-8",
        "utf-8-sig",
        "cp1252",
        "latin1",
        "iso-8859-1",
        "utf-16",
        "utf-16le",
        "utf-16be",
    ]
    last_err = None
    for enc in encodings:
        try:
            text = raw.decode(enc)
            # Let pandas sniff the delimiter (python engine); low_memory not supported with this engine
            return pd.read_csv(io.StringIO(text), sep=None, engine="python")
        except Exception as e:
            last_err = e
            continue
    # If all failed, decode with replacement and try again
    try:
        text = raw.decode("latin1", errors="replace")
        # Try auto-sep first, then explicit tab
        try:
            return pd.read_csv(io.StringIO(text), sep=None, engine="python")
        except Exception:
            return pd.read_csv(io.StringIO(text), sep="\t", engine="python")
    except Exception:
        # Re-raise the last strict error to inform the user
        raise last_err if last_err else RuntimeError("Failed to decode the uploaded text file.")


def add_datetime_features(df: pd.DataFrame, min_parse_ratio: float = 0.8) -> tuple[pd.DataFrame, dict]:
    """Detect datetime-like columns and add common features.
    Returns (df_with_features, summary) where summary maps original date col -> list of created feature names.
    """
    created: dict[str, list[str]] = {}
    out = df.copy()
    for col in list(out.columns):
        ser = out[col]
        dt_ser = None
        try:
            if pd.api.types.is_datetime64_any_dtype(ser):
                dt_ser = ser
            else:
                if pd.api.types.is_string_dtype(ser) or pd.api.types.is_object_dtype(ser):
                    parsed = pd.to_datetime(ser, errors="coerce", infer_datetime_format=True)
                    parse_ratio = float(parsed.notna().mean()) if len(parsed) else 0.0
                    if parse_ratio >= min_parse_ratio:
                        dt_ser = parsed
        except Exception:
            dt_ser = None
        if dt_ser is None:
            continue
        # Avoid duplicating if features already exist
        feats = []
        base = col
        year_name = f"{base}_year"
        month_name = f"{base}_month"
        dow_name = f"{base}_dow"
        weekend_name = f"{base}_is_weekend"
        try:
            if year_name not in out.columns:
                out[year_name] = dt_ser.dt.year.astype(float)
                feats.append(year_name)
            if month_name not in out.columns:
                out[month_name] = dt_ser.dt.month.astype(float)
                feats.append(month_name)
            if dow_name not in out.columns:
                out[dow_name] = dt_ser.dt.dayofweek.astype(float)
                feats.append(dow_name)
            if weekend_name not in out.columns:
                out[weekend_name] = dt_ser.dt.dayofweek.isin([5, 6]).astype(int).astype(float)
                feats.append(weekend_name)
            if feats:
                created[col] = feats
        except Exception:
            # Skip problematic columns silently
            continue
    return out, created


# def auto_fallback_chart(df: pd.DataFrame, top_k: int = 20):
#     """
#     Produce a meaningful chart using a more robust set of heuristics.
#     """
#     try:
#         import plotly.express as px
#         import pandas as pd

#         # --- 1. Refined Role Identification ---
        
#         # Identify potential identifiers to exclude from axes
#         ids = {c for c in df.columns if 'id' in c.lower() or df[c].nunique() > 0.9 * len(df)}

#         # Identify continuous numeric columns (high cardinality)
#         continuous_numeric = {
#             c for c, t in df.dtypes.items() 
#             if pd.api.types.is_numeric_dtype(t) and c not in ids and df[c].nunique() > 20
#         }
        
#         # Identify categorical columns (strings or low-cardinality numerics)
#         categorical = {
#             c for c, t in df.dtypes.items()
#             if (pd.api.types.is_string_dtype(t) or (pd.api.types.is_numeric_dtype(t) and df[c].nunique() <= 20)) 
#             and c not in ids
#         }
        
#         # Identify date columns
#         dates = {c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])}

#         # Make them lists to select the first element easily
#         continuous_numeric = sorted(list(continuous_numeric))
#         categorical = sorted(list(categorical))
#         dates = sorted(list(dates))

#         # --- 2. Upgraded Charting Rules ---

#         # Rule 1: Scatter Plot (2 continuous numerics) - BEST for the case in your screenshot
#         if len(continuous_numeric) >= 2:
#             x_ax, y_ax = continuous_numeric[0], continuous_numeric[1]
#             title = f"Relationship between {y_ax} and {x_ax}"
#             return px.scatter(df, x=x_ax, y=y_ax, title=title, trendline="ols")

#         # Rule 2: Time Series (Date + continuous numeric)
#         if dates and continuous_numeric:
#             x_ax, y_ax = dates[0], continuous_numeric[0]
#             title = f"Time Series of {y_ax} over {x_ax}"
#             return px.line(df, x=x_ax, y=y_ax, title=title)

#         # Rule 3: Bar Chart (Categorical + continuous numeric)
#         if categorical and continuous_numeric:
#             x_ax, y_ax = categorical[0], continuous_numeric[0]
#             agg_df = df.groupby(x_ax)[y_ax].mean().reset_index().sort_values(by=y_ax, ascending=False).head(top_k)
#             title = f"Average {y_ax} by {x_ax}"
#             return px.bar(agg_df, x=x_ax, y=y_ax, title=title)

#         # Rule 4: Count Plot (Categorical only)
#         if categorical:
#             x_ax = categorical[0]
#             counts = df[x_ax].value_counts().reset_index().head(top_k)
#             counts.columns = [x_ax, 'count']
#             title = f"Distribution of {x_ax}"
#             return px.bar(counts, x=x_ax, y='count', title=title)

#         # Rule 5: Histogram (Continuous numeric only)
#         if continuous_numeric:
#             x_ax = continuous_numeric[0]
#             title = f"Distribution of {x_ax}"
#             return px.histogram(df, x_ax, title=title)
            
#     except Exception:
#         return None
        
#     return None
# ---------------------------
# File Upload and Processing
# ---------------------------

st.markdown(
    """
Upload a file to begin. Supported formats: CSV (.csv) and Excel (.xlsx, .xls).
"""
)

uploaded_file = st.file_uploader("Choose a CSV/TSV or Excel file", type=["csv", "tsv", "txt", "xlsx", "xls"])
if not uploaded_file:
    st.info("Please upload a CSV or Excel file to get started.")
    st.stop()

# Load DataFrame (robust for text files)
name_lower = uploaded_file.name.lower()
if name_lower.endswith((".xlsx", ".xls")):
    df = pd.read_excel(uploaded_file)
else:
    df = _robust_read_table(uploaded_file)

# Normalize for safer operations/plots
df = coerce_unhashables(df)

# # Immediately after the profile expander
# st.subheader("🕵️ Agent's Data Quality Check")
# profile = profile_dataframe(df)

# # High missing (>30%)
# try:
#     rows = max(1, profile.get("shape", {}).get("rows", len(df)))
#     mv = profile.get("missing_values", {})
#     high_missing_cols = [col for col, count in mv.items() if rows and (count / rows) > 0.30]
#     if high_missing_cols:
#         st.warning(f"⚠️ High Missing Values: {high_missing_cols} have >30% missing. This may impact model performance.")
# except Exception:
#     pass

# # High-cardinality categoricals (>50 unique)
# try:
#     nuniq = profile.get("n_unique", {})
#     high_cardinality_cols = [
#         col for col, nunique in nuniq.items()
#         if nunique is not None and nunique > 50 and str(df[col].dtype) == "object"
#     ]
#     if high_cardinality_cols:
#         st.info(f"ℹ️ High Cardinality: {high_cardinality_cols} have many unique values. One-Hot Encoding may expand features.")
# except Exception:
#     pass


# Preview + Profile
st.subheader("Data Preview")
st.dataframe(df.head())

with st.expander("Data Profile", expanded=False):
    st.json(profile_dataframe(df))

# Gentle banner about duplicates right after profile
try:
    dup_cnt = int(df.duplicated().sum())
    if dup_cnt > 0:
        st.warning(f"⚠️ Found {dup_cnt} duplicate rows. Use 'Drop duplicate rows' in Data Cleaning to remove them.")
except Exception:
    pass

# ---------------------------
# Data Cleaning 
# ---------------------------
with st.expander("Data Cleaning", expanded=False):
    drop_dupes = st.checkbox("Drop duplicate rows", value=True)
    fill_missing = st.checkbox("Replace missing values (numeric→median, categorical→mode)", value=True)
    enable_drop_high_missing = st.checkbox("Drop columns with high missingness", value=False)
    high_missing_thresh = st.slider("High-missing column drop threshold", 0.5, 0.95, 0.70, 0.05)

    if st.button("Apply Data Cleaning", use_container_width=True):
        try:
            before_rows, before_cols = df.shape
            cols_dropped = []
            if enable_drop_high_missing:
                frac_missing = df.isna().mean()
                cols_to_drop = frac_missing[frac_missing > high_missing_thresh].index.tolist()
                if cols_to_drop:
                    df = df.drop(columns=cols_to_drop)
                    cols_dropped = cols_to_drop
            if drop_dupes:
                df = df.drop_duplicates(ignore_index=True)
            if fill_missing:
                for c in df.columns:
                    try:
                        if pd.api.types.is_numeric_dtype(df[c]):
                            med = df[c].median()
                            df[c] = df[c].fillna(med)
                        else:
                            mode_vals = df[c].mode(dropna=True)
                            if len(mode_vals) > 0:
                                df[c] = df[c].fillna(mode_vals.iloc[0])
                            else:
                                df[c] = df[c].fillna("")
                    except Exception:
                        df[c] = df[c].fillna("")
            after_rows, after_cols = df.shape
            msg = f"Cleaned: {before_rows}x{before_cols} → {after_rows}x{after_cols}."
            if cols_dropped:
                msg += f" Dropped columns: {cols_dropped}"
            st.success(msg)
            # Offer download of the cleaned dataset
            try:
                cleaned_csv = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇️ Download cleaned dataset (CSV)",
                    data=cleaned_csv,
                    file_name="cleaned_dataset.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            except Exception:
                pass
        except Exception as e:
            st.warning(f"Data cleaning failed: {e}")


# ---------------------------
# Auto Visualization
# ---------------------------

# st.subheader("Data Science Agent")


# # Default quick chart
# default_fig = auto_fallback_chart(df, top_k=5)
# if default_fig is not None:
#     st.plotly_chart(default_fig, use_container_width=True)
# else:
#     st.info("Could not infer a default chart from this dataset.")

# Options panel for custom chart
with st.expander("Visualization", expanded=False):
    chart_type = st.selectbox("Chart type", ["Bar", "Line", "Scatter", "Histogram", "Pie"], index=0)
    cols = list(df.columns)
    x = st.selectbox("X", cols, index=0)
    y = st.selectbox("Y (for Bar/Line/Scatter/Pie)", [None] + cols, index=0)
    color = st.selectbox("Color (optional)", [None] + cols, index=0)
    agg = st.selectbox("Aggregation", ["sum", "mean", "count"], index=0)
    top_k = st.number_input("Top-K (categorical)", min_value=1, max_value=50, value=5)
    render_btn = st.button("Render chart")

if render_btn:
    try:
        df2 = df.copy()
        fig = None
        if chart_type in ["Bar", "Line"] and y is not None:
            # If x is categorical and y numeric, aggregate
            if pd.api.types.is_string_dtype(df2[x].dtype) or isinstance(df2[x].dtype, pd.CategoricalDtype):
                if agg == "sum":
                    agg_df = df2.groupby(x, dropna=False)[y].sum().reset_index()
                elif agg == "mean":
                    agg_df = df2.groupby(x, dropna=False)[y].mean().reset_index()
                else:
                    agg_df = df2.groupby(x, dropna=False)[y].count().reset_index()
                agg_df = agg_df.sort_values(y, ascending=False).head(int(top_k))
                if chart_type == "Bar":
                    fig = px.bar(agg_df, x=x, y=y, color=color if color in agg_df.columns else None)
                else:
                    fig = px.line(agg_df, x=x, y=y, color=color if color in agg_df.columns else None)
            else:
                # Assume timeseries or numeric x
                if chart_type == "Bar":
                    fig = px.bar(df2, x=x, y=y, color=color if color else None)
                else:
                    fig = px.line(df2, x=x, y=y, color=color if color else None)
        elif chart_type == "Scatter" and y is not None:
            fig = px.scatter(df2, x=x, y=y, color=color if color else None)
        elif chart_type == "Histogram":
            fig = px.histogram(df2, x=x, color=color if color else None)
        elif chart_type == "Pie":
            # If Y provided and numeric, aggregate by X using selected agg; else use counts
            if y is not None and pd.api.types.is_numeric_dtype(df2[y]):
                # Ensure X is treated as categorical for grouping when appropriate
                if pd.api.types.is_string_dtype(df2[x].dtype) or isinstance(df2[x].dtype, pd.CategoricalDtype):
                    if agg == "sum":
                        agg_df = df2.groupby(x, dropna=False)[y].sum().reset_index()
                    elif agg == "mean":
                        agg_df = df2.groupby(x, dropna=False)[y].mean().reset_index()
                    else:
                        agg_df = df2.groupby(x, dropna=False)[y].count().reset_index()
                    agg_df = agg_df.sort_values(y, ascending=False).head(int(top_k))
                    fig = px.pie(agg_df, names=x, values=y)
                else:
                    # If X is not categorical-like, fallback to counts
                    vc = df2[x].astype(str).value_counts(dropna=False).reset_index()
                    vc.columns = [x, "count"]
                    vc = vc.head(int(top_k))
                    fig = px.pie(vc, names=x, values="count")
            else:
                vc = df2[x].astype(str).value_counts(dropna=False).reset_index()
                vc.columns = [x, "count"]
                vc = vc.head(int(top_k))
                fig = px.pie(vc, names=x, values="count")

        if fig is not None:
            # Persist last rendered chart
            st.session_state["viz"] = {
                "fig": fig,
                "params": {
                    "chart_type": chart_type, "x": x, "y": y, "color": color,
                    "agg": agg, "top_k": int(top_k)
                }
            }
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Could not build chart with the selected options.")
    except Exception as e:
        st.warning(f"Chart rendering failed: {e}")

# If no new render, show the last chart (if any)
if not render_btn and st.session_state.get("viz", {}).get("fig") is not None:
    st.plotly_chart(st.session_state["viz"]["fig"], use_container_width=True)



# ---------------------------
# Modeling (Agent, no LLM)
# ---------------------------

st.subheader("🕵️ Predictive Modeling Agent")

# Automatic smart feature engineering: datetime extraction
try:
    df, dt_created = add_datetime_features(df)
    if dt_created:
        # Flatten summary for display
        created_list = [f"{col}: {feats}" for col, feats in dt_created.items()]
        st.info("Added datetime features → " + "; ".join(created_list))
except Exception:
    pass


with st.expander("Modeling Tasks", expanded=False):
    target_col = st.selectbox("1. Select your target column to predict", [None] + list(df.columns), index=0)
    
    col1, col2 = st.columns(2)
    with col1:
        problem_override = st.selectbox("2. Select problem type (or leave as auto)", ["auto", "classification", "regression"], index=0)
    with col2:
        test_size = st.slider("3. Set test set size", min_value=0.1, max_value=0.5, value=0.2, step=0.05)

    st.markdown("---")
    st.markdown("**Advanced Options (Optional)**")
    
    col3, col4 = st.columns(2)
    with col3:
        scale_numeric = st.checkbox("Standardize numeric features", value=True)
        leakage_scan = st.checkbox("Scan & drop leaky features", value=True)
        auto_regularize = st.checkbox("Auto-regularize if overfitting", value=True)
        do_cv = st.checkbox("Compute 5-Fold Cross-Validation Score", value=False)
        
        reg_gap_thresh = st.slider("Overfitting gap threshold", min_value=0.01, max_value=0.30, value=0.05, step=0.01)
    with col4:
        time_split = st.checkbox("Use time-based split (for time series data)", value=False)
        date_col = None
        if time_split:
            date_candidates = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c]) or 'date' in c.lower()]
            date_col = st.selectbox("Select your datetime column", date_candidates or [None])
    
    train_btn = st.button("🚀 Run Automated Modeling Pipeline", use_container_width=True)

def _detect_problem_type(series: pd.Series) -> str:
    """Quickly determine the problem type."""
    # If the dtype is explicitly object/category, it's classification
    if series.dtype == 'object' or isinstance(series.dtype, pd.CategoricalDtype):
        return "classification"
    
    nunique = series.nunique(dropna=True)
    
    # FIX: Check for generic numeric types (int AND float).
    # If it's numeric but has very few unique values (like 0/1), it's likely classification.
    if pd.api.types.is_numeric_dtype(series):
        if nunique <= 20:
             # This is a heuristic: low-cardinality numbers could be categories (e.g., star rating 1-5)
             # but for 'price', it's better to default to regression. Let's make the threshold lower for auto-classification.
             if nunique <= 5: # A tighter threshold like 5 is safer for auto-classification
                 return "classification"
             return "regression" # Default to regression for numbers with > 5 unique values
        else:
            return "regression" # High cardinality numbers are always regression
            
    return "regression" # Fallback

def _build_modeling_pipeline(problem: str, model_name: str, numeric_feats, categorical_feats, scale_numeric: bool):
    try:
        from sklearn.compose import ColumnTransformer
        from sklearn.pipeline import Pipeline
        from sklearn.impute import SimpleImputer
        from sklearn.preprocessing import OneHotEncoder, StandardScaler
        from sklearn.linear_model import LogisticRegression, LinearRegression
        from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
        # Optional XGBoost (lazy import)
        try:
            from xgboost import XGBClassifier, XGBRegressor  # type: ignore
        except Exception:
            XGBClassifier = None  # type: ignore
            XGBRegressor = None  # type: ignore
    except Exception as e:
        st.error("Missing scikit-learn. Please install: pip install scikit-learn joblib")
        raise

    num_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        num_steps.append(("scaler", StandardScaler(with_mean=False)))

    pre = ColumnTransformer(
        transformers=[
            ("num", Pipeline(steps=num_steps), numeric_feats),
            ("cat", Pipeline(steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("ohe", OneHotEncoder(handle_unknown="ignore")),
            ]), categorical_feats),
        ],
        remainder="drop",
    )

    if problem == "classification":
        if model_name == "LogisticRegression":
            model = LogisticRegression(max_iter=200, n_jobs=None)
        elif model_name == "RandomForestClassifier":
            model = RandomForestClassifier(n_estimators=200, random_state=42)
        elif model_name == "XGBoostClassifier":
            if XGBClassifier is not None:
                model = XGBClassifier(
                    n_estimators=300,
                    learning_rate=0.1,
                    max_depth=6,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    random_state=42,
                    n_jobs=-1,
                    tree_method="hist",
                    eval_metric="logloss",
                )
            else:
                st.error("XGBoost is not installed. Run: pip install xgboost")
                raise RuntimeError("XGBoost not available")
        else:
            model = RandomForestClassifier(n_estimators=200, random_state=42)
    else:
        if model_name == "LinearRegression":
            model = LinearRegression()
        elif model_name == "RandomForestRegressor":
            model = RandomForestRegressor(n_estimators=200, random_state=42)
        elif model_name == "XGBoostRegressor":
            if XGBRegressor is not None:
                model = XGBRegressor(
                    n_estimators=300,
                    learning_rate=0.1,
                    max_depth=6,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    random_state=42,
                    n_jobs=-1,
                    tree_method="hist",
                    objective="reg:squarederror",
                )
            else:
                st.error("XGBoost is not installed. Run: pip install xgboost")
                raise RuntimeError("XGBoost not available")
        else:
            model = RandomForestRegressor(n_estimators=200, random_state=42)

    pipe = Pipeline(steps=[("pre", pre), ("model", model)])
    return pipe

def _train_evaluate_model(df: pd.DataFrame, target_col: str, problem: str, model_name: str, test_size: float, scale_numeric: bool, do_cv: bool=False, time_split: bool=False, date_col: str|None=None, leakage_scan: bool=True, xgb_early_stopping: bool=True, auto_regularize: bool=True, reg_gap_thresh: float=0.05):
    try:
        from sklearn.model_selection import train_test_split, cross_val_score
        from sklearn.metrics import (
            accuracy_score, f1_score, confusion_matrix, roc_curve, auc,
            mean_absolute_error, mean_squared_error, r2_score,
        )
        from sklearn.preprocessing import LabelEncoder
        from sklearn.linear_model import RidgeCV, LogisticRegressionCV
        import numpy as np
        import io
        import joblib
        import plotly.express as px
    except Exception:
        st.error("Missing dependencies. Please install: pip install scikit-learn joblib numpy")
        raise

    X = df.drop(columns=[target_col])
    y_raw = df[target_col]

    # Optional leakage scan: drop features that are duplicates or near-perfectly correlated with target
    if leakage_scan:
        try:
            # Drop exact duplicates of target
            dup_cols = [c for c in X.columns if X[c].equals(y_raw)]
            if dup_cols:
                st.warning(f"Dropping duplicate target columns (possible leakage): {dup_cols}")
                X = X.drop(columns=dup_cols)
            # High correlation for numeric features (safe computation)
            num_X = X.select_dtypes(include=[np.number])
            if not num_X.empty and pd.api.types.is_numeric_dtype(y_raw):
                def _safe_corr(col: pd.Series) -> float:
                    x = col.fillna(col.median())
                    y = y_raw.fillna(y_raw.median())
                    # Skip if either vector is constant
                    if float(np.nanstd(x)) == 0.0 or float(np.nanstd(y)) == 0.0:
                        return float('nan')
                    with np.errstate(invalid='ignore', divide='ignore'):
                        try:
                            return float(np.corrcoef(x, y)[0, 1])
                        except Exception:
                            return float('nan')
                corrs = num_X.apply(_safe_corr)
                high_corr = [c for c, r in corrs.items() if pd.notnull(r) and abs(r) > 0.995]
                if high_corr:
                    st.warning(f"Dropping highly correlated with target (>|0.995|): {high_corr}")
                    X = X.drop(columns=high_corr)
        except Exception:
            pass

    # Feature lists
    numeric_feats = [c for c, t in X.dtypes.items() if pd.api.types.is_numeric_dtype(t)]
    categorical_feats = [
        c for c, t in X.dtypes.items()
        if pd.api.types.is_string_dtype(t) or isinstance(t, pd.CategoricalDtype)
    ]

    pipe = _build_modeling_pipeline(problem, model_name, numeric_feats, categorical_feats, scale_numeric)

    # Encode classification targets to 0..K-1 for compatibility
    le = None
    if problem == "classification":
        le = LabelEncoder()
        # Keep original labels separately
        y_enc = le.fit_transform(y_raw)
        y_for_split = y_enc
    else:
        y_for_split = y_raw

    # Split: time-based or random
    if time_split and date_col and date_col in df.columns:
        try:
            order = pd.to_datetime(df[date_col], errors="coerce")
            order_idx = order.sort_values().index
            cutoff = int(len(order_idx) * (1 - test_size))
            train_idx = order_idx[:cutoff]
            test_idx = order_idx[cutoff:]
            X_train, X_test = X.loc[train_idx], X.loc[test_idx]
            y_train, y_test = (pd.Series(y_for_split).loc[train_idx].to_numpy(), pd.Series(y_for_split).loc[test_idx].to_numpy())
        except Exception:
            # fallback to random split if anything fails
            X_train, X_test, y_train, y_test = train_test_split(
                X, y_for_split, test_size=test_size, random_state=42,
                stratify=y_for_split if problem=="classification" and (len(np.unique(y_for_split))>1) else None,
            )
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_for_split, test_size=test_size, random_state=42,
            stratify=y_for_split if problem=="classification" and (len(np.unique(y_for_split))>1) else None,
        )

    # Fit (with optional early stopping for XGBoost)
    do_xgb_es = xgb_early_stopping and (model_name in ["XGBoostClassifier", "XGBoostRegressor"]) and 'XGB' in type(pipe.named_steps["model"]).__name__
    if do_xgb_es:
        try:
            # small validation split from training set
            X_tr, X_val, y_tr, y_val = train_test_split(
                X_train, y_train, test_size=0.1, random_state=42,
                stratify=y_train if problem=="classification" and (len(np.unique(y_train))>1) else None,
            )
            model = pipe.named_steps["model"]
            pre = pipe.named_steps["pre"]
            # Fit preprocessor on X_tr and transform
            X_tr_p = pre.fit_transform(X_tr)
            X_val_p = pre.transform(X_val)
            X_test_p = pre.transform(X_test)
            # Fit XGB with early stopping
            model.set_params(early_stopping_rounds=50, verbose=False)
            if problem == "classification" and hasattr(model, "eval_metric") and model.eval_metric is None:
                model.set_params(eval_metric="logloss")
            model.fit(X_tr_p, y_tr, eval_set=[(X_val_p, y_val)])
            # Build a new pipeline with fitted pre + model
            from sklearn.pipeline import Pipeline
            pipe = Pipeline(steps=[("pre", pre), ("model", model)])
        except Exception:
            pipe.fit(X_train, y_train)
    else:
        pipe.fit(X_train, y_train)

    y_pred = pipe.predict(X_test)

    results = {"problem": problem, "model": model_name}
    figs = {}

    if problem == "classification":
        # Metrics
        results["accuracy"] = float(accuracy_score(y_test, y_pred))
        try:
            results["f1_macro"] = float(f1_score(y_test, y_pred, average="macro"))
        except Exception:
            pass

        # Confusion matrix
        try:
            cm = confusion_matrix(y_test, y_pred)
            figs["confusion_matrix"] = px.imshow(cm, text_auto=True, color_continuous_scale="Blues", title="Confusion Matrix")
        except Exception:
            pass

        # ROC (binary)
        try:
            if len(np.unique(y_test)) == 2:
                if hasattr(pipe.named_steps["model"], "predict_proba"):
                    y_prob = pipe.predict_proba(X_test)[:,1]
                    fpr, tpr, _ = roc_curve(y_test, y_prob)
                    roc_auc = auc(fpr, tpr)
                    roc_df = pd.DataFrame({"fpr": fpr, "tpr": tpr})
                    figs["roc"] = px.line(roc_df, x="fpr", y="tpr", title=f"ROC AUC = {roc_auc:.3f}")
        except Exception:
            pass

    else:
        # Regression metrics
        results["mae"] = float(mean_absolute_error(y_test, y_pred))
        results["rmse"] = float(np.sqrt(mean_squared_error(y_test, y_pred)))
        results["r2"] = float(r2_score(y_test, y_pred))

        # Residuals plot
        try:
            resid_df = pd.DataFrame({"y_true": y_test, "y_pred": y_pred})
            resid_df["residuals"] = resid_df["y_true"] - resid_df["y_pred"]
            figs["residuals"] = px.scatter(resid_df, x="y_pred", y="residuals", title="Residuals vs Predicted")
        except Exception:
            pass

    # Feature importances for RandomForest
    try:
        from sklearn.preprocessing import OneHotEncoder
        model = pipe.named_steps["model"]
        pre = pipe.named_steps["pre"]
        if hasattr(model, "feature_importances_"):
            # Build feature names after preprocessing
            feature_names = []
            # Numeric passthrough features
            feature_names.extend(numeric_feats)
            # OHE feature names
            ohe: OneHotEncoder = pre.named_transformers_["cat"].named_steps["ohe"]
            ohe_names = list(ohe.get_feature_names_out(categorical_feats))
            feature_names.extend(ohe_names)
            importances = model.feature_importances_
            fi_df = pd.DataFrame({"feature": feature_names[:len(importances)], "importance": importances})
            fi_df = fi_df.sort_values("importance", ascending=False).head(20)
            figs["feature_importance"] = px.bar(fi_df, x="importance", y="feature", orientation="h", title="Top Feature Importances")
    except Exception:
        pass

    # Downloads
    try:
        import io, joblib
        model_buf = io.BytesIO()
        joblib.dump(pipe, model_buf)
        model_buf.seek(0)
        # Build predictions DataFrame with original labels when classification
        if problem == "classification" and le is not None:
            y_true_disp = le.inverse_transform(y_test)
            y_pred_disp = le.inverse_transform(y_pred)
        else:
            y_true_disp = y_test
            y_pred_disp = y_pred
        preds_df = pd.DataFrame({"y_true": y_true_disp})
        preds_df["y_pred"] = y_pred_disp
    except Exception:
        model_buf = None
        preds_df = None

    # Overfitting detection (train vs test gap)
    try:
        train_pred = pipe.predict(X_train)
        if problem == "regression":
            r2_tr = r2_score(y_train, train_pred)
            gap = r2_tr - results.get("r2", 0.0)
            results["r2_train"] = float(r2_tr)
            results["overfitting_gap"] = float(gap)
        else:
            acc_tr = accuracy_score(y_train, train_pred)
            gap = acc_tr - results.get("accuracy", 0.0)
            results["train_accuracy"] = float(acc_tr)
            results["overfitting_gap"] = float(gap)
    except Exception:
        pass

    # Auto-regularization pass: if gap exceeds threshold, refit with stronger regularization
    try:
        gap_val = float(results.get("overfitting_gap", 0.0))
        if auto_regularize and gap_val > reg_gap_thresh:
            # Keep the pre-regularization gap for messaging
            results["overfitting_gap_before"] = gap_val
            pre = pipe.named_steps.get("pre")
            from sklearn.pipeline import Pipeline as SkPipeline
            if problem == "regression" and model_name == "LinearRegression":
                # RidgeCV for better generalization
                ridge = RidgeCV(alphas=[0.1, 1.0, 10.0, 100.0])
                pipe = SkPipeline(steps=[("pre", pre), ("model", ridge)])
                pipe.fit(X_train, y_train)
                results["model"] = "RidgeCV"
                results["regularized"] = True
                try:
                    results["reg_alpha"] = float(getattr(ridge, "alpha_", None))
                except Exception:
                    pass
            elif problem == "classification" and model_name == "LogisticRegression":
                # LogisticRegressionCV tunes C across folds
                lrcv = LogisticRegressionCV(cv=5, max_iter=500, n_jobs=-1)
                pipe = SkPipeline(steps=[("pre", pre), ("model", lrcv)])
                pipe.fit(X_train, y_train)
                results["model"] = "LogisticRegressionCV"
                results["regularized"] = True
                try:
                    results["reg_C"] = float(np.mean(lrcv.C_)) if hasattr(lrcv, "C_") else None
                except Exception:
                    pass
            elif model_name in ["RandomForestRegressor", "RandomForestClassifier"] and 'RandomForest' in type(pipe.named_steps["model"]).__name__:
                # Refit RandomForest with stronger regularization
                rf = pipe.named_steps["model"]
                rf_params = {
                    "n_estimators": max(getattr(rf, "n_estimators", 200), 200),
                    "max_depth": 10,  # limit tree depth
                    "min_samples_leaf": 5,
                    "min_samples_split": 10,
                    "max_features": "sqrt" if problem == "classification" else "sqrt",
                    "bootstrap": True,
                    "random_state": 42,
                }
                try:
                    rf.set_params(**rf_params)
                except Exception:
                    pass
                pipe = SkPipeline(steps=[("pre", pre), ("model", rf)])
                pipe.fit(X_train, y_train)
                results["model"] = ("RandomForestClassifier (reg)" if problem=="classification" else "RandomForestRegressor (reg)")
                results["regularized"] = True
                results["reg_params"] = rf_params

            elif model_name in ["XGBoostRegressor", "XGBoostClassifier"] and 'XGB' in type(pipe.named_steps["model"]).__name__:
                # Refit XGB with stronger regularization
                xgb = pipe.named_steps["model"]
                new_params = {
                    "reg_lambda": 1.0,
                    "reg_alpha": 0.5,
                    "min_child_weight": 3,
                    "subsample": 0.8,
                    "colsample_bytree": 0.8,
                    "max_depth": min(getattr(xgb, "max_depth", 6), 6),
                }
                xgb.set_params(**new_params)
                pipe = SkPipeline(steps=[("pre", pre), ("model", xgb)])
                pipe.fit(X_train, y_train)
                results["model"] = ("XGBoostClassifier (reg)" if problem=="classification" else "XGBoostRegressor (reg)")
                results["regularized"] = True
                results["reg_params"] = new_params

            # Recompute predictions and metrics after regularization
            y_pred = pipe.predict(X_test)
            if problem == "classification":
                results["accuracy"] = float(accuracy_score(y_test, y_pred))
                try:
                    results["f1_macro"] = float(f1_score(y_test, y_pred, average="macro"))
                except Exception:
                    pass
                try:
                    cm = confusion_matrix(y_test, y_pred)
                    figs["confusion_matrix"] = px.imshow(cm, text_auto=True, color_continuous_scale="Blues", title="Confusion Matrix (Regularized)")
                except Exception:
                    pass
                # Recompute train metrics and gap for display
                try:
                    train_pred2 = pipe.predict(X_train)
                    acc_tr2 = accuracy_score(y_train, train_pred2)
                    results["train_accuracy"] = float(acc_tr2)
                    results["overfitting_gap"] = float(acc_tr2 - results.get("accuracy", 0.0))
                except Exception:
                    pass
            else:
                results["mae"] = float(mean_absolute_error(y_test, y_pred))
                results["rmse"] = float(np.sqrt(mean_squared_error(y_test, y_pred)))
                results["r2"] = float(r2_score(y_test, y_pred))
                try:
                    resid = y_test - y_pred
                    resid_df = pd.DataFrame({"pred": y_pred, "residual": resid})
                    figs["residuals"] = px.scatter(resid_df, x="pred", y="residual", title="Residuals (Regularized)")
                except Exception:
                    pass
                # Recompute train metrics and gap for display
                try:
                    train_pred2 = pipe.predict(X_train)
                    r2_tr2 = r2_score(y_train, train_pred2)
                    results["r2_train"] = float(r2_tr2)
                    results["overfitting_gap"] = float(r2_tr2 - results.get("r2", 0.0))
                except Exception:
                    pass

            # Refresh downloads with new predictions
            try:
                import io, joblib
                model_buf = io.BytesIO()
                joblib.dump(pipe, model_buf)
                model_buf.seek(0)
                if problem == "classification" and 'le' in locals() and le is not None:
                    y_true_disp = le.inverse_transform(y_test)
                    y_pred_disp = le.inverse_transform(y_pred)
                else:
                    y_true_disp = y_test
                    y_pred_disp = y_pred
                preds_df = pd.DataFrame({"y_true": y_true_disp})
                preds_df["y_pred"] = y_pred_disp
            except Exception:
                pass
    except Exception:
        pass

    # Optional Cross-Validation (5-Fold)
    if do_cv:
        try:
            scoring = 'r2' if problem == 'regression' else 'accuracy'
            cv_score = float(cross_val_score(pipe, X, y_for_split, cv=5, scoring=scoring).mean())
            results["cv_score"] = cv_score
            st.info(f"📈 5-Fold CV {('R²' if problem=='regression' else 'Accuracy')} = {cv_score:.3f}")
        except Exception:
            pass

    # Final overfitting message (after possible regularization)
    try:
        gap_final = float(results.get("overfitting_gap", 0.0))
        was_regularized = bool(results.get("regularized", False))
        gap_before = results.get("overfitting_gap_before", None)
        reduced = (gap_before is not None) and (gap_final < float(gap_before))
        if problem == "regression":
            r2_tr_final = results.get("r2_train")
            # Show success if we reduced gap (even if still above threshold); otherwise warn if above threshold; else silence
            if was_regularized and reduced:
                st.success(f"Overfitting reduced: Train R²={r2_tr_final:.3f}, Test R²={results.get('r2', float('nan')):.3f}")
            elif gap_final > reg_gap_thresh:
                st.warning(f"⚠️ Possible overfitting detected: Train R²={r2_tr_final:.3f}, Test R²={results.get('r2', float('nan')):.3f}")
        else:
            acc_tr_final = results.get("train_accuracy")
            if was_regularized and reduced:
                st.success(f"Overfitting reduced: Train Acc={acc_tr_final:.3f}, Test Acc={results.get('accuracy', float('nan')):.3f}")
            elif gap_final > reg_gap_thresh:
                st.warning(f"⚠️ Possible overfitting detected: Train Acc={acc_tr_final:.3f}, Test Acc={results.get('accuracy', float('nan')):.3f}")
    except Exception:
        pass

    return results, figs, model_buf, preds_df

if target_col and train_btn:
    # --- 1. Determine Problem and Models to Run ---
    inferred_problem = _detect_problem_type(df[target_col])
    problem = inferred_problem if problem_override == "auto" else problem_override
    
    st.info(f"Agent has detected a **{problem}** problem for target '{target_col}'. Beginning training...")
    
    models_to_run = {
        "classification": ["LogisticRegression", "RandomForestClassifier", "XGBoostClassifier"],
        "regression": ["LinearRegression", "RandomForestRegressor", "XGBoostRegressor"]
    }[problem]

    # --- 2. Run All Models and Collect Results ---
    all_results = []
    best_run = {"score": -1, "results": None, "figs": None, "model_buf": None, "preds_df": None}
    
    progress_bar = st.progress(0, text="Initializing...")
    
    for i, model_name in enumerate(models_to_run):
        progress_text = f"Training {model_name}... ({i+1}/{len(models_to_run)})"
        progress_bar.progress((i+1)/len(models_to_run), text=progress_text)
        try:
            results, figs, model_buf, preds_df = _train_evaluate_model(
                df=df, target_col=target_col, problem=problem, model_name=model_name,
                test_size=test_size, scale_numeric=scale_numeric, do_cv=do_cv,
                time_split=time_split, date_col=date_col, leakage_scan=leakage_scan,
                xgb_early_stopping=False
                , auto_regularize=auto_regularize, reg_gap_thresh=reg_gap_thresh
            )
            all_results.append(results)
            
            # Track the best model based on the primary metric
            current_score = results.get("accuracy" if problem == "classification" else "r2", -1)
            if current_score > best_run["score"]:
                best_run = {"score": current_score, "results": results, "figs": figs, "model_buf": model_buf, "preds_df": preds_df}

        except Exception as e:
            st.error(f"Failed to train {model_name}. Error: {e}")
            
    progress_bar.empty()
    st.success("✅ Automated modeling pipeline complete!")

    # --- 3. Display Results in Tabs ---
    leaderboard_df = pd.DataFrame(all_results)
    # Create a common primary metric column for robust sorting
    import numpy as np
    if problem == "classification":
        if "accuracy" not in leaderboard_df.columns:
            leaderboard_df["accuracy"] = np.nan
        leaderboard_df["primary_metric"] = leaderboard_df["accuracy"]
    else:
        if "r2" not in leaderboard_df.columns:
            leaderboard_df["r2"] = np.nan
        leaderboard_df["primary_metric"] = leaderboard_df["r2"]
    leaderboard_df = leaderboard_df.sort_values(by="primary_metric", ascending=False).reset_index(drop=True)
    
    # Save modeling results to session state for persistence
    st.session_state["modeling"] = {
        "problem": problem,
        "target_col": target_col,
        "all_results": all_results,
        "best_run": best_run,
        "leaderboard_df": leaderboard_df,
    }

    tab1, tab2 = st.tabs(["🏆 Leaderboard & Summary", "📊 Best Model Deep Dive"])

    with tab1:
        st.subheader("Model Leaderboard")
        st.dataframe(leaderboard_df)

        # Add recommendation with low-performance check
        best_model_name = best_run['results']['model'] if best_run['results'] else "N/A"
        best_score = best_run['score'] if best_run['results'] else float('nan')
        metric_name = "Accuracy" if problem == "classification" else "R-squared"

        st.markdown("### Agent's Recommendation")

        LOW_SCORE_THRESHOLD = 0.10  # adjustable threshold for regression low-signal detection
        if problem == "regression" and (pd.notnull(best_score) and best_score < LOW_SCORE_THRESHOLD):
            st.warning(f"⚠️ **Low Model Performance:** The best model achieved an R-squared of only **{best_score:.3f}**.")
            st.markdown(
                """
                This indicates that the model could not find a strong predictive pattern in the provided features. The model's predictions are likely not reliable.

                **Possible Reasons:**
                - The dataset may not contain features that are strongly related to the target variable.
                - The relationships might be too complex for the current models to capture.
                - There could be significant noise or data quality issues.

                **Recommendations:**
                - Consider adding more relevant features to the dataset (feature engineering).
                - Thoroughly review the quality and relevance of the existing columns.
                """
            )
        else:
            st.markdown(f"""
            The best performing model is **{best_model_name}** with a {metric_name} of **{best_score:.3f}**.
            - **For Classification:** An accuracy of {best_score:.3f} means the model correctly predicts the outcome ~{best_score:.1%} of the time on unseen test data.
            - **For Regression:** An R-squared of {best_score:.3f} means the model explains {best_score:.1%} of the variance in the `{target_col}` .
            """)

    with tab2:
        if best_run["results"]:
            st.subheader(f"Deep Dive: {best_run['results']['model']}")
            
            # Downloads for the best model
            col1, col2 = st.columns(2)
            if best_run['model_buf']:
                col1.download_button("Download Best Model (.joblib)", data=best_run['model_buf'], file_name="best_model.joblib")
            if best_run['preds_df'] is not None:
                csv_bytes = best_run['preds_df'].to_csv(index=False).encode("utf-8")
                col2.download_button("Download Predictions (.csv)", data=csv_bytes, file_name="predictions.csv")

            # Render all plots for the best model
            for key in ["confusion_matrix", "roc", "residuals", "feature_importance"]:
                fig_obj = best_run["figs"].get(key)
                if fig_obj is not None:
                    st.plotly_chart(fig_obj, use_container_width=True)
        else:
            st.warning("No models were successfully trained to show a deep dive.")

# Restore last modeling results if available and not training now
if (not (target_col and train_btn)) and st.session_state.get("modeling"):
    saved = st.session_state["modeling"]
    problem = saved["problem"]
    target_col = saved["target_col"]
    all_results = saved["all_results"]
    best_run = saved["best_run"]
    leaderboard_df = saved["leaderboard_df"]

    st.info("Showing last trained model results (restored). Train again to update.")
    tab1, tab2 = st.tabs(["🏆 Leaderboard & Summary", "📊 Best Model Deep Dive"])

    with tab1:
        st.subheader("Model Leaderboard")
        st.dataframe(leaderboard_df)

        best_model_name = best_run['results']['model'] if best_run['results'] else "N/A"
        best_score = best_run['score'] if best_run['results'] else float('nan')
        metric_name = "Accuracy" if problem == "classification" else "R-squared"
        st.markdown("### Agent's Recommendation")
        LOW_SCORE_THRESHOLD = 0.10
        if problem == "regression" and (pd.notnull(best_score) and best_score < LOW_SCORE_THRESHOLD):
            st.warning(f"⚠️ **Low Model Performance:** The best model achieved an R-squared of only **{best_score:.3f}**.")
        else:
            st.markdown(f"""
            The best performing model is **{best_model_name}** with a {metric_name} of **{best_score:.3f}**.
            - **For Classification:** An accuracy of {best_score:.3f} means the model correctly predicts the outcome ~{best_score:.1%} of the time on unseen test data.
            - **For Regression:** An R-squared of {best_score:.3f} means the model explains {best_score:.1%} of the variance in the `{target_col}` .
            """)

    with tab2:
        if best_run["results"]:
            st.subheader(f"Deep Dive: {best_run['results']['model']}")
            col1, col2 = st.columns(2)
            if best_run['model_buf']:
                col1.download_button("Download Best Model (.joblib)", data=best_run['model_buf'], file_name="best_model.joblib")
            if best_run['preds_df'] is not None:
                csv_bytes = best_run['preds_df'].to_csv(index=False).encode("utf-8")
                col2.download_button("Download Predictions (.csv)", data=csv_bytes, file_name="predictions.csv")
            for key in ["confusion_matrix", "roc", "residuals", "feature_importance"]:
                fig_obj = best_run["figs"].get(key)
                if fig_obj is not None:
                    st.plotly_chart(fig_obj, use_container_width=True)
        else:
            st.warning("No models were successfully trained to show a deep dive.")
