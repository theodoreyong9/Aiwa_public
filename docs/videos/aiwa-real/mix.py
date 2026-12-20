import json,subprocess,sys,wave
import numpy as np
SR=44100
total=float(sys.argv[1]); N=int(total*SR); rng=np.random.default_rng(5)
M={'hook':0,'sell':5.0847,'notbot':12.2033,'each':16.2711,'want':23.3898,'give':27.4576,'ctx':31.5254,'mandates':34.5762,'os':45.5762,'aiwa':51.6779,'free':55.7457}   # the scenes of video.html
def load(path,start=0.0):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(start),'-i',path,'-t',str(total+2),'-ac','2','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.int16).astype(float).reshape(-1,2)/32768
    o=np.zeros((N,2)); n=min(N,len(a)); o[:n]=a[:n]; return o
def envdb(points):
    t=np.arange(N)/SR; return 10**(np.interp(t,[p[0] for p in points],[p[1] for p in points])/20)
mus=load('music.mp3',0.405)
# the music: quiet ignition, then the pulse; ducked under the voice later
mus*=envdb([(0,-40),(1.0,-30),(2.6,-9),(5.0,-15),(9,-14),(12.2,-20),(15.4,-12),(16.3,-9),(23.4,-6),(27.5,-4),(31.5,1),(34.5,-8),(40,-9),(45.5,-9),(51.4,-3),(55.7,-4),(59.9,-8),(62.8,-40)])[:,None]
fx=np.zeros((N,2))
def put(sig,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i<0 or i>=N: return
    n=min(len(sig),N-i); l,r=(1-max(0,pan))*g,(1+min(0,pan))*g
    fx[i:i+n,0]+=sig[:n]*l; fx[i:i+n,1]+=sig[:n]*r
def bandfft(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def boom(t,g=.9):
    n=int(2.4*SR); tt=np.arange(n)/SR; f=64*np.exp(-tt*1.5)+32; ph=np.cumsum(2*np.pi*f/SR); put(np.sin(ph)*np.minimum(1,tt/.004)*np.exp(-tt/.8),t,g)
def tick(t,g=.4,f=1800):
    n=int(.06*SR); tt=np.arange(n)/SR; put(np.sin(2*np.pi*f*tt)*np.minimum(1,tt/.001)*np.exp(-tt/.012),t,g)
def whoosh(t,dur=.5,g=.3):
    n=int(dur*SR); x=bandfft(rng.standard_normal(n),400,9000); tt=np.linspace(0,1,n); put(x*tt**1.5*np.hanning(n)*2,t,g)
def riser(t0,t1,g=.28):
    n=int((t1-t0)*SR); x=bandfft(rng.standard_normal(n),700,12000); tt=np.linspace(0,1,n); put(x*tt**2.2*g*1.5,t0)
def ping(t,g=.35,f=1560,pan=0):
    n=int(1.5*SR); tt=np.arange(n)/SR; put((np.sin(2*np.pi*f*tt)+.4*np.sin(2*np.pi*f*2.01*tt))*np.minimum(1,tt/.004)*np.exp(-tt/.35),t,g,pan)
room=bandfft(rng.standard_normal(N),40,400)*.012+bandfft(rng.standard_normal(N),300,2200)*.004; fx+=room[:,None]
riser(0.2,2.4,.3); boom(1.2,.6); boom(1.85,.5); boom(2.5,.7); boom(2.9,.5)
for k in ['sell','notbot','each','want','give','ctx','mandates','os','aiwa','free']: whoosh(M[k]-.25,.4,.28)
for k in ['sell']: ping(M[k]+3.7+.9,.3,1300,.5); ping(M[k]+3.7+1.6,.25,1700,-.4)
riser(M['notbot']-2.0,M['notbot'],.2); boom(M['notbot']+1.5,.45); boom(M['notbot']+2.9,.5)
for i,c in enumerate([1.5,4.4,5.8]): ping(M['each']+c,.4,1100+i*260,(i-1)*.5)
for i,c in enumerate([0,1.0,1.8,2.6]): tick(M['want']+c,.55,1200+i*180); boom(M['want']+c,.35)
ping(M['give']+.5,.35,1500); ping(M['give']+1.7,.35,1800); ping(M['give']+2.9,.35,2100,-.4)
boom(M['ctx']+.1,.8); riser(M['os']-1.6,M['os']+.1,.25); boom(M['ctx']+2.3,.4)
for i,c in enumerate([1.0,1.5,2.1,2.6]): tick(M['mandates']+c,.5,900+i*150)      # the four old tools struck out
boom(M['mandates']+3.8,.6)
for i in range(5): tick(M['mandates']+6.15+i*.5,.5,1000+i*180); ping(M['mandates']+6.15+i*.5,.25,1200+i*200,(i-2)*.4)
riser(M['mandates']+8.2,M['mandates']+9.2,.25); boom(M['mandates']+9.2,.9)
boom(M['aiwa']+.35,.95); boom(M['free']+.35,.8); boom(M['free']+2.0,.6)
for i,c in enumerate([3.9,4.05,4.2,4.35]): tick(M['free']+c,.3,1500+i*120)
ping(M['free']+4.55,.4,2000)
vo=load('vo.wav'); lead=np.abs(vo[:,0]); 
env=lead.copy(); k=int(.05*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=env/(env.max()+1e-9)
# smooth duck
k2=int(.25*SR); env=np.convolve(env,np.ones(k2)/k2,'same'); duck=1-.62*np.clip(env*5,0,1); mus*=duck[:,None]
mix=mus*1.1+fx*1.1+vo*1.5
mix/=max(1.0,np.abs(mix).max()/.95)
i16=(np.clip(mix,-1,1)*32767).astype(np.int16)
w=wave.open('mix3d_raw.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(i16.tobytes()); w.close(); print('ok')
