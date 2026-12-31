"""Floating point proposer only. Use cutcheck.py to decide."""
import math, json
from pathlib import Path
from net import Circuit, Q, require
from relax import Guess
from measure import inputs,tags,space

F=10**8
V=10**6

def ids(p,beta,x,y,l,h):  # oriented outward current
    u=max(0.,(l if x>=y else h)-min(p*x,p*y))
    return beta*u*max(-u,min(u,x-y))

class Trial:
    def __init__(self,c,style="all"):
        require(style in ("zero","output","all"),"unknown reference rule")
        self.c=c
        self.g=Guess(c,None)
        self.n=n=len(c.nodes)
        self.y=c.nodes.index('y')
        self.s=1 if c.claims[0][0]=='below' else -1
        self.d=0 if self.s==1 else .94
        self.style=style
        self.B=list(map(float,c.budget))
        self.L=[1/r for l,r in self.g.J]
        self.H=[1/l for l,r in self.g.J]
        self.x=[self.d+self.s*float(c.ranges[':'+k][int(self.s>0)]) for k in c.nodes]
        self.indices=idx={k:i for i,k in enumerate(c.nodes)}
        self.maps={}
        for key,((d,g,s,b),(p,w,l)) in c.parts['m'].items():
            i=idx.get(d,d); j=idx.get(s,s)
            lo,hi=sorted(float(p*t) for t in c.ranges[key])
            self.maps[key]=(i,j,p*self.s,float(w/l)*(.1 if p>0 else .05),g,
                           lo-.3+.0006*float(c.ranges['T'][0]-27),
                           hi-.3+.0006*float(c.ranges['T'][1]-27))
        self.members={m:[i for i in range(n) if m>>i&1] for m in range(1,1<<n)}
        self.edges={}
        for m,ns in self.members.items():
            self.edges[m]=[(i,j,k) if i in ns else (j,i,k)
                for k,(i,j,*_) in self.maps.items() if (i in ns)!=(j in ns)]
    def step(self,t,u,prev,row,r0,r1,a):
        s,d,n=self.s,self.d,self.n
        dt=float(u-t)
        data=[]
        for i in range(n):
            j=2*i+int(s<0)
            e=self.g.caps[i]+1e-6
            data.append((d-max(prev[j^1],row[j^1])/V-e,d+max(prev[j],row[j])/V+e))
        pins=self.g.s.pins
        outside={k:d+max(s*float(x) for x in lr) for k,lr in pins.items()}
        chan={}
        for k,(i,j,p,b,g,l,h) in self.maps.items():
            v,w=sorted(p*(d+s*float(x)) for x in pins[g])
            chan[k]=(p,b,v+l,w+h)
        L,H,B=self.L,self.H,self.B
        dr=[B[i]*dt/float(self.c.window)-min(L[i]*(r1[i]-r0[i]),H[i]*(r1[i]-r0[i])) for i in range(n)]
        base={m:a[m]+sum(dr[i] for i in ns) for m,ns in self.members.items()}
        q=a.copy()
        def lower(x,i): return x/(H[i] if x>=0 else L[i])
        def upper(x,i): return x/(L[i] if x>=0 else H[i])
        for it in range(180):
            trial=[0.]
            for m,es in self.edges.items():
                net=0.
                for i,j,k in es:
                    p,b,l,h=chan[k]
                    mi=m^(1<<i)
                    x=max(data[i][0],min(r0[i]+lower(a[m]-a[mi]-1/F,i),r1[i]+lower(q[m]-q[mi]-1/F,i)))
                    if type(j)==int:
                        mj=m|(1<<j)
                        y=min(data[j][1],max(r0[j]+upper(a[mj]-a[m]+B[j]+1/F,j),r1[j]+upper(q[mj]-q[m]+B[j]+1/F,j)))
                    else: y=outside[j]
                    net-=ids(p,b,x,y,l,h)
                trial.append(base[m]+net*dt)
            if all(1e-12<x-y<2e-7 for x,y in zip(q[1:],trial[1:])):
                return q
            relax=min(.84,.19/dt) if it<100 else .1
            q=[0.]+[round(F*(x+relax*(y+3/F-x)))/F for x,y in zip(q[1:],trial[1:])]
        raise ValueError('cut iteration '+str(t))
    def run(self,N):
        guard=[self.g.initial]
        ref=[round(x*V)/V if self.style!="zero" else 0. for x in self.x]
        q=[0.]+[math.ceil(F*sum(max((self.x[i]-ref[i])*c for c in (self.L[i],self.H[i])) for i in ns)+.01)/F for ns in self.members.values()]
        cuts=[]; centers=[]; worst=10.
        def save():
            cuts.append([round(x*F) for x in q[1:]])
            centers.append([round(x*V) for x in ref])
        save()
        _,_,target,start,end=self.c.claims[0]
        for j in range(N*end):
            t,u=Q(j,N),Q(j+1,N)
            row=self.g.step(guard[-1],t,u)
            # Predict with fixed references, then recentre from the output
            # cut and its differences with the two-node cuts. Recompute
            # from the original left row. No predictor has proof status.
            a=q
            q=self.step(t,u,guard[-1],row,ref,ref,a)
            if self.style!="zero":
                i=self.y
                m=1<<i
                b=ref.copy()
                b[i]=round((ref[i]+q[m]/self.H[i])*V)/V
                if self.style=="all":
                    for k in range(self.n):
                        if k!=i: b[k]=round((ref[k]+(q[m|(1<<k)]-q[m])/self.H[k])*V)/V
                q=self.step(t,u,guard[-1],row,ref,b,a)
                ref=b
            guard.append(row); save()
            if u>=start:
                i=self.y
                worst=min(worst,self.d+self.s*float(target)-ref[i]-max((q[1<<i]+self.B[i])/c for c in (self.L[i],self.H[i])))
        return dict(binding=self.c.binding,mesh=N,guard=guard,center=centers,cuts=cuts),worst*1000

if __name__=='__main__':
    print('cell,zero_mV,output_mV,all_mV')
    for i in (5,8,12,19):
        tag=tags()[i-1]
        c=Circuit(*inputs(tag))
        ans=[]
        for style in ('zero','output','all'):
            space()
            cert,slack=Trial(c,style).run(8)
            ans.append(f'{slack:.6f}')
        require(cert==json.loads(Path('next/a',tag+'.json').read_text()),'regeneration')
        print(tag,*ans,sep=',',flush=True)
