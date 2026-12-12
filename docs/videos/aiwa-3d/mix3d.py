import json,subprocess,sys,wave
import numpy as np
SR=44100
total=float(sys.argv[1]); N=int(total*SR); rng=np.random.default_rng(5)
sched=json.load(open('sched3d.json'))['sched']; M={k:t for k,t,nb in sched}
def load(path,start=0.0):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(start),'-i',path,'-t',str(total+2),'-ac','2','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.int16).astype(float).reshape(-1,2)/32768
    o=np.zeros((N,2)); n=min(N,len(a)); o[:n]=a[:n]; return o
def envdb(points):
    t=np.arange(N)/SR; return 10**(np.interp(t,[p[0] for p in points],[p[1] for p in points])/20)
mus=load('inc-bet-you-can-ver-2.mp3',0.405)
# the music: quiet ignition, then the pulse; ducked under the voice later
mus*=envdb([(0,-40),(1.0,-30),(2.6,-12),(5.0,-5),(19.3,-5),(22,-3),(41.5,-1),(47.5,-2),(51.8,-4),(56,-4),(58.9,-40)])[:,None]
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
riser(0.2,2.4,.3); boom(2.5,.7)                         # ignition and the eyes opening
for k in ['recruit','sell','notbot','each','want','give','ctx','os','aiwa','free']: whoosh(M[k]-.25,.4,.28)
ping(M['recruit']+3.4+.9,.3,1300,.5); ping(M['sell']+4.0+.9,.3,1300,.5)
riser(M['notbot']-2.0,M['notbot'],.2)
for i,c in enumerate([.55,1.21,1.87,2.53]): tick(M['want']+c,.45,1200+i*180)
ping(M['give']+1.6,.35,1700); ping(M['give']+3.8,.35,1900,-.4)
boom(M['ctx']+.1,.8); riser(M['os']-1.6,M['os']+.1,.25)
boom(M['aiwa']+.45,.95); boom(M['free']+3.2,.9)
vo=load('vo3d.wav'); lead=np.abs(vo[:,0]); 
env=lead.copy(); k=int(.05*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=env/(env.max()+1e-9)
# smooth duck
k2=int(.25*SR); env=np.convolve(env,np.ones(k2)/k2,'same'); duck=1-.45*np.clip(env*5,0,1); mus*=duck[:,None]
mix=mus*.9+fx+vo*1.2
mix/=max(1.0,np.abs(mix).max()/.95)
i16=(np.clip(mix,-1,1)*32767).astype(np.int16)
w=wave.open('mix3d_raw.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(i16.tobytes()); w.close(); print('ok')
