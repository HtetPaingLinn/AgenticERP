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

    const drop_dupes = String(form.get("drop_dupes") ?? "true");
    const fill_missing = String(form.get("fill_missing") ?? "true");
    const enable_drop_high_missing = String(form.get("enable_drop_high_missing") ?? "false");
    const high_missing_thresh = String(form.get("high_missing_thresh") ?? "0.7");

    const backendForm = new FormData();
    const filename = (file as any)?.name || "upload.csv";
    backendForm.append("file", file as Blob, filename);
    backendForm.append("drop_dupes", drop_dupes);
    backendForm.append("fill_missing", fill_missing);
    backendForm.append("enable_drop_high_missing", enable_drop_high_missing);
    backendForm.append("high_missing_thresh", high_missing_thresh);

    const res = await fetch(`${fastapiBase}/data-agent/clean`, {
      method: "POST",
      body: backendForm,
    });

    if (!res.ok) {
      const text = await res.text().catch(() => res.statusText);
      return NextResponse.json({ error: text || "Clean failed" }, { status: res.status });
    }

    const data = await res.json();
    return NextResponse.json(data);
  } catch (e: any) {
    return NextResponse.json({ error: e?.message || "Clean proxy failed" }, { status: 500 });
  }
}
