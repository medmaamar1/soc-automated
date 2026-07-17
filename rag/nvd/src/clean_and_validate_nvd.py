import os
import json
import glob
import gzip
import hashlib
from pathlib import Path
from datetime import datetime


def parse_json_gz(path: Path):
    if path.suffix == '.gz':
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            return json.load(fh)
    else:
        with open(path, 'r', encoding='utf-8') as fh:
            return json.load(fh)


def parse_xml_gz(path: Path):
    import xml.etree.ElementTree as ET

    text = None
    if path.suffix == '.gz':
        with gzip.open(path, 'rt', encoding='utf-8', errors='ignore') as fh:
            text = fh.read()
    else:
        with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
            text = fh.read()

    # parse XML string
    try:
        root = ET.fromstring(text)
    except Exception:
        return []

    entries = []
    # try common patterns: <entry id="CVE-..."> or elements named 'entry' or 'vulnerability'
    for entry in root.findall('.//'):
        pass

    # Find all elements with attribute 'id' that look like CVE IDs
    for elem in root.iter():
        eid = elem.attrib.get('id') or elem.attrib.get('name')
        if eid and eid.upper().startswith('CVE-'):
            # try to find a description/summary in children
            desc = ''
            # search for common child tags
            for child in elem.iter():
                tag = child.tag.lower()
                if 'summary' in tag or 'description' in tag or 'vuln' in tag:
                    if child.text and child.text.strip():
                        desc = child.text.strip()
                        break
            entries.append({'cve_id': eid, 'description': desc, 'publishedDate': None})

    return entries


def normalize_date(s: str):
    if not s:
        return None
    try:
        # NVD uses Z for UTC; make ISO parseable
        if s.endswith('Z'):
            s = s.replace('Z', '+00:00')
        return datetime.fromisoformat(s).isoformat()
    except Exception:
        return None


def make_hash(cve_id: str, description: str) -> str:
    txt = (cve_id or '') + '||' + (description or '')
    return hashlib.sha256(txt.encode('utf-8')).hexdigest()


def main():
    base = Path(__file__).resolve().parents[2]
    data_dirs = [base / 'external' / 'data', base / 'data', base / 'nvd' / 'data', base / 'nvd' / 'external' / 'data']
    out_dir = base / 'external' / 'cleaned'
    reports_dir = Path(__file__).resolve().parents[3] / 'reports'
    out_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    files = []
    for d in data_dirs:
        files.extend(sorted(glob.glob(str(d / '*nvdcve*.json*'))))
        files.extend(sorted(glob.glob(str(d / '*nvdcve*.xml*'))))

    # As a last resort, search recursively from cwd for any nvdcve files
    if not files:
        cwd = Path.cwd()
        files = [str(p) for p in cwd.rglob('*nvdcve*')]
        files = sorted(files)
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    report_path = reports_dir / f'nvd_validation_{ts}.txt'
    cleaned_path = out_dir / f'nvd_cleaned_{ts}.jsonl'

    total = 0
    parsed = 0
    missing_cve = 0
    missing_desc = 0
    date_fail = 0
    seen_cve = set()
    seen_hash = set()
    deduped = 0

    if not files:
        msg = f'No NVD files found in any data directories: {data_dirs}\n'
        print(msg)
        with open(report_path, 'w', encoding='utf-8') as rf:
            rf.write(msg)
        return

    with open(cleaned_path, 'w', encoding='utf-8') as out_fh:
        for path in files:
            p = Path(path)
            if '.xml' in p.suffix or p.name.lower().endswith('.xml') or '.xml.' in p.name:
                # parse XML translation file
                entries = parse_xml_gz(p)
                for item in entries:
                    total += 1
                    cve_id = item.get('cve_id')
                    desc_text = item.get('description', '')
                    normalized_date = None

                    if not cve_id:
                        missing_cve += 1
                        continue

                    if not desc_text:
                        missing_desc += 1

                    content_hash = make_hash(cve_id, desc_text)
                    if cve_id in seen_cve or content_hash in seen_hash:
                        deduped += 1
                        continue

                    seen_cve.add(cve_id)
                    seen_hash.add(content_hash)
                    parsed += 1

                    out_obj = {
                        'cve_id': cve_id,
                        'description': desc_text,
                        'publishedDate': normalized_date,
                        'content_hash': content_hash,
                    }
                    out_fh.write(json.dumps(out_obj, ensure_ascii=False) + '\n')
            else:
                data = parse_json_gz(Path(path))
                for item in data.get('CVE_Items', []):
                    total += 1
                    cve_id = item.get('cve', {}).get('CVE_data_meta', {}).get('ID')
                    descriptions = item.get('cve', {}).get('description', {}).get('description_data', [])
                    desc_text = ''
                    if descriptions:
                        for d in descriptions:
                            if d.get('lang') == 'en':
                                desc_text = d.get('value', '')
                                break
                        if not desc_text:
                            desc_text = descriptions[0].get('value', '')

                    published = item.get('publishedDate')
                    normalized_date = normalize_date(published)

                    if not cve_id:
                        missing_cve += 1
                        continue

                    if not desc_text:
                        missing_desc += 1

                    if not normalized_date:
                        date_fail += 1

                    content_hash = make_hash(cve_id, desc_text)
                    if cve_id in seen_cve or content_hash in seen_hash:
                        deduped += 1
                        continue

                    seen_cve.add(cve_id)
                    seen_hash.add(content_hash)
                    parsed += 1

                    out_obj = {
                        'cve_id': cve_id,
                        'description': desc_text,
                        'publishedDate': normalized_date,
                        'content_hash': content_hash,
                    }
                    out_fh.write(json.dumps(out_obj, ensure_ascii=False) + '\n')

    summary = [
        f'Timestamp: {ts}',
        f'Input files: {files}',
        f'Total items scanned: {total}',
        f'Parsed items (unique): {parsed}',
        f'Deduplicated/skipped: {deduped}',
        f'Missing CVE IDs: {missing_cve}',
        f'Missing descriptions: {missing_desc}',
        f'Date parse failures: {date_fail}',
        f'Cleaned output: {cleaned_path}',
    ]

    with open(report_path, 'w', encoding='utf-8') as rf:
        rf.write('\n'.join(summary) + '\n')

    print('\n'.join(summary))


if __name__ == '__main__':
    main()
