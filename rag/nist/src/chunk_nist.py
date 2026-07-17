import argparse
from pathlib import Path
from PyPDF2 import PdfReader
import yaml
import re

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / 'config.yaml'


def load_config(path: Path):
    if not path.exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def text_from_pdf(path: Path):
    reader = PdfReader(str(path))
    parts = []
    for p in reader.pages:
        try:
            parts.append(p.extract_text() or '')
        except Exception:
            parts.append('')
    return '\n'.join(parts)


def chunk_text(text: str, words_per_chunk: int, overlap: int):
    words = re.split(r'\s+', text)
    chunks = []
    i = 0
    step = words_per_chunk - overlap
    while i < len(words):
        chunk = ' '.join(words[i:i+words_per_chunk]).strip()
        if chunk:
            chunks.append(chunk)
        i += step
    return chunks


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--file', '-f', required=True)
    p.add_argument('--config', '-c', default=str(DEFAULT_CONFIG))
    p.add_argument('--outdir', '-o', default=None)
    args = p.parse_args()

    cfg = load_config(Path(args.config))
    wp = cfg.get('chunk_size_words', 300)
    ov = cfg.get('chunk_overlap_words', 50)
    outdir = Path(args.outdir or Path(__file__).resolve().parents[2] / 'external' / 'chunks' / 'nist')
    outdir.mkdir(parents=True, exist_ok=True)

    text = text_from_pdf(Path(args.file))
    chunks = chunk_text(text, wp, ov)

    for idx, c in enumerate(chunks):
        fn = outdir / f'nist_chunk_{idx:04d}.txt'
        fn.write_text(c, encoding='utf-8')

    print('Wrote', len(chunks), 'chunks to', outdir)


if __name__ == '__main__':
    main()
