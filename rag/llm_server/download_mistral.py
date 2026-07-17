"""Download Mistral-7B weights to a local directory using huggingface_hub.

Notes:
- This only downloads model files to disk; it does NOT load the model into memory.
- Mistral-7B is large; ensure you have ~20-40 GB free for safe operation on CPU.
- Provide HF token via env var `HUGGINGFACE_HUB_TOKEN` or `--token` flag.
"""
import argparse
import shutil
import os
from huggingface_hub import snapshot_download


def check_disk(path: str) -> int:
    total, used, free = shutil.disk_usage(path)
    return free


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out-dir', '-o', default=os.path.join(os.path.dirname(__file__), 'models', 'mistral-7b'))
    p.add_argument('--model-id', default='mistral-ai/mistral-7b')
    p.add_argument('--token', default=os.environ.get('HUGGINGFACE_HUB_TOKEN'))
    p.add_argument('--yes', action='store_true')
    args = p.parse_args()

    out = os.path.abspath(args.out_dir)
    os.makedirs(out, exist_ok=True)

    free = check_disk(out)
    print('Free bytes at target:', free)
    print('Target dir:', out)
    print('Model id:', args.model_id)
    if not args.yes:
        print('This will download large model files (~several GB). Rerun with --yes to proceed.')
        return

    print('Starting download...')
    snapshot_download(repo_id=args.model_id, cache_dir=out, local_dir=out, token=args.token, allow_regex='.*')
    print('Download complete. Files stored in', out)


if __name__ == '__main__':
    main()
