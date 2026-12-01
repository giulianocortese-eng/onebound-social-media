import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image
from layout_engine import render
ROOT=Path(__file__).resolve().parents[1]
def reel(product, headline, dest):
    registry=json.loads((ROOT/"brand/video-library.json").read_text())["sources"]
    source=next(s for s in registry if s["product"]==product and s["role"]=="source")
    path=ROOT/source["path"]
    assert subprocess.check_output(["git","hash-object",str(path)],text=True).strip()==source["git_blob_sha"]
    with tempfile.TemporaryDirectory() as tmp:
        bg=Path(tmp)/"base.png"
        render(2,headline,bg,vertical=True)
        im=Image.open(bg).convert("RGB")
        from PIL import ImageDraw
        from layout_engine import font
        d=ImageDraw.Draw(im)
        d.rectangle((65,700,1015,1450),fill="#faf9f6")
        d.text((65,715),product.upper(),font=font(40,True),fill="#202023")
        d.text((65,1390),"Demo-Version. Alle Namen, Zahlen und Beispieldaten sind frei erfunden.",font=font(25,False),fill="#202023")
        im.save(bg)
        subprocess.run(["ffmpeg","-y","-loop","1","-i",str(bg),"-i",str(path),"-filter_complex","[1:v]scale=940:600:force_original_aspect_ratio=decrease,setsar=1[v];[0:v][v]overlay=(W-w)/2:790:shortest=1[out]","-map","[out]","-t","8","-r","30","-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(dest)],check=True)
if __name__=="__main__":
    reel(sys.argv[1],sys.argv[2],sys.argv[3])
