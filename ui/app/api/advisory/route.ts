import { NextRequest, NextResponse } from "next/server";
import { writeFile, mkdir } from "fs/promises";
import path from "path";

const FASTAPI_URL = process.env.FASTAPI_URL ?? "http://localhost:8000";

// FastAPI only allows paths inside its data/reports directory
const FASTAPI_ROOT = process.env.FASTAPI_ROOT ?? path.resolve("d:/bharat-climate");
const UPLOAD_DIR = path.join(FASTAPI_ROOT, "data", "reports");

export async function POST(req: NextRequest) {
  try {
    const formData = await req.formData();
    const file = formData.get("file") as File | null;
    const hazardType = formData.get("hazard_type") as string;
    const district = formData.get("district") as string;
    const query = formData.get("query") as string | null;

    if (!file) {
      return NextResponse.json({ error: "No file provided" }, { status: 400 });
    }

    // Ensure upload directory exists
    await mkdir(UPLOAD_DIR, { recursive: true });

    // Save file into FastAPI's allowed directory
    const safeName = file.name.replace(/[^a-zA-Z0-9._-]/g, "_");
    const savePath = path.join(UPLOAD_DIR, `upload_${Date.now()}_${safeName}`);
    const bytes = await file.arrayBuffer();
    await writeFile(savePath, Buffer.from(bytes));

    // Call FastAPI advisory endpoint with the allowed path
    const res = await fetch(`${FASTAPI_URL}/advisory`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        image_path: savePath,
        hazard_type: hazardType,
        district: district,
        query: query ?? undefined,
      }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      return NextResponse.json({ error: err.detail }, { status: res.status });
    }

    const data = await res.json();
    return NextResponse.json(data);
  } catch (err: unknown) {
    const msg = err instanceof Error ? err.message : "Internal error";
    return NextResponse.json({ error: msg }, { status: 500 });
  }
}
