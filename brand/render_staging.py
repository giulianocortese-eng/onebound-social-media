import json, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"brand"/"fonts"))
from load_font import font as brand_font
LOGO=next((p for p in sorted((ROOT/"assets").glob("*")) if p.is_file() and p.stem.lower() in ("logo","img_7911") and p.suffix.lower() in (".png",".jpg",".jpeg")),None)
def render(text, dest, vertical=False, layout=0, number="", demo=None):
    w,h=1080,1920 if vertical else 1350
    im=Image.new("RGB",(w,h),"white")
    d=ImageDraw.Draw(im)
    def font(n,b=True):
        return brand_font(n,b)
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
    if demo:
        # Editorial product layout: original screenshot, neutral device frame, warm paper.
        im=Image.new("RGB",(w,h),"#f3f0ea")
        d=ImageDraw.Draw(im)
        l=Image.open(LOGO).convert("RGB")
        l=ImageOps.contain(l,(150,105))
        # Preserve original dark logo marks; remove only white backing.
        mask=ImageOps.invert(ImageOps.grayscale(l))
        im.paste((24,25,23),(65,45,65+l.width,45+l.height),mask)
        d.text((1015,85),demo.upper()+" / "+str(layout+1).zfill(2),font=font(28,False),fill="#181917",anchor="ra")
        d.line((65,165,1015,165),fill="#b6b0a6",width=2)
        d.multiline_text((65,220),s,font=f,fill="#181917",spacing=16)
        top=int(h*.40); bottom=int(h*.79)
        d.rectangle((0,top,w,bottom),fill="#e2dbce")
        shot=Image.open(ROOT/"assets"/"approved-demos"/(demo+".png")).convert("RGB")
        shot.thumbnail((850,bottom-top-115))
        x=(w-shot.width)//2; y=top+(bottom-top-shot.height)//2-12
        shadow=Image.new("RGBA",(w,h)); sd=ImageDraw.Draw(shadow)
        sd.rounded_rectangle((x-35,y+20,x+shot.width+35,y+shot.height+65),radius=30,fill=(0,0,0,75))
        im.paste(shadow.filter(ImageFilter.GaussianBlur(25)),(0,0),shadow.filter(ImageFilter.GaussianBlur(25)))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((x-24,y-25,x+shot.width+24,y+shot.height+25),radius=22,fill="#181818",outline="#77746e",width=4)
        im.paste(shot,(x,y))
        d.polygon([(x-24,y+shot.height+25),(x+shot.width+24,y+shot.height+25),(x+shot.width+65,y+shot.height+47),(x-65,y+shot.height+47)],fill="#b8b8b3")
        d.line((65,bottom+40,1015,bottom+40),fill="#b6b0a6",width=2)
        d.text((65,bottom+65),"DEMO VERSION · FICTIONAL DATA",font=font(28),fill="#181917")
        d.text((65,bottom+110),"Alle Namen, Zahlen und Beispieldaten sind frei erfunden.",font=font(26,False),fill="#181917")
        d.text((65,h-75),"onebound.ch",font=font(28,False),fill="#181917")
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
