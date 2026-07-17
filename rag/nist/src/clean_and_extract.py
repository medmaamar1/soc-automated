import argparse
import json
import re
from pathlib import Path
import hashlib
from typing import List
import requests
from requests.exceptions import RequestException
import os


def make_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def clean_text(s: str) -> str:
    # normalize whitespace
    s = s.replace('\r\n', '\n')
    s = re.sub(r'\s+', ' ', s)
    # remove emails and simple IPs to avoid accidental PII
    s = re.sub(r"[\w\.-]+@[\w\.-]+", '[REDACTED_EMAIL]', s)
    s = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", '[REDACTED_IP]', s)
    # strip non-printable
    s = ''.join(ch for ch in s if ch.isprintable())
    return s.strip()


def heuristic_ir_phase(text: str) -> List[str]:
    phases = []
    t = text.lower()
    if any(k in t for k in ['prepar', 'prepare', 'planning']):
        phases.append('preparation')
    if any(k in t for k in ['detect', 'identify', 'analysis', 'detection']):
        phases.append('detection')
    if any(k in t for k in ['contain', 'isolate', 'quarantine']):
        phases.append('containment')
    if any(k in t for k in ['eradica', 'remove threat', 'eradicate', 'cleanup']):
        phases.append('eradication')
    if any(k in t for k in ['recover', 'recovery', 'restore']):
        phases.append('recovery')
    if any(k in t for k in ['lesson', 'post-incident', 'post incident', 'after action']):
        phases.append('postincident')
    return phases or ['detection']


def heuristic_attack_categories(text: str) -> List[str]:
    cats = set()
    t = text.lower()
    if any(k in t for k in ['ddos', 'denial of service']):
        cats.add('ddos')
    if any(k in t for k in ['brute force', 'bruteforce']):
        cats.add('bruteforce')
    if any(k in t for k in ['ransom', 'ransomware']):
        cats.add('ransomware')
    if any(k in t for k in ['web', 'waf', 'http', 'sql injection', 'xss']):
        cats.add('webattack')
    if any(k in t for k in ['malware', 'botnet', 'virus']):
        cats.add('malware')
    if any(k in t for k in ['credential', 'password', 'account compromise']):
        cats.add('credential')
    if any(k in t for k in ['phish', 'phishing']):
        cats.add('phishing')
    if any(k in t for k in ['scan', 'port scan', 'reconnaissance']):
        cats.add('recon')
    return sorted(list(cats)) or ['general']


def process_chunks(chunks_dir: Path, out_file: Path):
    out = out_file
    out.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(chunks_dir.glob('*.txt'))
    results = []
    for idx, f in enumerate(files):
        txt = f.read_text(encoding='utf-8')
        cleaned = clean_text(txt)
        chash = make_hash(cleaned)

        # Use LLM extractor if requested via env flag in caller (we'll call external function)
        item = {
            'source': 'nist',
            'file': str(f.name),
            'chunk_id': idx,
            'content_hash': chash,
            'content': cleaned,
        }
        results.append(item)

    # write JSONL
    with open(out, 'w', encoding='utf-8') as fh:
        for it in results:
            fh.write(json.dumps(it, ensure_ascii=False) + '\n')

    print(f'Processed {len(results)} chunks, wrote metadata to {out}')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--chunks-dir', '-d', default=str(Path(__file__).resolve().parents[2] / 'external' / 'chunks' / 'nist'))
    p.add_argument('--out', '-o', default=str(Path(__file__).resolve().parents[2] / 'external' / 'chunks' / 'nist' / 'metadata.jsonl'))
    p.add_argument('--use-llm', action='store_true', help='Use local LLM to extract metadata (falls back to heuristics)')
    args = p.parse_args()
    chunks_dir = Path(args.chunks_dir)
    out_file = Path(args.out)
    if not chunks_dir.exists():
        raise SystemExit('Chunks dir not found: ' + str(chunks_dir))
    # first pass: clean and prepare basic records
    process_chunks(chunks_dir, out_file)

    if args.use_llm:
        # call LLM extractor and enrich metadata.jsonl in-place
        enrich_with_llm(out_file)


def call_local_llm(prompt: str, timeout: int = 20) -> str:
    """Call local text-generation-inference HTTP API at 127.0.0.1:5000/generate.
    Returns generated text or raises RequestException.
    """
    url = 'http://127.0.0.1:5000/generate'
    payload = {
        'inputs': prompt,
        'parameters': {'max_new_tokens': 256, 'temperature': 0},
    }
    try:
        resp = requests.post(url, json=payload, timeout=timeout)
        resp.raise_for_status()
        j = resp.json()
        # handle different response shapes
        if isinstance(j, dict):
            if 'generated_text' in j:
                return j['generated_text']
            if 'results' in j and isinstance(j['results'], list) and len(j['results']) > 0:
                return j['results'][0].get('generated_text', '')
        # fallback: try raw text
        return str(j)
    except RequestException as e:
        raise


def call_hf_llm(prompt: str, timeout: int = 30, model: str = None) -> str:
    """Call Hugging Face Inference API. Expects env var HUGGINGFACE_API_KEY set.
    Returns the model's text output as string or raises RequestException.
    """
    key = os.environ.get('HUGGINGFACE_API_KEY')
    if not key:
        raise RequestException('HUGGINGFACE_API_KEY not set')
    model = model or os.environ.get('HF_MODEL', 'tiiuae/falcon-7b-instruct')
    url = f'https://api-inference.huggingface.co/models/{model}'
    headers = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}
    payload = {'inputs': prompt, 'parameters': {'max_new_tokens': 256, 'temperature': 0}}
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    j = resp.json()
    # HF may return list of strings or objects depending on model
    if isinstance(j, list):
        first = j[0]
        if isinstance(first, dict) and 'generated_text' in first:
            return first['generated_text']
        if isinstance(first, str):
            return first
    if isinstance(j, dict) and 'generated_text' in j:
        return j['generated_text']
    return str(j)


def enrich_with_llm(metadata_file: Path):
    tmp_out = metadata_file.with_suffix('.llm.jsonl')
    with open(metadata_file, 'r', encoding='utf-8') as fh_in, open(tmp_out, 'w', encoding='utf-8') as fh_out:
        for line in fh_in:
            rec = json.loads(line)
            prompt = build_prompt_for_chunk(rec['content'])
            try:
                # Prefer HF hosted model if token present, else call local LLM endpoint
                if os.environ.get('HUGGINGFACE_API_KEY'):
                    gen = call_hf_llm(prompt)
                else:
                    gen = call_local_llm(prompt)
                # expect JSON object in model output; attempt to extract JSON substring
                jtxt = extract_json_from_text(gen)
                if jtxt:
                    parsed = json.loads(jtxt)
                    # merge parsed fields into rec
                    for k in ['technique_ids', 'attack_categories', 'ir_phase', 'severity', 'platforms']:
                        if k in parsed:
                            rec[k] = parsed[k]
                else:
                    # fallback heuristics
                    rec.setdefault('ir_phase', heuristic_ir_phase(rec['content']))
                    rec.setdefault('attack_categories', heuristic_attack_categories(rec['content']))
            except RequestException:
                rec.setdefault('ir_phase', heuristic_ir_phase(rec['content']))
                rec.setdefault('attack_categories', heuristic_attack_categories(rec['content']))
            fh_out.write(json.dumps(rec, ensure_ascii=False) + '\n')
    # replace original
    metadata_file.unlink()
    tmp_out.rename(metadata_file)
    print('LLM enrichment complete — updated', metadata_file)


def build_prompt_for_chunk(content: str) -> str:
    prompt = f"Extract JSON only with the following keys from the provided document chunk: technique_ids (list of ATT&CK IDs), attack_categories (list from [ddos, bruteforce, portscan, webattack, botnet, ransomware, phishing, malware, recon, credential]), ir_phase (one of [preparation, detection, containment, eradication, recovery, postincident]), severity (critical|high|medium|low|informational), platforms (list).\nChunk:\n{content}\nRespond with JSON only."
    return prompt


def extract_json_from_text(s: str) -> str:
    # find first { ... } substring
    start = s.find('{')
    if start == -1:
        return ''
    # naive bracket matching
    depth = 0
    for i in range(start, len(s)):
        if s[i] == '{':
            depth += 1
        elif s[i] == '}':
            depth -= 1
            if depth == 0:
                return s[start:i+1]
    return ''


if __name__ == '__main__':
    main()
