"""Download and extract playbook repo zips into external/ directory.

This script uses urllib to fetch the repository zipball and extracts it using zipfile.
"""
import urllib.request
import zipfile
import io
from pathlib import Path


REPOS = [
    ("https://github.com/certsocietegenerale/IRM/archive/refs/heads/main.zip", "IRM"),
    # Counteractive repo may use 'master' as the default branch; try master zip
    ("https://github.com/counteractive/incident-response-plan-template/archive/refs/heads/master.zip", "counteractive"),
]


def download_and_extract(url: str, dest: Path, name: str):
    print(f"Downloading {url} ...")
    data = urllib.request.urlopen(url).read()
    print("Extracting...")
    z = zipfile.ZipFile(io.BytesIO(data))
    # extract into a temp folder then move
    temp_root = dest / (name + "_temp")
    if temp_root.exists():
        # clean
        for p in temp_root.rglob('*'):
            try:
                p.unlink()
            except Exception:
                pass
    temp_root.mkdir(parents=True, exist_ok=True)
    z.extractall(path=temp_root)
    # find the first child dir and move its contents to dest/name
    children = [d for d in temp_root.iterdir() if d.is_dir()]
    if not children:
        print("No folder found in zip")
        return
    src = children[0]
    final = dest / name
    if final.exists():
        print(f"Destination {final} exists, overwriting contents")
    else:
        final.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        target = final / item.name
        if item.is_dir():
            # copy tree
            import shutil
            if target.exists():
                shutil.rmtree(target)
            shutil.move(str(item), str(target))
        else:
            item.replace(target)
    # cleanup temp
    import shutil
    shutil.rmtree(temp_root)


def main():
    base = Path(__file__).resolve().parents[1] / 'external'
    base.mkdir(parents=True, exist_ok=True)
    for url, name in REPOS:
        try:
            download_and_extract(url, base, name)
            print(f"OK: {name}")
        except Exception as e:
            print(f"FAILED {name}: {e}")


if __name__ == '__main__':
    main()
