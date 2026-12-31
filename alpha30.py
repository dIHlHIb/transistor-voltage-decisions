"""Independent reader for the 30 frozen flat alpha circuits only.
All quantities here use V, ps, mA, fF and micrometres. Standard library only.
"""
import json
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run this review without -O or PYTHONOPTIMIZE")

def unique(items):
    obj = dict(items)
    assert len(obj) == len(items), 'duplicate field'
    return obj

def decode(s):
    return json.loads(s, object_pairs_hook=unique, parse_float=F, parse_constant=F)

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def frozen():
    manifest = Path('FROZEN.sha256')
    assert digest(manifest) == '141105ae1f995f4b1c65d1c8ffa83266ab4477f3b975187829c1056ed4f111e6'
    files = [Path('PLAN.md'), Path('design.py'), *sorted(Path('cells').iterdir())]
    assert len(files) == 62
    for line,p in zip(manifest.read_text().splitlines(), files, strict=True):
        assert line == digest(p)+'  '+str(p), p
    return [p.stem for p in files if p.suffix == '.sp']

class Deck:
    def __init__(self,tag,spec=None):
        self.tag = tag
        sp = Path('cells',tag+'.sp')
        spec = spec or sp.with_suffix('.json')
        self.binding = [digest(sp),digest(spec)]
        self.spec = d = decode(spec.read_bytes())
        assert d['law']=='alpha' and d['window']==10 and d['step']==1
        self.test, = d['claims']
        self.stop, = d['phases']
        self.nodes = sorted(d['initial'])
        self.budget = d['budget']
        self.box = {'T':d['temperature'],'@v':d['supply']['vdd'],**d['loads'],
                    **{':'+n:r for n,r in d['initial'].items()}}
        self.fixed_cap = dict.fromkeys(self.nodes,F(0))
        self.shunt, self.ramps, self.devices, self.wires = {}, {}, [], []
        self.dc = dict.fromkeys(self.nodes+['0'],F(0))
        lines = sp.read_text().lower().splitlines()
        assert lines[0]=='* '+tag.lower() and lines[1]=='vdd v 0 1' and lines[-1]=='.end'
        for row in lines[2:-1]:
            key,*parts = row.split()
            match key[0]:
                case 'c':
                    n,gnd,cap = parts
                    assert gnd=='0' and cap.endswith('f') and n not in self.shunt
                    assert self.box[key]==[F(cap[:-1])*i/100 for i in (85,115)]
                    self.shunt[n]=key
                case 'v':
                    n,gnd,first,a,r0,b,r1,c = parts
                    assert (gnd,first,a)==('0','pwl(0',b) and r0.endswith('p') and r1.endswith('p')
                    start,end = int(r0[:-1]),int(r1[:-1])
                    assert c.endswith(')') and int(a)+int(c[:-1])==1 and 0<start<end
                    self.ramps[n]=(start,end,int(a),int(c[:-1]))
                case 'm':
                    drain,gate,source,bulk,kind,w,l = parts
                    assert (kind,bulk) in [('p','v'),('n','0')]
                    assert w.startswith('w=') and w.endswith('n') and l=='l=100n'
                    width = F(w[2:-1])/1000
                    beta = width if kind=='n' else width/2
                    self.devices.append((drain,gate,source,kind,beta,key))
                    self.box[key]=d['mismatch'].get(key,d['mismatch']['*'])
                    for n,mult in [(drain,1),(gate,2),(source,1)]:
                        if n in self.nodes: self.fixed_cap[n]+=width*mult/5
                case 'r':
                    a,b,r = parts
                    self.wires.append((a,b,F(1000,int(r))))
                case 'i':
                    a,b,current = parts
                    assert current.endswith('u')
                    self.dc[a]-=F(current[:-1])/1000
                    self.dc[b]+=F(current[:-1])/1000
                case _:
                    raise ValueError(row)
        assert set(self.shunt)==set(self.nodes)==set(self.budget)
        assert set(self.shunt.values())==set(d['loads'])
        assert all(a<=b for a,b in self.box.values())
        self.box = {k:tuple(map(F,r)) for k,r in self.box.items()}
        self.pins = ['0','v',*self.ramps]

    def caps(self,point):
        return [self.fixed_cap[n]+point[self.shunt[n]] for n in self.nodes]
