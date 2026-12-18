# Self-made sound effects on the same beat grid as render2.py (no music; the song is added in Douyin).
import numpy as np, soundfile as sf, sys
SR=44100; B0,BEAT=0.092,1.0628
def bt(b): return B0+b*BEAT
dur=float(sys.argv[2]); N=int(SR*dur); out=np.zeros(N); rng=np.random.default_rng(11)
def add(x,t,g):
    i=int(t*SR); j=min(N,i+len(x)); out[i:j]+=x[:j-i]*g
def whoosh(l=0.9):
    n=int(SR*l); t=np.arange(n)/SR; x=rng.standard_normal(n)
    # sweep a simple one-pole lowpass upward then down
    env=np.sin(np.pi*np.clip(t/l,0,1))**2; y=np.zeros(n); a=0
    for i in range(n):
        c=0.02+0.25*env[i]; a+= c*(x[i]-a); y[i]=a
    return y*env
def pop():
    t=np.arange(int(SR*0.18))/SR; f=900*np.exp(-t*25)+300
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)
def tick():
    t=np.arange(int(SR*0.03))/SR; return np.sin(2*np.pi*2400*t)*np.exp(-t*220)
def boom():
    t=np.arange(int(SR*1.2))/SR; f=38+50*np.exp(-t*6)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2)
def shimmer():
    t=np.arange(int(SR*1.4))/SR
    return sum(np.sin(2*np.pi*f*t+rng.random()*6) for f in [1318,1568,1976,2637])*np.exp(-t*2.5)/4*np.minimum(1,t/0.02)
for b in [7.2,22.2,36.2,50.2]:
    add(whoosh(),bt(b)-0.45,0.35); add(boom(),bt(b),0.5)
add(shimmer(),bt(0.3),0.25); add(pop(),bt(3.0),0.35); add(pop(),bt(20.2),0.4)
add(pop(),bt(26.3),0.3); add(pop(),bt(27.5),0.3); add(pop(),bt(46.2),0.35); add(shimmer(),bt(51.8),0.25)
# counter ticks
for (b0,beats,count) in [(9.6,5.4,40),(17.0,1.6,14),(18.6,1.6,14),(29.8,2.4,30),(39.4,2.6,18)]:
    for k in range(count):
        x=k/count; tt=bt(b0)+beats*BEAT*(x)**0.8
        add(tick(),tt,0.10*(1-0.5*x))
fo=int(SR*1.6); out[-fo:]*=np.linspace(1,0,fo)
out/=max(1e-6,np.abs(out).max())*1.4
sf.write(sys.argv[1],np.stack([out,out],1),SR); print("ok")
