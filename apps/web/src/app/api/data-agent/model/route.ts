import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";

export async function POST(req: NextRequest) {
  try {
    const form = await req.formData();
    const file = form.get("file");
    if (!file || typeof file !== "object") {
      return NextResponse.json({ error: "Missing file" }, { status: 400 });
    }

    const fastapiBase = process.env.FASTAPI_URL || process.env.NEXT_PUBLIC_FASTAPI_URL || "http://localhost:8000";

    const backendForm = new FormData();
    const filename = (file as any)?.name || "upload.csv";
    backendForm.append("file", file as Blob, filename);
    backendForm.append("target_col", String(form.get("target_col") ?? ""));
    backendForm.append("problem_override", String(form.get("problem_override") ?? "auto"));
    backendForm.append("test_size", String(form.get("test_size") ?? "0.2"));
    backendForm.append("scale_numeric", String(form.get("scale_numeric") ?? "true"));
    backendForm.append("leakage_scan", String(form.get("leakage_scan") ?? "true"));
    backendForm.append("do_cv", String(form.get("do_cv") ?? "false"));
    backendForm.append("time_split", String(form.get("time_split") ?? "false"));
    backendForm.append("auto_regularize", String(form.get("auto_regularize") ?? "true"));
    backendForm.append("reg_gap_thresh", String(form.get("reg_gap_thresh") ?? "0.05"));
    const dateCol = form.get("date_col");
    if (dateCol != null) backendForm.append("date_col", String(dateCol));

    const res = await fetch(`${fastapiBase}/data-agent/model`, {
      method: "POST",
      body: backendForm,
    });

    if (!res.ok) {
      const text = await res.text().catch(() => res.statusText);
      return NextResponse.json({ error: text || "Modeling failed" }, { status: res.status });
    }

    const data = await res.json();
    return NextResponse.json(data);
  } catch (e: any) {
    return NextResponse.json({ error: e?.message || "Model proxy failed" }, { status: 500 });
  }
}
