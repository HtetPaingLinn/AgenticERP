import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";

export async function POST(req: NextRequest) {
  try {
    const form = await req.formData();
    const file = form.get("file");
    const model_id = String(form.get("model_id") || "");
    if (!file || typeof file !== "object" || !model_id) {
      return NextResponse.json({ error: "Missing file or model_id" }, { status: 400 });
    }

    const fastapiBase = process.env.FASTAPI_URL || process.env.NEXT_PUBLIC_FASTAPI_URL || "http://localhost:8000";

    const backendForm = new FormData();
    const filename = (file as any)?.name || "predict.csv";
    backendForm.append("file", file as Blob, filename);
    backendForm.append("model_id", model_id);

    const res = await fetch(`${fastapiBase}/data-agent/predict`, { method: "POST", body: backendForm });
    if (!res.ok) {
      const txt = await res.text().catch(() => "");
      return NextResponse.json({ error: txt || "Predict failed" }, { status: res.status });
    }

    const data = await res.json();
    return NextResponse.json(data);
  } catch (e: any) {
    return NextResponse.json({ error: e?.message || "Predict proxy failed" }, { status: 500 });
  }
}
