"""Exploratory geometric resolution study. Only masscheck.py can accept."""
import sys,json
from pathlib import Path
from masscheck import child,boundary,N,LOW,HIGH,interval
from net import Q
from solve import universal
from check import check
from measure import space,now

def crossing(v,t):
    # DC heuristic only. Return gate shift in microvolts.
    return 10**6*(v-Q(3,10)+Q(6,10000)*(t-27)-Q(825,10000)/(v-Q(4,5)))

def propose(c,i,j):
    v,w=interval(c,'@v',i)
    t,u=interval(c,'T',j)
    clip=lambda x:max(LOW,min(HIGH,x))
    a=clip(int(crossing(v,t))-150)
    b=clip(int(crossing(w,u))+800)
    record=dict(i=i,j=j,safe_end=a,fail_start=b,safe=None,fail=None)
    for role,l,h in (('safe',LOW,a),('fail',b,HIGH)):
        if l<h:
            d=child(c,i,j,l,h,role=='fail')
            try:
                cert=universal(d)
                check(d,cert)
                record[role]=cert
            except ValueError as e:
                print('unresolved',i,j,role,e,flush=True)
    return record

if __name__=='__main__':
    root=Path(sys.argv[1])
    c=boundary(root)
    file=root/'mass.jsonl'
    n=len(file.read_bytes().splitlines()) if file.exists() else 0
    with file.open('a') as f:
        for k in range(n,N*N):
            space()
            i,j=divmod(k,N)
            print(json.dumps(propose(c,i,j),separators=(',',':')),file=f,flush=True)
            if j==N-1: print(now(),i+1,'/',N,flush=True)
