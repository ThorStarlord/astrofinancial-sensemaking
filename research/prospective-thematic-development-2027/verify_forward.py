from datetime import datetime,timedelta
import numpy as np,swisseph as swe,json,hashlib,subprocess,sys
from pathlib import Path
swe.set_sid_mode(swe.SIDM_LAHIRI)
start=datetime(2026,12,8); days=389
B=[swe.SUN,swe.MOON,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN,swe.URANUS,swe.NEPTUNE,swe.PLUTO]
A=np.array([0,60,90,120,180]); D=[(5,7,9),(3,7,10)]
def pos(t,ids,sid=False):
 jd=swe.julday(t.year,t.month,t.day,t.hour+t.minute/60,swe.GREG_CAL)
 return [swe.calc_ut(jd,B[i],swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sid else 0))[0][0] for i in ids]
def makegrid(hours,anchor=None,ids=(5,6),sid=False):
 if anchor:
  ts=[datetime.fromisoformat(anchor)+timedelta(minutes=15*i) for i in range(121)]
 else: ts=[start+timedelta(days=i,hours=3+j) for i in range(days) for j in hours]
 return np.array([pos(t,ids,sid) for t in ts])
def circ(x):return abs((x+180)%360-180)
def mask(t,n,sid,orb=3):
 # independent classification by maximum of distance to nearest aspect for all natal samples;
 # also verify exact same single aspect across natal time for chosen threshold.
 a=circ(t[:,:,None,None]-n[None,None,:,:]);
 if not sid: return (abs(a[:,:,:,:,None]-A).max(axis=2).min(axis=-1)<=orb).reshape(-1,4)
 b=((n[None,None,:,:]//30-t[:,:,None,None]//30)%12+1)
 return np.stack([np.isin(b[:,i,:,j],D[i]).all(axis=1) for i in range(2) for j in range(2)],axis=1)
def ranges(x):
 inds=np.flatnonzero(x); chunks=np.split(inds,np.flatnonzero(np.diff(inds)>1)+1);return [(str((start+timedelta(days=int(c[0]))).date()),str((start+timedelta(days=int(c[-1]))).date()),len(c)) for c in chunks if len(c)]
focus={'BBAS3':('1853-08-31',(5,8,90),(6,5,7),['1808-10-12','1893-01-31','1905-12-30']), 'PETR4':('1954-04-02',(3,8,180),(6,4,3),['1953-10-03','1954-03-12','1954-04-03'])}
t3={sid:makegrid(range(0,24,3),sid=sid) for sid in [False,True]};t1={sid:makegrid(range(24),sid=sid) for sid in [False,True]}
raw=subprocess.check_output([sys.executable,str(Path(__file__).with_name('forward.py'))]);rep=json.loads(raw)['issuer_runs']
for ticker,(anchor,w,v,alternates) in focus.items():
 print('\n',ticker)
 for sid,f in [(False,w),(True,v)]:
  n=makegrid([],anchor,f[:2],sid)
  m3=mask(t3[sid],n,sid).reshape(days,8,4);m1=mask(t1[sid],n,sid).reshape(days,24,4)
  keys=[''.join(map(str,d[0].astype(int))) if (d==d[0]).all() else 'mixed:'+','.join(sorted(set(''.join(map(str,r.astype(int))) for r in d))) for d in m3]
  rkeys=[]
  for r in rep[ticker]['V' if sid else 'W']:
   rkeys += [r['state']]*((datetime.fromisoformat(r['end'])-datetime.fromisoformat(r['start'])).days+1)
  assert keys==rkeys
  print('frame',sid,'matched days',len(keys),'hourly changes',sum(not np.array_equal(x,y) for x,y in zip(m3.min(axis=1),m1.min(axis=1))), 'state varied 3h/1h',sum((x!=x[0]).any() for x in m3),sum((x!=x[0]).any() for x in m1))
  print("hourly difference dates",[(str((start+timedelta(days=i)).date()), "".join(map(str,x.astype(int))),"".join(map(str,y.astype(int)))) for i,(x,y) in enumerate(zip(m3.min(axis=1),m1.min(axis=1))) if not np.array_equal(x,y)])
  print('natal endpoint range',n.min(axis=0),n.max(axis=0))
  # Key periods: BB Western both touch first endpoint, and Jupiter whole-edge; PETR W dual joint, V distributed
  if not sid:
   for orb in [1,2,3,5]:
    d=mask(t3[sid],n,sid,orb).reshape(days,8,4).all(axis=1)
    print('orb',orb,'both_first',ranges(d[:,0]&d[:,2]),'J_joint',ranges(d[:,0]&d[:,1]),'dual_joint',ranges(d.all(axis=1)))
  else:
   d=m3.all(axis=1);print('distributed contacts (Guru second Shani first)',ranges(d[:,1]&d[:,2]))
  for alt in alternates:
   an=makegrid([],alt,f[:2],sid)
   if sid: edge=((an[:,1]//30-an[:,0]//30)%12+1==f[2]).all(); geometry=sorted(set(((an[:,1]//30-an[:,0]//30)%12+1).astype(int)))
   else: ang=circ(an[:,0]-an[:,1]);edge=(abs(ang-f[2])<=5).all();geometry=[round(ang.min(),3),round(ang.max(),3)]
   d=mask(t3[sid],an,sid).reshape(days,8,4).all(axis=1)
   print('alternate',alt,'edge preserved?',edge,'geometry',geometry,'matches primary state full day',int((d==m3.all(axis=1)).all(axis=1).sum()),'dual joint',ranges(d.all(axis=1)))
print('replay SHA256',hashlib.sha256(raw).hexdigest())
