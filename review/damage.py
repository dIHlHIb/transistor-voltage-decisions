"""From the release directory, run either reader against identical altered bytes."""
import sys,random,json,csv,hashlib,shutil
from pathlib import Path
from fractions import Fraction as F

sys.path.insert(0,str(Path.cwd()))
assert sys.argv[1] in ('original','offline')
external=sys.argv[1]=='original'
if external:
    from cutcheck import replay
    from net import Circuit,read_json
    def reader(tag):
        c=Circuit(Path('cells',tag+'.sp'),Path('cells',tag+'.json'))
        def evaluate(wire,level=None):
            saved=c.claims
            if level is not None:
                kind,pins,_,a,b=saved[0]
                c.claims=[(kind,pins,level,a,b)]
            try: return replay(c,read_json(wire))[0]
            finally: c.claims=saved
        return evaluate
else:
    from alpha30 import Deck,decode,frozen
    from verifycuts import charge
    frozen()
    def reader(tag):
        d=Deck(tag)
        def evaluate(wire,level=None):
            saved=d.test[2]
            if level is not None: d.test[2]=level
            try: return charge(d,decode(wire))
            finally: d.test[2]=saved
        return evaluate

def mutations(wire,seed):
    rng=random.Random(seed)
    def enc(q): return json.dumps(q,separators=(',',':')).encode()
    def new(): return json.loads(wire)
    def edit(key,k,j,fn):
        q=new()
        q[key][k][j]=fn(q[key][k][j])
        return enc(q)
    q=new()
    for k in q:
        a=new()
        del a[k]
        yield 'missing '+k,enc(a)
    yield 'extra',enc(q|{'verdict':'PROVED'})
    yield 'duplicate',b'{"mesh":8,'+wire[1:]
    yield 'swap digests',enc(q|{'binding':q['binding'][::-1]})
    for j in [0,1]:
        a=new()
        a['binding'][j]='f'*64
        yield f'digest {j}',enc(a)
    for m in [True,0,3,4,8.5,32,-8,'8',64,None]:
        yield 'mesh '+repr(m),enc(q|{'mesh':m})
    # 20 so far. Exercise both guard signs at launch and away from it.
    nt=len(q['guard'])
    for k in [0,1,2,3,rng.randrange(4,14)]:
        for j in rng.sample(range(len(q['guard'][0])),6):
            yield f'guard[{k},{j}] lower',edit('guard',k,j,lambda a: a-1001)
    for k in rng.sample(range(16,nt),10):
        j=rng.randrange(len(q['guard'][0]))
        yield f'guard[{k},{j}] inverted',edit('guard',k,j,lambda a:-5000000)
    for k in [nt//3,nt//2,nt-2,nt-1]:
        j=rng.randrange(len(q['guard'][0]))
        yield f'guard[{k},{j}] drift',edit('guard',k,j,lambda a:a-33)
    for key in ['guard','center','cuts']:
        for loss in ['truncated','width','fraction','boolean']:
            a=new()
            if loss=='truncated': a[key].pop()
            elif loss=='width': a[key][-1].pop()
            else: a[key][nt//2][0]=True if loss=='boolean' else .125
            yield key+' '+loss,enc(a)
    # 76 so far. Change an actual reference or sum by at least 1 mV or .01 fC.
    for key in ['center','cuts']:
        for k in [0,1,*sorted(rng.sample(range(2,nt-2),8)),nt-2,nt-1]:
            j=rng.randrange(len(q[key][0]))
            delta=-rng.randrange(1000,10001)*(1 if key=='center' else 1000)
            yield f'{key}[{k},{j}] {delta}',edit(key,k,j,lambda a:a+delta)
    for key in ['guard']*3+['center']*3+['cuts']*4:
        k=rng.randrange(1,nt)
        j=rng.randrange(len(q[key][0]))
        yield f'bit {key}[{k},{j}]',edit(key,k,j,lambda a:a^1)

dest=Path(sys.argv[2])
with dest.open('x') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['cell','id','edit','sha256','result','detail'])
    for file in sorted(Path('next/a').glob('*.json')):
        tag=file.stem
        seen=set()
        test=reader(tag)
        wire=file.read_bytes()
        slack,t=test(wire)
        spec=json.loads(Path('cells',tag+'.json').read_bytes(),parse_float=F)
        kind,_,level,lo,hi=spec['claims'][0]
        assert t==lo and slack>0
        boundary=level+(-slack if kind=='below' else slack)
        try: test(wire,boundary)
        except (ValueError,AssertionError) as e: print(tag,'equal threshold refused',boundary,str(e)[:96],flush=True)
        else: raise ArithmeticError('accepted equality')
        for n,(name,raw) in enumerate(mutations(wire,314159+int(tag[:2])),1):
            if n%5==0 and shutil.disk_usage('.').free<4e9: raise SystemExit('disk')
            digest=hashlib.sha256(raw).hexdigest()
            assert digest not in seen
            assert name=='duplicate' or json.loads(wire)!=json.loads(raw)
            seen.add(digest)
            try: detail=str(test(raw))
            except (ValueError,AssertionError) as err:
                outcome='rejected'
                detail=(str(err) or 'assertion')[:140]
            else: outcome='accepted'
            w.writerow([tag,n,name,digest,outcome,detail])
            f.flush()
            if outcome=='accepted' or n%25==0: print(tag,n,name,outcome,detail,flush=True)
        assert len(seen)==n==110
