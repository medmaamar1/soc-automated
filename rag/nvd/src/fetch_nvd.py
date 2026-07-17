import os
import requests
from pathlib import Path


FEEDS = [
    "https://nvd.nist.gov/feeds/json/cve/1.1/nvdcve-1.1-modified.json.gz",
    "https://nvd.nist.gov/feeds/json/cve/1.1/nvdcve-1.1-recent.json.gz",
]


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def download(url: str, out_dir: Path):
    filename = url.split('/')[-1]
    out_path = out_dir / filename
    if out_path.exists():
        print(f"Skipping existing: {out_path}")
        return out_path
    print(f"Downloading {url} -> {out_path}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    }
    resp = requests.get(url, stream=True, timeout=60, headers=headers)
    resp.raise_for_status()
    with open(out_path, 'wb') as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
    return out_path


def main():
    base = Path(__file__).resolve().parents[2]
    data_dir = base / 'external' / 'data'
    ensure_dir(data_dir)
    for url in FEEDS:
        try:
            download(url, data_dir)
        except Exception as e:
            print('Error downloading', url, e)


if __name__ == '__main__':
    main()
