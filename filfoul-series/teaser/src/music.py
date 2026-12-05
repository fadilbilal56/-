# Original background music for the teaser — synthesized from scratch (no samples, no third-party melodies).
# Ajam (major) scale on C, maqsum rhythm, plucked lead + soft pad + 4-note "story chime".
import numpy as np, wave, sys
SR=44100; BPM=104; beat=60/BPM; DUR=38.5
N=int(SR*DUR); out=np.zeros((N,2))
def note(f,start,dur,amp=0.2,kind='pluck',pan=0.0):
    n=int(dur*SR); t=np.arange(n)/SR
    if kind=='pluck':   # qanun-like pluck
        s=sum(np.sin(2*np.pi*f*k*t)/k**1.6 for k in range(1,7))*np.exp(-t*4.5)
    elif kind=='pad':
        s=(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.003*t)+0.3*np.sin(2*np.pi*f*0.5*t))
        env=np.minimum(1,t/0.4)*np.minimum(1,(dur-t)/0.6); s*=env
    elif kind=='chime':  # celesta-like
        s=(np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*4*t)*np.exp(-t*8))*np.exp(-t*2.2)
    elif kind=='bass':
        s=np.sin(2*np.pi*f*t)*np.exp(-t*3)+0.3*np.sin(2*np.pi*2*f*t)*np.exp(-t*6)
    i=int(start*SR); j=min(N,i+n); s=s[:j-i]*amp
    out[i:j,0]+=s*(1-pan)/1.0*0.5+s*0.5*(1-abs(pan)); out[i:j,1]+=s*(1+pan)/1.0*0.5+s*0.5*(1-abs(pan))
def drum(start,kind,amp):
    n=int(0.35*SR); t=np.arange(n)/SR
    if kind=='doum': s=np.sin(2*np.pi*(70+60*np.exp(-t*30))*t)*np.exp(-t*9)
    else: s=(np.random.RandomState(int(start*1000)).randn(n)*0.5+np.sin(2*np.pi*900*t))*np.exp(-t*35)
    i=int(start*SR); j=min(N,i+n); out[i:j]+= (s[:j-i]*amp)[:,None]
C=261.63; ratio=[1,9/8,5/4,4/3,3/2,5/3,15/8,2]
def deg(d,oct=0): return C*ratio[d%7]*(2**(d//7+oct))
# chime motif "نغمة الحكاية": 5-3-1-8 (sol mi do do')
def chime(t0):
    for k,d in enumerate([4,2,0,7]): note(deg(d,1),t0+k*0.28,2.2,0.16,'chime',pan=-0.3+0.2*k)
chime(0.2)
start=2.0; end=29.0
# maqsum: D T _ T D _ T _  (8 eighth-notes)
pat=[('doum',1),('tek',1),None,('tek',1),('doum',1),None,('tek',1),None]
t=start; bar=0
melody=[[0,2,4,2,4,5,4,2],[3,4,5,7,5,4,2,4],[0,2,4,5,7,5,4,2],[3,2,1,2,0,None,0,None]]
chords=[0,3,4,0]
while t<end:
    for k,p in enumerate(pat):
        tt=t+k*beat/2
        if p and tt<end: drum(tt,p[0],0.32 if p[0]=='doum' else 0.13)
    m=melody[bar%4]
    for k,d in enumerate(m):
        if d is not None and t+k*beat/2<end: note(deg(d,1),t+k*beat/2,0.6,0.11,'pluck',pan=0.25)
    root=chords[bar%4]
    note(deg(root,-2),t,beat*1.5,0.22,'bass'); note(deg(root,-2),t+beat*2,beat*1.5,0.18,'bass')
    for d in (root,root+2,root+4): note(deg(d,-1),t,beat*4,0.035,'pad',pan=-0.4)
    t+=beat*4; bar+=1
# outro: soft pad + chime under slogan
for d in (0,2,4): note(deg(d,-1),29.0,9.0,0.05,'pad')
note(deg(0,-2),29.0,4,0.2,'bass')
chime(30.0); chime(35.2)
out/=np.max(np.abs(out))*1.15
fade=int(1.2*SR); out[-fade:]*=np.linspace(1,0,fade)[:,None]
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes())
print('ok')
