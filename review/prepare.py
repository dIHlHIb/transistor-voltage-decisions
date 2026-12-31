"""Translate four flat decks to specialized C++ functions and a separate test oracle.
No circuit/simulation libraries. Run from a fresh build directory with the release root as argument.
"""
from pathlib import Path
import hashlib, json, sys
from fractions import Fraction
from math import ceil

base=Path(sys.argv[1])
Path('evidence').mkdir(exist_ok=True)
def emit(tag,code):
    sp=base/'cells'/(tag+'.sp')
    req=sp.with_suffix('.json')
    cert=json.loads((base/'next/a'/(tag+'.json')).read_bytes())
    assert [hashlib.sha256(x.read_bytes()).hexdigest() for x in (sp,req)]==cert['binding']
    s=json.loads(req.read_bytes(),parse_float=Fraction)
    (direction,y,level,start,end),=s['claims']
    assert s['law']=='alpha' and s['window']==10 and s['phases']==[end] and cert['mesh']==8
    names=sorted(s['initial'])
    n=len(names)
    assert set(s['budget'])==set(names) and set(s['budget'].values())=={Fraction(1,200)}
    def idx(x): return names.index(x)
    val={x:'v[%d]'%idx(x) for x in names}|{'0':'0.', 'v':'par[0]'}
    cap=[Fraction(0)]*n
    loads={}
    mos=[]
    bounds={'v':s['supply']['vdd'],'T':s['temperature']}
    assert s['mismatch'].keys()=={'*'}
    for row in sp.read_text().lower().splitlines():
        name,*p=row.split()
        if name in ('*','.end'): continue
        if name=='vdd':
            assert p==['v','0','1']
        elif name.startswith('v'):
            x,b,z,l,t,ll,u,r=p
            assert (b,z,t,u,l)==('0','pwl(0','2p','8p',ll)
            assert (l,r) in [('1','0)'),('0','1)')]
            val[x]='(1-f)' if l=='1' else 'f'
        elif name.startswith('c'):
            x,gnd,c=p
            assert gnd=='0' and x not in loads and c.endswith('f')
            loads[x]=name
        else:
            d,g,a,b,pol,w,length=p
            assert name.startswith('m') and length=='l=100n' and w.startswith('w=') and w.endswith('n')
            assert (pol,b) in [('n','0'),('p','v')] and g not in names and d in names
            width=Fraction(w[2:-1])/1000
            for x in (a,d):
                if x in names: cap[idx(x)]+=width/5
            bounds[name]=s['mismatch']['*']
            mos.append((d,g,a,pol,width))
    assert len(loads)==n
    for x in names: bounds[loads[x]]=s['loads'][loads[x]]
    for x in names: bounds['V0_'+x]=s['initial'][x]
    assert len(bounds)==2+len(mos)+2*n and all(lo<hi for lo,hi in bounds.values())
    print(tag,'bit 0 first:',*bounds,'nodes',*names,'device C',*cap)
    print('struct D%s {'%tag[:2],file=code)
    def scalar(k,a): print(f' static constexpr int {k}={a};',file=code)
    def arr(k,a): print(' static constexpr double %s[]={%s};'%(k,','.join(str(float(x)) for x in a)),file=code)
    for k,x in dict(n=n,nm=len(mos),dim=len(bounds),out=idx(y),first=8*start,stop=8*end,
                    sign=(1 if direction=='below' else -1),seed=313100+int(tag[:2])).items(): scalar(k,x)
    print(f' static constexpr const char *tag="{tag}"; static constexpr double target={float(level)};',file=code)
    arr('lower',[x[0] for x in bounds.values()])
    arr('upper',[x[1] for x in bounds.values()])
    arr('cdev',cap)
    arr('mem',[ceil(10**12*Fraction(1,200)/(c+s['loads'][loads[x]][0]))/1e12 for x,c in zip(names,cap)])
    print(' static void flows(const double* v,const double* par,double f,double* i) {',file=code)
    print('  double threshold=0.30-0.0006*(par[1]-27);',file=code)
    for j,(d,g,a,p,w) in enumerate(mos):
        print(f'  double j{j}=mos<{1 if p=="n" else -1}>({val[d]},{val[a]},{val[g]}+par[{2+j}],threshold,{float(w)*(1 if p=="n" else .5)});',file=code)
        print(f'  i[{idx(d)}]-=j{j};',file=code)
        if a in names: print(f'  i[{idx(a)}]+=j{j};',file=code)
    print(' }',file=code)
    print(' static double junction(const double* v,double rail) { double minGap=10;',file=code)
    for x in names:
        for p in ('n','p'):
            if any(x in (d,a) and pol==p for d,g,a,pol,w in mos):
                print('  minGap=std::min(minGap,0.3%s%s);'%('+' if p=='n' else '+rail-',val[x]),file=code)
    print('  return minGap; }\n};',file=code)
    with open('evidence/'+tag+'.rows','w') as file:
        for guard,ref,cuts in zip(cert['guard'],cert['center'],cert['cuts'],strict=True):
            print(*guard,*ref,*cuts,file=file)

with open('decks.h','w') as out:
    for tag in ['05_NAND4','08_NOR4','12_OAI22','19_TINV']: emit(tag,out)
