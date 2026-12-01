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
    raw=Image.open(logo).convert("L")
    # Crop only the central original mark, excluding screenshot edges.
    raw=raw.crop((int(raw.width*.08),int(raw.height*.08),int(raw.width*.92),int(raw.height*.82)))
    mask=raw.point(lambda p: 255-p if p<170 else 0)
    bbox=mask.getbbox()
    if not bbox: raise ValueError("Empty logo")
    mask=ImageOps.contain(mask.crop(bbox),(130,76))
    offset=160 if vertical else 45
    im.paste(FG,(65,offset,65+mask.width,offset+mask.height),mask)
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
                d.multiline_text((x,y-b[1]),txt,font=f,fill=color,spacing=12); return
        raise ValueError("Text overflow")
    header=260 if vertical else 165
    shift=header-165
    d.line((65,header,1015,header),fill="#d8d6d3",width=2)
    labels=["PRODUCT SHOWCASE","PERSPEKTIVE","WEBSITE SHOWCASE","WISSEN","FEATURE","ONEBOUND","VERGLEICH","BEHIND THE PRODUCT","PROBLEM / LÖSUNG","PROJEKT STARTEN"]
    d.text((1015,85+shift),(product.upper()+" / "+labels[layout-1]) if product and layout!=7 else labels[layout-1],font=font(24,False),fill=MUTED,anchor="ra")
    footer=h-300 if vertical else h-105
    bottom=footer-125 if product else footer-45
    if product:
        shot=Image.open(ROOT/"assets/approved-demos"/(product+".png")).convert("RGB")
        top={1:420,3:390,5:470,7:400,8:360}[layout]+shift
        if layout==8:
            block(headline,65,195+shift,950,top-205-shift,58)
        else:
            block(headline,65,210+shift,950,top-230-shift,84 if layout==1 else 72)
        if layout==7:
            for j,p in enumerate((product,second_product)):
                x=65+j*485
                src=Image.open(ROOT/"assets/approved-demos"/(p+".png")).convert("RGB")
                src.thumbnail((450,380))
                d.text((x,top+20),p.upper(),font=font(34,True),fill=FG)
                im.paste(src,(x,top+85))
                block({"roomly":"Raumplanung","employio":"Mitarbeiterportal","insight":"Mitarbeiterfeedback","tavola":"Gastronomie"}[p],x,top+430,450,100,34,False)
            block("Demo-Version. Alle Namen, Zahlen und Beispieldaten sind frei erfunden.",65,bottom,950,100,27,False)
            d.line((65,footer,1015,footer),fill="#d8d6d3",width=2)
            d.text((65,footer+30),"onebound.ch",font=font(28,False),fill=FG)
            im.save(dest)
            return
        panel_end=min(bottom-35,top+790) if vertical else bottom-35
        d.rectangle((65,top,1015,panel_end),fill="#e9e6df")
        shot.thumbnail((880,panel_end-top-95))
        x=(w-shot.width)//2; y=top+35 if vertical else top+(bottom-35-top-shot.height)//2
        d.rounded_rectangle((x-12,y-12,x+shot.width+12,y+shot.height+12),radius=16,fill=FG)
        im.paste(shot,(x,y))
        if vertical:
            block(product.upper(),65,panel_end+25,950,65,40)
            if detail: block(detail,65,panel_end+95,950,max(60,bottom-panel_end-100),40,False)
        block("Demo-Version. Alle Namen, Zahlen und Beispieldaten sind frei erfunden.",65,bottom,950,100,27,False)
    else:
        if layout==2:
            block(headline,65,440 if vertical else 300,950,h-650,128)
        elif layout==4:
            d.text((65,220+shift),"01 / WISSEN",font=font(28,False),fill=MUTED)
            block(headline,65,310+shift,950,400,85)
            d.line((65,750,1015,750),fill=FG,width=2)
            block(detail or "Digitale Prozesse verständlich gestalten.",65,800,950,bottom-830,48,False)
        elif layout==6:
            block(headline,65,h//3,950,500,110)
        elif layout==9:
            block(headline,65,230+shift,950,400,84)
            d.rectangle((65,700,1015,min(bottom-35,1100)),fill="#e9e6df")
            block(detail or "Individuelle digitale Lösungen.",105,790,870,270,65)
        elif layout==10:
            block(headline,65,280+shift,950,450,100)
            d.rounded_rectangle((65,bottom-200,1015,bottom-80),radius=8,outline=FG,width=3)
            block("Projekt starten – Link in Bio",100,bottom-170,880,75,44)
        else: raise ValueError("Product layout requires original source")
    d.line((65,footer,1015,footer),fill="#d8d6d3",width=2)
    d.text((65,footer+30),"onebound.ch",font=font(28,False),fill=FG)
    im.save(dest)
