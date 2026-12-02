# Synthesised soundtrack for the 60 s promo (no samples, no licences needed).
import numpy as np, wave, sys
SR=44100; DUR=60.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
t_all=np.arange(N)/SR

def add(sig,start,gain=1.0,pan=0.0):
    i=int(start*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*gain
    L[i:j]+=s*np.sqrt((1-pan)/2); R[i:j]+=s*np.sqrt((1+pan)/2)

def lp(x,a):  # one-pole low-pass
    y=np.empty_like(x); acc=0.0
    for k in range(len(x)):
        acc+= a*(x[k]-acc); y[k]=acc
    return y
def lp_fast(x,a):
    from scipy.signal import lfilter
    return lfilter([a],[1,-(1-a)],x)
try:
    import scipy; LP=lp_fast
except Exception:
    LP=lp

def env(n,att,dec):
    t=np.arange(n)/SR
    return np.minimum(1,t/max(att,1e-4))*np.exp(-t/dec)

def heartbeat(gain=1.0):
    n=int(0.5*SR); t=np.arange(n)/SR
    def thump(f0,f1,d):
        f=f1+(f0-f1)*np.exp(-t/0.04)
        return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.004,d)
    lub=thump(90,45,0.09); dub=np.roll(thump(110,55,0.07)*0.7,int(0.19*SR)); dub[:int(0.19*SR)]=0
    return (lub+dub)*gain

def clack(bright=1.0):
    n=int(0.08*SR); t=np.arange(n)/SR
    nz=rng.standard_normal(n); hp=nz-LP(nz,0.15)
    ping=np.sin(2*np.pi*2400*t)*0.4+np.sin(2*np.pi*3700*t)*0.2
    return (hp*0.6+ping*bright)*env(n,0.001,0.018)

def kick():
    n=int(0.4*SR); t=np.arange(n)/SR
    f=45+120*np.exp(-t/0.03)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.16)

def whoosh(d=0.5,up=True):
    n=int(d*SR); nz=rng.standard_normal(n); t=np.linspace(0,1,n)
    a=(0.02+0.25*(t if up else 1-t))
    out=np.zeros(n); acc=0
    # time-varying low-pass
    for k in range(0,n,256):
        seg=nz[k:k+256]; out[k:k+256]=LP(seg,a[k])
    return out*np.sin(np.pi*t)**2*1.5

def impact():
    n=int(2.5*SR); t=np.arange(n)/SR
    f=38+90*np.exp(-t/0.06)
    boom=np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.6)
    nz=rng.standard_normal(n); crack=(nz-LP(nz,0.2))*env(n,0.001,0.05)
    return boom*1.2+crack*0.5

def tone(freqs,d,att,dec,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*f*2.003*t) for f in freqs)
    return s*env(n,att,dec)*g/len(freqs)

# ---------- 0–8.5 s : dull city noise + flat drone ----------
nz=rng.standard_normal(int(8.5*SR))
brown=LP(nz,0.01); brown/=np.abs(brown).max()
mid=LP(nz,0.08)-LP(nz,0.01); mid/=np.abs(mid).max()
amb=brown*0.35+mid*0.10
t=np.arange(len(amb))/SR
amb+=0.06*np.sin(2*np.pi*60*t)+0.03*np.sin(2*np.pi*120*t)   # electrical hum
amb*=np.minimum(1,t/0.8)
amb[-int(0.02*SR):]*=np.linspace(1,0,int(0.02*SR))           # hard cut into silence
add(amb,0,0.9)
for s in (2.6,4.2,5.6): add(whoosh(0.35,False),s,0.18)        # lazy swipes
for s in (1.3,6.4): add(tone([1320],0.25,0.002,0.06,0.10),s,1,0.4)  # far notifications
# 8.5–9.5 : true silence
# 9.5 : colour flash hit
add(impact(),9.5,0.8); add(clack(1.5),9.5,0.8)

# ---------- 10–25 s : heartbeat + printing press, accelerating ----------
tcur=10.0
while tcur<25.0:
    bpm=84+(tcur-10)/15*36       # 84 -> 120
    beat=60/bpm
    add(heartbeat(),tcur,0.9)
    add(kick(),tcur,0.35)
    for k in range(4):           # press clacks on 16ths
        add(clack(0.6 if k else 1.0),tcur+k*beat/4,0.22 if k else 0.32, pan=(-0.3 if k%2 else 0.3))
    tcur+=beat
for s in np.arange(10.0,25.0,1.5): add(whoosh(0.3,True),s-0.15,0.15)

# ---------- 25–42 s : slower, suspense ----------
n=int(17*SR); t=np.arange(n)/SR
drone=(np.sin(2*np.pi*55*t)+0.6*np.sin(2*np.pi*55.4*t)+0.35*np.sin(2*np.pi*82.4*t)+0.15*np.sin(2*np.pi*164.8*t+np.sin(2*np.pi*0.2*t)))
drone*=np.minimum(1,t/1.5)*np.minimum(1,(17-t)/0.5)*0.18
add(drone,25)
tcur=25.0
while tcur<42: add(heartbeat(0.55),tcur); tcur+=60/66
for s in np.arange(25.25,42,0.5): add(clack(0.3),s,0.07,pan=0.6)   # clock tick
for s in (27.5,31.0,34.5,38.0): add(whoosh(0.7,False),s,0.12,-0.4)   # page turns
for s in (29.0,33.0,37.0,40.5): add(tone([440,523.25],1.6,0.3,0.9,0.05),s)

# ---------- 42–52 s : climax ----------
tcur=42.0; beat=60/128
while tcur<51.6:
    add(kick(),tcur,0.8); add(heartbeat(0.5),tcur)
    for k in range(4): add(clack(1.0 if k==0 else 0.5),tcur+k*beat/4,0.3 if k==0 else 0.18,pan=(0.4 if k%2 else -0.4))
    tcur+=beat
add(whoosh(3.5,True),48.1,0.6)                                         # riser
n=int(9.6*SR); t=np.arange(n)/SR
add((np.sin(2*np.pi*73.4*t)+0.5*np.sin(2*np.pi*110*t))*np.minimum(1,t/2)*0.12,42)
# hard stop at 51.6 → silence until 52.0
i=int(51.6*SR); j=int(52.0*SR); L[i:j]=0; R[i:j]=0

# ---------- 52–60 s : logo impact + resolve pad ----------
add(impact(),52.0,1.0)
add(tone([146.83,220,293.66,349.23],8,0.05,3.5,0.35),52.0)
add(tone([587.33],2.5,0.01,0.8,0.08),52.05,1,0.3)

mix=np.stack([L,R],1)
mix=np.tanh(mix*1.6)/np.tanh(1.6)
i=int(51.6*SR); j=int(52.0*SR); mix[i:j]=0
i=int(8.5*SR); j=int(9.5*SR); mix[i:j]=0
mix[-int(1.0*SR):]*=np.linspace(1,0,int(1.0*SR))[:,None]
mix/=np.abs(mix).max()*1.12
out=(mix*32767).astype(np.int16)
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('ok')
