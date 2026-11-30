# Ambient oriental-style pad + chimes + soft drum hits, synced to the ad timeline (28 s)
import numpy as np, wave
SR=44100; D=29.5; t=np.arange(int(SR*D))/SR
def env(a,r,start,dur=None):
    x=t-start; e=np.where(x<0,0,np.minimum(1,x/a))*np.exp(-np.clip(x,0,None)/r); return e
out=np.zeros_like(t)
# drone (D Hijaz-ish colours): D2, A2, D3, Eb3 whisper
for f,g in [(73.4,.22),(110,.16),(146.8,.12),(155.6,.03),(220,.05)]:
    out+=g*np.sin(2*np.pi*f*t+0.3*np.sin(2*np.pi*.11*t))*(0.7+0.3*np.sin(2*np.pi*.17*t+f))
out*=np.minimum(1,t/2.5)*np.minimum(1,(D-t)/2.0)
# chimes on reveals (pluck: harmonics with decay)
notes={1.5:587.3,6.1:440,9.6:587.3,11.5:622.3,13.4:740,15.3:880,17.6:587.3,19.8:740,20.7:880,23.4:587.3,23.8:880}
for st,f in notes.items():
    for h,g in [(1,.25),(2,.1),(3,.05),(4.2,.03)]:
        out+=g*np.sin(2*np.pi*f*h*(t-st))*env(.004,.9/h,st)
# soft frame-drum "dum" hits
for st in [1.5,4.3,6.1,9.2,9.6,11.5,13.4,15.3,17.5,22.4,23.8]:
    x=t-st; ph=2*np.pi*(60*x+ 40*(1-np.exp(-x/0.06))*0.06*... if False else 0) if False else None
    out+=0.5*np.sin(2*np.pi*(55*x+25*0.08*(1-np.exp(-np.clip(x,0,None)/0.08))))*env(.003,.25,st)
# whooshes at transitions (filtered noise swell)
rng=np.random.default_rng(3); n=rng.standard_normal(len(t)); n=np.convolve(n,np.ones(40)/40,'same')
for st in [4.0,8.9,17.2,22.1]:
    x=t-st; out+=0.5*n*np.exp(-((x-.35)/.22)**2)
out/=np.abs(out).max()*1.15
pcm=(np.stack([out,out*0.98],1)*32767).astype(np.int16)
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('ok')
