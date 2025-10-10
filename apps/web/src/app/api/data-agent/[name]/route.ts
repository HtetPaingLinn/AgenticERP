import { NextRequest } from "next/server";
import fs from "fs";
import path from "path";

export async function GET(_req: NextRequest, { params }: { params: { name: string } }) {
  try {
    const allowed = new Set(["loyalty", "house_sales"]);
    const rawName = (params?.name || "").replace(/\.csv$/i, "");
    if (!allowed.has(rawName)) {
      return new Response("Not found", { status: 404 });
    }
    const filePath = path.join(process.cwd(), "src", "app", "api", "data-agent", `${rawName}.csv`);
    if (!fs.existsSync(filePath)) {
      return new Response("Not found", { status: 404 });
    }
    const data = await fs.promises.readFile(filePath);
    return new Response(data, {
      status: 200,
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": `inline; filename=${rawName}.csv`,
        "Cache-Control": "no-store",
      },
    });
  } catch (e: any) {
    return new Response(`Error: ${e?.message || "failed"}`, { status: 500 });
  }
}
