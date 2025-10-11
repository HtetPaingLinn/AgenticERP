"use client";

import React, { useEffect, useState } from "react";
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  LineChart,
  Line,
  ScatterChart,
  Scatter,
} from "recharts";
import DashboardLayout from "@/components/layout/DashboardLayout";
import ProtectedRoute from "@/components/auth/ProtectedRoute";
import { PERMISSIONS } from "@/types/auth";

type Profile = {
  columns: string[];
  dtypes: Record<string, string>;
  missing_values: Record<string, number>;
  n_unique: Record<string, number>;
  shape: { rows: number; cols: number };
  duplicates_rows: number;
  duplicates_pct: number;
  error?: string;
};

function DataAgentContent() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [preview, setPreview] = useState<any[] | null>(null);
  const [filename, setFilename] = useState<string | null>(null);
  const [cleaning, setCleaning] = useState({
    drop_dupes: true,
    fill_missing: true,
    enable_drop_high_missing: false,
    high_missing_thresh: 0.7,
  });
  const [cleanedB64, setCleanedB64] = useState<string | null>(null);
  const [isClean, setIsClean] = useState(false);
  const [vizParams, setVizParams] = useState({
    chart_type: "Bar" as "Bar" | "Line" | "Scatter" | "Histogram" | "Pie",
    x: "",
    y: "",
    color: "",
    agg: "sum" as "sum" | "mean" | "count",
    top_k: 5,
  });
  const [vizData, setVizData] = useState<{ columns: string[]; rows: any[] } | null>(null);
  const [modelLoading, setModelLoading] = useState(false);
  const [modelError, setModelError] = useState<string | null>(null);
  const [modelResult, setModelResult] = useState<{ created_datetime_features: Record<string, string[]>; metrics: any } | null>(null);
  const [modelOut, setModelOut] = useState<any | null>(null);
  const [trainIdx, setTrainIdx] = useState(0);
  const [trainNames, setTrainNames] = useState<string[]>([]);

  // When profile is available (after clean), default X to the first column if empty
  useEffect(() => {
    if (profile && profile.columns?.length && !vizParams.x) {
      setVizParams((s) => ({ ...s, x: profile.columns[0] }));
    }
  }, [profile]);

  // Determine if cleaning is needed based on current profile
  const missingTotal = profile ? Object.values(profile.missing_values || {}).reduce((a: number, b: any) => a + (Number(b) || 0), 0) : 0;
  const hasDupes = !!(profile && (profile.duplicates_rows || 0) > 0);
  const needsClean = !!(profile && (hasDupes || missingTotal > 0));

  // Use Next.js API routes as a proxy to FastAPI to avoid CORS issues
  const API_ANALYZE = "/api/data-agent/analyze";
  const API_CLEAN = "/api/data-agent/clean";
  const API_MODEL = "/api/data-agent/model";

  const onFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFile(e.target.files?.[0] || null);
  };

  const downloadPredictExcel = () => {
    if (!predictB64) return;
    try {
      const binary = atob(predictB64);
      const bytes = new Uint8Array(binary.length);
      for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
      const blob = new Blob([bytes], { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = predictName || "predictions.xlsx";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch {
      setPredictError("Failed to download Excel");
    }
  };

  // Predict state
  const [predictFile, setPredictFile] = useState<File | null>(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [predictError, setPredictError] = useState<string | null>(null);
  const [predictRows, setPredictRows] = useState<any[] | null>(null);
  const [predictB64, setPredictB64] = useState<string | null>(null);
  const [predictName, setPredictName] = useState<string | null>(null);

  const onPredict = async () => {
    try {
      setPredictError(null);
      setPredictRows(null);
      setPredictB64(null);
      if (!predictFile) {
        setPredictError("Please choose a file to predict.");
        return;
      }
      if (!modelOut?.model_id) {
        setPredictError("No trained model found. Train a model first.");
        return;
      }
      setPredictLoading(true);
      const form = new FormData();
      form.append("file", predictFile);
      form.append("model_id", modelOut.model_id);
      const res = await fetch("/api/data-agent/predict", { method: "POST", body: form });
      if (!res.ok) {
        const txt = await res.text().catch(() => "");
        throw new Error(`Predict failed (${res.status}): ${txt || res.statusText}`);
      }
      const data = await res.json();
      setPredictRows(data.rows || null);
      setPredictB64(data.excel_b64 || null);
      setPredictName(data.filename || "predictions.xlsx");
    } catch (e: any) {
      setPredictError(e?.message || "Failed to run prediction");
    } finally {
      setPredictLoading(false);
    }
  };

  // Load a demo CSV from bundled paths and immediately Analyze
  const loadDemo = async (name: "loyalty" | "house_sales") => {
    try {
      setError(null);
      setProfile(null);
      setPreview(null);
      setIsClean(false);
      setLoading(true);
      const url = `/api/data-agent/${name}`;
      const resp = await fetch(url);
      if (!resp.ok) throw new Error(`Failed to load demo (${resp.status})`);
      const blob = await resp.blob();
      const f = new File([blob], `${name}.csv`, { type: "text/csv" });
      setFile(f);
      // Immediately analyze after a tick so state updates
      setTimeout(async () => {
        try {
          const form = new FormData();
          form.append("file", f);
          const res = await fetch(API_ANALYZE, { method: "POST", body: form });
          if (!res.ok) {
            const txt = await res.text().catch(() => "");
            throw new Error(`Upload failed (${res.status}): ${txt || res.statusText}`);
          }
          const data = await res.json();
          setFilename(data.filename || f.name);
          setProfile(data.profile || null);
          setPreview(data.preview?.rows || null);
        } catch (e: any) {
          setError(e?.message || "Failed to analyze demo file");
        } finally {
          setLoading(false);
        }
      }, 0);
    } catch (e: any) {
      setLoading(false);
      setError(e?.message || "Failed to load demo file");
    }
  };

  const [modelParams, setModelParams] = useState({
    target_col: "",
    problem_override: "auto" as "auto" | "classification" | "regression",
    test_size: 0.2,
    scale_numeric: true,
    leakage_scan: true,
    do_cv: false,
    time_split: false,
    date_col: "",
    auto_regularize: true,
    reg_gap_thresh: 0.05,
  });

  const onRunModel = async () => {
    try {
      setModelError(null);
      setModelResult(null);
      setModelOut(null);
      setTrainIdx(0);
      // Prepare a candidate list to show in progress UI
      const names = modelParams.problem_override === 'classification'
        ? ['LogisticRegression', 'XGBClassifier', 'RandomForestClassifier']
        : modelParams.problem_override === 'regression'
        ? ['LinearRegression', 'XGBRegressor', 'RandomForestRegressor']
        : ['Detecting problem…', 'LinearRegression', 'XGBRegressor', 'RandomForestRegressor'];
      setTrainNames(names);
      if (!file) {
        setModelError("Please choose a file first.");
        return;
      }
      if (!modelParams.target_col) {
        setModelError("Select a target column to predict.");
        return;
      }
      setModelLoading(true);
      const form = new FormData();
      form.append("file", file);
      form.append("target_col", modelParams.target_col);
      form.append("problem_override", modelParams.problem_override);
      form.append("test_size", String(modelParams.test_size));
      form.append("scale_numeric", String(modelParams.scale_numeric));
      form.append("leakage_scan", String(modelParams.leakage_scan));
      form.append("do_cv", String(modelParams.do_cv));
      form.append("time_split", String(modelParams.time_split));
      if (modelParams.date_col) form.append("date_col", modelParams.date_col);
      form.append("auto_regularize", String(modelParams.auto_regularize));
      form.append("reg_gap_thresh", String(modelParams.reg_gap_thresh));

      const res = await fetch(API_MODEL, { method: "POST", body: form });
      if (!res.ok) {
        const txt = await res.text().catch(() => "");
        throw new Error(`Modeling failed (${res.status}): ${txt || res.statusText}`);
      }
      const data = await res.json();
      setModelOut(data);
    } catch (e: any) {
      setModelError(e?.message || "Failed to run modeling");
    } finally {
      setModelLoading(false);
    }
  };

  // Animate a simple progress bar during modeling
  useEffect(() => {
    if (!modelLoading || trainNames.length === 0) return;
    setTrainIdx(0);
    const id = setInterval(() => {
      setTrainIdx((i) => (i + 1) % Math.max(trainNames.length, 1));
    }, 900);
    return () => clearInterval(id);
  }, [modelLoading, trainNames]);

  // Render a chart using Recharts based on current vizParams + vizData
  const renderChart = () => {
    if (!vizData || !vizData.columns?.length) return null;
    const xKey = vizParams.x;
    const yKey = vizParams.y || (vizData.columns.includes("count") ? "count" : (vizData.columns[1] || "value"));

    // Build histogram counts on the client if Histogram selected and only X provided
    let data = vizData.rows as any[];
    if (vizParams.chart_type === "Histogram") {
      const counts: Record<string, number> = {};
      for (const r of vizData.rows) {
        const key = String(r[xKey]);
        counts[key] = (counts[key] || 0) + 1;
      }
      data = Object.entries(counts).map(([k, v]) => ({ [xKey]: k, count: v }));
    }

    const COLORS = ["#60a5fa", "#34d399", "#fbbf24", "#f87171", "#a78bfa", "#f472b6", "#4ade80", "#f59e0b"]; // Tailwind palette

    if (vizParams.chart_type === "Pie") {
      const valueKey = vizData.columns.includes("count") ? "count" : yKey;
      return (
        <ResponsiveContainer width="100%" height={360}>
          <PieChart>
            <Pie data={data} dataKey={valueKey} nameKey={xKey} outerRadius={120} label>
              {data.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      );
    }

    if (vizParams.chart_type === "Bar") {
      return (
        <ResponsiveContainer width="100%" height={360}>
          <BarChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={xKey} angle={0} tick={{ fontSize: 12 }} interval={0} hide={false} />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey={yKey} fill="#60a5fa" />
          </BarChart>
        </ResponsiveContainer>
      );
    }

    if (vizParams.chart_type === "Line") {
      return (
        <ResponsiveContainer width="100%" height={360}>
          <LineChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={xKey} />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey={yKey} stroke="#34d399" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      );
    }

    if (vizParams.chart_type === "Scatter") {
      return (
        <ResponsiveContainer width="100%" height={360}>
          <ScatterChart margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={xKey} name={xKey} />
            <YAxis dataKey={yKey} name={yKey} />
            <Tooltip />
            <Legend />
            <Scatter data={data} fill="#a78bfa" />
          </ScatterChart>
        </ResponsiveContainer>
      );
    }

    // Default: fall back to Bar with counts
    return (
      <ResponsiveContainer width="100%" height={360}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey={xKey} />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey={vizData.columns.includes("count") ? "count" : yKey} fill="#60a5fa" />
        </BarChart>
      </ResponsiveContainer>
    );
  };

  const onVisualize = async () => {
    try {
      setError(null);
      setVizData(null);
      if (!file) {
        setError("Please choose a file first.");
        return;
      }
      // Validation based on chart type
      const requiresY = ["Bar", "Line", "Scatter"].includes(vizParams.chart_type);
      if (!vizParams.x) {
        setError("Please select X column.");
        return;
      }
      if (requiresY && !vizParams.y) {
        setError("Please select Y column for this chart type.");
        return;
      }
      setLoading(true);
      const form = new FormData();
      form.append("file", file);
      form.append("chart_type", vizParams.chart_type);
      form.append("x", vizParams.x);
      if (vizParams.y) form.append("y", vizParams.y);
      if (vizParams.color) form.append("color", vizParams.color);
      form.append("agg", vizParams.agg);
      form.append("top_k", String(vizParams.top_k));

      const res = await fetch("/api/data-agent/visualize", { method: "POST", body: form });
      if (!res.ok) {
        const txt = await res.text().catch(() => "");
        throw new Error(`Visualize failed (${res.status}): ${txt || res.statusText}`);
      }
      const data = await res.json();
      setVizData({ columns: data.columns || [], rows: data.rows || [] });
    } catch (e: any) {
      setError(e?.message || "Failed to visualize");
    } finally {
      setLoading(false);
    }
  };

  const onClean = async () => {
    try {
      setError(null);
      if (!file) {
        setError("Please choose a file first.");
        return;
      }
      setLoading(true);

      const form = new FormData();
      form.append("file", file);
      form.append("drop_dupes", String(cleaning.drop_dupes));
      form.append("fill_missing", String(cleaning.fill_missing));
      form.append("enable_drop_high_missing", String(cleaning.enable_drop_high_missing));
      form.append("high_missing_thresh", String(cleaning.high_missing_thresh));

      const res = await fetch(API_CLEAN, {
        method: "POST",
        body: form,
      });
      if (!res.ok) {
        const txt = await res.text().catch(() => "");
        throw new Error(`Clean failed (${res.status}): ${txt || res.statusText}`);
      }
      const data = await res.json();
      setProfile(data.profile || null);
      setPreview(data.preview?.rows || null);
      setCleanedB64(data.cleaned_csv_b64 || null);
      setIsClean(true);
    } catch (e: any) {
      setError(e?.message || "Failed to clean file");
    } finally {
      setLoading(false);
    }
  };

  const onDownloadCleaned = () => {
    if (!cleanedB64) return;
    try {
      const bytes = atob(cleanedB64);
      const arr = new Uint8Array(bytes.length);
      for (let i = 0; i < bytes.length; i++) arr[i] = bytes.charCodeAt(i);
      const blob = new Blob([arr], { type: "text/csv;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = (filename?.replace(/\.[^.]+$/, "") || "cleaned_dataset") + "_cleaned.csv";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError("Failed to download cleaned CSV");
    }
  };

  const onSubmit = async () => {
    try {
      setError(null);
      setProfile(null);
      setPreview(null);
      setIsClean(false);
      if (!file) {
        setError("Please choose a file first.");
        return;
      }
      setLoading(true);

      const form = new FormData();
      form.append("file", file);

      const res = await fetch(API_ANALYZE, {
        method: "POST",
        body: form,
      });

      if (!res.ok) {
        const txt = await res.text().catch(() => "");
        throw new Error(`Upload failed (${res.status}): ${txt || res.statusText}`);
      }

      const data = await res.json();
      setFilename(data.filename || file.name);
      setProfile(data.profile || null);
      setPreview(data.preview?.rows || null);
    } catch (e: any) {
      setError(e?.message || "Failed to analyze file");
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout
      title="Data Agent"
      subtitle="Upload a CSV/TSV/TXT/XLSX file to get a quick profile and preview"
    >
      <div className="space-y-6">
        {/* Empty state hero */}
        {!profile && !preview && !file && (
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 items-center">
              <div className="md:col-span-2">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">What can the Data Agent do?</h2>
                <ul className="text-sm text-gray-800 space-y-2 list-disc ml-5">
                  <li><span className="font-medium">Profiling:</span> detects column types, missing values, duplicates.</li>
                  <li><span className="font-medium">Cleaning:</span> drops duplicates, fills missings, optional high-missing columns removal.</li>
                  <li><span className="font-medium">Visualization:</span> quick Bar/Line/Scatter/Histogram/Pie from your columns.</li>
                  <li><span className="font-medium">Modeling:</span> auto-detects problem type, trains Logistic/Linear, RandomForest, XGBoost; leaderboard; deep-dive with confusion matrix, residuals, feature importance.</li>
                  <li><span className="font-medium">Safeguards:</span> leakage scan, standardization, time-split, and auto-regularization when overfitting.</li>
                </ul>
                <div className="mt-4 flex flex-wrap gap-3">
                  <button onClick={() => loadDemo("loyalty")} className="inline-flex items-center px-3 py-2 rounded-md bg-indigo-600 text-white hover:bg-indigo-700 text-sm">Load Loyalty Demo</button>
                  <button onClick={() => loadDemo("house_sales")} className="inline-flex items-center px-3 py-2 rounded-md bg-sky-600 text-white hover:bg-sky-700 text-sm">Load House Sales Demo</button>
                </div>
              </div>
              <div className="md:col-span-1">
                <div className="border rounded-md p-4 bg-gray-50 text-sm text-gray-800">
                  <div className="font-medium mb-2">Quick Start</div>
                  <ol className="list-decimal ml-5 space-y-1">
                    <li>Load a demo or upload your file below.</li>
                    <li>Analyze to see profile and preview.</li>
                    <li>Clean if needed, then visualize.</li>
                    <li>Run the Predictive Modeling Agent.</li>
                  </ol>
                </div>
              </div>
            </div>
          </div>
        )}
        {/* Upload Card */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex flex-col md:flex-row md:items-center md:space-x-4 space-y-3 md:space-y-0">
            <input
              type="file"
              accept=".csv,.tsv,.txt,.xlsx,.xls"
              onChange={onFileChange}
              className="block text-sm text-gray-900"
            />
            <button
              onClick={onSubmit}
              disabled={!file || loading}
              className="inline-flex items-center px-4 py-2 rounded-md bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? "Analyzing..." : "Analyze"}
            </button>
          </div>
          {error && <div className="text-red-600 text-sm mt-3">{error}</div>}
        </div>

        {/* Data Quality Alert */}
        {profile && needsClean && (
          <div className="border border-amber-300 bg-amber-50 text-amber-900 rounded-md p-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="font-semibold">Data needs cleaning</div>
                <div className="text-sm mt-1">
                  {hasDupes && (<span className="mr-4">Duplicates: <span className="font-medium">{profile.duplicates_rows}</span></span>)}
                  {missingTotal > 0 && (<span>Missing values: <span className="font-medium">{missingTotal}</span></span>)}
                </div>
              </div>
              <button
                onClick={onClean}
                disabled={!file || loading}
                className="shrink-0 inline-flex items-center px-3 py-1.5 rounded-md bg-amber-600 text-white hover:bg-amber-700 disabled:opacity-50 text-sm"
              >
                Clean now
              </button>
            </div>
          </div>
        )}

        {/* Data is clean message */}
        {profile && !needsClean && (
          <div className="border border-emerald-300 bg-emerald-50 text-emerald-900 rounded-md p-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="font-semibold">Data looks clean</div>
                <div className="text-sm mt-1">
                  No duplicate rows and no missing values detected.
                </div>
              </div>
            </div>
          </div>
        )}

        {/* File Info
        {filename && (
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-lg font-semibold mb-2 text-gray-900">File</h2>
            <div className="text-sm text-gray-800">{filename}</div>
          </div>
        )} */}

        {/* Cleaning (only when needed) */}
        {profile && needsClean && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold mb-4 text-gray-900">Data Cleaning</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <label className="flex items-center space-x-2 text-gray-900">
              <input
                type="checkbox"
                checked={cleaning.drop_dupes}
                onChange={(e) => setCleaning((s) => ({ ...s, drop_dupes: e.target.checked }))}
              />
              <span className="font-medium">Drop duplicate rows</span>
            </label>
            <label className="flex items-center space-x-2 text-gray-900">
              <input
                type="checkbox"
                checked={cleaning.fill_missing}
                onChange={(e) => setCleaning((s) => ({ ...s, fill_missing: e.target.checked }))}
              />
              <span className="font-medium">Fill missing values</span>
            </label>
            <label className="flex items-center space-x-2 text-gray-900">
              <input
                type="checkbox"
                checked={cleaning.enable_drop_high_missing}
                onChange={(e) => setCleaning((s) => ({ ...s, enable_drop_high_missing: e.target.checked }))}
              />
              <span className="font-medium">Drop columns with high missingness</span>
            </label>
            <div>
              <label className="block text-xs text-gray-700 mb-1">High missing threshold (0.5 - 0.95)</label>
              <input
                type="number"
                min={0.5}
                max={0.95}
                step={0.05}
                value={cleaning.high_missing_thresh}
                onChange={(e) => setCleaning((s) => ({ ...s, high_missing_thresh: Number(e.target.value) }))}
                className="border border-gray-300 rounded px-2 py-1 w-40 text-gray-900 placeholder-gray-400"
              />
            </div>
          </div>
          <div className="mt-4 flex items-center space-x-3">
            <button
              onClick={onClean}
              disabled={!file || loading}
              className="inline-flex items-center px-4 py-2 rounded-md bg-emerald-600 text-white hover:bg-emerald-700 disabled:opacity-50"
            >
              {loading ? "Cleaning..." : "Apply Cleaning"}
            </button>
            {cleanedB64 && (
              <button
                onClick={onDownloadCleaned}
                className="inline-flex items-center px-4 py-2 rounded-md bg-gray-100 text-gray-900 hover:bg-gray-200"
              >
                Download cleaned data
              </button>
            )}
          </div>
        </div>
        )}

        {/* Data Profile (raw JSON) - single collapsible */}
        {profile && (!needsClean || isClean) && (
          <details className="bg-white rounded-lg shadow-sm border border-gray-200">
            <summary className="cursor-pointer select-none px-6 py-4 text-lg font-semibold text-gray-900">Data Profile (raw JSON)</summary>
            <div className="px-6 pb-6">
              <div className="mt-2 bg-gray-50 border border-gray-200 rounded p-3 overflow-auto max-h-96">
                <pre className="text-xs leading-5 text-gray-900 whitespace-pre-wrap">{JSON.stringify(profile, null, 2)}</pre>
              </div>
            </div>
          </details>
        )}




        {/* Data Preview (collapsible) */}
        {preview && (!needsClean || isClean) && (
          <details open className="bg-white rounded-lg shadow-sm border border-gray-200">
            <summary className="cursor-pointer select-none px-6 py-4 text-lg font-semibold text-gray-900">Data Preview</summary>
            <div className="px-6 pb-6 overflow-auto">
              <table className="min-w-full text-sm">
                <thead>
                  <tr>
                    {Object.keys(preview[0] || {}).map((col) => (
                      <th key={col} className="border-b px-2 py-2 text-left text-gray-900">
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {preview.slice(0, 5).map((row, idx) => (
                    <tr key={idx} className="odd:bg-gray-50">
                      {Object.keys(preview[0] || {}).map((col) => (
                        <td key={col} className="border-b px-2 py-2 text-gray-900">
                          {String(row[col])}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        )}


        {/* Visualization (collapsible) */}
        {profile && (!needsClean || isClean) && (
          <details open className="bg-white rounded-lg shadow-sm border border-gray-200">
            <summary className="cursor-pointer select-none px-6 py-4 text-lg font-semibold text-gray-900">Visualization</summary>
            <div className="px-6 pb-6 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <label className="block text-xs text-gray-700 mb-1">Chart type</label>
                <select
                  value={vizParams.chart_type}
                  onChange={(e) => setVizParams((s) => ({ ...s, chart_type: e.target.value as any }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                >
                  <option>Bar</option>
                  <option>Line</option>
                  <option>Scatter</option>
                  <option>Histogram</option>
                  <option>Pie</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">X</label>
                <select
                  value={vizParams.x}
                  onChange={(e) => setVizParams((s) => ({ ...s, x: e.target.value }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                >
                  <option value="" disabled>Select column</option>
                  {(profile?.columns || []).map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">Y (optional)</label>
                <select
                  value={vizParams.y}
                  onChange={(e) => setVizParams((s) => ({ ...s, y: e.target.value }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                >
                  <option value="">None</option>
                  {(profile?.columns || []).map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">Color (optional)</label>
                <select
                  value={vizParams.color}
                  onChange={(e) => setVizParams((s) => ({ ...s, color: e.target.value }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                >
                  <option value="">None</option>
                  {(profile?.columns || []).map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">Aggregation</label>
                <select
                  value={vizParams.agg}
                  onChange={(e) => setVizParams((s) => ({ ...s, agg: e.target.value as any }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                >
                  <option>sum</option>
                  <option>mean</option>
                  <option>count</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">Top-K</label>
                <input
                  type="number"
                  min={1}
                  max={50}
                  value={vizParams.top_k}
                  onChange={(e) => setVizParams((s) => ({ ...s, top_k: Number(e.target.value) }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 placeholder-gray-500 bg-white"
                />
              </div>
            </div>
            <div className="mt-4 px-6 pb-6">
              {(() => {
                const dt = profile?.dtypes || {};
                const typeOf = (c: string) => (c ? (dt[c] ?? "unknown") : "-");
                const isNum = (c: string) => /int|float|double|number|decimal/i.test(typeOf(c));
                const isCat = (c: string) => !isNum(c);
                const requiresY = ["Bar", "Line", "Scatter"].includes(vizParams.chart_type);

                let guidance = "";
                if (vizParams.chart_type === "Bar") {
                  guidance = "Bar: X categorical (recommended) and Y numeric. If X is categorical, Y will be aggregated by X using the selected Aggregation.";
                } else if (vizParams.chart_type === "Line") {
                  guidance = "Line: X time or ordered/categorical, Y numeric. Ideal for trends over X.";
                } else if (vizParams.chart_type === "Scatter") {
                  guidance = "Scatter: X numeric and Y numeric to show relationship between two measures.";
                } else if (vizParams.chart_type === "Histogram") {
                  guidance = "Histogram: X only. Shows the distribution of X (counts). Y is ignored.";
                } else if (vizParams.chart_type === "Pie") {
                  guidance = "Pie: X categorical. With no Y → counts of X. With numeric Y → aggregated Y by X.";
                }

                const xType = typeOf(vizParams.x);
                const yType = typeOf(vizParams.y);
                const issues: string[] = [];
                if (vizParams.chart_type === "Scatter") {
                  if (vizParams.x && !isNum(vizParams.x)) issues.push("X should be numeric for Scatter.");
                  if (vizParams.y && !isNum(vizParams.y)) issues.push("Y should be numeric for Scatter.");
                }
                if (vizParams.chart_type === "Bar" || vizParams.chart_type === "Line") {
                  if (vizParams.y && !isNum(vizParams.y)) issues.push("Y should be numeric for Bar/Line.");
                }
                if (vizParams.chart_type === "Pie" && vizParams.y && !isNum(vizParams.y)) {
                  issues.push("Y should be numeric when provided for Pie (otherwise leave Y empty for counts).");
                }

                return (
                  <div className="text-xs text-gray-700 mb-2 space-y-1">
                    <div>{guidance}</div>
                    <div className="text-gray-600">Selected types → X: <span className="font-medium">{xType}</span>{requiresY || vizParams.chart_type === "Pie" ? (<span>, Y: <span className="font-medium">{yType}</span></span>) : null}</div>
                    {issues.length > 0 && (
                      <ul className="list-disc ml-5 text-amber-700">
                        {issues.map((m, i) => (
                          <li key={i}>{m}</li>
                        ))}
                      </ul>
                    )}
                    </div>
                );
              })()}
              <button
                onClick={onVisualize}
                disabled={(() => {
                  const requiresY = ["Bar", "Line", "Scatter"].includes(vizParams.chart_type);
                  if (!file || loading || !vizParams.x) return true;
                  if (requiresY && !vizParams.y) return true;
                  return false;
                })()}
                className="inline-flex items-center px-4 py-2 rounded-md bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50"
              >
                {loading ? "Rendering..." : "Render"}
              </button>
            </div>

            {vizData && (
              <div className="mt-4 overflow-auto px-6 pb-6">
                <div className="mb-4">
                  {renderChart()}
                </div>
                {/* <table className="min-w-full text-sm">
                  <thead>
                    <tr>
                      {vizData.columns.map((c) => (
                        <th key={c} className="border-b px-2 py-2 text-left text-gray-900">{c}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {vizData.rows.map((row, idx) => (
                      <tr key={idx} className="odd:bg-gray-50">
                        {vizData.columns.map((c) => (
                          <td key={c} className="border-b px-2 py-2 text-gray-900">{String(row[c])}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table> */}
              </div>
            )}
          </details>
        )}

                {/* Predictive Modeling Agent */}
                {profile && (!needsClean || isClean) && (
          <details open className="bg-white rounded-lg shadow-sm border border-gray-200">
            <summary className="cursor-pointer select-none px-6 py-4 text-lg font-semibold text-gray-900">Predictive Modeling Agent</summary>
            <div className="px-6 pb-6 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div>
                <label className="block text-xs text-gray-700 mb-1">Target column</label>
                <select
                  value={modelParams.target_col}
                  onChange={(e) => setModelParams((s) => ({ ...s, target_col: e.target.value }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                >
                  <option value="" disabled>Select target</option>
                  {(profile?.columns || []).map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">Problem type</label>
                <select
                  value={modelParams.problem_override}
                  onChange={(e) => setModelParams((s) => ({ ...s, problem_override: e.target.value as any }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                >
                  <option value="auto">auto</option>
                  <option value="classification">classification</option>
                  <option value="regression">regression</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">Test size</label>
                <input
                  type="number"
                  step={0.05}
                  min={0.1}
                  max={0.5}
                  value={modelParams.test_size}
                  onChange={(e) => setModelParams((s) => ({ ...s, test_size: Number(e.target.value) }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                />
              </div>
              <div className="flex items-center gap-2">
                <input
                  id="scale_numeric"
                  type="checkbox"
                  checked={modelParams.scale_numeric}
                  onChange={(e) => setModelParams((s) => ({ ...s, scale_numeric: e.target.checked }))}
                />
                <label htmlFor="scale_numeric" className="text-gray-900">Standardize numeric features</label>
              </div>
              <div className="flex items-center gap-2">
                <input
                  id="leakage_scan"
                  type="checkbox"
                  checked={modelParams.leakage_scan}
                  onChange={(e) => setModelParams((s) => ({ ...s, leakage_scan: e.target.checked }))}
                />
                <label htmlFor="leakage_scan" className="text-gray-900">Scan & drop leaky features</label>
              </div>
              <div className="flex items-center gap-2">
                <input
                  id="do_cv"
                  type="checkbox"
                  checked={modelParams.do_cv}
                  onChange={(e) => setModelParams((s) => ({ ...s, do_cv: e.target.checked }))}
                />
                <label htmlFor="do_cv" className="text-gray-900">Compute 5-Fold CV score</label>
              </div>
              <div className="flex items-center gap-2">
                <input
                  id="auto_regularize"
                  type="checkbox"
                  checked={modelParams.auto_regularize}
                  onChange={(e) => setModelParams((s) => ({ ...s, auto_regularize: e.target.checked }))}
                />
                <label htmlFor="auto_regularize" className="text-gray-900">Auto-regularize if overfitting</label>
              </div>
              <div>
                <label className="block text-xs text-gray-700 mb-1">Overfitting gap threshold</label>
                <input
                  type="number"
                  step={0.01}
                  min={0}
                  max={0.3}
                  value={modelParams.reg_gap_thresh}
                  onChange={(e) => setModelParams((s) => ({ ...s, reg_gap_thresh: Number(e.target.value) }))}
                  className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                />
              </div>
              <div className="flex items-center gap-2">
                <input
                  id="time_split"
                  type="checkbox"
                  checked={modelParams.time_split}
                  onChange={(e) => setModelParams((s) => ({ ...s, time_split: e.target.checked }))}
                />
                <label htmlFor="time_split" className="text-gray-900">Use time-based split</label>
              </div>
              {modelParams.time_split && (
                <div>
                  <label className="block text-xs text-gray-700 mb-1">Datetime column</label>
                  <select
                    value={modelParams.date_col}
                    onChange={(e) => setModelParams((s) => ({ ...s, date_col: e.target.value }))}
                    className="border border-gray-300 rounded px-2 py-1 w-full text-gray-900 bg-white"
                  >
                    <option value="">Select column</option>
                    {(profile?.columns || []).map((c) => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
              )}
            </div>
            <div className="px-6 pb-6">
              <button
                onClick={onRunModel}
                disabled={!file || modelLoading || !modelParams.target_col}
                className="inline-flex items-center px-4 py-2 rounded-md bg-emerald-600 text-white hover:bg-emerald-700 disabled:opacity-50"
              >
                {modelLoading ? "Running..." : "Run Automated Modeling Pipeline"}
              </button>
              {modelError && <div className="text-red-600 text-sm mt-2">{modelError}</div>}
              {modelLoading && (
                <div className="mt-3 space-y-2">
                  <div className="border border-blue-200 bg-blue-50 text-blue-900 rounded p-3">
                    {trainNames[0]?.includes('Detecting')
                      ? `Agent is detecting problem type for target '${modelParams.target_col}'...`
                      : `Preparing training...`}
                  </div>
                  <div className="text-sm text-gray-700">
                    {trainNames.length > 0 ? `Training ${trainNames[Math.min(trainIdx, trainNames.length-1)]}... (${(Math.min(trainIdx+1, trainNames.length))}/${trainNames.length})` : 'Running modeling pipeline...'}
                  </div>
                  <div className="w-full bg-gray-200 rounded h-2">
                    <div className="bg-blue-500 h-2 rounded" style={{ width: `${Math.round(((Math.min(trainIdx+1, Math.max(trainNames.length, 1))) / Math.max(trainNames.length, 1)) * 100)}%` }} />
                  </div>
                </div>
              )}
            </div>
            {modelOut && (
              <div className="px-6 pb-6 text-sm text-gray-900 space-y-4">
                {/* Completion banner */}
                <div className="border border-emerald-200 bg-emerald-50 text-emerald-900 rounded p-3">Automated modeling pipeline complete!</div>
                {(() => {
                  // Heuristic quality gate: warn if metrics are weak
                  const lb = Array.isArray(modelOut.leaderboard) ? modelOut.leaderboard : [];
                  if (lb.length === 0) return null;
                  const top = lb[0] || {} as any;
                  const poor = modelOut.problem === 'classification'
                    ? ((top.accuracy ?? 0) < 0.6 && (top.f1_macro ?? 0) < 0.6)
                    : ((top.r2 ?? -1) < 0.3);
                  if (!poor) return null;
                  const msg = modelOut.problem === 'classification'
                    ? `Low performance: accuracy ${(top.accuracy ?? 0).toFixed(3)}${top.f1_macro !== undefined ? `, F1-macro ${(top.f1_macro ?? 0).toFixed(3)}` : ''}. Consider more data, better features, or different split.`
                    : `Low performance: R² ${(top.r2 ?? 0).toFixed(3)}${top.rmse !== undefined ? `, RMSE ${(top.rmse ?? 0).toFixed(3)}` : ''}. Consider more data, non-linear models, or feature engineering.`;
                  return (
                    <div className="border border-amber-300 bg-amber-50 text-amber-900 rounded p-3">
                      {msg}
                    </div>
                  );
                })()}
                {modelOut.created_datetime_features && Object.keys(modelOut.created_datetime_features).length > 0 && (
                  <div className="border border-blue-200 bg-blue-50 text-blue-900 rounded p-3">
                    Added datetime features → {Object.entries(modelOut.created_datetime_features).map(([k, v]) => `${k}: [${(v as string[]).join(', ')}]`).join('; ')}
                  </div>
                )}

                {/* Best model summary */}
                {modelOut.best_model && (
                  <div className="border rounded p-3">
                    <div className="font-medium mb-1">Agent's Recommendation</div>
                    {modelOut.problem === 'classification' ? (
                      <div className="text-sm text-gray-800">
                        <span className="font-semibold">{modelOut.best_model}</span> is the best model based on accuracy.
                        {Array.isArray(modelOut.leaderboard) && modelOut.leaderboard.length > 0 && (
                          <> Achieved accuracy of <span className="font-semibold">{(modelOut.leaderboard[0].accuracy ?? 0).toFixed(3)}</span>
                          {modelOut.leaderboard[0].f1_macro !== undefined ? (
                            <> and F1-macro of <span className="font-semibold">{(modelOut.leaderboard[0].f1_macro ?? 0).toFixed(3)}</span></>
                          ) : null} on the test split.</>
                        )}
                      </div>
                    ) : (
                      <div className="text-sm text-gray-800">
                        <span className="font-semibold">{modelOut.best_model}</span> is the best model based on R-squared.
                        {Array.isArray(modelOut.leaderboard) && modelOut.leaderboard.length > 0 && (
                          <> Achieved R² of <span className="font-semibold">{(modelOut.leaderboard[0].r2 ?? 0).toFixed(3)}</span> with RMSE <span className="font-semibold">{(modelOut.leaderboard[0].rmse ?? 0).toFixed(3)}</span>.</>
                        )}
                      </div>
                    )}
                    </div>
                )}
                {/* Leaderboard */}
                {Array.isArray(modelOut.leaderboard) && modelOut.leaderboard.length > 0 && (
                  <div className="border rounded p-3">
                    <div className="font-medium mb-2">Model Leaderboard</div>
                    <div className="overflow-auto">
                      <table className="min-w-full text-xs">
                        <thead>
                          <tr>
                            <th className="border-b px-2 py-1 text-left">model</th>
                            {modelOut.problem === 'classification' ? (
                              <>
                                <th className="border-b px-2 py-1 text-left">accuracy</th>
                                <th className="border-b px-2 py-1 text-left">f1_macro</th>
                                <th className="border-b px-2 py-1 text-left">accuracy_train</th>
                              </>
                            ) : (
                              <>
                                <th className="border-b px-2 py-1 text-left">mae</th>
                                <th className="border-b px-2 py-1 text-left">rmse</th>
                                <th className="border-b px-2 py-1 text-left">r2</th>
                                <th className="border-b px-2 py-1 text-left">r2_train</th>
                              </>
                            )}
                            <th className="border-b px-2 py-1 text-left">overfitting_gap</th>
                            {modelOut.leaderboard.some((r: any) => r.cv_mean !== undefined) && (
                              <>
                                <th className="border-b px-2 py-1 text-left">cv_mean</th>
                                <th className="border-b px-2 py-1 text-left">cv_std</th>
                              </>
                            )}
                          </tr>
                        </thead>
                        <tbody>
                          {modelOut.leaderboard.map((r: any, idx: number) => (
                            <tr key={idx} className="odd:bg-gray-50">
                              <td className="border-b px-2 py-1">{r.model}</td>
                              {modelOut.problem === 'classification' ? (
                                <>
                                  <td className="border-b px-2 py-1">{r.accuracy?.toFixed?.(3) ?? '-'}</td>
                                  <td className="border-b px-2 py-1">{r.f1_macro?.toFixed?.(3) ?? '-'}</td>
                                  <td className="border-b px-2 py-1">{r.accuracy_train?.toFixed?.(3) ?? '-'}</td>
                                </>
                              ) : (
                                <>
                                  <td className="border-b px-2 py-1">{r.mae?.toFixed?.(3) ?? '-'}</td>
                                  <td className="border-b px-2 py-1">{r.rmse?.toFixed?.(3) ?? '-'}</td>
                                  <td className="border-b px-2 py-1">{r.r2?.toFixed?.(3) ?? '-'}</td>
                                  <td className="border-b px-2 py-1">{r.r2_train?.toFixed?.(3) ?? '-'}</td>
                                </>
                              )}
                              <td className="border-b px-2 py-1">{r.overfitting_gap?.toFixed?.(3) ?? '-'}</td>
                              {r.cv_mean !== undefined && (
                                <>
                                  <td className="border-b px-2 py-1">{r.cv_mean?.toFixed?.(3) ?? '-'}</td>
                                  <td className="border-b px-2 py-1">{r.cv_std?.toFixed?.(3) ?? '-'}</td>
                                </>
                              )}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}

                {/* Deep Dive (collapsed by default) */}
                {modelOut.deep_dive && (
                  <details className="border rounded">
                    <summary className="cursor-pointer select-none px-3 py-2 font-medium">Best Model Deep Dive: {modelOut.best_model}</summary>
                    <div className="p-3">
                    {/* Regression: residuals vs predicted */}
                    {modelOut.problem === 'regression' && modelOut.deep_dive.residuals_vs_predicted ? (
                      <div className="w-full h-80">
                        <ResponsiveContainer width="100%" height="100%">
                          <ScatterChart>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="predicted" name="predicted" />
                            <YAxis dataKey="residuals" name="residuals" />
                            <Tooltip />
                            <Legend />
                            <Scatter data={modelOut.deep_dive.residuals_vs_predicted.predicted.map((p: number, i: number) => ({ predicted: p, residuals: modelOut.deep_dive.residuals_vs_predicted.residuals[i] }))} fill="#60a5fa" />
                          </ScatterChart>
                        </ResponsiveContainer>
                      </div>
                    ) : null}
                    {/* Classification: confusion matrix */}
                    {modelOut.problem === 'classification' && modelOut.deep_dive.confusion_matrix ? (
                      <div>
                        <div className="text-xs text-gray-700 mb-2">Confusion Matrix</div>
                        <div className="w-full flex justify-center">
                          <div className="inline-block border p-2">
                          <table className="text-sm md:text-base">
                            <tbody>
                              {modelOut.deep_dive.confusion_matrix.matrix.map((row: number[], rIdx: number) => (
                                <tr key={rIdx}>
                                  {row.map((val: number, cIdx: number) => (
                                    <td
                                      key={cIdx}
                                      className="w-16 h-12 text-center border font-medium"
                                      style={{ backgroundColor: `rgba(99,102,241,${Math.min(1, val / (Math.max(...row, 1)) || 0)})`, color: '#111827', minWidth: '4rem' }}
                                    >
                                      {val}
                                    </td>
                                  ))}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                          </div>
                        </div>
                      </div>
                    ) : null}

                    {/* Feature importance bar chart if available */}
                    {Array.isArray(modelOut.deep_dive.feature_importance) && modelOut.deep_dive.feature_importance.length > 0 && (
                      <div className="mt-4">
                        <div className="text-xs text-gray-700 mb-2">Top Feature Importances</div>
                        <div className="w-full h-96">
                          <ResponsiveContainer width="100%" height="100%">
                            <BarChart
                              data={modelOut.deep_dive.feature_importance.slice(0, 20).map((d: any) => ({ feature: String(d.feature), importance: Number(d.importance) }))}
                              layout="vertical"
                              margin={{ top: 10, right: 20, left: 80, bottom: 10 }}
                            >
                              <CartesianGrid strokeDasharray="3 3" />
                              <XAxis type="number" domain={[0, 'dataMax']} />
                              <YAxis type="category" dataKey="feature" width={150} />
                              <Tooltip />
                              <Legend />
                              <Bar dataKey="importance" fill="#93c5fd" />
                            </BarChart>
                          </ResponsiveContainer>
                        </div>
                      </div>
                    )}
                    </div>
                  </details>
                )}
              </div>
            )}
          </details>
        )}



      </div>
      {/* Predict with trained model */}
      {modelOut?.model_id && (
        <div className="mt-6 bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold mb-3 text-gray-900">Predict with trained model</h2>
          <div className="text-xs text-gray-600 mb-3">Model ID: <span className="font-mono">{modelOut.model_id}</span></div>
          <div className="flex flex-col md:flex-row md:items-center md:space-x-4 space-y-3 md:space-y-0">
            <input type="file" accept=".csv,.tsv,.txt,.xlsx,.xls" onChange={(e) => setPredictFile(e.target.files?.[0] || null)} className="block text-sm text-gray-900" />
            <button onClick={onPredict} disabled={!predictFile || predictLoading} className="inline-flex items-center px-4 py-2 rounded-md bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50">
              {predictLoading ? "Predicting..." : "Run Prediction"}
            </button>
            {predictB64 && (
              <button onClick={downloadPredictExcel} className="inline-flex items-center px-4 py-2 rounded-md bg-emerald-600 text-white hover:bg-emerald-700">Download Excel</button>
            )}
          </div>
          {predictError && <div className="text-red-600 text-sm mt-2">{predictError}</div>}
          {predictRows && (
            <div className="mt-4 overflow-auto">
              <table className="min-w-full text-sm">
                <thead>
                  <tr>
                    {Object.keys(predictRows[0] || {}).map((c) => (
                      <th key={c} className="border-b px-2 py-1 text-left text-gray-900">{c}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {predictRows.slice(0, 5).map((r, i) => (
                    <tr key={i} className="odd:bg-gray-50">
                      {Object.keys(predictRows[0] || {}).map((c) => (
                        <td key={c} className="border-b px-2 py-1 text-gray-900">{String(r[c])}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </DashboardLayout>
  );
}

export default function DataAgentPage() {
  return (
    <ProtectedRoute requiredPermission={PERMISSIONS.CHAT_BASIC}>
      <DataAgentContent />
    </ProtectedRoute>
  );
}



