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

    const chart_type = String(form.get("chart_type") ?? "Bar");
    const x = String(form.get("x") ?? "");
    const y = form.get("y");
    const color = form.get("color");
    const agg = String(form.get("agg") ?? "sum");
    const top_k = String(form.get("top_k") ?? "5");

    const backendForm = new FormData();
    const filename = (file as any)?.name || "upload.csv";
    backendForm.append("file", file as Blob, filename);
    backendForm.append("chart_type", chart_type);
    backendForm.append("x", x);
    if (y != null) backendForm.append("y", String(y));
    if (color != null) backendForm.append("color", String(color));
    backendForm.append("agg", agg);
    backendForm.append("top_k", top_k);

    const res = await fetch(`${fastapiBase}/data-agent/visualize`, {
      method: "POST",
      body: backendForm,
    });

    if (!res.ok) {
      const text = await res.text().catch(() => res.statusText);
      return NextResponse.json({ error: text || "Visualize failed" }, { status: res.status });
    }

    const data = await res.json();
    return NextResponse.json(data);
  } catch (e: any) {
    return NextResponse.json({ error: e?.message || "Visualize proxy failed" }, { status: 500 });
  }
}
