from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageOps
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"brand/fonts"))
from load_font import font
BG="#faf9f6"
FG="#202023"
MUTED="#777578"
def render(layout, headline, dest, product=None, vertical=False, detail="", second_product=None):
    if layout not in range(1,11): raise ValueError("Unknown layout")
    if layout in (1,3,5,7,8) and not product: raise ValueError("Original product required")
    if product and product not in ("roomly","employio","insight","tavola"): raise ValueError("Unknown product")
    if layout==7 and (second_product not in ("roomly","employio","insight","tavola") or second_product==product): raise ValueError("Distinct second product required")
    w,h=1080,1920 if vertical else 1350
    im=Image.new("RGB",(w,h),BG)
    d=ImageDraw.Draw(im)
    logo=next(p for p in sorted((ROOT/"assets").glob("*")) if p.stem.lower() in ("logo","img_7911") and p.suffix.lower() in (".jpg",".jpeg",".png"))
    l=ImageOps.contain(Image.open(logo).convert("RGB"),(160,100))
    im.paste(FG,(65,45,65+l.width,45+l.height),ImageOps.invert(ImageOps.grayscale(l)))
    def block(s,x,y,width,height,maxsize=100,bold=True,color=FG):
        for n in range(maxsize,23,-2):
            f=font(n,bold); lines=[]
            for para in s.split("\n"):
                line=""
                for word in para.split():
                    test=(line+" "+word).strip()
                    if line and d.textlength(test,font=f)>width: lines.append(line); line=word
                    else: line=test
                lines.append(line)
            txt="\n".join(lines)
            b=d.multiline_textbbox((0,0),txt,font=f,spacing=12)
            if b[2]<=width and b[3]-b[1]<=height:
                d.multiline_text((x,y),txt,font=f,fill=color,spacing=12); return
        raise ValueError("Text overflow")
    d.line((65,165,1015,165),fill="#d8d6d3",width=2)
    labels=["PRODUCT SHOWCASE","PERSPEKTIVE","WEBSITE SHOWCASE","WISSEN","FEATURE","ONEBOUND","VERGLEICH","BEHIND THE PRODUCT","PROBLEM / LÖSUNG","PROJEKT STARTEN"]
    d.text((1015,85),labels[layout-1],font=font(24,False),fill=MUTED,anchor="ra")
    bottom=h-240 if product else h-150
    if product:
        shot=Image.open(ROOT/"assets/approved-demos"/(product+".png")).convert("RGB")
        top={1:420,3:390,5:470,7:400,8:360}[layout]
        if layout==8:
            block(headline,65,195,950,top-205,58)
        else:
            block(headline,65,210,950,top-230,84 if layout==1 else 72)
        if layout==7:
            for j,p in enumerate((product,second_product)):
                x=65+j*485
                src=Image.open(ROOT/"assets/approved-demos"/(p+".png")).convert("RGB")
                src.thumbnail((450,380))
                d.text((x,top+20),p.upper(),font=font(34,True),fill=FG)
                im.paste(src,(x,top+85))
                block({"roomly":"Raumplanung","employio":"Mitarbeiterportal","insight":"Mitarbeiterfeedback","tavola":"Gastronomie"}[p],x,top+430,450,100,34,False)
            block("Demo-Version. Alle Namen, Zahlen und Beispieldaten sind frei erfunden.",65,bottom,950,100,30,False)
            d.line((65,h-105,1015,h-105),fill="#d8d6d3",width=2)
            d.text((65,h-75),"onebound.ch",font=font(28,False),fill=FG)
            im.save(dest)
            return
        d.rectangle((65,top,1015,bottom-35),fill="#e9e6df")
        shot.thumbnail((880,bottom-top-95))
        x=(w-shot.width)//2; y=top+35 if vertical else top+(bottom-35-top-shot.height)//2
        d.rounded_rectangle((x-12,y-12,x+shot.width+12,y+shot.height+12),radius=16,fill=FG)
        im.paste(shot,(x,y))
        if vertical and detail:
            block(detail,100,y+shot.height+65,880,max(60,bottom-y-shot.height-120),48,False)
        block("Demo-Version. Alle Namen, Zahlen und Beispieldaten sind frei erfunden.",65,bottom,950,100,30,False)
    else:
        if layout==2:
            block(headline,65,300,950,h-650,128)
        elif layout==4:
            d.text((65,220),"01 / WISSEN",font=font(28,False),fill=MUTED)
            block(headline,65,310,950,400,85)
            d.line((65,750,1015,750),fill=FG,width=2)
            block(detail or "Digitale Prozesse verständlich gestalten.",65,800,950,bottom-830,48,False)
        elif layout==6:
            block(headline,65,h//3,950,500,110)
        elif layout==9:
            block(headline,65,230,950,400,84)
            d.rectangle((65,700,1015,bottom-35),fill="#e9e6df")
            block(detail or "Individuelle digitale Lösungen.",105,750,870,bottom-800,65)
        elif layout==10:
            block(headline,65,280,950,450,100)
            d.rounded_rectangle((65,bottom-200,1015,bottom-80),radius=8,outline=FG,width=3)
            block("Projekt starten – Link in Bio",100,bottom-170,880,75,44)
        else: raise ValueError("Product layout requires original source")
    d.line((65,h-105,1015,h-105),fill="#d8d6d3",width=2)
    d.text((65,h-75),"onebound.ch",font=font(28,False),fill=FG)
    im.save(dest)
