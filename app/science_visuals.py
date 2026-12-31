"""Deterministic, narration-matched astronomy documentary visuals.

No stock searches, paid image generators, or unrelated fallbacks.
Uses two NASA source photographs (with graceful procedural fallback) and
original science diagrams for each beat in the Sun-disappearance story.
"""
from __future__ import annotations

import io
import math
import random
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1280, 720
NASA_MEDIA = {
    "earth": "https://d2pn8kiwq2w21t.cloudfront.net/original_images/jpegPIA18033.jpg",
    "sun": "https://upload.wikimedia.org/wikipedia/commons/8/81/Image_of_Sun_From_NASA%E2%80%99s_Solar_Dynamics_Observatory_%28PIA26681%29.jpg",
}
# 52 beats mapped to the actual narration paragraphs, rather than
# searching the first few nouns from a paragraph in a stock library.
BEATS = [
    ("sun","THE SUN VANISHES","An impossible event"),
    ("city","EARTH DOES NOT NOTICE","An ordinary day continues"),
    ("clock","EIGHT MINUTES REMAIN","The final sunlight is still traveling"),
    ("earth","ONE WORLD, MANY CONSEQUENCES","What survives without a star?"),
    ("clock","THE SPEED OF LIGHT","299,792 kilometers each second"),
    ("clock","A JOURNEY ACROSS SPACE","Eight minutes and twenty seconds"),
    ("sun","THE LAST LIGHT","Already in transit"),
    ("orbit","GRAVITY HAS A DELAY","Changes propagate at light speed"),
    ("city","NOON BECOMES NIGHT","No gradual sunset"),
    ("city","THE BLUE SKY GOES BLACK","Stars emerge during daytime"),
    ("city","NOT AN ECLIPSE","The entire dayside goes dark"),
    ("orbit","EARTH IS MOVING","Roughly 30 kilometers per second"),
    ("orbit","THE ORBIT BREAKS","Earth follows its tangent"),
    ("rogue","A WANDERING PLANET","No longer orbiting the Sun"),
    ("earth","EARTH'S GRAVITY REMAINS","Air, oceans and the Moon persist"),
    ("cooling","NO INSTANT ICE AGE","The planet stores tremendous heat"),
    ("cooling","UNEQUAL COOLING","Land and oceans respond differently"),
    ("cooling","ENERGY OUT, NONE IN","Heat continues escaping into space"),
    ("ice","THE STORED HEAT RUNS OUT","Surface temperatures fall"),
    ("power","THE POWER GRID","Some generators still operate"),
    ("power","DEMAND SURGES","Heating becomes critical"),
    ("city","THE INFRASTRUCTURE CRISIS","Heating, fuel and transportation"),
    ("power","WHEN THE LIGHTS FAIL","Water systems and hospitals depend on power"),
    ("city","A FRAGILE SUPPLY CHAIN","Distribution begins to collapse"),
    ("crops","FOOD COMES FROM SUNLIGHT","Photosynthesis powers ecosystems"),
    ("ocean","THE OCEAN FOOD WEB","Surface organisms depend on light"),
    ("crops","CROPS CAN'T REGROW","Stored food is finite"),
    ("greenhouse","ARTIFICIAL PHOTOSYNTHESIS","Food grown beneath lamps"),
    ("greenhouse","THE SCALE OF SURVIVAL","Feeding billions is another matter"),
    ("oxygen","WILL OXYGEN RUN OUT?","Not immediately"),
    ("oxygen","THE ATMOSPHERE IS A RESERVOIR","Cold and hunger come first"),
    ("bunker","A CITY UNDERGROUND","An engineered refuge"),
    ("bunker","RELIABLE BASELOAD ENERGY","Nuclear and geothermal power"),
    ("bunker","SELF-SUFFICIENCY IS HARD","Water, food and spare parts"),
    ("bunker","ONE FAILURE TOO MANY","Every system depends on another"),
    ("ocean","GO BENEATH THE ICE","A different world survives"),
    ("vents","HYDROTHERMAL VENTS","Heat from the ocean floor"),
    ("vents","CHEMOSYNTHESIS","Energy from chemistry, not sunlight"),
    ("vents","LIFE IN PERMANENT DARKNESS","Deep-sea ecosystems"),
    ("vents","ANOTHER SOURCE OF ENERGY","Earth's interior still matters"),
    ("ice","ICE CAN INSULATE","Deep water may remain liquid"),
    ("rogue","THE FROZEN CONTINENTS","A planet without its star"),
    ("earth","NOT COMPLETELY LIFELESS","Some hidden worlds could endure"),
    ("memory","A CHILD WITHOUT SUNLIGHT","Born beneath the surface"),
    ("memory","WHAT DID SUNLIGHT FEEL LIKE?","A memory from another world"),
    ("sun","OUR MOST FAMILIAR STAR","Easy to take for granted"),
    ("redgiant","THE REAL FUTURE OF THE SUN","A red giant billions of years away"),
    ("earth","ONE IMPOSSIBLE THOUGHT EXPERIMENT","What makes Earth habitable?"),
    ("sun","150 MILLION KILOMETERS","Energy crossing space"),
    ("sun","AN ORDINARY SUNRISE","Eight minutes in transit"),
    ("rogue","AFTER THE FINAL EIGHT MINUTES","The real consequences begin"),
    ("choice","WHERE WOULD YOU SURVIVE?","Underground or among the stars?"),
]


def _font(sz: int, bold: bool = False):
    files = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for fn in files:
        try:
            return ImageFont.truetype(fn, sz)
        except OSError:
            continue
    return ImageFont.load_default()


def _fetch_image(kind: str, root: Path):
    dest = root / (kind + ".jpg")
    try:
        if not dest.is_file():
            r = requests.get(NASA_MEDIA[kind], timeout=25,
                             headers={"User-Agent": "ScienceDocumentary/1.0"})
            r.raise_for_status()
            loaded = Image.open(io.BytesIO(r.content)).convert("RGB")
            if loaded.width < 500 or loaded.height < 500:
                raise RuntimeError("Image resolution too small")
            loaded.save(dest, quality=91)
        return Image.open(dest).convert("RGB")
    except Exception:
        return None


def _background(seed: int):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        u = y / H
        d.line((0, y, W, y), fill=(int(4 + u * 2), int(12 + u * 7), int(25 + u * 15)))
    rng = random.Random(seed + 2027)
    for _ in range(230):
        x, y = rng.randrange(W), rng.randrange(H)
        c = rng.randint(70, 205)
        r = 1 if rng.random() < .91 else 2
        d.ellipse((x-r,y-r,x+r,y+r),fill=(c,c,int(c*.98)))
    return im


def _planet(im, photo, x, y, radius, cold=False, dark=False):
    d = ImageDraw.Draw(im, "RGBA")
    for grow, alpha in ((34, 13), (20, 25), (10, 35)):
        d.ellipse((x-radius-grow,y-radius-grow,x+radius+grow,y+radius+grow),
                  fill=(46, 165, 255, alpha))
    size = radius * 2
    if photo:
        pw, ph = photo.size
        square = photo.crop(((pw-min(pw,ph))//2,(ph-min(pw,ph))//2,
                             (pw+min(pw,ph))//2,(ph+min(pw,ph))//2))
        p = square.resize((size, size), Image.Resampling.LANCZOS)
        if cold:
            p = ImageEnhance.Color(p).enhance(.27)
            tint = Image.new("RGB", (size,size), (75,125,199))
            p = Image.blend(p, tint, .34)
        if dark:
            p = ImageEnhance.Brightness(p).enhance(.18)
        mask = Image.new("L", (size,size),0)
        ImageDraw.Draw(mask).ellipse((2,2,size-3,size-3),fill=255)
        im.paste(p,(int(x-radius),int(y-radius)),mask)
    else:
        d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(18,70,122,255))
        d.arc((x-radius//2,y-radius//2,x+radius//3,y+radius//2),20,270,
              fill=(65,190,160,230),width=35)
    d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=(135,194,255,80),width=3)


def _sun(im, photo, x, y, r, red=False):
    d = ImageDraw.Draw(im,"RGBA")
    for grow,alpha in ((100,5),(70,9),(44,14),(22,28)):
        d.ellipse((x-r-grow,y-r-grow,x+r+grow,y+r+grow),
                  fill=((255,70,35,alpha) if red else (245,144,45,alpha)))
    if photo:
        n=min(photo.size)
        p=photo.crop(((photo.width-n)//2,(photo.height-n)//2,
                      (photo.width+n)//2,(photo.height+n)//2)).resize((r*2,r*2))
        if red:
            layer=Image.new("RGB",p.size,(236,37,17))
            p=Image.blend(p,layer,.53)
        mask=Image.new("L",p.size,0)
        ImageDraw.Draw(mask).ellipse((3,3,p.width-3,p.height-3),fill=255)
        im.paste(p,(x-r,y-r),mask)
    else:
        d.ellipse((x-r,y-r,x+r,y+r),fill=((246,57,22,255) if red else (249,170,26,255)))


def _city(im, seed, blackout=True):
    d=ImageDraw.Draw(im,"RGBA")
    rng=random.Random(seed+350)
    d.rectangle((380,565,W,H),fill=(6,19,31,255))
    x=340
    while x<W:
        bw=rng.randrange(43,90)
        ht=rng.randrange(90,300)
        y=590-ht
        d.rectangle((x,y,x+bw,720),fill=(14,30,48,255))
        for xx in range(x+12,x+bw-7,15):
            for yy in range(y+17,600,23):
                if rng.random()<(.25 if blackout else .80):
                    d.rectangle((xx,yy,xx+5,yy+9),
                                fill=(241,189,97,180))
        x+=bw-3
    d.line((350,597,W,597),fill=(68,143,194,60),width=3)


def _orbit(im, earth, sun, idx):
    d=ImageDraw.Draw(im,"RGBA")
    center=(830,364)
    bbox=(480,108,1185,625)
    d.ellipse(bbox,outline=(79,144,200,185),width=3)
    for a in range(0,360,25):
        t=math.radians(a)
        x=int(center[0]+353*math.cos(t));y=int(center[1]+258*math.sin(t))
        d.ellipse((x-2,y-2,x+2,y+2),fill=(80,139,205,100))
    _sun(im,sun,830,365,77)
    phase=math.radians((idx*11+45)%360)
    ex=int(center[0]+353*math.cos(phase))
    ey=int(center[1]+258*math.sin(phase))
    _planet(im,earth,ex,ey,39)
    if idx in (13,14):
        d.line((ex,ey,ex+170,ey-88),fill=(255,133,90,255),width=6)
        d.polygon([(ex+170,ey-88),(ex+147,ey-83),(ex+158,ey-66)],
                  fill=(255,133,90,255))
    d.text((660,658),"ILLUSTRATION - NOT TO SCALE",font=_font(15),fill=(145,161,183,230))


def _clock(im, idx):
    d=ImageDraw.Draw(im,"RGBA")
    x,y=940,370
    for radius,color in ((230,(12,47,79,100)),(193,(63,153,225,140))):
        d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=color,width=5)
    for deg in range(0,360,30):
        t=math.radians(deg)
        d.line((x+176*math.sin(t),y-176*math.cos(t),
                x+187*math.sin(t),y-187*math.cos(t)),fill=(151,203,241,220),width=4)
    display=["08:20","08:00","00:00"]
    d.text((x,y-34),display[min(2,idx//4)],font=_font(78,True),
           fill=(237,245,255,255),anchor="mm")
    d.text((x,y+76),"LIGHT-TRAVEL DELAY",font=_font(18,True),
           fill=(93,192,252,230),anchor="mm")


def _power(im, seed):
    _city(im,seed,blackout=True)
    d=ImageDraw.Draw(im,"RGBA")
    d.line((850,210,790,270,930,320,860,400),fill=(255,201,93,255),width=12)
    for x in (700,1050):
        d.line((x,285,x-65,590),fill=(110,165,206,220),width=7)
        d.line((x,285,x+65,590),fill=(110,165,206,220),width=7)
        for y in (330,400,475):
            d.line((x-80,y,x+80,y),fill=(110,165,206,210),width=4)


def _crops(im, greenhouse=False):
    d=ImageDraw.Draw(im,"RGBA")
    if greenhouse:
        d.arc((470,170,1230,940),180,355,fill=(96,204,248,175),width=8)
        for x in range(555,1190,125):
            d.line((x,177,x,610),fill=(57,98,132,100),width=3)
            d.ellipse((x,220,x+20,238),fill=(255,234,145,210))
    for row in range(5):
        y=500+row*42
        d.polygon([(440,y+25),(1220,y+25),(1190,y+45),(460,y+45)],
                  fill=(62+row*8,51+row*4,39,235))
        for x in range(505+row*8,1165,74):
            d.line((x,y+26,x,y-17),fill=(86,196,126,230),width=5)
            d.ellipse((x-22,y-30,x+4,y-13),fill=(64,174,102,235))
            d.ellipse((x,y-42,x+26,y-19),fill=(52,163,104,235))


def _oxygen(im):
    d=ImageDraw.Draw(im,"RGBA")
    for x,y,r in ((825,340,102),(1009,340,102)):
        d.ellipse((x-r,y-r,x+r,y+r),fill=(38,102,180,240),
                  outline=(125,207,255,240),width=6)
        d.text((x,y),"O",font=_font(93,True),anchor="mm",fill="white")
    for off in (-14,14):
        d.line((923,340+off,912,340+off),fill=(228,245,255,255),width=5)
    d.text((919,530),"21% of today's atmosphere",font=_font(27),
           fill=(184,218,235,255),anchor="mm")


def _bunker(im):
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle((380,265,W,340),fill=(41,54,67,255))
    d.line((380,339,W,339),fill=(120,133,129,245),width=5)
    for row in range(2):
        y=365+row*150
        for col in range(3):
            x=420+col*260
            d.rounded_rectangle((x,y,x+225,y+126),radius=10,fill=(18,51,68,255),
                                outline=(79,198,212,210),width=3)
            d.line((x+17,y+32,x+207,y+32),fill=(249,223,139,230),width=7)
            if col == 0:
                for bx in range(x+40,x+194,46):
                    d.line((bx,y+101,bx,y+57),fill=(68,171,116,255),width=4)
                    d.ellipse((bx-13,y+46,bx+8,y+69),fill=(85,195,130,255))
            elif col==1:
                d.rounded_rectangle((x+40,y+52,x+183,y+103),radius=7,
                                    fill=(43,107,147,255))
                d.line((x+65,y+77,x+160,y+77),fill=(171,241,248,240),width=5)
            else:
                for bx in (x+46,x+105,x+165):
                    d.rectangle((bx,y+58,bx+25,y+104),fill=(90,119,145,240))
    d.text((818,305),"UNDERGROUND HABITAT",font=_font(24,True),
           anchor="mm",fill=(218,230,237,255))


def _vents(im):
    d=ImageDraw.Draw(im,"RGBA")
    for y in range(120,H):
        t=(y-120)/(H-120)
        d.line((340,y,W,y),fill=(int(3+t*5),int(27-t*8),int(52-t*13),255))
    d.polygon([(350,636),(640,580),(820,648),(1020,600),(1279,660),(1279,720),(350,720)],
              fill=(18,37,52,255))
    for x,tip in ((675,340),(958,430)):
        d.polygon([(x-90,655),(x-37,520),(x-24,tip),(x+17,tip),
                   (x+44,512),(x+87,650)],fill=(47,66,72,255))
        d.ellipse((x-23,tip-20,x+25,tip+15),fill=(250,129,65,240))
        for k in range(22):
            px=x+math.sin(k*1.9)*k*2
            py=tip-22-k*9
            a=max(10,105-k*4)
            d.ellipse((px-12,py-12,px+12,py+12),fill=(104,209,227,a))
    for x,y in ((520,590),(840,617),(1170,620)):
        d.ellipse((x-18,y-11,x+20,y+10),fill=(213,130,83,180))
        d.line((x,y-11,x+8,y-38),fill=(176,194,167,170),width=3)


def _memory(im):
    d=ImageDraw.Draw(im,"RGBA")
    for y in range(H):
        t=y/H
        d.line((360,y,W,y),fill=(int(30+140*t),int(59+40*t),int(105-55*t),255))
    d.ellipse((780,180,1070,470),fill=(255,204,92,255))
    d.polygon([(360,590),(600,500),(760,555),(980,440),(W,510),(W,H),(360,H)],
              fill=(20,47,62,255))
    d.polygon([(360,680),(540,590),(800,630),(1100,530),(W,590),(W,H),(360,H)],
              fill=(10,31,43,255))


def _visual(im, idx, kind, earth, sun):
    if kind in ("earth","rogue","cooling","ice"):
        _planet(im,earth,910,388,242,cold=kind in ("cooling","ice"),
                dark=kind=="rogue")
        if kind in ("ice","cooling"):
            d=ImageDraw.Draw(im,"RGBA")
            for x in range(640,1190,60):
                d.line((x,590,x+48,640),fill=(125,210,255,90),width=2)
    elif kind in ("sun","redgiant"):
        _sun(im,sun,925,371,246,red=(kind=="redgiant"))
    elif kind=="orbit":
        _orbit(im,earth,sun,idx)
    elif kind=="clock":
        _clock(im,idx)
    elif kind=="city":
        _city(im,idx)
    elif kind=="power":
        _power(im,idx)
    elif kind in ("crops","greenhouse"):
        _crops(im,kind=="greenhouse")
    elif kind=="oxygen":
        _oxygen(im)
    elif kind=="bunker":
        _bunker(im)
    elif kind in ("ocean","vents"):
        _vents(im)
    elif kind=="memory":
        _memory(im)
    elif kind=="choice":
        _bunker(im)
        d=ImageDraw.Draw(im,"RGBA")
        d.line((820,200,820,H),fill=(238,241,245,130),width=3)
        d.polygon([(960,235),(1050,290),(960,345),(980,290)],
                  fill=(196,216,239,255))
        d.line((955,340,885,480),fill=(64,181,238,220),width=8)


def _textbox(im, idx, heading, sub):
    d=ImageDraw.Draw(im,"RGBA")
    # Deliberately leave lower 140 px clear for burned-in narration captions.
    d.rounded_rectangle((45,52,538,195),radius=18,fill=(3,13,25,205))
    d.rectangle((58,67,63,113),fill=(81,203,255,255))
    d.text((81,74),"WHAT IF?  /  SCIENCE DOCUMENTARY",font=_font(15,True),
           fill=(83,204,248,250))
    if len(heading)>23:
        words=heading.split()
        a=[];b=[]
        for w in words:
            if len(" ".join(a+[w])) < 23:
                a.append(w)
            else:b.append(w)
        d.text((80,118)," ".join(a),font=_font(31,True),fill=(242,248,255,255))
        d.text((80,154)," ".join(b),font=_font(26,True),fill=(242,248,255,255))
        y=216
    else:
        d.text((80,122),heading,font=_font(31,True),fill=(242,248,255,255))
        y=215
    d.text((67,y),sub,font=_font(19),fill=(173,203,220,250))
    d.line((66,665,1215,665),fill=(69,141,180,110),width=2)
    d.text((68,680),f"SCENE {idx:02d} / 52",font=_font(13,True),
           fill=(128,170,188,225))


def generate_science_visuals(project_dir, scenes, progress_callback=None):
    project_dir=Path(project_dir)
    dest=project_dir/"videos"
    assets=project_dir/"assets"/"science_media"
    dest.mkdir(parents=True,exist_ok=True)
    assets.mkdir(parents=True,exist_ok=True)
    earth=_fetch_image("earth",assets)
    sun=_fetch_image("sun",assets)
    (assets/"credits.txt").write_text(
        "Earth: NASA/JPL, PIA18033 (Blue Marble composite)\n"
        "Sun: NASA/GSFC/Solar Dynamics Observatory, PIA26681\n"
        "Other visuals: original procedural explanatory illustrations.\n",
        encoding="utf-8"
    )
    rows=[]
    for n,scene in enumerate(scenes):
        idx=n+1
        if idx <= len(BEATS):
            kind,title,sub=BEATS[idx-1]
        else:
            kind,title,sub=("earth","WHAT IF THE SUN VANISHED?","Science visualization")
        im=_background(idx*31)
        _visual(im,idx,kind,earth,sun)
        # Shade the text column, keeping the illustration prominent.
        overlay=Image.new("RGBA",im.size,(0,0,0,0))
        od=ImageDraw.Draw(overlay)
        for x in range(0,595,5):
            od.rectangle((x,0,x+5,H),fill=(0,0,0,int(125*(1-x/600))))
        im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB")
        _textbox(im,idx,title,sub)
        filename=f"science_{idx:02d}_{kind}.png"
        im.save(dest/filename,optimize=True)
        duration=float(scene.get("duration_sec_needed") or scene.get("duration_sec") or 3.0)
        rows.append({
            "index":scene.get("index",idx),
            "file":f"videos/{filename}",
            "search_query":title,
            "duration_sec_needed":duration,
            "timeline_start_sec":scene.get("timeline_start_sec",0),
            "timeline_end_sec":scene.get("timeline_end_sec",duration),
            "scene_text":scene.get("text",""),
            "status":"downloaded",
            "source":"science_visualization",
        })
        if progress_callback:
            progress_callback(f"Science scene {idx}/{len(scenes)}: {title}",idx,len(scenes))
    return rows
