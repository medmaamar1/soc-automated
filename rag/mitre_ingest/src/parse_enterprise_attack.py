"""Parse MITRE Enterprise ATT&CK JSON into per-technique documents."""
import argparse
import json
import os
from pathlib import Path

try:
    from mitreattack.stix20 import MitreAttackData
except Exception:
    MitreAttackData = None


def safe_mkdir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def parse_with_mitre_lib(input_path: Path, outdir: Path):
    attack = MitreAttackData(str(input_path))
    # Attempt to get techniques via library helpers
    techniques = []
    if hasattr(attack, "get_all_techniques"):
        techniques = attack.get_all_techniques()
    elif hasattr(attack, "get_techniques"):
        techniques = attack.get_techniques()
    else:
        # best effort fallback
        try:
            objs = getattr(attack, "stix_objects")
        except Exception:
            objs = []
        for o in objs:
            if o.get("type") == "attack-pattern":
                techniques.append(o)

    index = []
    for tech in techniques:
        # technique might be either a dict or an object-like from the lib
        try:
            tech_obj = dict(tech)
        except Exception:
            # try attribute access
            tech_obj = tech.__dict__ if hasattr(tech, "__dict__") else tech

        # attack id
        attack_id = None
        for ref in tech_obj.get("external_references", []) or []:
            if ref.get("source_name") == "mitre-attack" and ref.get("external_id"):
                attack_id = ref.get("external_id")
                break

        name = tech_obj.get("name") or tech_obj.get("id")
        desc = tech_obj.get("description") or ""
        platforms = tech_obj.get("x_mitre_platforms") or tech_obj.get("platforms") or []
        tactics = []
        for kcp in tech_obj.get("kill_chain_phases", []) or []:
            tactics.append(kcp.get("phase_name"))

        # attempt to get mitigations via library if available
        mitigations = []
        try:
            if hasattr(attack, "get_mitigations_mitigating_technique") and attack_id:
                mit_objs = attack.get_mitigations_mitigating_technique(attack_id)
                for m in mit_objs:
                    if isinstance(m, dict):
                        mitigations.append(m.get("name"))
                    else:
                        mitigations.append(getattr(m, "name", str(m)))
        except Exception:
            pass

        out = {
            "attack_id": attack_id,
            "name": name,
            "description": desc,
            "platforms": platforms,
            "tactics": tactics,
            "mitigations": mitigations,
        }

        file_name = (attack_id or tech_obj.get("id") or name).replace("/", "_")
        out_path = outdir / f"{file_name}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)

        index.append({"attack_id": attack_id, "name": name, "file": str(out_path.name)})

    # write index
    idx_path = outdir / "techniques-index.json"
    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(index)} technique files to {outdir}")


def fallback_parse(input_path: Path, outdir: Path):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    objs = data.get("objects", [])
    techniques = [o for o in objs if o.get("type") == "attack-pattern"]
    index = []
    for tech in techniques:
        attack_id = None
        for ref in tech.get("external_references", []) or []:
            if ref.get("source_name") == "mitre-attack" and ref.get("external_id"):
                attack_id = ref.get("external_id")
                break

        name = tech.get("name")
        desc = tech.get("description")
        platforms = tech.get("x_mitre_platforms") or []
        tactics = [k.get("phase_name") for k in tech.get("kill_chain_phases", []) or []]

        out = {
            "attack_id": attack_id,
            "name": name,
            "description": desc,
            "platforms": platforms,
            "tactics": tactics,
            "mitigations": [],
        }

        file_name = (attack_id or tech.get("id") or name).replace("/", "_")
        out_path = outdir / f"{file_name}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
        index.append({"attack_id": attack_id, "name": name, "file": str(out_path.name)})

    idx_path = outdir / "techniques-index.json"
    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(index)} technique files to {outdir} (fallback parser)")


def main():
    p = argparse.ArgumentParser(description="Parse enterprise-attack JSON into per-technique files")
    p.add_argument("--input", "-i", required=True, help="Path to enterprise-attack.json")
    p.add_argument("--outdir", "-o", default="data/techniques", help="Directory to write technique files")
    args = p.parse_args()

    input_path = Path(args.input)
    outdir = Path(args.outdir)
    safe_mkdir(outdir)

    if MitreAttackData is not None:
        try:
            parse_with_mitre_lib(input_path, outdir)
            return
        except Exception as e:
            print("Library parse failed, falling back:", e)

    fallback_parse(input_path, outdir)


if __name__ == "__main__":
    main()
