import argparse
from pathlib import Path
import yaml

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / 'config.yaml'


def load_config(path: Path):
    if not path.exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--chunks-dir', '-d', required=True)
    args = p.parse_args()

    pth = Path(args.chunks_dir)
    if not pth.exists():
        raise SystemExit('Chunks dir not found')
    files = list(sorted(pth.glob('*.txt')))
    print('Chunks found:', len(files))
    sizes = [len(f.read_text(encoding='utf-8').split()) for f in files]
    if sizes:
        print('Min words:', min(sizes), 'Max words:', max(sizes), 'Avg:', sum(sizes)/len(sizes))


if __name__ == '__main__':
    main()
