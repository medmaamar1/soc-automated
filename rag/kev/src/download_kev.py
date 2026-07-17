import argparse
import requests
from pathlib import Path
import yaml

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config.yaml"


def load_config(path: Path):
    if not path.exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def download(url: str, out: Path, force: bool = False):
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and not force:
        print('Using existing file', out)
        return out
    print('Downloading', url)
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    out.write_bytes(r.content)
    print('Saved to', out)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', '-o', default=None)
    p.add_argument('--config', '-c', default=str(DEFAULT_CONFIG))
    p.add_argument('--force', action='store_true')
    args = p.parse_args()

    cfg = load_config(Path(args.config))
    url = cfg.get('source_url')
    out = Path(args.output or cfg.get('default_output') or 'data/known_exploited_vulnerabilities.json')

    if not url:
        raise SystemExit('No source URL in config')

    download(url, out, force=args.force)


if __name__ == '__main__':
    main()
