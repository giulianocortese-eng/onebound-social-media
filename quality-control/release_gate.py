import hashlib, json, sys
from pathlib import Path
from check import check
ROOT=Path(__file__).resolve().parents[1]
def release(manifest):
    p=Path(manifest).resolve()
    check(p)
    m=json.loads(p.read_text())
    registry=json.loads((ROOT/"brand/master-layouts.json").read_text())
    assert any(x["id"]==m["template"] and x["approved"] for x in registry["layouts"]), "Template not approved in registry"
    assert registry["status"]=="production", "Staging only: publication blocked"
    # Production activation requires a separate reviewed integration.
    raise RuntimeError("Metricool release integration not activated")
if __name__=="__main__":
    release(sys.argv[1])
