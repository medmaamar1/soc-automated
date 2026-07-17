import argparse
import json
from pathlib import Path
from datetime import datetime
import hashlib
import yaml
from pymilvus import connections, Collection, utility

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config.yaml"


def load_config(path: Path):
    if not path.exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def make_hash(text: str):
    return hashlib.sha256((text or '').encode('utf-8')).hexdigest()


def try_parse_date(s: str):
    if not s:
        return None
    try:
        # Accept ISO-like strings; allow trailing Z
        if s.endswith('Z'):
            s2 = s.replace('Z', '+00:00')
            return datetime.fromisoformat(s2)
        return datetime.fromisoformat(s)
    except Exception:
        return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--file', '-f', required=True)
    p.add_argument('--config', '-c', default=str(DEFAULT_CONFIG))
    p.add_argument('--milvus-host', default=None)
    p.add_argument('--milvus-port', default=None)
    p.add_argument('--report-dir', default=str(Path(__file__).resolve().parents[2] / 'reports'))
    args = p.parse_args()

    cfg = load_config(Path(args.config))
    milvus_host = args.milvus_host or cfg.get('milvus', {}).get('host', '127.0.0.1')
    milvus_port = str(args.milvus_port or cfg.get('milvus', {}).get('port', 19530))
    collection_name = cfg.get('milvus', {}).get('collection', 'kev')

    pth = Path(args.file)
    if not pth.exists():
        raise SystemExit('File not found: ' + str(pth))

    data = json.loads(pth.read_text(encoding='utf-8'))
    entries = data.get('vulnerabilities') or []

    total = len(entries)
    missing_cve = 0
    missing_desc = 0
    parsed_dates = 0
    hashes = []

    for e in entries:
        cve = e.get('cveID')
        desc = e.get('shortDescription') or ''
        required = e.get('requiredAction') or ''
        dateAdded = e.get('dateAdded') or ''
        if not cve:
            missing_cve += 1
        if not desc:
            missing_desc += 1
        if try_parse_date(dateAdded):
            parsed_dates += 1
        content = (cve or '') + ' ' + desc + ' ' + required
        hashes.append(make_hash(content))

    unique_hashes = len(set(hashes))

    # connect to milvus to check existing hashes
    existing = set()
    try:
        connections.connect(alias='default', host=milvus_host, port=milvus_port)
        if utility.has_collection(collection_name):
            coll = Collection(collection_name)
            try:
                rows = coll.query(expr='pk >= 0', output_fields=['content_hash'])
                for r in rows:
                    h = r.get('content_hash')
                    if h:
                        existing.add(h)
            except Exception:
                pass
    except Exception:
        # milvus not available; skip server-side checks
        pass

    new_hashes = [h for h in set(hashes) if h not in existing]

    # write report
    report_dir = Path(args.report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    rpt = report_dir / f'kev_validation_{ts}.txt'
    with open(rpt, 'w', encoding='utf-8') as f:
        f.write(f'KEV Validation Report {ts}\n')
        f.write(f'File: {pth}\n')
        f.write(f'Total entries: {total}\n')
        f.write(f'Entries missing cveID: {missing_cve}\n')
        f.write(f'Entries missing description: {missing_desc}\n')
        f.write(f'Dates parsed as ISO: {parsed_dates}\n')
        f.write(f'Unique content_hashes in file: {unique_hashes}\n')
        f.write(f'Existing hashes in Milvus collection `{collection_name}`: {len(existing)}\n')
        f.write(f'New unique hashes to insert: {len(new_hashes)}\n')
        if len(new_hashes) > 0:
            f.write('\nSample new hashes:\n')
            for h in new_hashes[:20]:
                f.write(h + '\n')

    print('Validation report written to', rpt)


if __name__ == '__main__':
    main()
