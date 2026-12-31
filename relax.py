"""Optional search for stiff nodes. Floats here can propose, never prove.
This fast path targets diagonal alpha decks. Only gridcheck decides.
"""
import math, sys, json
from pathlib import Path
from net import Circuit, require, Q, read_json
from physics import System,U
from gridcheck import expanded,replay
from solve import points
from refine import adverse_corner
from measure import inputs,tags,space,timed,next_process,now
from check import summary

def current(pol,beta,d,g,s):
    u=max(0.,g-min(d,s))
    return pol*beta*u*min(u,max(-u,d-s))

class Guess:
    def __init__(self,c,pt):
        self.c=c
        self.pt=pt
        s=System(c,pt)
        self.initial=s.initial
        self.caps=[float(x) for x in s.cap]
        self.rate=[x/float(c.window) for x in self.caps]
        self.J=[]
        for i,row in enumerate(s.J):
            require(all(x==(0,0) for j,x in enumerate(row) if i!=j),'diagonal only')
            self.J.append(tuple(map(float,row[i])))
        self.branches={n:[] for n in c.nodes}
        self.res={n:[] for n in c.nodes}
        for k,((d,g,src,b),(p,w,l)) in s.mos:
            beta=float(w/l)*(.1 if p>0 else .05)
            off=[float(p*di-Q(3,10)+Q(6,10000)*(temp-27)) for di,temp in
                 zip(s.r[k] if p==1 else reversed(s.r[k]),s.r['T'])]
            for a,z in ((d,src),(src,d)):
                if a in self.branches: self.branches[a].append((p,beta,z,g,*off))
        for ((a,b),r) in c.parts['r'].values():
            for x,y in ((a,b),(b,a)):
                if x in self.res: self.res[x].append((y,1000/float(r)))
        self.s=s

    def step(self,a,t,u):
        s=self.s
        s.slab(t,u)
        dt=float(u-t)
        volts={n:tuple(map(float,lr)) for n,lr in s.pins.items()}
        bias={n:[0.,0.] for n in self.c.nodes}
        for x,y,(p,q) in s.independent:
            if x in bias: bias[x][0]-=float(q); bias[x][1]-=float(p)
            if y in bias: bias[y][0]+=float(p); bias[y][1]+=float(q)
        b=a.copy()
        # Damping gives a contracting face a chance to recover from an overshoot.
        # Re-evaluate the whole coupled vector after the integer updates.
        for it in range(120):
            if max(map(abs,b))>3000000: raise ValueError(f'large level at {t}')
            for i,n in enumerate(self.c.nodes):
                eps=self.caps[i]+1/U
                volts[n]=(-max(a[2*i+1],b[2*i+1])/U-eps,max(a[2*i],b[2*i])/U+eps)
            need=[]
            for i,n in enumerate(self.c.nodes):
                vl,vh=volts[n]
                for j in (2*i,2*i+1):
                    sign=1 if j%2==0 else -1
                    # To maximize signed inflow, take the near own endpoint
                    # and far neighbor endpoint. Gate bounds depend on flow sign.
                    own=sign*min(a[j],b[j])/U
                    volts[n]=(own,vh) if sign>0 else (vl,own)
                    flow=sign*bias[n][int(sign>0)]
                    for pol,beta,z,g,gl,gh in self.branches[n]:
                        other=volts[z][int(sign>0)]
                        d,r=pol*own,pol*other
                        if sign*(own-other)>0:
                            gate=pol*volts[g][int(pol<0)]+gl
                        else:
                            gate=pol*volts[g][int(pol>0)]+gh
                        flow-=sign*current(pol,beta,d,gate,r)
                    for z,gain in self.res[n]:
                        flow+=sign*gain*(volts[z][int(sign>0)]-own)
                    dv=flow*self.J[i][int(flow>0)]+self.rate[i]
                    need.append(a[j]+dt*U*dv)
                    volts[n]=vl,vh
            if all(x>=y+1e-5 for x,y in zip(b,need)):
                return b
            relax=min(.82,.31/dt) if it<70 else .18
            b=[round(x+relax*(y+2.8-x)) for x,y in zip(b,need)]
        raise ValueError(f'damping exhausted at {t} ps')

    def tube(self,depth):
        c=self.c
        parts=[depth]*(len(c.times)-1)
        times=expanded(c,parts).times
        rows=[self.initial]
        cert=dict(verdict='PROVED',levels=rows,binding=c.binding,splits=parts)
        for t,u in zip(times,times[1:]):
            row=self.step(rows[-1],t,u)
            rows.append(row)
            for j,(kind,ns,x,lo,hi) in enumerate(c.claims):
                if not lo<=u<=hi: continue
                # Screen only. Exact verification is still mandatory.
                k=2*self.s.index[ns[0]]
                if self.pt is None:
                    z=(row[k] if kind=='below' else row[k+1])/U+self.caps[k//2]
                    if z>=(float(x) if kind=='below' else -float(x)):
                        raise ValueError(f'candidate short by {1e3*(z-(float(x) if kind=="below" else -float(x))):.5g} mV at {u}')
                elif u.denominator==1:
                    if (kind=='below' and row[k+1]<-x*U) or (kind=='above' and row[k]<x*U):
                        cert.update(verdict='REFUTED',index=j,time=int(u),point={k:str(q) for k,q in self.pt.items()})
                        return cert
        if self.pt is not None: raise ValueError('point did not cross in enclosure')
        return cert

def search(c,meta):
    require(c.law=='alpha' and c.times[-1]!=None and all(x[0] in ('above','below') for x in c.claims),
            'finite scalar alpha only')
    hist=meta['trials']=[]
    def test(depth,pt,label):
        try:
            cert=Guess(c,pt).tube(depth)
            wire=json.dumps(cert,separators=(',',':'))+'\n'
            info=summary(replay(c,read_json(wire)))
            meta.update(method=label,depth=depth)
            hist.append((label,depth,info))
            return wire,info
        except ValueError as e:
            hist.append((label,depth,str(e)))
    for d in (1,2,4,8,16):
        ans=test(d,None,'universal')
        if ans: return ans
    # Cold, slow drive, maximum capacitance. Also vary the rail and
    # complementary device strength. No monotonicity assumption.
    p=adverse_corner(c)
    for n in c.nodes:
        p[':'+n]=c.ranges[':'+n][int(c.claims[0][0]=='below')]
    for i in range(4):
        pt=p.copy()
        if i&1: pt['@v']=c.ranges['@v'][1]
        if i&2:
            for k,(_,geo) in c.parts['m'].items():
                if (geo[0]>0)==(c.claims[0][0]=='above'):
                    pt[k]=c.ranges[k][int(geo[0]>0)]
        ans=test(8,pt,'stress-'+str(i))
        if ans: return ans
    return None,hist[4][-1]

if __name__=='__main__':
    directory=Path(sys.argv[1])
    dest=directory/'relax'
    dest.mkdir(parents=True,exist_ok=True)
    space()
    for tag in tags():
        path=dest/(tag+'.log')
        if path.exists(): continue
        if json.loads((directory/'base'/(tag+'.log')).read_text())['verdict']!='UNDECIDED': continue
        meta=dict(tag=tag,start=now())
        def job():
            c=Circuit(*inputs(tag))
            meta.update(binding=c.binding,nodes=len(c.nodes),mos=len(c.parts['m']))
            return search(c,meta)
        (wire,why),cost=timed(job)
        verdict='UNDECIDED'
        if wire:
            verdict=json.loads(wire)['verdict']
            path.with_suffix('.json').write_text(wire)
        meta.update(cost,verdict=verdict,detail=why)
        path.write_text(json.dumps(meta,indent=2)+'\n')
        print(now(),tag,cost['seconds'],verdict,why,flush=True)
        next_process()
