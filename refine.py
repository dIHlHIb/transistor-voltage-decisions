"""Untrusted retries for unresolved alpha claims. No physics change.
Kept separate from gridcheck, which imports no search functions.
"""
import json, sys, time
from pathlib import Path
from net import Circuit, Q, read_json, require
from solve import advance, solve, points
from physics import System, U
from check import margin, summary
from gridcheck import replay

def adverse_corner(c):
    """Low drive and cold rail with slow, heavy nodes. A guess only."""
    pt={k:r[0] for k,r in c.ranges.items()}
    for k in c.parts['c']: pt[k]=c.ranges[k][1]
    for k,(_,g) in c.parts['m'].items(): pt[k]=c.ranges[k][int(g[0]<0)]
    for n in c.nodes:
        if c.ranges[':'+n][0]>.5: pt[':'+n]=c.ranges[':'+n][1]
    return pt

def attempt(c,depth,pt=None,adaptive=False):
    """Keep a complete partition even when the witness stops early."""
    s=System(c,pt)
    rows=[s.initial]
    splits=[1]*(len(c.times)-1)
    cert=dict(verdict='PROVED',binding=c.binding,levels=rows,splits=splits)
    for k,(a,b) in enumerate(zip(c.times,c.times[1:])):
        if b is None:
            if pt is not None: break
            rows.append(advance(s,rows[-1],a,b))
            continue
        count=depth
        while True:
            block=[]
            cur=rows[-1]
            dt=Q(b-a,count)
            try:
                for j in range(count):
                    t=a+j*dt
                    new=advance(s,cur,t,t+dt)
                    s.domain(cur,new)
                    if adaptive and count<16:
                        # A large overshoot of a level in one slab pollutes
                        # all subsequent boxes even when domain checks pass.
                        if max(abs(x-y) for x,y in zip(cur,new))>130000:
                            raise ValueError('large movement')
                    cur=new
                    block.append(new)
                break
            except ValueError:
                if not adaptive or count==16: raise
                count*=2
        rows.extend(block)
        splits[k]=count
        if pt is not None:
            for i,test in enumerate(c.claims):
                lo,hi=test[-2:]
                if lo<=b and (hi is None or b<=hi) and margin(s,test,cur,True)>0:
                    cert.update(verdict='REFUTED',index=i,time=b,point={k:str(v) for k,v in pt.items()})
                    return cert
    if pt is not None: raise ValueError('no certified crossing at an original knot')
    return cert

def verify(c,cert):
    wire=json.dumps(cert,separators=(',',':'))+'\n'
    return wire,summary(replay(c,read_json(wire)))

def retry(c,meta):
    require(c.law=='alpha','alpha retries only')
    trials=meta['trials']=[]
    def run(label,*args):
        t=time.perf_counter()
        try:
            candidate=attempt(c,*args)
            ans=verify(c,candidate)
            msg=ans[1]
        except ValueError as e:
            msg=str(e)
            ans=None
        trials.append(dict(method=label,detail=msg,ok=ans is not None,
                           seconds=round(time.perf_counter()-t,6)))
        return ans
    # Change the search point alone first. Universal retries do not use a point.
    pt=adverse_corner(c)
    corner=run('corner-1',1,pt)
    if corner:
        meta['method']='corner-1'
        return corner
    for method,args in [('adaptive',(1,None,True)),('half',(2,)),('quarter',(4,)),('eighth',(8,))]:
        ans=run(method,*args)
        if ans:
            meta['method']=method
            return ans
    for i,p in enumerate([pt,*points(c)]):
        method='witness-'+('corner' if not i else str(i-1))
        ans=run(method,2,p,True)
        if ans:
            meta['method']=method
            return ans
    return None,trials[4]['detail']

def main():
    if len(sys.argv)!=4: raise SystemExit('refine.py input.sp claim.json new.json')
    sp,claim,out=sys.argv[1:]
    c=Circuit(sp,claim)
    wire,why=solve(c)
    if not wire: wire,why=retry(c,{})
    if wire:
        with open(out,'x') as f: f.write(wire)
        print(json.loads(wire)['verdict'],why)
    else: print('UNDECIDED',why)
if __name__=='__main__': main()
