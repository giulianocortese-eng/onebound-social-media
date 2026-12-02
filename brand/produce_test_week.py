import json,sys,subprocess
from pathlib import Path
from PIL import Image
from layout_engine import render
from reel_staging import reel
ROOT=Path(__file__).resolve().parents[1]
plan_path=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/"brand/staging-plans/2026-12-07.json"
plan=json.loads(plan_path.read_text())
assert plan["status"]=="staging"
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
for i,p in enumerate(plan["posts"],1):
    assert p["caption"].split().count("#onebound")==1
    assert "#kmd" not in json.dumps(p,ensure_ascii=False).casefold()
    folder=out/f"{i:02d}";folder.mkdir(exist_ok=True)
    (folder/"caption.txt").write_text(p["caption"])
    if p["format"]=="reel":
        reel(p["product"],p["headline"],folder/"reel.mp4")
        subprocess.run(["ffmpeg","-v","error","-i",str(folder/"reel.mp4"),"-f","null","-"],check=True)
    else:
        for j,headline in enumerate(p.get("slides",[p.get("headline")]),1):
            vertical=p["format"]=="story"
            dest=folder/f"slide-{j:02d}.png"
            render(p["template"],headline,dest,vertical=vertical,detail=("ONEBOUND · Digitale Lösungen" if p["format"]=="carousel" else ""))
            if vertical:
                from PIL import ImageDraw
                from layout_engine import font
                im=Image.open(dest);ImageDraw.Draw(im).text((65,1550),"#onebound",font=font(30,False),fill="#202023");im.save(dest)
            with Image.open(dest) as im: assert im.size==(1080,1920 if vertical else 1350)
assert len(list(out.glob("*/*.mp4")))==sum(p["format"]=="reel" for p in plan["posts"])
assert len(list(out.glob("*/*.png")))==sum(len(p.get("slides",[p.get("headline")])) for p in plan["posts"] if p["format"]!="reel")
assert len(list(out.glob("*/caption.txt")))==len(plan["posts"])
print("Staging previews only; no publication authorization.")
