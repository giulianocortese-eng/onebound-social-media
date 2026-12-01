import json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
LOGO=next((p for p in sorted((ROOT/"assets").glob("*")) if p.is_file() and p.stem.lower() in ("logo","img_7911") and p.suffix.lower() in (".png",".jpg",".jpeg")),None)
def render(text, dest, vertical=False, layout=0, number="", demo=None):
    w,h=1080,1920 if vertical else 1350
    im=Image.new("RGB",(w,h),"white")
    d=ImageDraw.Draw(im)
    def font(n,b=True):
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if b else "")+".ttf",n)
    logo=LOGO
    if logo is not None:
        l=Image.open(logo).convert("RGBA"); l.thumbnail((220,140)); im.paste(l,(80,80),l)
    else:
        d.text((80,80),"ONEBOUND",font=font(32),fill="black")
    for size in range(100,29,-2):
        f=font(size); lines=[]
        for para in text.split("\n"):
            line=""
            for word in para.split():
                candidate=(line+" "+word).strip()
                if d.textlength(candidate,font=f)>920 and line:
                    lines.append(line); line=word
                else: line=candidate
            lines.append(line)
        s="\n".join(lines)
        b=d.multiline_textbbox((0,0),s,font=f,spacing=16)
        if b[2]<=920 and b[3]-b[1]<(int(h*0.40)-300 if demo else h-500): break
    else: raise ValueError("Text too long")
    y=240 if demo else (h-(b[3]-b[1]))//2
    if layout%2: d.rectangle((80,y-70,200,y-58),fill="black")
    d.multiline_text((80,y),s,font=f,fill="black",spacing=16)
    d.line((80,h-180,1000,h-180),fill="black",width=2)
    d.text((80,h-140),"onebound.ch",font=font(28,False),fill="black")
    d.text((1000,h-140),number,font=font(28,False),fill="black",anchor="ra")
    if demo:
        shot=Image.open(ROOT/"assets"/"approved-demos"/(demo+".png")).convert("RGB")
        shot.thumbnail((920, int(h*0.48)))
        im.paste(shot,((w-shot.width)//2,int(h*0.42)))
        d.text((80,int(h*0.40)-35),"LIVE PRODUCT DEMO",font=font(22,False),fill="black")
    im.save(dest)
for p in sorted((ROOT/"content").glob("*.json")):
    job=json.loads(p.read_text())
    slug=job["id"]
    if not re.fullmatch(r"[a-z0-9-]+",slug): raise ValueError("Invalid id")
    kind=job["type"]
    if kind not in ("post","carousel","story","reel"): raise ValueError("Invalid type")
    if not job.get("test") and LOGO is None: raise ValueError("Original logo required")
    out=ROOT/"media"/slug; out.mkdir(parents=True,exist_ok=True)
    frames=job["slides"]
    if not frames or len(frames)>10: raise ValueError("Invalid slide count")
    if kind in ("post","story") and len(frames)!=1: raise ValueError("Single image required")
    for i,t in enumerate(frames):
        demo=t.get("demo") if isinstance(t,dict) else None
        if demo and demo not in ("roomly","insight","employio","tavola"): raise ValueError("Unknown demo")
        t=t["text"] if isinstance(t,dict) else t
        render(t,out/f"{i+1:02}.png",kind in ("story","reel"),i,f"{i+1:02} / {len(frames):02}" if len(frames)>1 else "",demo)
    if kind=="reel":
        args=["ffmpeg","-y"]
        for i in range(len(frames)): args+=["-loop","1","-t","3","-i",str(out/f"{i+1:02}.png")]
        filters=";".join(f"[{i}:v]fps=30,format=yuv420p,setsar=1[v{i}]" for i in range(len(frames)))+";"+"".join(f"[v{i}]" for i in range(len(frames)))+f"concat=n={len(frames)}:v=1:a=0[v]"
        subprocess.run(args+["-filter_complex",filters,"-map","[v]","-c:v","libx264","-threads","2","-movflags","+faststart",str(out/"reel.mp4")],check=True)
