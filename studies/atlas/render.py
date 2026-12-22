"""Small independent motion studies. Run with Python 3, Pillow, numpy, FFmpeg."""
from pathlib import Path
import math as m
import subprocess as sp
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

root = Path(__file__).resolve().parents[2]
W, H, fps = 960, 540, 30
pi = m.pi
paper, ink, flame = '#f6eedb', '#151619', '#f34a28'
@lru_cache(None)
def font(size, face):
    f = ImageFont.truetype(str(root/'templates'/'forma'/(face+'.ttf')), size)
    if face == 'Inter':
        f.set_variation_by_axes([a['maximum'] for a in f.get_variation_axes()])
    return f

def label(x,y,s,size,c,face='Inter'):
    d.text((x,y),s,c,font(size,face),anchor='mm')

def ellipse(x,y,a,b,c):
    d.ellipse((x-a,y-b,x+a,y+b),fill=c)

def ease(p):
    p=max(0,min(1,p))
    return p*p*(3-2*p)

def typecut(t):
    # Bold moving poster. Rows share baselines and opposing travel.
    d.rectangle((0,0,W,H),'#dbff35')
    for i,word in enumerate(['MOVE','WITH','ME']):
        offset = 1-ease((t-i*.075)/.21)-ease((t-.65-i*.065)/.2)
        x=480+(1 if i%2 else -1)*900*offset
        y=105+i*164
        label(x,y,word,204,ink)
        if i==2:
            for j in [-1,1]:
                a=x+j*295
                d.line((a-78*j,y,a+78*j,y),ink,31)
                d.line([(a,y-65),(a+78*j,y),(a,y+65)],ink,29)

def printshop(t):
    # Paper collage held on twos. Grain stays attached to the paper.
    t=int(t*45)/45
    d.rectangle((0,0,W,H),paper)
    a=t*2*pi
    ellipse(540+155*m.sin(a),224-70*m.cos(a),154,154,flame)
    for i in range(3):
        rng=np.random.default_rng(i)
        edge=[(x,287+i*72+55*m.sin(.009*x+i*2+a)+rng.uniform(-5,5)) for x in range(-10,980,7)]
        d.polygon(edge+[(980,H),(0,H)], ['#f8b23c','#125662','#0b2836'][i])
    for i in range(3):
        x=224+i*88+38*m.sin(a)
        y=100+i%2*37+18*m.cos(a+i)
        s=15*m.sin(a*2+i)
        d.line([(x-26,y+s),(x,y+6),(x+26,y+s)],ink,6)
    arr=np.array(im,dtype=np.int16)+grain
    im.paste(Image.fromarray(arr.clip(0,255).astype('uint8')))

def character(t):
    # Pose hierarchy. Feet remain on the floor during anticipation and recovery.
    d.rectangle((0,0,W,H),'#ffbc91')
    v=max(0,min(1,(t-.25)/.41))
    h=145*4*v*(1-v)
    squish=.27*m.exp(-((t-.206)/.05)**2)+.32*m.exp(-((t-.69)/.047)**2)
    sy=1-squish+.14*m.sin(pi*v)
    sx=1/m.sqrt(sy)
    x,y=480,427-h
    ellipse(x,427,140-h*.32,15-h*.045,'#df735e')
    def pt(dx,dy): return (x+dx*sx,y+dy*sy)
    for side in (-1,1):
        d.polygon([pt(side*102,-103),pt(side*97,-222),pt(side*23,-163)],ink)
    ellipse(*pt(0,-95),108*sx,95*sy,ink)
    for side in (-1,1):
        blink=1-.96*m.exp(-((t-.82)/.023)**2)
        ellipse(*pt(side*46,-102),27*sx,34*sy*blink,paper)
        ellipse(*pt(side*46,-102-11*m.sin(pi*v)),10*sx,20*sy*blink,ink)
    d.polygon([pt(-9,-73),pt(9,-73),pt(0,-65)],'#ff9981')

def data(t):
    # Illustrative counts. Values and geometry always share the same scale.
    d.rectangle((0,0,W,H),'#f4f3ef')
    label(480,89,'Trips by bicycle',66,ink,'Serif')
    for i,(name,val) in enumerate(zip(['May','Jun','Jul'],[24,32,56])):
        y=204+i*99
        label(152,y,name,34,ink)
        value=round(val*ease((t-.09*i)/.46))
        if value:
            d.rectangle((216,y-25,216+value*10,y+25),[ink,ink,'#174afa'][i])
        label(265+value*10,y,str(value),34,ink)

def orbit(t):
    # Orthographic projection and depth ordering of a knotted tube.
    a=2*pi*t
    pts=[]
    for u in np.linspace(0,2*pi,280,endpoint=False):
        r=138+56*m.cos(3*u)
        x,y,z=r*m.cos(2*u),r*m.sin(2*u),86*m.sin(3*u)
        x,z=x*m.cos(a)-z*m.sin(a),x*m.sin(a)+z*m.cos(a)
        pts.append((z,x,y))
    for z,x,y in sorted(pts):
        k=(z+200)/400
        ellipse(480+x,270+y,37,37,(int(43+190*k),int(40+165*k),251))

def identity(t):
    d.rectangle((0,0,W,H),'#152d27')
    p=ease(t/.4)-ease((t-.68)/.32)
    for i in range(12):
        a=pi*i/6+pi*p
        b=a+pi*.43*(1-p)
        r=175-115*p
        x,y=480+r*m.cos(a),270+r*m.sin(a)
        dx,dy=110*m.cos(b),110*m.sin(b)
        c='#c4f59b' if i%2 else '#fff8d5'
        d.line((x,y,x+dx,y+dy),c,26)
        for u in [0,1]:ellipse(x+dx*u,y+dy*u,13,13,c)

def generative(t):
    for j in range(62):
        p=j/61
        pts=[]
        for x in range(-2,965,4):
            a=2*pi*(t-p*.55)
            r=m.sin(pi*x/W)**2
            y=135+p*270+r*(106*m.sin(a+x*.007)+58*m.sin(2*a-x*.012))
            pts.append((x,y))
        d.line(pts,(255,round(75+p*161),round(32+p*140)),2)

def layout(t):
    d.rectangle((0,0,W,H),'#fbf2df')
    a=2*pi*t
    for j in range(6):
        x=80+j*160
        offset=85*m.cos(a-j*.67)
        d.rounded_rectangle((x-72,30,x+72,510),72,'#18347f')
        ellipse(x,270+offset,72,72,'#ffb998')
        ellipse(x,270+offset,26,26,'#18347f')

grain=np.random.default_rng(42).normal(0,9,(H,W,1)).astype('int16')
studies={f.__name__:f for f in [typecut,printshop,character,data,orbit,identity,generative,layout]}
if __name__=='__main__':
    out=Path('atlas-output')
    out.mkdir(exist_ok=True)
    for name in sys.argv[1:] or studies:
        draw=studies[name]
        proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r',str(fps),'-i','-','-c:v','libx264','-threads','3','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out/(name+'.mp4'))],stdin=sp.PIPE)
        for i in range(3*fps):
            im=Image.new('RGB',(W,H),'#0d0e18')
            d=ImageDraw.Draw(im)
            draw(i/(fps*3))
            if i==45 or (name=='data' and i==80):
                im.save(out/(name+'.png'))
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait(): raise SystemExit('Encoding failed')
