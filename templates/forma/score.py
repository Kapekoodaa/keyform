import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000
rng=np.random.default_rng(77)
mix=np.zeros((sr*17,2))
def time(seconds):return np.arange(int(sr*seconds))/sr
def noise(t,f,h):
    return sosfilt(butter(3,[f,h],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(t)))
def put(start,x,gain,pan=.5):
    idx=round(start*sr)
    x=x[:len(mix)-idx]
    mix[idx:idx+len(x)]+=x[:,None]*gain*np.sqrt([1-pan,pan])
def pulse(start,f,level):
    t=time(.7)
    a=2*np.pi*(f*t+1.25*(1-np.exp(-58*t)))
    put(start,(np.sin(a)+.32*np.sin(a*2.02))*np.exp(-t*9)*(1-np.exp(-t*400)),level)
def key(start,pan,level):
    t=time(.11)
    x=noise(t,760,3100)*np.exp(-t*125)+noise(t,230,680)*np.exp(-t*49)*1.6
    put(start,x,level,pan)
    put(start+.034,x[::-1]*np.exp(-t*5),level*.16,pan)
def move(start,duration,pan,level):
    t=time(duration);u=t/duration
    x=noise(t,80,440)*1.7+noise(t,670,2430)*.22
    put(start,x*np.sin(u*np.pi)**3,level,pan)
def chord(start,notes,duration,level):
    t=time(duration)
    for i,f in enumerate(notes):
        phase=2*np.pi*f*t+.22*np.sin(t*5)
        x=np.sin(phase)+.29*np.sin(phase*2.001)+.13*np.sin(phase*3.007)
        put(start+.025*i,x*(1-np.exp(-t*10))*np.exp(-3.3*t/duration)*np.minimum(1,(duration-t)*7),level/(1+i*.36),.26+.48*(i%2))
for at,notes,d in [(0,[110,164.81,246.94,329.63],3.2),(2.72,[82.41,164.81,196,293.66],3.4),(5.62,[87.31,130.81,220,329.63],2.2),(7.32,[65.41,130.81,196,293.66,329.63],3.2),(9.62,[98,146.83,220,293.66],3),(12.47,[73.42,146.83,220,329.63,440],3.4),(14.97,[110,164.81,246.94,329.63],1.96)]:
    chord(at,notes,d,.122)
for at,pitch,level in [(.18,55,.29),(1.71,82,.20),(2.71,64,.28),(5.55,55,.31),(6.13,82,.12),(6.46,65,.14),(7.32,49,.38),(9.64,55,.26),(12.14,97,.2),(12.55,55,.4),(14.97,55,.31)]:pulse(at,pitch,level)
for start,end,count in [(3.18,5.03,39),(10.04,11.55,20)]:
    for i,at in enumerate(np.linspace(start,end,count)):
        if i%4!=2:key(at+rng.uniform(-.01,.01),.31+.35*i/count,rng.uniform(.093,.21))
for at in [2.67,5.53,12.12]:
    key(at,.58,.47);key(at+.064,.55,.24)
for i in range(13):key(5.79+i*.082,.22+.04*i,.076)
for a,d,p,l in [(0,.68,.4,.14),(1.12,.77,.68,.24),(2.55,.65,.27,.25),(5.4,.74,.7,.33),(6.56,1.12,.44,.34),(9.02,1,.62,.27),(12.03,.96,.4,.35),(14.26,1,.57,.28)]:move(a,d,p,l)
for i in range(2):
    t=time(.67)
    ir=noise(t,190,3600)*np.exp(-t*9);ir[:960]=0
    mix[:,i]+=.18*fftconvolve(mix[:,i],ir/np.linalg.norm(ir))[:len(mix)]
mix=np.tanh(2.07*mix)
mix[-19200:]*=np.linspace(1,0,19200)[:,None]
write('score.wav',sr,(mix*.81/np.abs(mix).max()).astype('float32'))
