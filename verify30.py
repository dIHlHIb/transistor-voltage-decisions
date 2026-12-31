"""Independent read-only replay of these frozen claims, including probability bounds.

This checker is intentionally specific to the hashed flat decks. It does not
use the proposal code or the AnyCell parser, device library or checker.
No simulation data enter the inequalities. The complete release entry point is replay.py.
"""
from collections import Counter
from math import ceil, lcm
from alpha30 import Deck, F, Path, decode, frozen

U = 10**6
MODES = ('base','retry','relax','partition','deep','focus')
stats = Counter()

def exact(x):
    assert x == int(x)
    return int(x)

def leaf(d, q, box, test):
    ref = q['verdict']=='REFUTED'
    kind,*names,limit,first,last = test
    fields = {'binding','verdict','levels'}
    if 'splits' in q: fields.add('splits')
    if ref:
        fields.update(('point','time','index'))
        assert type(q['index']) is int and q['index']==0
        assert type(q['time']) is int and first<=q['time']<=last and q['time']>0
        first = last = q['time']
        assert q['point'].keys()==box.keys()
        point = {}
        for k,(l,h) in box.items():
            s=q['point'][k]
            assert type(s) is str and len(s)<150 and 'e' not in s.lower()
            x=F(s)
            assert l<=x<=h
            point[k]=(x,x)
        box=point
    assert set(q)==fields
    nodes=d.nodes
    assert names==(['y','yb'] if kind=='order' else ['y'])
    assert kind in ('above','below','order') and not (ref and kind=='order')
    tail = d.stop=='inf'
    assert (first==0 and last=='inf' and not ref and not d.ramps) if tail else last<=d.stop
    count=1 if tail else d.stop
    ns=q.get('splits',[1]*count)
    assert type(ns) is list and len(ns)==count and sum(ns)<=10000
    assert all(type(k) is int and k in (1,2,4,8,16,32) for k in ns)
    if tail: assert ns==[1]
    if ref: ns=ns[:last]
    rows=q['levels']
    assert type(rows) is list and len(rows)==sum(ns)+1
    for r in rows:
        assert type(r) is list and len(r)==2*len(nodes)
        assert all(type(x) is int and abs(x)<=10**9 for x in r)
        assert all(x+y>=0 for x,y in zip(r[::2],r[1::2]))
    # Exact integer units. K represents one volt, B one unit of beta,
    # C one fF. K includes input ramp fractions and the 1 pV memory grid.
    K=lcm(10**12,*(32*(b-a) for a,b,_,_ in d.ramps.values()),
          *(v.denominator for r in box.values() for v in r),
          *((F(3,5000)*(t-27)).denominator for t in box['T']))
    micro=K//U
    B=lcm(*(v.denominator for v in [*d.dc.values(),*(f[4] for f in d.devices),
                                      *(r[2] for r in d.wires)]))
    caps=[d.caps({k:v[i] for k,v in box.items()}) for i in (0,1)]
    C=lcm(*(v.denominator for r in caps for v in r))
    temp=[exact(K*(F(3,5000)*(t-27)-F(3,10))) for t in box['T']]
    mem={}
    faces=[]
    for j,n in enumerate(nodes):
        l,h=box[':'+n]
        assert -rows[0][2*j+1]<=U*l and rows[0][2*j]>=U*h
        mem[n]=0 if ref else ceil(10**12*d.budget[n]/caps[0][j])*(K//10**12)
        cap=[exact(C*r[j]) for r in caps]
        channels=[]
        for x,g,y,kind_m,beta,name in d.devices:
            if n not in (x,y): continue
            assert x!=y and n!=g
            pol=1 if kind_m=='n' else -1
            adj=sorted(exact(K*pol*v) for v in box[name])
            channels.append((y if x==n else x,g,pol,exact(beta*B),adj[0]+temp[0],adj[1]+temp[1]))
        wires=[(x if n==y else y,exact(gain*B*K)) for x,y,gain in d.wires if n in (x,y)]
        for side,sgn in enumerate((1,-1)):
            faces.append((n,sgn,1-side,channels,wires,sgn*exact(d.dc[n]*B*K*K),cap))
    pins={'0':(0,0),'v':tuple(exact(v*K) for v in box['@v'])}
    best=None
    def probe(r):
        j=2*nodes.index('y')
        if kind=='order':
            return -r[j+1]*micro-mem['y']-r[2*nodes.index('yb')]*micro-mem['yb']-exact(limit*K)
        high=(kind=='above')!=ref
        return (1 if high else -1)*(-exact(limit*K))-r[j+int(high)]*micro-mem['y']
    pos=0
    for t,num in enumerate(ns):
        for sub in range(num):
            a,b=rows[pos:pos+2]
            pos+=1
            if tail:
                assert all(x<=y for x,y in zip(a,b))
                a=b
            v=pins.copy()
            for n,(start,end,p,r) in d.ramps.items():
                def at(i):
                    u=min(max(0,num*(t-start)+i),num*(end-start))
                    return K*p+(r-p)*u*(K//(num*(end-start)))
                v[n]=sorted((at(sub),at(sub+1)))
            for j,n in enumerate(nodes):
                upper,lower=2*j,2*j+1
                pad=mem[n]+micro
                v[n]=(-max(a[lower],b[lower])*micro-pad,max(a[upper],b[upper])*micro+pad)
            for x,g,y,typ,_,_ in d.devices:
                for node in (x,y):
                    if typ=='n': assert v[node][0]>=-3*K//10
                    elif node!='v': assert v[node][1]-v['v'][0]<=3*K//10
            for i,(n,sgn,side,channels,wires,flow,cap) in enumerate(faces):
                own=sgn*min(a[i],b[i])*micro
                # Inflow increases in neighbour voltage and decreases in own
                # voltage. Maximise overdrive for favourable current only.
                for z,g,pol,beta,offlo,offhi in channels:
                    other=v[z][side]
                    drop=sgn*(other-own)
                    if drop>0: gate=pol*v[g][pol==1]+offhi
                    else: gate=pol*v[g][pol==-1]+offlo
                    u=gate-min(pol*own,pol*other)
                    if u>0: flow+=beta*u*max(-u,min(u,drop))
                for z,gain in wires: flow+=gain*sgn*(v[z][side]-own)
                # flow/(B*K^2) mA, cap/C fF. Add memory cost per 10 ps.
                slope=(b[i]-a[i])*micro*num
                assert 10*C*flow <= B*K*cap[flow<0]*(10*slope-mem[n]), (d.tag,t,sub,i)
            # Window endpoints are integer grid points. Affine extrema
            # occur at endpoints. The infinite row is stationary.
            for idx,row in [(t*num+sub,a),(t*num+sub+1,b)]:
                if tail or first*num<=idx<=last*num:
                    gap=probe(row)
                    assert gap>0,(d.tag,t,idx)
                    if best is None or gap<best[0]: best=(gap,F(0) if tail else F(idx,num))
    assert best is not None and pos+1==len(rows)
    stats['leaves']+=1
    stats['slabs']+=pos
    stats['faces']+=pos*len(faces)
    return F(best[0],K),best[1]

def verify(d,q,box=None,test=None,depth=0):
    assert type(q) is dict and depth<=15 and q['binding']==d.binding
    assert q['verdict']=='PROVED' or (q['verdict']=='REFUTED' and depth==0 and box is None)
    if box is None: box=d.box
    if test is None: test=d.test
    if 'branch' not in q: return leaf(d,q,box,test)
    assert q['verdict']=='PROVED' and set(q)=={'branch','binding','verdict','left','right'}
    k=q['branch']
    l,h=box[k]
    assert l<h
    mid=(l+h)/2
    stats['branches']+=1
    return min(verify(d,q[side],box|{k:interval},test,depth+1)
               for side,interval in [('left',(l,mid)),('right',(mid,h))])

def cases(root=Path('data'),cuts=Path('next/a'),check_bands=True):
    """Return one result per claim, after checking all successes for that claim."""
    from verifycuts import TAGS, charge, bands
    stats.clear()
    tags=frozen()
    assert len(tags)==30
    results=[]
    scores=Counter()
    for tag in tags:
        d=Deck(tag)
        runs={}
        wins=[]
        for mode in MODES:
            path=root/mode/(tag+'.json')
            log=path.with_suffix('.log')
            if not log.exists():
                assert not path.exists() and mode!='base'
                continue
            meta=decode(log.read_bytes())
            runs[mode]=meta
            outcome=meta['verdict']
            assert meta['tag']==tag and meta['binding']==d.binding
            if mode=='base':
                assert (len(d.nodes),len(d.devices))==(meta['nodes'],meta['mos'])
            assert outcome in ('PROVED','REFUTED','UNDECIDED')
            assert path.exists()==(outcome!='UNDECIDED')
            if not path.exists(): continue
            q=decode(path.read_bytes())
            assert q['verdict']==outcome
            before=stats['leaves']
            margin,at=verify(d,q)
            detail=f'probe 0 {float(margin)*1000:.6g} mV spare at {at} ps'
            assert detail==meta['detail'], (tag,detail,meta['detail'])
            print(tag,mode,outcome,stats['leaves']-before,'leaves',margin,'V at',at,'ps',flush=True)
            wins.append((outcome,path,margin,at))
            stats['files']+=1
        if tag in TAGS:
            assert not wins
            path=cuts/(tag+'.json')
            raw=path.read_bytes()
            meta=decode(path.with_suffix('.log').read_bytes())
            rows=[]
            margin,at=charge(d,decode(raw),rows)
            assert (meta['tag'],meta['mesh'],meta['verdict'])==(tag,8,'PROVED')
            assert (meta['slack_V'],meta['at_ps'])==(str(margin),str(at))
            assert meta['bytes']==len(raw) and meta['comparisons']==len(rows)
            assert all(q>0 and a*q+v<=b*q for a,v,q,b in rows)
            if check_bands: bands(tag,rows)
            runs['charge']=meta
            wins.append(('PROVED',path,margin,at))
            print(tag,'charge PROVED',len(rows),'comparisons',margin,'V at',at,'ps',flush=True)
            stats['charge_files']+=1
            stats['charge_rows']+=len(rows)
        assert len({w[0] for w in wins})==1,tag
        scores[wins[0][0]]+=1
        results.append((d,runs,*wins[0]))
    assert scores=={'PROVED':23,'REFUTED':7}
    assert (stats['files'],stats['charge_files'])==(31,4)
    print('Decisions',dict(scores),dict(stats),flush=True)
    return results

def probability():
    root=Path('data/rare')
    main=Deck('01_INV_X1')
    assert main.test==['above','y',F(4,5),90,90]
    failure=['below',*main.test[1:]]
    assert main.box['@v']==(F('.94'),F('1.06')) and main.box['T']==(-20,85)
    assert main.box['m5']==(F('-.04'),F('.04')) and not any(main.budget.values())
    cuts={'rail':('@v',F('.944'),1),'temperature':('T',F(15),1),'shift':('m5',F('.020'),0)}
    def subcase(label,changes,goal):
        d=Deck(main.tag,root/(label+'.json'))
        assert d.box==main.box|changes and d.test==goal
        for k in ('window','budget','step','phases','law'):
            assert d.spec[k]==main.spec[k]
        if label!='corner':
            q=decode((root/(label+'.cert.json')).read_bytes())
            assert q['verdict']=='PROVED'
            verify(d,q)
        return d
    ranges={}
    for label,(key,cut,side) in cuts.items():
        l,h=main.box[key]
        assert l<cut<h
        parts=[(l,cut),(cut,h)]
        subcase(label,{key:parts[side]},main.test)
        ranges[key]=parts[1-side]
    corner=subcase('corner',ranges,main.test)
    small={'@v':(F('.94'),F('.9409')),'T':(F(-20),F(-12)),'m5':(F('.0352'),F('.04'))}
    subcase('failure',small,failure)
    def volume(box):
        weight=F(1)
        for k,(x,y) in main.box.items():
            a,b=box[k]
            assert x<=a<=b<=y
            if x!=y: weight*=(b-a)/(y-x)
        return weight
    assert volume(main.box|small)==F(3,87500)
    assert volume(corner.box)==F(1,360)
    seen=set()
    masses=Counter()
    counts=Counter()
    for line in (root/'mass.jsonl').read_bytes().splitlines():
        row=decode(line)
        assert set(row)==set('i j safe_end fail_start safe fail'.split())
        i,j,u,v=[row[k] for k in ('i','j','safe_end','fail_start')]
        assert all(type(z) is int for z in (i,j,u,v))
        assert (i,j) not in seen and 0<=i<25 and 0<=j<25 and 20000<=u<=v<=40000
        seen.add((i,j))
        # Direct coordinates in V and deg C. Sum only proved widths.
        tile=corner.box.copy()
        tile['@v']=tuple(F('.94')+x*F('.00016') for x in (i,i+1))
        tile['T']=tuple(-20+x*F(7,5) for x in (j,j+1))
        for role,l,h,goal in [('fail',v,40000,failure),('safe',20000,u,main.test)]:
            prop=row[role]
            if prop is None: continue
            assert l<h and prop['verdict']=='PROVED'
            tile['m5']=(F(l,U),F(h,U))
            verify(corner,prop,tile,goal)
            assert volume(tile)==F(h-l,360*625*20000)
            masses[role]+=volume(tile)
            counts[role]+=1
    assert len(seen)==625 and sum(counts.values())==807
    lo,hi=masses['fail'],volume(corner.box)-masses['safe']
    assert (lo,hi)==(F(238823,1125000000),F(84057,250000000))
    # Integer powers avoid any ambiguity in outward rounding to 0.01%.
    floor,rem=divmod(10000*(hi.denominator-hi.numerator)**10000,hi.denominator**10000)
    upper,rest=divmod(10000*(lo.denominator-lo.numerator)**10000,lo.denominator**10000)
    assert (floor,upper+bool(rest))==(346,1197)
    print('Tiles',len(seen),dict(counts),'p',lo,hi,'miss 3.46% to 11.97%')
    print('Overall including rare subclaims',dict(stats))

if __name__=='__main__':
    cases()
    probability()
