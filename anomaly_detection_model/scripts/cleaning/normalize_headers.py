import os
import re
import json
import argparse
from typing import List, Tuple, Dict

import pandas as pd


def clean_col(c: str) -> str:
    """Clean a single column name: remove BOMs, replacement chars, trim and normalize whitespace/punctuation."""
    if pd.isna(c):
        return ""
    s = str(c)
    s = s.replace("\ufeff", "").replace("\ufffd", " ")
    s = s.strip()
    s = re.sub(r"\s+", " ", s)
    # collapse common separators to single space
    s = re.sub(r"[,;:\(\)\[\]\/\\]+", " ", s)
    s = s.replace(" .", ".")
    s = s.strip()
    return s


def ensure_unique(cols: List[str]) -> List[str]:
    """Append .1, .2 suffixes to duplicate column names to ensure uniqueness."""
    seen: Dict[str, int] = {}
    out: List[str] = []
    for c in cols:
        base = c or "col"
        if base not in seen:
            seen[base] = 0
            out.append(base)
        else:
            seen[base] += 1
            out.append(f"{base}.{seen[base]}")
    return out


def process_file(path: str, out_dir: str, chunksize: int = 200_000) -> Tuple[List[Tuple[str, str]], str]:
    """Read header, produce cleaned unique column names, and write a normalized copy to out_dir.

    Returns mapping (original->cleaned) and output path.
    """
    os.makedirs(out_dir, exist_ok=True)
    try:
        hdr = pd.read_csv(path, nrows=0).columns.tolist()
    except Exception:
        # fallback: read first line manually
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            first = f.readline()
            hdr = [c.strip() for c in first.split(",")]

    cleaned = [clean_col(c) for c in hdr]
    unique = ensure_unique(cleaned)
    mapping = list(zip(hdr, unique))

    out_path = os.path.join(out_dir, os.path.basename(path))
    first_write = True
    # stream and rename columns present in chunk
    for chunk in pd.read_csv(path, chunksize=chunksize, dtype=str):
        rename_map = {orig: new for orig, new in mapping if orig in chunk.columns}
        chunk = chunk.rename(columns=rename_map)
        # ensure all columns exist and order them
        for c in unique:
            if c not in chunk.columns:
                chunk[c] = pd.NA
        chunk = chunk[unique]
        if first_write:
            chunk.to_csv(out_path, index=False, mode="w", encoding="utf-8")
            first_write = False
        else:
            chunk.to_csv(out_path, index=False, header=False, mode="a", encoding="utf-8")

    return mapping, out_path


def main():
    parser = argparse.ArgumentParser(description="Normalize CSV headers across files and write cleaned copies.")
    parser.add_argument("--src-dir", default=os.path.join("02_SIEM_Install", "data", "MachineLearningCVE"), help="Source directory with CSV files")
    parser.add_argument("--combined", default=os.path.join("02_SIEM_Install", "data", "combined_MachineLearningCVE.csv"), help="Optional combined CSV to include")
    parser.add_argument("--out-dir", default=os.path.join("02_SIEM_Install", "data", "preprocessing", "normalized_headers"), help="Output directory for normalized CSVs")
    parser.add_argument("--chunksize", type=int, default=200000)
    args = parser.parse_args()

    src = args.src_dir
    combined = args.combined
    out_dir = args.out_dir
    chunksize = args.chunksize

    os.makedirs(out_dir, exist_ok=True)
    mapping_rows = []
    all_mappings = {}

    files = []
    if os.path.isdir(src):
        files.extend([os.path.join(src, f) for f in sorted(os.listdir(src)) if f.lower().endswith(".csv")])
    if os.path.exists(combined):
        files.append(combined)

    for f in files:
        mapping, outp = process_file(f, out_dir, chunksize=chunksize)
        all_mappings[os.path.basename(f)] = {orig: new for orig, new in mapping}
        for orig, new in mapping:
            mapping_rows.append({"file": os.path.basename(f), "original": orig, "cleaned": new, "output": os.path.basename(outp)})

    print("Normalized headers written to", out_dir)


if __name__ == "__main__":
    main()
