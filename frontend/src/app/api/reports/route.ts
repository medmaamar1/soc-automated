import { NextResponse } from "next/server";
import fs from "fs";
import path from "path";

const REPORTS_DIR = path.join(process.cwd(), "reports");

export async function GET() {
  try {
    const files = fs.readdirSync(REPORTS_DIR);
    const reportFiles = files
      .filter((f) => f.endsWith(".txt") || f.endsWith(".csv"))
      .map((name) => {
        const filePath = path.join(REPORTS_DIR, name);
        const stat = fs.statSync(filePath);
        return {
          name,
          path: "/reports/" + name,
          modified: stat.mtime.toISOString().slice(0, 19).replace("T", " "),
        };
      })
      .sort((a, b) => b.modified.localeCompare(a.modified));
    return NextResponse.json(reportFiles);
  } catch {
    return NextResponse.json([], { status: 200 });
  }
}
