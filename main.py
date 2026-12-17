#!/usr/bin/env python3
"""Tiny mint robot lifting a hilariously lopsided sourdough like a trophy.
Procedural PIL, supersampled 2x, deterministic."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

S = 2
W = 1024 * S
rng = random.Random(7101)

def C(hexs, a=255):
    h = hexs.lstrip('#')
    return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))+(255,)

def vgrad(img, top, bot, y0=0, y1=None):
    y1 = y1 or img.height
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        d.line([(0,y),(img.width,y)], fill=lerp(C(top),C(bot),(y-y0)/max(1,y1-y0)))

def rr(d, box, r, **kw):
    d.rounded_rectangle([v*S for v in box], radius=r*S, **kw)

def ell(d, box, **kw):
    d.ellipse([v*S for v in box], **kw)

def line(d, pts, fill, w):
    d.line([(x*S,y*S) for x,y in pts], fill=fill, width=int(w*S), joint='curve')
    for x,y in pts: ell(d,[x-w/2,y-w/2,x+w/2,y+w/2], fill=fill)

def blob(img, cx, cy, rx, ry, color, alpha, seed, n=14, blur=6):
    r = random.Random(seed)
    lay = Image.new('RGBA', img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x = cx + r.gauss(0, rx*0.45); y = cy + r.gauss(0, ry*0.45)
        rad = r.uniform(0.25,0.65)*min(rx,ry)
        ell(d,[x-rad,y-rad*0.7,x+rad,y+rad*0.7], fill=C(color,alpha))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur*S/2)))

def shadow(img, box, alpha=70, blur=18):
    lay = Image.new('RGBA', img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    ell(d, box, fill=(60,35,20,alpha))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur*S/2)))

# ---------- lopsided loaf ----------
def loaf(img, cx, cy, w, h, tilt_deg, seed=3):
    """Sourdough: small flat left end, huge swollen right dome, leaning."""
    lay = Image.new('RGBA',(W,W),(0,0,0,0)); d=ImageDraw.Draw(lay)
    # silhouette sampled: top profile asymmetric, flat-ish bottom
    pts=[]
    for i in range(120):
        a=2*math.pi*i/120; ca,sa=math.cos(a),math.sin(a)
        x=cx+(w/2)*ca
        if sa<0:  # top: right dome swells high, left side squashed
            y=cy+(h/2)*sa*(1.18+0.42*ca)
            x+= -sa*34*(0.5+0.5*ca)  # dome leans right
        else:     # flattish bottom
            y=cy+(h/2)*sa*0.58
        pts.append((x,y))
    d.polygon([(x*S,y*S) for x,y in pts], fill=C('#c97e35'))
    # crust gradient bands clipped to silhouette
    mask=Image.new('L',(W,W),0); ImageDraw.Draw(mask).polygon([(x*S,y*S) for x,y in pts],fill=255)
    grad=Image.new('RGBA',(W,W),(0,0,0,0)); gd=ImageDraw.Draw(grad)
    for yy in range(int((cy-h)*S), int((cy+h)*S)):
        t=(yy/S-(cy-h))/(2*h)
        col=lerp(C('#e8a856'),C('#8a4d1c'),max(0,min(1,t)))
        gd.line([(0,yy),(W,yy)],fill=col)
    lay.paste(grad,(0,0),mask)
    d=ImageDraw.Draw(lay)
    # golden highlight on swollen dome
    hl=Image.new('RGBA',(W,W),(0,0,0,0)); hd=ImageDraw.Draw(hl)
    ell(hd,[cx+w*0.02,cy-h*0.72,cx+w*0.42,cy-h*0.18],fill=(255,214,140,90))
    ell(hd,[cx-w*0.40,cy-h*0.34,cx-w*0.05,cy],fill=(255,196,110,50))
    lay.alpha_composite(hl.filter(ImageFilter.GaussianBlur(14*S)))
    d=ImageDraw.Draw(lay)
    # scoring slash: pale curved gash across dome, with ear flap
    slash=[]
    for i in range(41):
        t=i/40; x=cx-w*0.30+w*0.62*t
        y=cy-h*0.30 + h*0.22*t - h*0.16*math.sin(math.pi*t)
        slash.append((x,y))
    line(d,slash,C('#f7e3b8'),h*0.14)
    line(d,[(x,y-h*0.075) for x,y in slash],C('#fff3d4'),h*0.09)
    line(d,[(x,y+h*0.10) for x,y in slash],C('#9a5a22',200),h*0.045)
    # crackle + flour dusting on crust
    r=random.Random(seed)
    for _ in range(130):
        t=r.random(); x=cx-w/2+w*t
        dome=math.sin(math.pi*(0.12+0.76*t))**0.75
        top=cy-h*(0.18+0.62*dome)+h*0.22*(1-t); bot=cy+h*0.3
        y=r.uniform(top+8,bot-6)
        rad=r.uniform(1.5,5)
        ell(d,[x-rad,y-rad,x+rad,y+rad],fill=C('#7c451a',r.randint(50,130)) if r.random()<0.6 else C('#ffe9bd',r.randint(60,150)))
    # outline
    d.line([(x*S,y*S) for x,y in pts+[pts[0]]],fill=C('#6e3c14'),width=5*S,joint='curve')
    if tilt_deg:
        lay=lay.rotate(tilt_deg, resample=Image.BICUBIC, center=(cx*S,cy*S))
    img.alpha_composite(lay)

def flour_specks(img, box, n, seed, amax=210):
    r=random.Random(seed); lay=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    for _ in range(n):
        x=r.uniform(box[0],box[2]); y=r.uniform(box[1],box[3]); rad=r.uniform(1.5,6)
        ell(d,[x-rad,y-rad*0.75,x+rad,y+rad*0.75],fill=(255,252,244,r.randint(70,amax)))
    img.alpha_composite(lay)

def main():
    img=Image.new('RGBA',(W,W),(255,255,255,255))
    vgrad(img,'#fdeed3','#f6cf9e',0,int(760*S))
    d=ImageDraw.Draw(img)
    # wall tiles faint
    for x in range(0,1024,128): line(d,[(x,0),(x,760)],C('#eecfa5',120),3)
    for y in range(0,760,128): line(d,[(0,y),(1024,y)],C('#eecfa5',120),3)
    # morning window left
    rr(d,[56,86,330,430],26,fill=C('#fff7e0'),outline=C('#b9834f'),width=10*S)
    rr(d,[78,108,308,408],18,fill=C('#bfe6ef'))
    ell(d,[110,140,190,220],fill=C('#ffe28a'))  # sun
    blob(img,235,190,80,34,'#ffffff',200,11,10,4)
    blob(img,150,330,90,36,'#ffffff',170,12,10,4)
    line(d,[(193,108),(193,408)],C('#b9834f'),9); line(d,[(78,258),(308,258)],C('#b9834f'),9)
    # shelf right with jars
    rr(d,[700,250,972,278],10,fill=C('#a96f3d'))
    for i,(x,col) in enumerate([(724,'#e88f6a'),(806,'#7fb7a3'),(888,'#e9c46a')]):
        rr(d,[x,168,x+62,250],14,fill=C(col),outline=C('#8a5a30'),width=4*S)
        rr(d,[x+8,150,x+54,172],8,fill=C('#8a5a30'))
        ell(d,[x+16,196,x+46,226],fill=C('#fff3d6',200))
    rr(d,[700,470,972,498],10,fill=C('#a96f3d'))
    for x in (730,820,905):  # bowls
        d.pieslice([x*S,408*S,(x+76)*S,492*S],0,180,fill=C('#d96f5a'),outline=C('#8a4636'),width=4*S)
    # bunting
    cols=['#e76f51','#e9c46a','#2a9d8f','#f4a261']
    for i in range(9):
        x=360+i*72; y=54+26*math.sin(i/8*math.pi)
        d.polygon([((x)*S,y*S),((x+54)*S,y*S),((x+27)*S,(y+58)*S)],fill=C(cols[i%4]))
    # counter / floor
    vgrad(img,'#c98d54','#9a6535',int(760*S),W)
    d=ImageDraw.Draw(img)
    line(d,[(0,760),(1024,760)],C('#7c4f27'),8)
    for x in range(-200,1200,180): line(d,[(x,1024),(x+120,760)],C('#8a5a30',130),4)
    # flour spill on counter
    blob(img,512,930,280,42,'#fffaf0',110,21,16,12)
    flour_specks(img,[180,840,850,990],90,22)
    shadow(img,[300,900,724,982],80,20)

    # ---- robot: mint, arms raised holding tray overhead ----
    d=ImageDraw.Draw(img)
    # legs / feet (tiny, tiptoe)
    line(d,[(462,838),(452,908)],C('#3d7a6e'),34); line(d,[(562,838),(574,908)],C('#3d7a6e'),34)
    rr(d,[398,900,500,938],18,fill=C('#2f5f55'),outline=C('#1f423b'),width=5*S)
    rr(d,[524,900,626,938],18,fill=C('#2f5f55'),outline=C('#1f423b'),width=5*S)
    blob(img,450,918,44,14,'#ffffff',180,31,8,3); blob(img,578,918,44,14,'#ffffff',180,32,8,3)
    # arms raised (behind tray): shoulder->elbow->hand under tray
    for sx,ex,hx in [(408,330,352),(616,694,672)]:
        line(d,[(sx,650),(ex,520),(hx,392)],C('#57a894'),46)
        line(d,[(sx,650),(ex,520),(hx,392)],C('#8fd0bd'),20)
        ell(d,[ex-30,490,ex+30,550],fill=C('#2f5f55'),outline=C('#1f423b'),width=5*S)
    # body: rounded mint tin
    rr(d,[398,600,626,856],64,fill=C('#7fc8b2'),outline=C('#2f5f55'),width=7*S)
    rr(d,[420,622,500,834],44,fill=C('#a9dfcd',160))
    # apron
    d.polygon([(452*S,668*S),(572*S,668*S),(596*S,842*S),(428*S,842*S)],fill=C('#fff6e3'),outline=C('#d8b98a'),width=5*S)
    line(d,[(452,668),(512,612),(572,668)],C('#e76f51'),10)
    rr(d,[478,756,546,812],14,outline=C('#d8b98a'),width=5*S)
    ell(d,[496,724,528,756],fill=C('#e76f51'))  # apron button heart-ish
    # belly dial + bolts
    ell(d,[492,640,532,680],fill=C('#f4d35e'),outline=C('#2f5f55'),width=5*S)
    line(d,[(512,660),(526,646)],C('#2f5f55'),6)
    for x,y in [(424,630),(600,630),(424,826),(600,826)]:
        ell(d,[x-9,y-9,x+9,y+9],fill=C('#2f5f55')); line(d,[(x-6,y),(x+6,y)],C('#bfe6da'),4)
    blob(img,470,800,60,36,'#ffffff',85,33,10,10)   # flour on apron
    blob(img,575,700,38,48,'#ffffff',70,34,8,10)
    # neck + head
    rr(d,[482,560,542,612],12,fill=C('#3d7a6e'))
    # ears / side dials
    ell(d,[338,462,398,542],fill=C('#e9c46a'),outline=C('#2f5f55'),width=6*S)
    ell(d,[626,462,686,542],fill=C('#e9c46a'),outline=C('#2f5f55'),width=6*S)
    ell(d,[360,488,376,516],fill=C('#2f5f55')); ell(d,[648,488,664,516],fill=C('#2f5f55'))
    rr(d,[378,398,646,592],72,fill=C('#8fd0bd'),outline=C('#2f5f55'),width=7*S)
    rr(d,[398,416,470,574],50,fill=C('#b9e6d6',150))
    # antenna bent with star bulb
    line(d,[(512,398),(512,344),(548,318)],C('#2f5f55'),12)
    ell(d,[524,290,576,342],fill=C('#ffd166'),outline=C('#c98a2d'),width=5*S)
    blob(img,550,316,20,16,'#ffffff',170,35,6,3)
    # face screen
    rr(d,[410,432,614,560],52,fill=C('#173f3a'),outline=C('#0f2c28'),width=6*S)
    # proud closed happy eyes (arched LED) looking up
    for cx in (466,558):
        d.arc([(cx-34)*S,452*S,(cx+34)*S,512*S],180,360,fill=C('#7df0d4'),width=13*S)
    # rosy cheeks, open proud smile
    ell(d,[424,508,472,538],fill=C('#ff9d8a',210)); ell(d,[552,508,600,538],fill=C('#ff9d8a',210))
    d.pieslice([478*S,492*S,546*S,556*S],15,165,fill=C('#fff3d6'),outline=C('#7df0d4'),width=5*S)
    # flour dusted on face/head
    blob(img,448,448,44,24,'#ffffff',110,36,8,7)
    blob(img,590,540,38,20,'#ffffff',100,37,8,7)
    blob(img,512,408,80,18,'#ffffff',90,38,8,8)
    flour_specks(img,[390,400,640,590],46,39)
    # hands gripping tray underside
    for hx in (352,672):
        ell(d,[hx-38,352,hx+38,408],fill=C('#57a894'),outline=C('#2f5f55'),width=6*S)
        for fx in (-22,0,22): ell(d,[hx+fx-11,338,hx+fx+11,372],fill=C('#57a894'),outline=C('#2f5f55'),width=4*S)
    # tray
    shadow(img,[250,330,780,392],55,14)
    d=ImageDraw.Draw(img)
    ell(d,[238,318,786,382],fill=C('#c7ccd1'),outline=C('#7d868d'),width=6*S)
    ell(d,[272,330,752,370],fill=C('#e8edf0'))
    # THE LOAF: huge, lopsided, tilted like a trophy
    loaf(img,512,252,545,250,7,seed=7)
    blob(img,330,300,60,26,'#ffffff',140,41,10,5)
    # sparkle stars around loaf
    d=ImageDraw.Draw(img)
    for x,y,r in [(196,180,26),(828,150,32),(872,330,22),(150,360,20),(700,84,20)]:
        d.polygon([(x*S,(y-r)*S),((x+r*0.28)*S,(y-r*0.28)*S),((x+r)*S,y*S),((x+r*0.28)*S,(y+r*0.28)*S),(x*S,(y+r)*S),((x-r*0.28)*S,(y+r*0.28)*S),((x-r)*S,y*S),((x-r*0.28)*S,(y-r*0.28)*S)],fill=C('#ffb703'))
    flour_specks(img,[120,60,920,520],70,42,150)
    # warm vignette
    vig=Image.new('RGBA',(W,W),(0,0,0,0)); vd=ImageDraw.Draw(vig)
    vd.ellipse([-260*S,-260*S,1284*S,1284*S],outline=(90,50,20,90),width=190*S)
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(90*S)))

    out=os.environ.get('OUTPUT_DIR','/output'); os.makedirs(out,exist_ok=True)
    img.convert('RGB').resize((1024,1024),Image.LANCZOS).save(os.path.join(out,'entry.png'),optimize=True)

if __name__=='__main__': main()
