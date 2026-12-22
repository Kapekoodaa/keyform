import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
R=np.random.default_rng(42)
def save(a,path,grain):
    a=np.clip(a,0,255)
    noise=R.normal(size=a.shape[:2]).astype('f')
    a+=noise[...,None]*grain*np.minimum(1,a/36+.1)
    Image.fromarray(np.uint8(a.clip(0,255))).save(path)
def rgb(a):return np.array(a,dtype='f')
def glow(z):return np.exp(-z*z)
def ramp(a,palette):
    return np.stack([np.interp(a,np.linspace(0,1,len(palette)),ch) for ch in zip(*palette)],axis=2).astype('f')
y,x=np.mgrid[-1:1:1440j,-1:1:2400j].astype('f')
u=x+.46*y
v=y-.7*x
light=0*x
for i in [-2,-1,0,1,2]:
    d=u+.21*np.sin(3.2*v+i*.83)+.025*v*v-i*.32
    env=glow((v+i*.19)/(.76 if i else 1.02))
    light+=env*(.48*np.exp(-np.abs(d)*np.where(d<0,10,75))+.24*glow(d/.26)+.23*glow(d/.032))
light+=.13*glow((x+.05)/.75)*glow(y/.8)
light*=np.clip(1.38-.71*(x*x+y*y),0,1)
for night in (0,1):
    colors=[[4,4,7],[30,11,11],[107,26,6],[213,61,8],[255,146,40],[255,231,173]] if not night else [[2,3,9],[7,10,38],[15,26,116],[31,55,216],[46,143,255],[159,238,255]]
    save(ramp(light*.92,colors),'silk%d.png'%night,3)
H,W=1240,2160
y,x=np.mgrid[0:1:1240j,0:1:2160j].astype('f')
r=np.hypot((x-.735)*W/H,y-.44)
profiles=[]
for j in range(8):
    z=.56+.064*j+.06*np.sin(6*x[0]+j*1.94)+.04*np.sin(x[0]*12+j*.9)
    for k in range(9):
        z+=np.interp(x[0],np.linspace(0,1,6*2**k),R.standard_normal(6*2**k))*.036*.56**k
    profiles.append(z)
for night in (0,1):
    colors=[[41,12,22],[135,33,23],[241,80,30],[255,151,61],[255,194,106]] if not night else [[3,5,28],[7,21,81],[22,62,178],[52,116,249],[126,194,251]]
    im=ramp(y*1.42+.2*x,colors)
    im+=glow(r/.27)[...,None]*rgb([20,62,34] if not night else [10,23,42])
    if night:
        for i in range(570):
            xx,yy=R.integers(30,W-30),R.integers(0,640)
            im[yy:yy+2,xx:xx+2]+=R.uniform(30,165)
    moon=im.copy()
    im[r<.215]=rgb([255,246,192] if not night else [214,243,255])
    if night:
        cut=np.hypot((x-.79)*W/H,y-.38)<.209
        im[cut]=moon[cut]
    for j,z in enumerate(profiles):
        mask=y>z[None,:]
        shade=rgb([240,91,36] if not night else [46,95,211])*(1-j/8)**1.85+rgb([14,6,12] if not night else [2,3,17])
        im[mask]=shade
        im+=np.where(mask,np.exp(-(y-z[None,:]).clip(0,1)*18),0)[...,None]*rgb([28,13,5] if not night else [7,15,37])*(1-j/8)
    im*=np.clip(.26+x*1.27+.11*y,.2,1)[...,None]
    save(im,'dunes%d.png'%night,5.6)
