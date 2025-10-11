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

    const res = await fetch(`${fastapiBase}/data-agent/analyze`, {
      method: "POST",
      body: backendForm,
    });

    if (!res.ok) {
      const text = await res.text().catch(() => res.statusText);
      return NextResponse.json({ error: text || "Analyze failed" }, { status: res.status });
    }

    const data = await res.json();
    return NextResponse.json(data);
  } catch (e: any) {
    return NextResponse.json({ error: e?.message || "Analyze proxy failed" }, { status: 500 });
  }
}
