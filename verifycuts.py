"""Exact replay of the four compensated charge proofs on the frozen decks.

All voltage endpoints, including K/C terms, are integers in a common unit.
Rows are reconstructed from scratch, without using Lean files as input.
"""
from math import ceil, lcm
from alpha30 import F, Path

TAGS = ('05_NAND4','08_NOR4','12_OAI22','19_TINV')
V, Q, N = 10**6, 10**8, 8  # microvolts, 10^-8 fC, steps per ps

def integer(x):
    assert x == int(x)
    return int(x)

def charge(d, cert, ledger=None):
    assert d.tag in TAGS and not d.wires and not any(d.dc.values())
    assert set(cert)=={'binding','mesh','guard','center','cuts'}
    assert d.binding==cert['binding'] and type(cert['mesh']) is int and cert['mesh']==N
    kind,out,level,start,stop=d.test
    assert kind in ('above','below') and 0<start<=stop==d.stop
    sign=1 if kind=='below' else -1
    shift=F(0) if sign==1 else F('.94')
    n=len(d.nodes)
    size=1<<n
    assert n in (3,4)
    def matrix(key,width,limit):
        rows=cert[key]
        assert type(rows) is list and len(rows)==N*stop+1,key+' coverage'
        for r in rows:
            assert type(r) is list and len(r)==width,key+' width'
            assert all(type(x) is int and abs(x)<=limit for x in r),key+' units'
        return rows
    guard=matrix('guard',2*n,10**9)
    ref=matrix('center',n,10**11)
    cuts=[[0]+r for r in matrix('cuts',size-1,10**11)]
    def debit(a,delta,b,where):
        assert a+delta<=b,where
        if ledger is not None:
            ledger.append((a,delta.numerator,delta.denominator,b))

    # For memory rounding, keep 12 decimal places in volts.
    caps=list(zip(*(d.caps({k:r[h] for k,r in d.box.items()}) for h in (0,1))))
    assert all(0<l<=h for l,h in caps)
    H=lcm(10**12,*(N*(b-a) for a,b,_,_ in d.ramps.values()),
          *(Q*c.numerator for pair in caps for c in pair))
    unit=H//V
    div=[[integer(F(H,Q)/c) for c in pair] for pair in caps]
    budget=[d.budget[x] for x in d.nodes]
    B=[integer(b*Q) for b in budget]
    mem=[ceil(10**12*b/pair[0])*(H//10**12) for b,pair in zip(budget,caps)]
    gain=lcm(*(m[4].denominator for m in d.devices))
    fluxUnit=N*gain*H*H
    links=[]
    for a,g,b,typ,beta,name in d.devices:
        assert a in d.nodes and b in d.nodes+d.pins and g in d.pins and a!=b
        p=1 if typ=='n' else -1
        offsets=[integer(H*(p*m+F(3,5000)*(t-27)-F(3,10)))
                 for m in d.box[name] for t in d.box['T']]
        links.append((d.nodes.index(a),d.nodes.index(b) if b in d.nodes else b,
                      g,p,integer(beta*gain),min(offsets),max(offsets)))
    # Reorient a boundary channel so its near end is always inside.
    members=[[i for i in range(n) if (mask>>i)&1] for mask in range(size)]
    crossing=[]
    for group in members:
        edges=[]
        for a,b,*data in links:
            if (a in group)!=(b in group):
                edges.append((a,b,*data) if a in group else (b,a,*data))
        crossing.append(edges)

    for k,row in enumerate(guard):
        for i in range(n):
            debit(-row[2*i],0,row[2*i+1],('empty guard',k,i))
    for i,x in enumerate(d.nodes):
        l,h=d.box[':'+x]
        for j,u in enumerate((h,-l)):
            debit(ceil(u*V),0,guard[0][2*i+j],('guard launch',x,j))

    entry=[]
    for i,x in enumerate(d.nodes):
        entry.append(max(c*(shift+sign*u-F(ref[0][i],V))*Q
                         for c in caps[i] for u in d.box[':'+x]))
    # Ledger order is guard first, then entry, drifts and strict readouts.
    cutrows=[] if ledger is not None else None
    def sumrow(a,v,b,where):
        assert a+v<=b,where
        if cutrows is not None: cutrows.append((a,v.numerator,v.denominator,b))
    for m,group in enumerate(members):
        sumrow(0,sum(entry[i] for i in group),cuts[0][m],('charge launch',m))

    pins={'0':(0,0),'v':tuple(integer(v*H) for v in d.box['@v'])}
    for k in range(N*stop):
        for x,(lo,hi,v,w) in d.ramps.items():
            span=N*(hi-lo)
            pins[x]=sorted(v*H+(w-v)*min(span,max(0,t-N*lo))*(H//span) for t in (k,k+1))
        a,b=guard[k:k+2]
        # Maximum signed voltage, including the full disturbance and 1 uV collar.
        box=[max(r,s)*unit+unit+mem[j//2] for j,(r,s) in enumerate(zip(a,b))]
        for left,right,g,p,*_ in links:
            for i in (left,right):
                if type(i) is int:
                    forward=box[2*i+1] if p==1 else box[2*i]-pins['v'][0]
                    assert 10*forward<=3*H,('bulk',k,i)
                else:
                    assert (p,right) in ((1,'0'),(-1,'v'))
        # x,y are signed physical voltages. An increase in the gate
        # overdrive favours inflow only when the signed drop is positive.
        gates={(g,p):sorted((p*pins[g][0],p*pins[g][1])) for g in pins for p in (-1,1)}
        def net(mask,s,near,far):
            total=0
            for i,j,g,p,beta,lo,hi in crossing[mask]:
                x=near[i]
                y=far[j] if type(j) is int else s*pins[j][int(s==1)]
                drop=y-x
                low,high=gates[g,p]
                gate=high+hi if drop>=0 else low+lo
                u=max(0,gate-min(s*p*x,s*p*y))
                total+=beta*u*max(-u,min(drop,u))
            return total
        for j in range(2*n):
            i=j//2
            flow=net(1<<i,1 if j%2==0 else -1,{i:min(a[j],b[j])*unit},box[j%2::2])
            value=F(flow,fluxUnit)/caps[i][int(flow<0)]+F(mem[i],H*N*d.spec['window'])
            debit(a[j],V*value,b[j],('guard drift',k,j))

        # Keep the same endpoint for both levels and the moving reference.
        # A pair of masks differing by bit i gives both one-sided bounds.
        r0=[x*unit-integer(H*shift) for x in ref[k]]
        r1=[x*unit-integer(H*shift) for x in ref[k+1]]
        cost=[F(B[i],N*d.spec['window'])-min(F((r1[i]-r0[i])*Q,H)*c for c in caps[i])
              for i in range(n)]
        A,D=cuts[k:k+2]
        low,high=[{} for _ in members],[{} for _ in members]
        for m,group in enumerate(members):
            for i in group:
                t=m^(1<<i)
                h0,h1=A[m]-A[t],D[m]-D[t]
                u,v=div[i]
                def extreme(op,add):
                    return op(r0[i]+op((h0+add)*u,(h0+add)*v),
                              r1[i]+op((h1+add)*u,(h1+add)*v))
                low[m][i]=max(-box[2*i+int(sign>0)],extreme(min,-1))
                high[t][i]=min(box[2*i+int(sign<0)],extreme(max,1+B[i]))
        for m in range(1,size):
            bill=F(Q*net(m,sign,low[m],high[m]),fluxUnit)+sum(cost[i] for i in members[m])
            sumrow(A[m],bill,D[m],('charge drift',k,m))
    if ledger is not None: ledger.extend(cutrows)

    i=d.nodes.index(out)
    target=shift+sign*level
    margins=[]
    for k in range(N*start,N*stop+1):
        worst=F(ref[k][i],V)+max(F(cuts[k][1<<i]+B[i],Q)/c for c in caps[i])
        debit(worst.numerator*target.denominator,1,target.numerator*worst.denominator,
              ('strict threshold',k))
        margins.append((target-worst,F(k,N)))
    return min(margins)

def bands(tag,rows):
    """Compare every byte, including the proof commands, to a fresh export."""
    lines=['import Bands','set_option maxRecDepth 4000','set_option maxHeartbeats 4000000']
    for offset in range(0,len(rows),64):
        name=f'row{tag[:2]}_{offset//64}'
        data='|'.join(','.join(map(str,r)) for r in rows[offset:offset+64])
        lines.extend([f'#band {name} "{data}"',f'#print axioms {name}'])
    assert Path('next/ledger',tag+'.lean').read_bytes()==('\n'.join(lines)+'\n').encode()
