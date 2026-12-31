"""Counterfactual numerical diagnostics. No decisions about the frozen claims.
Same damped iteration with 1/8 ps pieces. Remove sources of uncertainty separately.
"""
from measure import inputs, tags, space, now
from relax import Guess
from net import Circuit, Q
from copy import copy
import csv,sys,json
from pathlib import Path

def nominal_ratio(c):
    # Estimate one on-state linearized RC rate for each dynamic node.
    # Sum all incident channels as if fully on at 0.7 V overdrive.
    # This deliberately overstates simultaneously conducting devices.
    g={n:0. for n in c.nodes}
    for (d,a,s,b),(p,w,l) in c.parts['m'].values():
        for n in (d,s):
            if n in g: g[n]+=float(w/l)*(.1 if p>0 else .05)*.7
    for (a,b),r in c.parts['r'].values():
        for n in (a,b):
            if n in g: g[n]+=1000/float(r)
    J=Guess(c,None).J
    return max((round(g[n]*J[i][1],4),n) for i,n in enumerate(c.nodes))

def margin(c,allparams,charge):
    m=copy(c)
    if not allparams: m.ranges={k:((a+b)/2,)*2 for k,(a,b) in c.ranges.items()}
    if not charge: m.budget=[Q(0)]*len(c.nodes)
    s=Guess(m,None)
    v=s.initial
    kind,(node,),x,t1,t2=c.claims[0]
    i=c.nodes.index(node)
    def level():
        sign=1 if kind=='below' else -1
        return 1000*(sign*float(x)-v[2*i+int(sign<0)]/1e6-s.caps[i])
    worst=level() if t1==0 else float('inf')
    for j in range(8*t2):
        try: v=s.step(v,Q(j,8),Q(j+1,8))
        except ValueError: return 'stalled'
        if j+1>=8*t1: worst=min(worst,level())
    return round(worst,4)

if __name__=='__main__':
    root=Path(sys.argv[1])
    with (root/'diagnostics.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(['cell','fast_node_hint','on_rate_per_ps','nominal_clean_mV','nominal_disturbed_mV',
                    'ranges_clean_mV','ranges_disturbed_mV'])
        for tag in tags():
            if (root/'base'/(tag+'.json')).exists(): continue
            space()
            c=Circuit(*inputs(tag))
            rate,node=nominal_ratio(c)
            row=[tag,node,rate]+[margin(c,a,b) for a in (False,True) for b in (False,True)]
            w.writerow(row)
            f.flush()
            print(now(),row,flush=True)
