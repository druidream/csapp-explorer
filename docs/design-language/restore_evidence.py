"""Restore the private, checksummed Design Language evidence in a research checkout."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/design-language/RESEARCH_ARCHIVE_MANIFEST.json"

def restore(archive: Path) -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    expected = {item["path"]: item for item in manifest["files"]}
    with ZipFile(archive) as zipped:
        names = zipped.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected) | {"RESEARCH_ARCHIVE_MANIFEST.json"}:
            raise ValueError("Archive members differ from the pinned manifest")
        if json.loads(zipped.read("RESEARCH_ARCHIVE_MANIFEST.json")) != manifest:
            raise ValueError("Archive manifest does not match repository manifest")
        destinations = []
        for name, item in expected.items():
            target = ROOT / name
            # Restrict restoration to the three archived data roots.
            prefix = Path(name).parts[:4]
            if prefix[:2] != ("docs", "design-language") or prefix[2] not in {
                "extraction-01", "validation-01", "validation-02"
            } or prefix[3] != "data":
                raise ValueError("Unexpected archive path")
            if ".." in Path(name).parts or not target.resolve().is_relative_to(ROOT.resolve()):
                raise ValueError("Unsafe archive path")
            data = zipped.read(name)
            if len(data) != item["size"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
                raise ValueError("Archive checksum mismatch: " + name)
            if target.exists() and target.read_bytes() != data:
                raise FileExistsError("Refusing to overwrite different evidence: " + name)
            destinations.append((target, data))
        for target, data in destinations:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    return len(destinations)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(f"Restored {restore(args.archive)} verified evidence files.")
