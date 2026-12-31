"""Single-process transients in libngspice. One independent copy per draw.
The five chosen decks have only DC drivers and a single point probe.
"""
import ctypes as ct
import math, os, json, random, sys, time
from pathlib import Path
from net import Circuit, Q
from measure import space, now, footprint, rss, inputs, tags

IDS=(1,3,6,17,28)
BATCH=20
N=10000
def draws(c,index,seed=None):
    rng=random.Random(123100+index if seed is None else seed)
    limits=[(k,float(a),float(b)) for k,(a,b) in sorted(c.ranges.items())]
    for _ in range(N): yield {k:rng.uniform(a,b) for k,a,b in limits}

class Vec(ct.Structure):
    _fields_=[('name',ct.c_char_p),('type',ct.c_int),('flags',ct.c_short),
              ('real',ct.POINTER(ct.c_double)),('complex',ct.c_void_p),('size',ct.c_int)]

class Spice:
    def __init__(self):
        # Keep user startup files out of this standalone batch process.
        # The v47 library on our system crashes in pre-init nospinit().
        os.environ['HOME']=str(Path.cwd())
        os.environ['SPICE_USERINIT_DIR']=str(Path.cwd())
        os.environ['OMP_NUM_THREADS']='1'
        libname='/opt/homebrew/lib/libngspice.dylib' if sys.platform=='darwin' else 'libngspice.so'
        self.lib=g=ct.CDLL(os.environ.get('NGSPICE_LIB',libname))
        self.messages=[]
        @ct.CFUNCTYPE(ct.c_int,ct.c_char_p,ct.c_int,ct.c_void_p)
        def report(s,i,u):
            self.messages.append(s.decode(errors='replace'))
            return 0
        @ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_bool,ct.c_bool,ct.c_int,ct.c_void_p)
        def finish(code,immediate,quit_,i,u):
            self.messages.append('fatal exit %d'%code)
            return 0
        self.callbacks=report,finish
        g.ngSpice_Init.argtypes=[ct.c_void_p]*7
        g.ngSpice_Circ.argtypes=[ct.POINTER(ct.c_char_p)]
        g.ngSpice_Command.argtypes=[ct.c_char_p]
        if g.ngSpice_Init(report,None,finish,None,None,None,None): raise RuntimeError(self.messages)
        g.ngGet_Vec_Info.restype=ct.POINTER(Vec)
        g.ngGet_Vec_Info.argtypes=[ct.c_char_p]
        self.cmd('set nomoremode')
        self.cmd('set num_threads=1')
        self.cmd('version')
        print(*self.messages,sep='\n',flush=True)

    def cmd(self,s):
        if self.lib.ngSpice_Command(s.encode()): raise RuntimeError(s,self.messages)
    def final(self,name):
        vec=self.lib.ngGet_Vec_Info(name.encode())
        if not vec or vec.contents.size<2 or not vec.contents.real:
            raise RuntimeError('missing data '+name,self.messages)
        v=vec.contents.real[vec.contents.size-1]
        if not math.isfinite(v): raise RuntimeError('nonfinite',self.messages)
        return v
    def transient(self,lines,signals,t):
        self.messages.clear()
        ptrs=(ct.c_char_p*(len(lines)+1))(*(s.encode() for s in lines),None)
        if self.lib.ngSpice_Circ(ptrs): raise RuntimeError(self.messages)
        self.cmd('run')
        if abs(self.final('time')-t*1e-12)>1e-20: raise RuntimeError('early exit',self.messages)
        out=[self.final(sig) for sig in signals]
        if any(any(word in s.lower() for word in ('error','fatal','aborted','warning')) for s in self.messages):
            raise RuntimeError(self.messages)
        self.cmd('destroy all')
        self.cmd('remcirc')
        return out

def netlist(c,points,step=.5):
    assert c.law=='alpha' and not c.waves and not any(c.budget) and len(c.claims)==1
    sense,(out,),limit,t,end=c.claims[0]
    assert t==end and t>0
    lines=['* Independent AnyCell alpha samples']
    probes=[]
    for i,p in enumerate(points):
        prefix='s%d_'%i
        def n(x): return '0' if x=='0' else prefix+x
        def volts(x): return '0' if x=='0' else 'v('+n(x)+')'
        for k,((a,b),wave) in c.parts['v'].items():
            lines.append(f'V{prefix}{k} {n(a)} 0 {p["@"+a]:.17g}')
        for k,((a,b),v) in c.parts['c'].items():
            lines.append(f'C{prefix}{k} {n(a)} {n(b)} {p[k]:.17g}f')
        for k,((a,b),v) in c.parts['r'].items():
            lines.append(f'R{prefix}{k} {n(a)} {n(b)} {float(v):.17g}')
        for k,((a,b),wave) in c.parts['i'].items():
            assert wave[0]=='dc'
            lines.append(f'I{prefix}{k} {n(a)} {n(b)} {float(wave[1][0][1])/1000:.17g}')
        for k,((d,g,s,b),(pol,w,l)) in c.parts['m'].items():
            # The sign of physical channel current is the sign of D-S for either polarity.
            vt=.30-.0006*(p['T']-27)
            beta=float(w/l)*(1e-4 if pol==1 else 5e-5)
            a,z,bias=volts(d),volts(s),volts(g)
            u=f'max(0,({bias}+({p[k]:.17g})-min({a},{z}))-({vt:.17g}))' if pol==1 else \
              f'max(0,(max({a},{z})-{bias}-({p[k]:.17g}))-({vt:.17g}))'
            lines.append(f'B{prefix}{k} {n(d)} {n(s)} I={beta:.17g}*{u}*min({u},max(-{u},{a}-{z}))')
            for j,node in enumerate((d,g,s)):
                if node in c.nodes:
                    cap=float(w)*2e5*(2 if j==1 else 1)
                    lines.append(f'C{prefix}dev{k}_{j} {n(node)} 0 {cap:.17g}f')
        lines.append('.ic '+' '.join(f'{volts(x)}={p[":"+x]:.17g}' for x in c.nodes))
        probes.append(n(out))
    tight=step<.5
    lines+=['.options method=gear maxord=2 '+('reltol=1e-9 vntol=1e-11 abstol=1e-15' if tight else
                                             'reltol=1e-6 vntol=1e-8 abstol=1e-13'),
            '.save time '+' '.join('v('+s+')' for s in probes),
            f'.tran {step}p {t}p 0 {step}p uic','.end']
    return lines,probes,t

def signed(c,v):
    kind,n,limit,*_=c.claims[0]
    return (v-float(limit))*(1 if kind=='above' else -1)

def run(tag,out,spice,conditional=None,seed=None):
    c=conditional if conditional else Circuit(*inputs(tag))
    file=out/(tag+'.csv')
    if not file.exists(): file.write_text('draw,y_V,margin_V\n')
    prev=file.read_text().splitlines()[1:]
    assert len(prev)%BATCH==0 and len(prev)<=N
    for j,row in enumerate(prev):
        a,v,m=row.split(',')
        assert int(a)==j and float(m)==signed(c,float(v))
    r=draws(c,int(tag[:2]),seed)
    for _ in prev: next(r)
    start=time.perf_counter()
    with file.open('a') as f:
        for first in range(len(prev),N,BATCH):
            space()
            points=[next(r) for _ in range(BATCH)]
            values=spice.transient(*netlist(c,points))
            chunk=''.join(f'{first+j},{v!r},{signed(c,v)!r}\n' for j,v in enumerate(values))
            f.write(chunk)
            f.flush()
            if (first+BATCH)%1000==0:
                print(now(),tag,first+BATCH,round(time.perf_counter()-start,3),rss(),footprint(),flush=True)
    # Repeat the closest 20, the worst draw and any certified failing point individually.
    rows=file.read_text().splitlines()[1:]
    margins=[float(row.split(',')[2]) for row in rows]
    worst=min(range(N),key=margins.__getitem__)
    ids=set(sorted(range(N),key=lambda i:abs(margins[i]))[:20])|{worst}
    pts={str(i):p for i,p in enumerate(draws(c,int(tag[:2]),seed)) if i in ids}
    cert=None if conditional else certificate(tag)
    if cert and cert['verdict']=='REFUTED': pts['witness']={k:float(Q(v)) for k,v in cert['point'].items()}
    fine={}
    for name,p in pts.items():
        lines,sig,t=netlist(c,[p],.05)
        if name=='witness': (out/(tag+'.cir')).write_text('\n'.join(lines)+'\n')
        fine[name]=signed(c,spice.transient(lines,sig,t)[0])
    changed=[i for i in ids if (margins[i]<=0)!=(fine[str(i)]<=0)]
    report=dict(tag=tag,binding=c.binding,seed=seed if seed is not None else 123100+int(tag[:2]),draws=N,
                failures=sum(m<=0 for m in margins),min_margin_V=min(margins),worst=worst,
                fine_margin_V=fine,changed=changed,
                max_shift_V=max(abs(fine[str(i)]-margins[i]) for i in ids))
    print(tag,report,flush=True)
    (out/(tag+'.json')).write_text(json.dumps(report,indent=2)+'\n')

def certificate(tag):
    for mode in ('retry','base'):
        file=Path('data',mode,tag+'.json')
        if file.exists(): return json.loads(file.read_text())

if __name__=='__main__':
    space()
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    spice=Spice()
    for tag in tags():
        if int(tag[:2]) in IDS and (len(sys.argv)==2 or tag[:2] in sys.argv[2:]):
            run(tag,out,spice)
