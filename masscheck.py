"""Exact volume accounting. Independent of proposal cuts and all search code."""
from pathlib import Path
import sys
from copy import copy
from net import Q,require,integer,keys,read_json
from check import check,load
from rare import full,boxes,volume,pmos

N=25
AXES=('@v','T')
LOW,HIGH=20000,40000 # physical gate offset, microvolts

def interval(c,k,i):
    lo,hi=c.ranges[k]
    h=(hi-lo)/N
    return lo+i*h,lo+(i+1)*h

def child(c,i,j,left,right,fail):
    require(LOW<=left<right<=HIGH,'invalid shift slice')
    d=copy(c)
    d.ranges=dict(c.ranges)
    d.ranges['@v']=interval(c,'@v',i)
    d.ranges['T']=interval(c,'T',j)
    d.ranges[pmos]=Q(left,10**6),Q(right,10**6)
    kind,*rest=c.claims[0]
    require(kind=='above' and rest==[['y'],Q(4,5),90,90],'original claim changed')
    if fail: d.claims=[('below',*rest)]
    return d

def boundary(root):
    cases=boxes(root,False)
    c=cases['corner']
    require(c.ranges[pmos]==(Q(LOW,10**6),Q(HIGH,10**6)),'offset span')
    require(volume(c)==Q(1,360),'corner volume')
    for k,name in zip(('@v','T',pmos),('rail','temperature','shift')):
        d=cases[name]
        prop=load(root/(name+'.cert.json'))
        require(prop['verdict']=='PROVED' and d.claims==full.claims==c.claims,'safe side')
        check(d,prop)
        for key,r in full.ranges.items():
            if key==k:
                s,u=d.ranges[key],c.ranges[key]
                if k==pmos: s,u=u,s
                require(s[1]==r[1] and u[0]==r[0] and s[0]==u[1],'coverage')
            else: require(d.ranges[key]==r,'missing nuisance range')
    require(all(k in ('@v','T',pmos) or c.ranges[k]==r for k,r in full.ranges.items()),'nuisance range')
    return c

def verify(root):
    c=boundary(root)
    safe=fail=Q(0)
    count=0
    with (root/'mass.jsonl').open('rb') as f:
        for i in range(N):
            for j in range(N):
                row=read_json(f.readline())
                keys(row,['i','j','safe_end','fail_start','safe','fail'],'tile',True)
                require((integer(row['i']),integer(row['j']))==(i,j),'missing or duplicate tile')
                a,b=integer(row['safe_end']),integer(row['fail_start'])
                require(LOW<=a<=b<=HIGH,'overlap or gap accounting')
                for role,l,h in (('safe',LOW,a),('fail',b,HIGH)):
                    prop=row[role]
                    if prop is None: continue
                    d=child(c,i,j,l,h,role=='fail')
                    require(prop['verdict']=='PROVED','universal evidence required')
                    check(d,prop)
                    if role=='fail': fail+=volume(d)
                    else: safe+=volume(d)
                    count+=1
        require(f.read()==b'','extra rows')
    upper=volume(c)-safe
    require(0<=fail<=upper<=volume(c),'mass')
    print('accepted',count,'tiles',N*N,'probability bounds',fail,upper,'ppm',float(fail*10**6),float(upper*10**6))
    print('miss probability bounds (decimal display)',float(1-upper)**10000,float(1-fail)**10000)
    return fail,upper

if __name__=='__main__': verify(Path(sys.argv[1]))
