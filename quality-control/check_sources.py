import hashlib, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
def check_sources():
    registry = json.loads((ROOT / "brand/approved-sources.json").read_text())
    for name, source in registry["sources"].items():
        p = ROOT / source["path"]
        data = p.read_bytes()
        actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if actual != source["git_blob_sha"]:
            raise ValueError(f"Unapproved source change: {name}")
        with Image.open(p) as im:
            if im.format != "PNG":
                raise ValueError(f"Invalid source format: {name}")
            im.verify()
    print("PASS: registered original screenshot integrity")
if __name__ == "__main__":
    check_sources()
