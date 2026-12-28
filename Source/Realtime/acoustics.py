"""Condition the original field effects and make gapless stereo loops.
Input: 48kHz stereo, signed 16-bit PCM. This step is optional: the distributed
Explorer/Campus/Ambience/ directory is already ready to use.
"""
from campus_io import *
import scipy.signal as sig
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
R=48000
IN=WORK/'godot-dev'/'field'
DEST=OUT/'Ambience'
DEST.mkdir(exist_ok=True)
def source(name,secs):
 path=IN/(name+'.wav')
 if not path.exists():path=next(IN.glob('*-'+str(secs)+'s-*.wav'))
 rate,a=wavfile.read(path)
 assert rate==R and a.dtype==np.int16
 return a.astype('f')/32768.
def filt(a,hp=68,lp=16500):
 return sig.sosfiltfilt(sig.butter(2,[hp,lp],btype='bandpass',fs=R,output='sos'),a,axis=0)
def rms(a):
 return np.mean(a*a)**.5
def save(key,x):
 # Mild analog-style limiting only at peaks. Leave generous headroom when
 # the shoreline and the rain bed are mixed at the same time.
 d=np.int16(np.rint(x.clip(-.985,.985)*32767))
 wavfile.write(DEST/(key+'.wav'),R,d)
 return x
def ambience(key,data,db,join=2.53):
 a=filt(data,74,15300)
 a=.87*a+.13*a.mean(1)[:,None]
 # Correct slow gain drift without pumping on individual birds or drops.
 energy=gaussian_filter1d((a.reshape(-1,480,2)**2).mean((1,2)),76)**.5
 lim=np.percentile(energy,57)
 gain=np.interp(np.arange(len(a))/480-.5,np.arange(len(energy)),(lim/np.maximum(.00001,energy)).clip(.69,1.31))
 a=a*gain[:,None]
 a=a[int(.289*R):-int(.38*R)]
 n=int(join*R)
 t=np.linspace(0,math.pi/2,n,endpoint=False)[:,None]
 a=np.concatenate([a[n:-n],np.cos(t)*a[-n:]+np.sin(t)*a[:n]])
 a*=10**(db/20)/rms(a)
 print(key,len(a)/R,round(20*np.log10(rms(a)),1),np.round(np.abs(a).max(),2))
 return save(key,.881*np.tanh(a/.881))
def single(t,a,before=.06,after=.34,soft=False):
 # Start at force application, taper the natural tail instead of holding a
 # regular sample clock. Godot triggers these from either foot contact.
 x=a[int((t-before)*R):int((t+after)*R)].copy()
 pop=int(.053*R)
 x[:pop]*=np.sin(np.linspace(0,math.pi/2,pop))**2
 x[pop:]*=np.cos(np.linspace(0,math.pi/2,len(x)-pop))**1.35
 x=filt(x,95 if soft else 73,9100 if soft else 8750)
 x*=.067/max(.00001,rms(x[:int(.188*R)]))
 return x
def run():
 shore=ambience('cove',source('cove',17),-25.7)
 leaf=ambience('grove',source('grove',23),-26.4,3.167)
 rain=ambience('shower',source('shower',18),-27.5)
 hard=source('stone',8.8).mean(1)
 soft=source('leaves',8.7).mean(1)
 wood=source('bridge',9.4).mean(1)
 c=[single(t,wood,.089,.36)for t in(.38,1.34,2.36,3.36,4.41,5.44,6.46,7.47,8.46)]
 a=[single(t,hard,.065,.384) for t in (.37,1.42,2.41,3.41,4.37,5.36,6.26,7.26,8.21)]
 b=[single(t,soft,.065,.384,True)for t in(.20,1.14,1.80,2.25,2.75,3.31,3.88,5.26,7.23)]
 for j,(u,v) in enumerate(zip(a,b)):
  n=min(len(u),len(v),len(c[j]))
  u=u[:n];v=v[:n]
  for tag,x in [('pave',u+.117*v),('leaf',v*.641+filt(u,98,1751)*.51),('wood',c[j][:n]*.876+filt(v,250,4910)*.058)]:
   x=.72*np.tanh(.945*x/.63)
   save(tag+str(j),x)
 # A local listening check with a path-leaf-bridge sequence, not game music.
 test=leaf[:R*8]*.427+shore[:R*8]*np.linspace(.063,.408,R*8)[:,None]
 for j in range(21):
  f=['pave','leaf','wood'][j//7]
  _,a=wavfile.read(DEST/(f+str(j%9)+'.wav'));a=a/32768
  start=int((.335+j*.357)*R)
  test[start:start+len(a)]+=a[:,None]*.38
 wavfile.write(IN.parent/'trial.wav',R,np.int16(test.clip(-1,1)*32767))
if __name__=='__main__':run()

