"""Independent replay of moving charge constraints. Standard library only."""
from net import Circuit,Q,keys,integer,require,fixed
from physics import System
from check import check,load,summary
from gridcheck import expanded
from laws import enclose
import sys

V=10**6
F=10**8
EPS=Q(1,F)

def replay(c,cert,ledger=None):
    keys(cert,'binding mesh guard center cuts'.split(),'charge certificate',True)
    require(cert['binding']==c.binding,'changed deck or obligation')
    require(c.law=='alpha' and not c.parts['i'] and not c.parts['r'],'MOS-only alpha')
    require(all('0' in ns for ns,_ in c.parts['c'].values()),'diagonal shunts only')
    require(len(c.claims)==1 and c.claims[0][0] in ('below','above'),'one scalar probe')
    kind,(out,),level,lo,hi=c.claims[0]
    require(0<lo<=hi==c.ends[-1] and c.step==1,'need finite end and unit grid')
    sign=1 if kind=='below' else -1
    shift=Q(0) if sign==1 else Q(94,100)
    def orient(x): return shift+sign*x
    s=System(c)
    N=s.size
    M=1<<N
    require(N<=4 and all(ns[1] not in s.index for _,(ns,_) in s.mos),'fixed or driven gates')
    require(all(ns[0] in s.index and ns[2]!=ns[0] for _,(ns,_) in s.mos),'distinct channels')
    grid=expanded(c,[integer(cert['mesh'])]*(len(c.times)-1))
    # The inherited voltage comparison independently checks both sides
    # and the entire domain. No readout is delegated to the guard.
    grid.claims=[]
    guard=cert['guard']
    check(grid,dict(binding=c.binding,levels=guard,verdict='PROVED'),ledger)
    def unpack(name,n,unit):
        rows=cert[name]
        require(type(rows)==list and len(rows)==len(grid.times),'coverage '+name)
        for r in rows:
            require(type(r)==list and len(r)==n,'width '+name)
            require(all(type(x) in (int,Q) and int(x)==x and abs(x)<=10**11 for x in r),'integer '+name)
        return [[Q(int(x),unit) for x in row] for row in rows]
    center=unpack('center',N,V)
    K=[[Q(0)]+r for r in unpack('cuts',M-1,F)]
    C=[(1/s.J[i][i][1],1/s.J[i][i][0]) for i in range(N)]
    def debit(a,d,b,msg):
        require(a+d<=b,msg)
        if ledger is not None:
            require((a*F).denominator==(b*F).denominator==1,'noninteger level')
            ledger.append((int(a*F),(d*F).numerator,(d*F).denominator,int(b*F)))
    members=[{i for i in range(N) if m&(1<<i)} for m in range(M)]
    launch=[max((orient(x)-center[0][i])*cap for x in c.ranges[':'+n] for cap in C[i])
            for i,n in enumerate(c.nodes)]
    crossings=[]
    for m,ns in enumerate(members):
        debit(Q(0),sum((launch[i] for i in ns),Q(0)),K[0][m],f'launch mask {m}')
        cross=[]
        for name,(pins,mos) in s.mos:
            ends=[j for j in (0,2) if s.index.get(pins[j]) in ns]
            if len(ends)==1: cross.append((name,pins,mos,ends[0]))
        crossings.append(cross)
    for k,(t,u) in enumerate(zip(grid.times,grid.times[1:])):
        dt=u-t
        s.slab(t,u)
        v=s.box(guard[k],guard[k+1])
        # Every terminal on a crossing has a one-sided bound. At the
        # inside terminal use the cut with that terminal deleted.
        # At the outside terminal use the union with that terminal.
        bounds={}
        def edge(m,node,inside):
            key=(m,node)
            if key in bounds: return bounds[key]
            i=s.index[node]
            require(inside==(i in members[m]),'edge orientation')
            h=m^(1<<i)
            choose=min if inside else max
            def at(z):
                diff=K[z][m]-K[z][h]-EPS if inside else K[z][h]-K[z][m]+c.budget[i]+EPS
                return center[z][i]+choose(diff/cap for cap in C[i])
            bound=choose(at(k),at(k+1))
            other=max if inside else min
            bound=other(bound,choose(map(orient,v[node])))
            bounds[key]=fixed(sign*(bound-shift))
            return bounds[key]
        cost=[dt*c.budget[i]/c.window-min((center[k+1][i]-center[k][i])*cap for cap in C[i])
              for i in range(N)]
        for m in range(1,M):
            change=sum(cost[i] for i in members[m])
            for name,pins,mos,terminal in crossings[m]:
                vs=[s.pins[n] if n in s.pins else edge(m,n,j==terminal) for j,n in enumerate(pins)]
                current=enclose('alpha',mos,vs,c.ranges['T'],c.ranges[name])[terminal][0]
                change+=dt*max(sign*x for x in current)
            debit(K[k][m],change,K[k+1][m],f'cut drift mask {m} at {t}')
    i=s.index[out]
    worst=None
    require(lo in grid.times and hi in grid.times,'probe boundaries')
    for k,t in enumerate(grid.times):
        if lo<=t<=hi:
            left=center[k][i]+max((K[k][1<<i]+c.budget[i])/cap for cap in C[i])
            right=orient(level)
            slack=right-left
            require(slack>0,f'nonpositive margin at {t}')
            if ledger is not None:
                ledger.append((left.numerator*right.denominator,1,1,right.numerator*left.denominator))
            if worst is None or slack<worst[0]: worst=slack,t
    return {0:worst}

if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('usage: cutcheck.py deck claim certificate')
    try:
        result=replay(Circuit(*sys.argv[1:3]),load(sys.argv[3]))
    except Exception as err:
        raise SystemExit('REFUSED '+str(err))
    print('PROVED alpha',summary(result))
