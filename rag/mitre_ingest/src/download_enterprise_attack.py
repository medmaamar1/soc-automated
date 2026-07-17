import argparse
import os
import requests
import yaml
from pathlib import Path

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config.yaml"


def load_config(path: Path):
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def download(url: str, outpath: Path, force: bool = False):
    outpath.parent.mkdir(parents=True, exist_ok=True)
    if outpath.exists() and not force:
        print(f"Using existing file {outpath}")
        return outpath
    print(f"Downloading {url} -> {outpath}")
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    outpath.write_bytes(resp.content)
    print("Download complete")
    return outpath


def main():
    p = argparse.ArgumentParser(description="Download MITRE enterprise-attack JSON")
    p.add_argument("--output", "-o", default=None, help="Output path for enterprise-attack.json")
    p.add_argument("--config", "-c", default=str(DEFAULT_CONFIG), help="Path to config.yaml")
    p.add_argument("--url", default=None, help="Override download URL")
    p.add_argument("--force", action="store_true", help="Force re-download")
    args = p.parse_args()

    cfg = load_config(Path(args.config))
    url = args.url or cfg.get("source_url")
    out = Path(args.output or cfg.get("default_output") or "data/enterprise-attack.json")

    if not url:
        raise SystemExit("No source URL configured; provide --url or update config.yaml")

    download(url, out, force=args.force)


if __name__ == "__main__":
    main()
