import hashlib, json, subprocess, sys, re
from pathlib import Path
from PIL import Image
def check(manifest):
    root=Path(manifest).resolve().parent
    m=json.loads(Path(manifest).read_text())
    assert m["format"] in ("feed","carousel","reel","story"), "Unknown format"
    assert re.findall(r"#[\w]+", m["caption"]).count("#onebound")==1, "Exactly one #onebound required"
    assert "#kmd" not in m["caption"].casefold(), "Forbidden hashtag"
    assert m["template"] in range(1,11), "Unknown template"
    assert m["font"]=="Instrument Sans", "Original font required"
    assert m["visual_review"] is True, "Visual review required"
    assert m["cta"]=="Projekt starten – Link in Bio", "CTA mismatch"
    assert m.get("template_approved") is True, "Template approval required"
    size=(1080,1920 if m["format"] in ("reel","story") else 1350)
    for item in m["frames"]:
        p=(root/item["path"]).resolve()
        assert p.is_relative_to(root), "Invalid frame path"
        assert hashlib.sha256(p.read_bytes()).hexdigest()==item["sha256"], "Frame changed"
        with Image.open(p) as im: assert im.size==size, "Wrong dimensions"
        if item.get("product"):
            assert item["source_sha256"] in m["approved_source_hashes"], "Unapproved source"
            assert item["demo_disclosure_reviewed"] is True, "Missing disclosure review"
    assert m["frames"], "No frames"
    assert len(m["frames"]) == (1 if m["format"] in ("feed","story") else len(m["frames"])), "Unexpected frame count"
    if m["format"]=="reel":
        p=(root/m["video"]).resolve()
        assert p.is_relative_to(root), "Invalid video path"
        assert hashlib.sha256(p.read_bytes()).hexdigest()==m["video_sha256"], "Video changed"
        info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(p)]))
        v=next(s for s in info["streams"] if s["codec_type"]=="video")
        assert (v["width"],v["height"])==size and v["codec_name"]=="h264" and v.get("pix_fmt")=="yuv420p", "Invalid video"
    print("PASS: technical checks and recorded review attestations")
if __name__=="__main__":
    check(sys.argv[1])
