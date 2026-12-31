"""Second exact calculation for the four fixed decks. No imports from AnyCell.
This is a cross-check, not a parser for new inputs. Use the strict checker first.
"""
from fractions import Fraction as R
from pathlib import Path
import hashlib, json, time

def run(tag):
    deck=Path('cells',tag+'.sp').read_bytes()
    spec=Path('cells',tag+'.json').read_bytes()
    law=json.loads(spec,parse_float=R)
    cert=json.loads(Path('next/a',tag+'.json').read_text())
    assert cert['binding']==[hashlib.sha256(x).hexdigest() for x in (deck,spec)]
    nodes=sorted(law['initial'])
    n=len(nodes)
    g=cert['guard']
    N=cert['mesh']
    assert N==8 and law['law']=='alpha' and law['window']==10
    assert law['temperature']==[-20,85] and law['supply']=={'vdd':[R('.94'),R('1.06')]}
    assert law['mismatch']=={'*':[R('-.04'),R('.04')]}
    assert set(law['budget'].values())=={R('.005')}
    B=R('.005')
    D=R(1,10**8)
    V=R(1,10**6)
    C={k:[0,0] for k in nodes}
    ramps={}
    edges=[]
    for line in deck.decode().lower().splitlines():
        w=line.split()
        if w[0][0] in '*.': continue
        if w[0]=='vdd':
            assert w[1:]==['v','0','1']
        elif w[0][0]=='v':
            assert w[2:]==['0','pwl(0','0','2p','0','8p','1)'] or w[2:]==['0','pwl(0','1','2p','1','8p','0)']
            ramps[w[1]]=int(w[4])
        elif w[0][0]=='c':
            assert w[2]=='0'
            for j in (0,1): C[w[1]][j]+=law['loads'][w[0]][j]
        else:
            name,a,pin,b,body,mos,width,length=w
            assert name[0]=='m' and length=='l=100n' and width[-1]=='n'
            assert pin not in nodes and body==('0' if mos=='n' else 'v')
            um=R(width[2:-1])/1000
            for x in (a,b):
                if x in C: C[x]=[c+um/5 for c in C[x]]
            edges.append((a,b,pin,1 if mos=='n' else -1,um if mos=='n' else um/2,name))
    noise={x:R(-(-(B/min(C[x])*10**12)//1),10**12) for x in nodes}
    dirs,output,goal,begin,end=law['claims'][0]
    assert len(law['claims'])==1 and dirs in ('above','below') and output=='y'
    sigma=1 if dirs=='below' else -1
    # Use signed physical volts here. Translate the reference coordinates only.
    ref=[{x:v*V-(0 if sigma==1 else R('.94')) for x,v in zip(nodes,row)} for row in cert['center']]
    sets=[frozenset(x for j,x in enumerate(nodes) if m & (1<<j)) for m in range(2**n)]
    K=[dict(zip(sets,[0]+[v*D for v in row])) for row in cert['cuts']]
    assert len(g)==len(K)==len(ref)==end*N+1
    for S in sets:
        assert sum(max(c*(sigma*v-ref[0][x]) for c in C[x] for v in law['initial'][x]) for x in S)<=K[0][S]
    for j,x in enumerate(nodes):
        for h in (0,1): assert max((-1)**h*v for v in law['initial'][x])<=g[0][2*j+h]*V
    old,new=[],[]
    diagnostic=None
    for z in range(end*N):
        t=R(z,N)
        pins={'0':(0,0),'v':(R('.94'),R('1.06'))}
        for x,init in ramps.items():
            pins[x]=tuple(sorted(init+(1-2*init)*min(1,max(0,(t+i*R(1,N)-2)/6)) for i in (0,1)))
        upper={}
        for j,x in enumerate(nodes):
            for h in (0,1):
                k=2*j+h
                upper[x,(-1)**h]=max(g[z][k],g[z+1][k])*V+noise[x]+V
                assert upper[x,(-1)**h]<= (R('1.24') if h==0 else R('.30'))
                assert g[z+1][2*j]+g[z+1][2*j+1]>=0
        def flow(e,d,u,v):
            # Both inputs in signed physical volts. Magnitude depends on
            # polarity-normalized smaller terminal, direction on the drop.
            _,_,gate,p,gain,_=e
            if u>=v:
                gate_eff=min(p*h for h in pins[gate])-R('0.3682')
            else:
                gate_eff=max(p*h for h in pins[gate])-R('0.2252')
            over=max(0,gate_eff-min(d*p*u,d*p*v))
            return gain*over*min(abs(v-u),over)*(1 if v>=u else -1)
        def visit(S,d,low,high):
            net=0
            for e in edges:
                a,b=e[:2]
                if b in S: a,b=b,a
                if a in S and b not in S:
                    far=high[b] if b in C else max(d*v for v in pins[b])
                    net+=flow(e,d,low[a],far)
            return net
        for j,x in enumerate(nodes):
            for h,d in enumerate((1,-1)):
                k=2*j+h
                i=visit({x},d,{x:min(g[z][k],g[z+1][k])*V},{y:upper[y,d] for y in nodes})
                for cap in C[x]:
                    assert cap*((g[z+1][k]-g[z][k])*V*N-noise[x]/10)>=i
        for S in sets[1:]:
            low,high={},{}
            cost=len(S)*B/10
            for x in nodes:
                if x in S:
                    T=S-{x}
                    lower=min(ref[b][x]+(K[b][S]-K[b][T]-D)/c for c in C[x] for b in (z,z+1))
                    low[x]=max(lower,-upper[x,-sigma])
                    cost+=max(c*N*(ref[z][x]-ref[z+1][x]) for c in C[x])
                else:
                    T=S|{x}
                    higher=max(ref[b][x]+(K[b][T]-K[b][S]+B+D)/c for c in C[x] for b in (z,z+1))
                    high[x]=min(higher,upper[x,sigma])
            assert (K[z+1][S]-K[z][S])*N>=cost+visit(S,sigma,low,high)
        ix=2*nodes.index(output)+int(sigma<0)
        if t==20:
            # Freeze both terminal voltages at the old adverse faces.
            # The two directions separately maximize the *same* channel.
            vals={x:g[z][2*j+int(sigma<0)]*V for j,x in enumerate(nodes)}
            left=[]
            for e in edges:
                a,b=e[:2]
                if a in nodes and b in nodes:
                    left.append((e[-1],flow(e,sigma,vals[a],vals[b])+flow(e,sigma,vals[b],vals[a])))
            diagnostic=' '.join('%s=%.6f'%(k,1000*v) for k,v in left)
        if z+1>=N*begin:
            old.append(sigma*goal-g[z+1][ix]*V-noise[output])
            for c in C[output]:
                new.append(sigma*goal-ref[z+1][output]-(K[z+1][frozenset([output])]+B)/c)
    assert min(new)>0 and str(min(new))==json.loads(Path('next/a',tag+'.log').read_text())['slack_V']
    print(tag,'old/new mV %.6f %.6f, 20 ps excess uA'%(min(old)*1000,min(new)*1000),diagnostic,flush=True)

if __name__=='__main__':
    if not __debug__: raise SystemExit('requires assertions')
    start=time.perf_counter()
    for tag in ('05_NAND4','08_NOR4','12_OAI22','19_TINV'): run(tag)
    print('Independent check seconds',round(time.perf_counter()-start,3))
