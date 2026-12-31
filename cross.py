"""Independent parser + RK4 (second.py). No checker, search or ngspice imports.
Compare every numerical draw and certified witness, stress-test every proof.
"""
from second import Model, np
import json,sys,random,csv
from fractions import Fraction
from pathlib import Path
from measure import tags, inputs, space, now

def alias(k):
    if k.startswith('v:'): return '@'+k[2:]
    if k.startswith('x:'): return ':'+k[2:]
    return k

def compare_csv(tag,m,folder,seed):
    assert not m.noisy
    file=folder/(tag+'.csv')
    tab=list(csv.DictReader(file.open()))
    assert len(tab)==10000
    exact=np.array([float(row['margin_V']) for row in tab])
    gen=random.Random(seed)
    order=sorted(m.rng,key=alias)
    draws=np.array([[gen.random() for k in order] for _ in tab])
    draws=draws[:,[order.index(k) for k in m.keys]]
    vals=[]
    for i in range(0,len(draws),500):
        space()
        v,_=m.run(draws[i:i+500],None,None,h=.125,faces=False)
        vals.extend(v[0])
    y=np.array(vals)
    flips=np.where((exact<=0)!=(y<=0))[0]
    return dict(failures=int(np.sum(y<=0)),max_dev_V=float(np.max(np.abs(exact-y))),changed=flips.tolist())

def audit(tag,root):
    deck,spec=inputs(tag)
    if tag=='01_conditional': deck=inputs('01_INV_X1')[0]; spec=root/'rare'/'corner.json'
    cert=None
    for mode in ('base','retry','relax','partition','deep','focus'):
        path=root/mode/(tag+'.json')
        if path.exists(): cert=json.loads(path.read_text()); break
    proved=cert and cert['verdict']=='PROVED'
    check_faces=proved and 'branch' not in cert
    m=Model(deck.read_text(),json.loads(spec.read_text()),cert if check_faces else None)
    report={}
    if tag=='01_conditional':
        return compare_csv(tag,m,root/'rare',20261231)
    if cert and not proved:
        c=cert
        fr=[]
        for k,(lo,hi) in m.rng.items():
            x=float(Fraction(c['point'][alias(k)]))
            assert lo-1e-12<=x<=hi+1e-12
            if k in m.keys: fr.append((x-lo)/(hi-lo))
        # Evaluate the exact observation at the witness time only.
        t=c['time']
        m.sp['claims'][0][-2:]=[t,t]
        m.end=t
        z=np.zeros((1,len(m.noisy),2))
        for h in (.125,.0625):
            v,_=m.run(np.array([fr]),z,np.zeros(1),h=h)
            report['witness_margin_'+str(h)]=float(v[0,0])
            assert v[0,0]<0
        m=Model(deck.read_text(),json.loads(spec.read_text()))
    if (root/'mc'/(tag+'.csv')).exists():
        report.update(compare_csv(tag,m,root/'mc',123100+int(tag[:2])))
    if proved or not cert:
        # 128 random extremes + 128 interior draws, each with periodic pulses.
        # Test all time-grid samples at 1/16 ps including source breakpoints.
        if proved and 'splits' in cert:
            g=[0.]
            for a,b,n in zip(m.grid,m.grid[1:],cert['splits']):
                g.extend(a+(b-a)*j/n for j in range(1,n+1))
            m.grid=g
        rng=np.random.default_rng(123100+int(tag[:2]))
        n=256
        frac=rng.random((n,len(m.keys)))
        frac[:n//2]=np.round(frac[:n//2])
        signs=rng.choice([-1.,1.],(n,len(m.noisy),2))
        phases=rng.integers(0,161,n)/16
        v,f=m.run(frac,signs,phases,h=.0625)
        report.update(stress_miss=int(np.sum(v[0]<=0)),min_margin_V=float(np.min(v)))
        if check_faces:
            report.update(min_face_V=float(np.min(f)))
            assert np.min(f)>-1e-6
        if proved: assert np.min(v)>0
    return report

if __name__=='__main__':
    root=Path(sys.argv[1])
    dest=root/'rk4'
    dest.mkdir(exist_ok=True)
    for tag in tags()+(['01_conditional'] if (root/'rare/01_conditional.csv').exists() else []):
        space()
        path=dest/(tag+'.json')
        if path.exists(): continue
        report=audit(tag,root)
        print(now(),tag,report,flush=True)
        path.write_text(json.dumps(report,indent=2)+'\n')
