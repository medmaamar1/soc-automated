"""Chunk community playbook markdown files into JSON chunks.

Usage:
  python chunk_playbooks.py --repos external/IRM external/counteractive --outdir external/chunks/playbooks --chunk-words 500 --overlap 80

This script expects the repositories to already be cloned under the paths given in
`--repos`. It walks markdown files, extracts plain text, and writes chunk JSON files
with metadata for later embedding.
"""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from datetime import datetime


def extract_text_from_markdown(md_text: str) -> str:
    # crude markdown -> plain text: strip code blocks and markdown formatting
    # remove fenced code blocks
    text = re.sub(r"```[\s\S]*?```", "\n", md_text)
    # remove inline code
    text = re.sub(r"`([^`]*)`", r"\1", text)
    # remove headings markup
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    # remove links but keep link text
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    # remove other markdown punctuation
    text = re.sub(r"[*_]{1,3}", "", text)
    # collapse multiple newlines
    text = re.sub(r"\n{2,}", "\n\n", text)
    return text.strip()


def words(text: str):
    return text.split()


def chunk_words_list(words_list, chunk_size, overlap):
    i = 0
    n = len(words_list)
    while i < n:
        end = min(i + chunk_size, n)
        chunk = words_list[i:end]
        yield chunk
        if end == n:
            break
        i = end - overlap


def write_chunk(out_dir: Path, repo_name: str, rel_path: Path, chunk_id: int, content: str, seen_hashes: set = None):
    """Write a chunk JSON file. If `seen_hashes` is provided and the content
    hash is already present, skip writing and return None. Otherwise return
    the content hash string."""
    digest = hashlib.sha256(content.encode('utf-8')).hexdigest()
    # If dedupe set provided and digest already seen, skip
    if seen_hashes is not None and digest in seen_hashes:
        return None

    fname = f"{repo_name}--{rel_path.as_posix().replace('/', '_')}--chunk-{chunk_id}.json"
    out_path = out_dir / fname
    meta = {
        "source": repo_name,
        "file": rel_path.as_posix(),
        "title": rel_path.name,
        "chunk_id": chunk_id,
        "content": content,
        "content_hash": digest,
        "last_updated": datetime.utcnow().isoformat() + "Z",
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    if seen_hashes is not None:
        seen_hashes.add(digest)

    return digest
    return digest


def process_repo(repo_path: Path, out_dir: Path, chunk_words: int, overlap: int, seen_hashes: set = None):
    repo_name = repo_path.name
    md_files = list(repo_path.rglob('*.md')) + list(repo_path.rglob('*.markdown'))
    count = 0
    for md in md_files:
        try:
            txt = md.read_text(encoding='utf-8')
        except Exception:
            continue
        plain = extract_text_from_markdown(txt)
        w = words(plain)
        if not w:
            continue
        for cid, chunk in enumerate(chunk_words_list(w, chunk_words, overlap)):
            content = ' '.join(chunk)
            digest = write_chunk(out_dir, repo_name, md.relative_to(repo_path), cid, content, seen_hashes=seen_hashes)
            if digest is not None:
                count += 1
    return count


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repos', nargs='+', required=True, help='Paths to cloned repos')
    p.add_argument('--outdir', required=True)
    p.add_argument('--chunk-words', type=int, default=500)
    p.add_argument('--overlap', type=int, default=80)
    p.add_argument('--dedupe', action='store_true', help='Skip duplicate chunks across repos by content hash')
    args = p.parse_args()

    out_dir = Path(args.outdir)
    # clean target directory to ensure deterministic output
    if out_dir.exists():
        import shutil
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    total = 0
    seen_hashes = set() if args.dedupe else None
    for r in args.repos:
        repo = Path(r)
        if not repo.exists():
            print(f"Repository path not found: {repo}")
            continue
        print(f"Processing {repo} ...")
        c = process_repo(repo, out_dir, args.chunk_words, args.overlap, seen_hashes=seen_hashes)
        print(f"Wrote {c} chunks for {repo.name}")
        total += c
    print(f"Total chunks written: {total}")


if __name__ == '__main__':
    main()
