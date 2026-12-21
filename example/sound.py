import numpy as np
from scipy import signal
from scipy.io.wavfile import write
sr=48000
rng=np.random.default_rng(433)
mix=np.zeros((1608000,2))
def clock(duration):
    return np.arange(round(sr*duration))/sr
def texture(t,lo,hi):
    filt=signal.butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos')
    x=signal.sosfilt(filt,rng.normal(size=len(t)))
    return x/(x.std()+1e-10)
def place(at,x,level,pan=0):
    i=round(sr*at)
    x=x/(np.max(np.abs(x))+1e-9)*level
    x[-200:]*=np.linspace(1,0,200)
    theta=(pan+1)*np.pi/4
    mix[i:i+len(x)]+=np.column_stack([x*np.cos(theta),x*np.sin(theta)])
def contact(at,level,scale,pan=0):
    t=clock(.15)
    x=texture(t,135*scale,460*scale)*np.exp(-t/.016)
    x+=.75*texture(t,740*scale,1650*scale)*np.exp(-t/.006)
    x+=.22*texture(t,2150,4650)*np.exp(-t/.0025)
    x+=.54*np.sin(t*2*np.pi*206*scale)*np.exp(-t/.021)
    place(at,x*(1-np.exp(-t/.00048)),level,pan)
def weight(at,level,f,duration):
    t=clock(duration)
    body=np.zeros_like(t)
    for partial,depth,decay in [(1,1,4.7),(1.98,.52,6),(3.04,.26,9),(4.13,.14,13)]:
        body+=depth*np.sin(2*np.pi*(t*f*partial+.15*partial*(1-np.exp(-t/.013))))*np.exp(-decay*t/duration)
    body+=.66*texture(t,68,190)*np.exp(-t/.065)
    place(at,body*(1-np.exp(-t/.007)),level)
def brush(at,duration,level,start,end):
    t=clock(duration)
    u=t/duration
    bed=texture(t,175,570)+.41*texture(t,640,1300)+.07*texture(t,1800,3900)
    place(at,bed*np.sin(np.pi*u)**3,level,start+(end-start)*u)
def type_phrase(start,duration,phrase):
    for i,c in enumerate(phrase):
        if i%5 in [1,3]: continue
        at=start+duration*(i+1)/len(phrase)+rng.uniform(-.011,.011)
        contact(at,rng.uniform(.076,.124),.68 if c==' ' else rng.uniform(.98,1.24),rng.uniform(-.16,.09))
        if i%3==0: contact(at+.027,.033,1.48,.06)
def shutter(at,level):
    contact(at,level,1.06,.14)
    contact(at+.019,.30*level,1.42,.09)
    contact(at+.064,.55*level,.68,.10)
    weight(at+.022,.48*level,103,.28)
brush(.0,.30,.095,-.16,.06)
weight(.2,.34,82,.48)
contact(.224,.20,.79)
brush(1.75,.61,.17,-.26,.21)
contact(2.302,.18,.91,.20)
type_phrase(2.5,.89,'Build a music dashboard.')
type_phrase(3.54,1.77,'Let me explore plays by day, track and city.')
shutter(6.055,.33)
brush(6.1,.48,.092,.03,.20)
contact(6.61,.14,.82,-.28)
weight(6.91,.25,92,.42)
contact(6.91,.19,.63,.03)
shutter(8.27,.33)
t=clock(.42)
place(8.29,(texture(t,66,188)+.29*texture(t,250,560))*(t/.42)**3,.28)
weight(8.7,.52,57,1.02)
# dry broken beat, short muted electric bass
def bass(at,f,dur,amp):
 t=clock(dur)
 phase=2*np.pi*f*t+.44*(1-np.exp(-t*80))
 x=sum(np.sin(phase*k)*a*np.exp(-t*k*2.7) for k,a in enumerate([0,1,.62,.22,.11,.08,.04]))
 place(at,x*(1-np.exp(-t*110))*np.minimum(1,(dur-t)*8),amp)
def kick(at,amp):
 t=clock(.37)
 place(at,np.sin(2*np.pi*(51*t+1.6*(1-np.exp(-t*54))))*np.exp(-t*13)+texture(t,400,1200)*.22*np.exp(-t*220),amp)
def rim(at,amp):
 t=clock(.19)
 place(at,(texture(t,740,5200)*.37+texture(t,330,1270)*.76)*np.exp(-t*35)+np.sin(t*1180)*np.exp(-t*36),amp,-.13)
beat=.58
for i,f in enumerate([73.42,73.42,65.41,55,49,49,65.41,55]):
 a=8.86+i*beat*4
 kick(a,.34)
 bass(a+.032,f,.76,.225)
 if i!=7:
  kick(a+beat*(2.75 if i%2 else 2.5),.235)
  bass(a+beat*(2.75 if i%2 else 2.5)+.028,f*(1.5 if i%2 else 1),.31,.155)
 if i in (1,3,5):bass(a+beat*3.54,f*1.12246,.198,.115)
 rim(a+beat*2+.014,.132)
 for j in ([.54,1.54,3.54] if i in (1,2,4,5,6) else [.54,1.54]):
  t=clock(.12)
  place(a+beat*j,texture(t,5100,10200)*np.exp(-t*rng.uniform(40,90)),rng.uniform(.042,.073),rng.uniform(-.45,.45))
for a,p,f in [(11.18,.34,1.25),(15.44,.2,.85),(18.84,-.23,1.07),(25.05,-.2,1.14)]:
 contact(a-.004,.34,f,p)
 contact(a+.056,.125,f*1.36,p)
for i in range(15):contact(11.234+i*.033,.035+i*.003,1.02+i*.055,-.44+.06*i)
contact(13.92,.17,.94,.18)
for i in range(5):contact(15.56+i*.079,.115-i*.012,1.01-i*.09,-.22)
brush(18.86,.72,.127,-.35,.2)
weight(19.43,.22,73,.64)
brush(26.77,.67,.22,-.13,.14)
for i,a in enumerate([27.25,28.48,29.64]):
 weight(a,.38+i*.055,[82,73.42,55][i],.85)
 contact(a,.22,[1.15,.88,.71][i])
brush(31.03,.51,.18,.23,-.21)
weight(31.46,.52,73.42,1.18)
contact(31.51,.22,.77)
# Short, damped room reflections.
for ch in range(2):
    t=clock(.26)
    ir=texture(t,155,3500)*np.exp(-t/.043)
    ir[:int(sr*.012)]=0
    ir=.096*ir/np.linalg.norm(ir)
    mix[:,ch]+=signal.fftconvolve(mix[:,ch],ir)[:len(mix)]
mix=signal.sosfilt(signal.butter(2,38,fs=sr,btype='highpass',output='sos'),mix,axis=0)
mix=np.tanh(3.9*mix)
mix*=.79/np.max(np.abs(mix))
write('tempo.wav',sr,mix.astype('float32'))
