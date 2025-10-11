from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
import pandas as pd
import io
from typing import Any, Dict
import numpy as np

router = APIRouter(prefix="/data-agent", tags=["Data Agent"]) 


def _robust_read_table_bytes(raw: bytes) -> pd.DataFrame:
    # Try encodings and auto-sep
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
    last_err: Exception | None = None
    for enc in encodings:
        try:
            text = raw.decode(enc)
            return pd.read_csv(io.StringIO(text), sep=None, engine="python")
        except Exception as e:  # noqa: BLE001
            last_err = e
            continue
    # Fallback replace decode
    text = raw.decode("latin1", errors="replace")
    try:
        return pd.read_csv(io.StringIO(text), sep=None, engine="python")
    except Exception:
        return pd.read_csv(io.StringIO(text), sep="\t", engine="python")


def _coerce_unhashables(df: pd.DataFrame) -> pd.DataFrame:
    def make_hashable_cell(x: Any):
        if isinstance(x, (dict, list, set)):
            try:
                import json
                return json.dumps(x, sort_keys=True, default=str)
            except Exception:  # noqa: BLE001
                return str(x)
        return x

    out = df.copy()
    for col in out.columns:
        try:
            if out[col].apply(lambda v: isinstance(v, (dict, list, set))).any():
                out[col] = out[col].apply(make_hashable_cell)
        except Exception:  # noqa: BLE001
            out[col] = out[col].astype(str)
    return out


def _profile_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    try:
        dup_mean = float(df.duplicated().mean()) if len(df) else 0.0
        # Ensure finite float
        dup_mean = float(np.nan_to_num(dup_mean, nan=0.0, posinf=0.0, neginf=0.0))
        profile = {
            "columns": df.columns.tolist(),
            "dtypes": {k: str(v) for k, v in df.dtypes.items()},
            "missing_values": {k: int(v) for k, v in df.isnull().sum().items()},
            "n_unique": {col: int(df[col].nunique(dropna=True)) for col in df.columns},
            "shape": {"rows": int(df.shape[0]), "cols": int(df.shape[1])},
            "duplicates_rows": int(df.duplicated().sum()),
            "duplicates_pct": dup_mean,
        }
    except Exception as e:  # noqa: BLE001
        profile = {"error": str(e)}
    return profile


@router.post("/analyze")
async def analyze_dataset(file: UploadFile = File(...)):
    """
    Accept a CSV/TSV/TXT/XLSX/XLS file, return a quick profile and preview rows.
    """
    try:
        contents = await file.read()
        filename = (file.filename or "").lower()

        if filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            df = _robust_read_table_bytes(contents)

        df = _coerce_unhashables(df)
        profile = _profile_dataframe(df)

        # Preview rows (limit to 50) — robust JSON safe
        import json as _json
        max_rows = 50
        df_safe = df.replace([np.inf, -np.inf], np.nan)
        # Use pandas to_json to correctly map NaN/NaT to null, then parse back
        preview_rows = _json.loads(df_safe.head(max_rows).to_json(orient="records", date_format="iso"))

        return JSONResponse(
            {
                "filename": file.filename,
                "profile": profile,
                "preview": {
                    "rows": preview_rows,
                    "row_count": min(len(df), max_rows),
                    "total_rows": int(len(df)),
                },
            }
        )
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Failed to analyze file: {e}")


@router.post("/clean")
async def clean_dataset(
    file: UploadFile = File(...),
    drop_dupes: bool = True,
    fill_missing: bool = True,
    enable_drop_high_missing: bool = False,
    high_missing_thresh: float = 0.70,
):
    """
    Apply basic cleaning operations similar to mono.py:
    - optionally drop duplicate rows
    - optionally fill missing (numeric->median, categorical->mode)
    - optionally drop columns above missingness threshold
    Returns cleaned preview, profile and CSV content for download.
    """
    try:
        contents = await file.read()
        filename = (file.filename or "").lower()

        if filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            df = _robust_read_table_bytes(contents)

        df = _coerce_unhashables(df)

        # Apply cleaning
        if enable_drop_high_missing:
            try:
                frac_missing = df.isna().mean()
                cols_to_drop = frac_missing[frac_missing > float(high_missing_thresh)].index.tolist()
                if cols_to_drop:
                    df = df.drop(columns=cols_to_drop)
            except Exception:
                pass

        if drop_dupes:
            try:
                df = df.drop_duplicates(ignore_index=True)
            except Exception:
                pass

        if fill_missing:
            for c in list(df.columns):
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

        profile = _profile_dataframe(df)

        # Preview rows (limit to 50)
        import json as _json
        max_rows = 50
        preview_rows = _json.loads(df.head(max_rows).to_json(orient="records", date_format="iso"))

        # CSV content for download (base64)
        import base64
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        csv_b64 = base64.b64encode(csv_bytes).decode("ascii")

        return JSONResponse(
            {
                "filename": file.filename,
                "profile": profile,
                "preview": {
                    "rows": preview_rows,
                    "row_count": min(len(df), max_rows),
                    "total_rows": int(len(df)),
                },
                "cleaned_csv_b64": csv_b64,
                "encoding": "base64:utf-8",
            }
        )
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Failed to clean dataset: {e}")


@router.post("/visualize")
async def visualize_dataset(
    file: UploadFile = File(...),
    chart_type: str = Form("Bar"),
    x: str = Form(""),
    y: str | None = Form(None),
    color: str | None = Form(None),
    agg: str = Form("sum"),
    top_k: int = Form(5),
):
    """
    Build aggregated data for client-side charts (table-based), inspired by mono.py.
    Returns { columns: [], rows: [] } with JSON-safe values. No images.
    """
    try:
        contents = await file.read()
        filename = (file.filename or "").lower()

        if filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            df = _robust_read_table_bytes(contents)

        df = _coerce_unhashables(df)

        if x == "":
            raise HTTPException(status_code=400, detail="'x' is required")

        # Prepare DataFrame
        df2 = df.copy()

        def json_safe_df(dfin: pd.DataFrame) -> pd.DataFrame:
            tmp = dfin.replace([np.inf, -np.inf], np.nan)
            tmp = tmp.where(pd.notna(tmp), None)
            return tmp

        out_df: pd.DataFrame | None = None

        if chart_type in ["Bar", "Line"] and y is not None and y != "":
            # If x is categorical-like, aggregate, else use raw
            try:
                if pd.api.types.is_string_dtype(df2[x]) or isinstance(df2[x].dtype, pd.CategoricalDtype):  # type: ignore[attr-defined]
                    if agg == "sum":
                        out_df = df2.groupby(x, dropna=False)[y].sum().reset_index()
                    elif agg == "mean":
                        out_df = df2.groupby(x, dropna=False)[y].mean().reset_index()
                    else:
                        out_df = df2.groupby(x, dropna=False)[y].count().reset_index()
                    out_df = out_df.sort_values(by=y, ascending=False).head(int(top_k))
                else:
                    out_df = df2[[x, y]].copy()
            except Exception:
                out_df = df2[[x]].assign(value=df2[y]).rename(columns={"value": str(y)})
        elif chart_type == "Scatter" and y is not None and y != "":
            out_df = df2[[x, y]].copy()
        elif chart_type == "Histogram":
            # Return a simple 1-col DataFrame to let FE bin or display raw
            out_df = df2[[x]].copy()
        elif chart_type == "Pie":
            if y is not None and y != "" and pd.api.types.is_numeric_dtype(df2[y]):
                try:
                    if pd.api.types.is_string_dtype(df2[x]) or isinstance(df2[x].dtype, pd.CategoricalDtype):  # type: ignore[attr-defined]
                        if agg == "sum":
                            out_df = df2.groupby(x, dropna=False)[y].sum().reset_index()
                        elif agg == "mean":
                            out_df = df2.groupby(x, dropna=False)[y].mean().reset_index()
                        else:
                            out_df = df2.groupby(x, dropna=False)[y].count().reset_index()
                        out_df = out_df.sort_values(y, ascending=False).head(int(top_k))
                    else:
                        vc = df2[x].astype(str).value_counts(dropna=False).reset_index()
                        vc.columns = [x, "count"]
                        out_df = vc.head(int(top_k))
                except Exception:
                    vc = df2[x].astype(str).value_counts(dropna=False).reset_index()
                    vc.columns = [x, "count"]
                    out_df = vc.head(int(top_k))
            else:
                vc = df2[x].astype(str).value_counts(dropna=False).reset_index()
                vc.columns = [x, "count"]
                out_df = vc.head(int(top_k))
        else:
            # Fallback: return first 2 columns
            cols = [c for c in [x, y] if c]
            if not cols:
                cols = [x]
            out_df = df2[cols].copy()

        out_df = json_safe_df(out_df)
        rows = out_df.to_dict(orient="records")

        return JSONResponse({
            "columns": list(out_df.columns),
            "rows": rows,
        })
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Failed to build visualization data: {e}")


# ---------------------------
# Predictive Modeling Agent
# ---------------------------

def _add_datetime_features(df: pd.DataFrame, min_parse_ratio: float = 0.8):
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
        base = col
        try:
            feats = []
            if f"{base}_year" not in out.columns:
                out[f"{base}_year"] = dt_ser.dt.year.astype(float)
                feats.append(f"{base}_year")
            if f"{base}_month" not in out.columns:
                out[f"{base}_month"] = dt_ser.dt.month.astype(float)
                feats.append(f"{base}_month")
            if f"{base}_dow" not in out.columns:
                out[f"{base}_dow"] = dt_ser.dt.dayofweek.astype(float)
                feats.append(f"{base}_dow")
            if f"{base}_is_weekend" not in out.columns:
                out[f"{base}_is_weekend"] = dt_ser.dt.dayofweek.isin([5, 6]).astype(int).astype(float)
                feats.append(f"{base}_is_weekend")
            if feats:
                created[col] = feats
        except Exception:
            pass
    return out, created


def _detect_problem_type(series: pd.Series) -> str:
    if series.dtype == 'object' or isinstance(series.dtype, pd.CategoricalDtype):  # type: ignore[attr-defined]
        return "classification"
    nunique = series.nunique(dropna=True)
    if pd.api.types.is_numeric_dtype(series):
        if nunique <= 5:
            return "classification"
        return "regression"
    return "regression"


@router.post("/model")
async def train_model(
    file: UploadFile = File(...),
    target_col: str = Form(...),
    problem_override: str = Form("auto"),  # auto|classification|regression
    test_size: float = Form(0.2),
    scale_numeric: bool = Form(True),
    leakage_scan: bool = Form(True),
    do_cv: bool = Form(False),
    time_split: bool = Form(False),
    date_col: str | None = Form(None),
    auto_regularize: bool = Form(True),
    reg_gap_thresh: float = Form(0.05),
):
    try:
        # Read dataset
        contents = await file.read()
        filename = (file.filename or "").lower()
        if filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            df = _robust_read_table_bytes(contents)
        df = _coerce_unhashables(df)

        # Feature engineering
        df, dt_created = _add_datetime_features(df)

        # Validate target
        if target_col not in df.columns:
            raise HTTPException(status_code=400, detail=f"Target column '{target_col}' not found")

        # Problem type
        problem = problem_override if problem_override in {"classification", "regression"} else _detect_problem_type(df[target_col])

        # Build and train
        from sklearn.compose import ColumnTransformer
        from sklearn.pipeline import Pipeline
        from sklearn.impute import SimpleImputer
        from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder
        from sklearn.model_selection import train_test_split, cross_val_score
        from sklearn.metrics import (
            accuracy_score, f1_score,
            mean_absolute_error, mean_squared_error, r2_score,
        )
        from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
        from sklearn.linear_model import LinearRegression, RidgeCV, LogisticRegression
        # Optional XGBoost
        try:
            from xgboost import XGBClassifier, XGBRegressor  # type: ignore
            _xgb_available = True
        except Exception:
            _xgb_available = False
        import numpy as np

        X = df.drop(columns=[target_col])
        y_raw = df[target_col]

        # Optional leakage scan
        if leakage_scan:
            try:
                dup_cols = [c for c in X.columns if X[c].equals(y_raw)]
                if dup_cols:
                    X = X.drop(columns=dup_cols)
            except Exception:
                pass

        num_feats = [c for c, t in X.dtypes.items() if pd.api.types.is_numeric_dtype(t)]
        cat_feats = [c for c, t in X.dtypes.items() if (pd.api.types.is_string_dtype(t) or isinstance(t, pd.CategoricalDtype))]  # type: ignore[attr-defined]

        num_steps = [("imputer", SimpleImputer(strategy="median"))]
        if scale_numeric:
            num_steps.append(("scaler", StandardScaler(with_mean=False)))
        pre = ColumnTransformer(
            transformers=[
                ("num", Pipeline(steps=num_steps), num_feats),
                ("cat", Pipeline(steps=[("imputer", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_feats),
            ],
            remainder="drop",
        )

        if problem == "classification":
            le = LabelEncoder()
            y = le.fit_transform(y_raw)
        else:
            y = y_raw

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=float(test_size), random_state=42,
            stratify=y if problem == "classification" and len(np.unique(y)) > 1 else None,
        )

        # Assemble candidate models
        candidates: list[tuple[str, object]] = []
        if problem == "classification":
            candidates = [
                ("LogisticRegression", LogisticRegression(max_iter=1000)),
                ("RandomForestClassifier", RandomForestClassifier(n_estimators=200, random_state=42)),
            ]
            if _xgb_available:
                candidates.insert(1, ("XGBClassifier", XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1, subsample=0.8, colsample_bytree=0.8, n_jobs=0, tree_method="hist", eval_metric="logloss", random_state=42)))
        else:
            candidates = [
                ("LinearRegression", LinearRegression()),
                ("RandomForestRegressor", RandomForestRegressor(n_estimators=200, random_state=42)),
            ]
            if _xgb_available:
                candidates.insert(1, ("XGBRegressor", XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.1, subsample=0.8, colsample_bytree=0.8, n_jobs=0, tree_method="hist", random_state=42, objective="reg:squarederror")))

        import os, json, uuid, io
        import joblib
        from datetime import datetime

        ARTIFACT_DIR = os.environ.get("DATA_AGENT_ARTIFACTS", os.path.join(os.getcwd(), "artifacts"))
        os.makedirs(ARTIFACT_DIR, exist_ok=True)

        leaderboard: list[dict[str, Any]] = []
        best_name = None
        best_primary = -1e18
        best_pipe = None
        best_pred = None

        for name, base_model in candidates:
            pipe = Pipeline(steps=[("pre", pre), ("model", base_model)])
            pipe.fit(X_train, y_train)
            y_pred = pipe.predict(X_test)

            # Train metric for overfitting check
            y_pred_tr = pipe.predict(X_train)

            row: Dict[str, Any] = {"problem": problem, "model": name}
            if problem == "classification":
                acc_test = float(accuracy_score(y_test, y_pred))
                acc_train = float(accuracy_score(y_train, y_pred_tr))
                # Always compute macro-F1; handle missing-class cases deterministically
                f1m = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
                row.update({"accuracy": acc_test, "accuracy_train": acc_train, "f1_macro": f1m})
                primary = acc_test
                gap = float(abs(acc_train - acc_test))
            else:
                r2_te = float(r2_score(y_test, y_pred))
                r2_tr = float(r2_score(y_train, y_pred_tr))
                mae = float(mean_absolute_error(y_test, y_pred))
                rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
                row.update({"mae": mae, "rmse": rmse, "r2": r2_te, "r2_train": r2_tr})
                primary = r2_te
                gap = float(abs(r2_tr - r2_te))

            row["overfitting_gap"] = gap

            # Auto-regularize pass
            if auto_regularize and gap > float(reg_gap_thresh):
                if problem == "regression" and name == "LinearRegression":
                    reg = RidgeCV(alphas=(0.1, 1.0, 10.0))
                    pipe_reg = Pipeline(steps=[("pre", pre), ("model", reg)])
                    pipe_reg.fit(X_train, y_train)
                    y_pred_reg = pipe_reg.predict(X_test)
                    y_pred_tr_reg = pipe_reg.predict(X_train)
                    r2_te = float(r2_score(y_test, y_pred_reg))
                    r2_tr = float(r2_score(y_train, y_pred_tr_reg))
                    mae = float(mean_absolute_error(y_test, y_pred_reg))
                    rmse = float(np.sqrt(mean_squared_error(y_test, y_pred_reg)))
                    row = {"problem": problem, "model": "RidgeCV", "mae": mae, "rmse": rmse, "r2": r2_te, "r2_train": r2_tr, "overfitting_gap": float(abs(r2_tr - r2_te))}
                    pipe = pipe_reg
                    y_pred = y_pred_reg
                    primary = r2_te
                if problem == "classification" and name == "LogisticRegression":
                    lr = LogisticRegression(max_iter=1000, C=0.5)
                    pipe_reg = Pipeline(steps=[("pre", pre), ("model", lr)])
                    pipe_reg.fit(X_train, y_train)
                    y_pred_reg = pipe_reg.predict(X_test)
                    y_pred_tr_reg = pipe_reg.predict(X_train)
                    acc_test = float(accuracy_score(y_test, y_pred_reg))
                    acc_train = float(accuracy_score(y_train, y_pred_tr_reg))
                    row = {"problem": problem, "model": "LogisticRegression(C=0.5)", "accuracy": acc_test, "accuracy_train": acc_train, "overfitting_gap": float(abs(acc_train - acc_test))}
                    pipe = pipe_reg
                    y_pred = y_pred_reg
                    primary = acc_test

            if do_cv:
                try:
                    scores = cross_val_score(pipe, X, y, cv=5, scoring=("accuracy" if problem == "classification" else "r2"))
                    row["cv_mean"] = float(np.mean(scores))
                    row["cv_std"] = float(np.std(scores))
                except Exception:
                    pass

            leaderboard.append(row)
            # Track best
            if primary > best_primary:
                best_primary = primary
                best_name = row["model"]
                best_pipe = pipe
                best_pred = y_pred

        # Prepare deep dive
        deep_dive: Dict[str, Any] = {}
        if best_pipe is not None and best_pred is not None:
            if problem == "regression":
                try:
                    residuals = (np.array(y_test) - np.array(best_pred)).tolist()
                    deep_dive["residuals_vs_predicted"] = {
                        "predicted": np.array(best_pred).tolist(),
                        "residuals": residuals,
                    }
                except Exception:
                    pass
            else:
                deep_dive["y_true"] = np.array(y_test).tolist()
                deep_dive["y_pred"] = np.array(best_pred).tolist()

            # Feature importance if RandomForest best
            try:
                model_step = getattr(best_pipe, "named_steps", {}).get("model")
                pre_step = getattr(best_pipe, "named_steps", {}).get("pre")
                if hasattr(model_step, "feature_importances_") and pre_step is not None:
                    try:
                        feat_names = pre_step.get_feature_names_out()
                    except Exception:
                        feat_names = [f"f{i}" for i in range(len(getattr(model_step, "feature_importances_", [])))]
                    importances = getattr(model_step, "feature_importances_", None)
                    if importances is not None:
                        pairs = sorted(
                            [
                                {"feature": str(feat_names[i]) if i < len(feat_names) else f"f{i}", "importance": float(val)}
                                for i, val in enumerate(importances)
                            ],
                            key=lambda x: x["importance"],
                            reverse=True,
                        )
                        deep_dive["feature_importance"] = pairs[:50]
            except Exception:
                pass

            # Confusion matrix for classification
            if problem == "classification":
                try:
                    from sklearn.metrics import confusion_matrix
                    cm = confusion_matrix(y_test, best_pred)
                    deep_dive["confusion_matrix"] = {
                        "labels": (list(range(cm.shape[0]))),
                        "matrix": cm.astype(int).tolist(),
                    }
                except Exception:
                    pass

        detection_msg = f"Agent has detected a {problem} problem for target '{target_col}'. Beginning training..."

        # Sort leaderboard by primary metric
        if problem == "classification":
            leaderboard = sorted(leaderboard, key=lambda r: r.get("accuracy", 0.0), reverse=True)
        else:
            leaderboard = sorted(leaderboard, key=lambda r: r.get("r2", -1e18), reverse=True)

        # Persist best model artifact and metadata
        model_id = None
        try:
            import os, json, uuid
            from datetime import datetime
            import joblib
            ART_DIR = os.environ.get("DATA_AGENT_ARTIFACTS", os.path.join(os.getcwd(), "artifacts"))
            os.makedirs(ART_DIR, exist_ok=True)
            model_id = datetime.utcnow().strftime("%Y%m%d-%H%M%S-") + str(uuid.uuid4())[:8]
            if best_pipe is not None:
                joblib.dump(best_pipe, os.path.join(ART_DIR, f"{model_id}.joblib"))
                meta = {
                    "model_id": model_id,
                    "problem": problem,
                    "target_col": target_col,
                    "best_model": best_name,
                    "created_datetime_features": dt_created,
                    "created_at": datetime.utcnow().isoformat() + "Z",
                }
                with open(os.path.join(ART_DIR, f"{model_id}.json"), "w", encoding="utf-8") as f:
                    json.dump(meta, f)
        except Exception:
            pass

        return JSONResponse({
            "created_datetime_features": dt_created,
            "problem": problem,
            "detection_message": detection_msg,
            "leaderboard": leaderboard,
            "best_model": best_name,
            "model_id": model_id,
            "deep_dive": deep_dive,
        })
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Failed to train model: {e}")


@router.post("/predict")
async def predict_with_model(
    file: UploadFile = File(...),
    model_id: str = Form(...),
):
    """Predict using a previously trained best model. Returns predictions and Excel (base64)."""
    try:
        import os, json, base64
        import io
        import joblib
        import pandas as pd
        from datetime import datetime

        contents = await file.read()
        filename = (file.filename or "").lower()
        if filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            df = _robust_read_table_bytes(contents)
        df = _coerce_unhashables(df)

        ART_DIR = os.environ.get("DATA_AGENT_ARTIFACTS", os.path.join(os.getcwd(), "artifacts"))
        model_path = os.path.join(ART_DIR, f"{model_id}.joblib")
        meta_path = os.path.join(ART_DIR, f"{model_id}.json")
        if not os.path.exists(model_path) or not os.path.exists(meta_path):
            raise HTTPException(status_code=404, detail="Model artifact not found")
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        target_col = meta.get("target_col")
        if target_col in df.columns:
            try:
                df = df.drop(columns=[target_col])
            except Exception:
                pass

        pipe = joblib.load(model_path)
        preds = pipe.predict(df)

        out_df = df.copy()
        out_df["prediction"] = preds

        # If classifier with predict_proba
        try:
            if hasattr(pipe, "predict_proba"):
                proba = pipe.predict_proba(df)
                if proba is not None:
                    if proba.shape[1] == 2:
                        out_df["prob_1"] = proba[:, 1]
                    else:
                        # add top class prob
                        out_df["prob_max"] = proba.max(axis=1)
        except Exception:
            pass

        # Excel export (base64)
        bio = io.BytesIO()
        with pd.ExcelWriter(bio, engine="openpyxl") as writer:
            out_df.to_excel(writer, index=False)
        xlsx_b64 = base64.b64encode(bio.getvalue()).decode("ascii")

        # Sample preview
        preview = out_df.head(20).replace([np.inf, -np.inf], np.nan).where(lambda d: pd.notna(d), None).to_dict(orient="records")

        return JSONResponse({
            "model_id": model_id,
            "rows": preview,
            "excel_b64": xlsx_b64,
            "filename": f"predictions_{model_id}.xlsx",
        })
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Failed to predict: {e}")
