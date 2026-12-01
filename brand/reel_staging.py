import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
from layout_engine import render, font
ROOT=Path(__file__).resolve().parents[1]
def run(args):
    subprocess.run(["ffmpeg","-v","error","-y",*args],check=True)
def reel(product, headline, dest):
    registry=json.loads((ROOT/"brand/video-library.json").read_text())["sources"]
    source=next(s for s in registry if s["product"]==product and s["role"]=="source")
    path=ROOT/source["path"]
    assert subprocess.check_output(["git","hash-object",str(path)],text=True).strip()==source["git_blob_sha"]
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True))
    assert duration>=18,"Original recording too short"
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        clips=[]
        def scene(title,seconds,start=None):
            i=len(clips); bg=tmp/f"{i}.png"; clip=tmp/f"{i}.mp4"
            render(2,title,bg,vertical=True)
            if start is not None:
                im=Image.open(bg).convert("RGB");d=ImageDraw.Draw(im)
                d.rectangle((65,690,1015,1510),fill="#faf9f6")
                d.text((65,710),product.upper(),font=font(40,True),fill="#202023")
                d.text((65,1410),"DEMO VERSION · FICTIONAL DATA",font=font(30,True),fill="#202023")
                d.text((65,1460),"Alle gezeigten Beispieldaten sind frei erfunden.",font=font(28,False),fill="#202023")
                im.save(bg)
                args=["-loop","1","-framerate","30","-i",str(bg),"-ss",str(start),"-i",str(path),"-filter_complex","[1:v]scale=940:600:force_original_aspect_ratio=decrease,setsar=1[v];[0:v][v]overlay=(W-w)/2:790:shortest=1[out]","-map","[out]"]
            else:
                args=["-loop","1","-framerate","30","-i",str(bg)]
            run(args+["-t",str(seconds),"-r","30","-an","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-movflags","+faststart",str(clip)])
            clips.append(clip)
        scene(headline,3)
        for j,start in enumerate((1,(duration-8)/2,duration-8)):
            scene(("Einblick in "+product.upper(),"Digitale Abläufe.","Individuell gedacht.")[j],6,start)
        scene("Projekt starten – Link in Bio",3)
        listing=tmp/"concat.txt";listing.write_text("".join("file '"+str(p)+"'\n" for p in clips))
        run(["-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(dest)])
        actual=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(dest)],text=True))
        assert 23.8<=actual<=24.2,actual
if __name__=="__main__":
    reel(sys.argv[1],sys.argv[2],sys.argv[3])
