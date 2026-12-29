"""Original synthesized one-shots, aligned to the source skill's peak anchors.
No external sound recording is bundled or required.
"""
from functools import lru_cache
import numpy as np
CLIPS = {'tap': (14400,2640), 'pop': (10704,1824), 'pop2': (11040,2160), 'glitch': (28656,11856), 'air': (37440,16320), 'tone': (20880,1680), 'tick': (3600,1680), 'whoosh': (21984,10560), 'ring': (23520,7344), 'shine': (50400,36000), 'ping': (11040,2256)}
@lru_cache(maxsize=11)
def make_wavelet(name):
    n,p=CLIPS[name]; t=np.arange(n,dtype=np.float64)/48000; x=t-p/48000
    attack=np.clip((t/max(p/48000,.004))**2,0,1); decay=np.exp(-np.maximum(x,0)/(max((n-p)/48000,.01)/4))
    env=attack*decay; noise=np.random.default_rng(700+list(CLIPS).index(name)).normal(0,1,n)
    if name in ('air','whoosh','glitch'):
        sm=np.convolve(noise,np.ones(17)/17,mode='same'); y=.7*sm+.12*np.sin(2*np.pi*(190*t+430*t*t))
        if name=='glitch': y=(.55*np.sign(np.sin(2*np.pi*120*t))+.2*noise)*(.5+.5*np.sign(np.sin(2*np.pi*13*t)))
    else:
        f={'tap':420,'pop':320,'pop2':510,'tone':180,'tick':1250,'ring':880,'shine':1046,'ping':1568}[name]
        y=np.sin(2*np.pi*(f*t+(.7*f if name in ('pop','pop2') else 0)*t*t))+.24*np.sin(2*np.pi*2*f*t)
        if name in ('tap','tick'): y=.5*y+.5*noise
        if name in ('ring','shine','ping'): y+=.28*np.sin(2*np.pi*1.5*f*t)
    y=y*env; m=min(240,n//4); y[:m]*=np.linspace(0,1,m); y[-m:]*=np.linspace(1,0,m)
    return (y/max(.001,np.max(np.abs(y)))).astype(np.float32)
