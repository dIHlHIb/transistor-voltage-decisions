"""Optional AnyCell replay of the original six search stages, including mutations."""
from pathlib import Path
import sys,json,hashlib,copy
from collections import Counter
from net import Circuit, Q, require
from measure import inputs,tags,space,footprint,rss
from check import load, summary
from boxcheck import replay

def rejects(c,cert,**changes):
    try: replay(c,dict(cert,**changes))
    except ValueError: return 1
    raise ValueError(f'accepted mutation {changes.keys()}')

def test_mutations(c,cert):
    if 'branch' in cert:
        return (rejects(c,cert,branch='unknown')+rejects(c,cert,left={})+
                rejects(c,cert,right={'verdict':'REFUTED'})+rejects(c,cert,binding=[]))
    rows=cert['levels']
    bad=[list(row) for row in rows]
    bad[0][0]+=2000000
    n=rejects(c,cert,binding=['',''])+rejects(c,cert,levels=rows[:-1])
    n+=rejects(c,cert,levels=bad)
    n+=rejects(c,cert,splits=[1]*len(c.times))
    for d in (0,3,-1,Q(1,2),True,64):
        n+=rejects(c,cert,splits=[d]+[1]*(len(c.times)-2))
    if 'splits' in cert and max(cert['splits'])>1:
        n+=rejects(c,cert,splits=[1]*(len(c.times)-1))
    if cert['verdict']=='REFUTED':
        n+=rejects(c,cert,point=dict(cert['point'],T='86'))
        n+=rejects(c,cert,time=0)
        n+=rejects(c,cert,index=1)
    return n

def manifest():
    stamp,digest=Path('FROZEN.utc').read_text().split()
    raw=Path('FROZEN.sha256').read_bytes()
    require(hashlib.sha256(raw).hexdigest()==digest,'changed manifest')
    entries=raw.decode().splitlines()
    files=[Path('PLAN.md'),Path('design.py'),*sorted(Path('cells').iterdir())]
    require(len(entries)==len(files)==62,'input count')
    for entry,path in zip(entries,files):
        require(entry==hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path),'changed '+str(path))
    print('frozen',stamp,digest)

def run(directory):
    manifest()
    assert not {'solve','refine'}.intersection(sys.modules)
    total,mutations,checks=0,0,0
    final,base=Counter(),Counter()
    for tag in tags():
        space()
        c=Circuit(*inputs(tag))
        accepted=set()
        for mode in ('base','retry','relax','partition','deep','focus'):
            if mode!='base' and initial!='UNDECIDED': break
            if mode in ('partition','deep','focus') and accepted: break
            rec=directory/mode/(tag+'.log')
            meta=json.loads(rec.read_text())
            path=rec.with_suffix('.json')
            v=meta['verdict']
            require(meta['binding']==c.binding and tag==meta['tag'],'input metadata')
            if mode=='base':
                base[v]+=1
                initial=v
            if v=='UNDECIDED':
                require(not path.exists(),'spurious certificate')
                continue
            cert=load(path)
            require(v in ('PROVED','REFUTED') and cert['verdict']==v,'verdict')
            audit=[]
            result=summary(replay(c,cert,audit))
            require(meta['detail']==result,'readout metadata')
            # Recompute emitted comparisons independently by integer multiplication.
            require(all(q>0 and a*q+n<=b*q for a,n,q,b in audit),'comparison ledger')
            checks+=len(audit)
            total+=1
            mutations+=test_mutations(c,cert)
            accepted.add(v)
            print(tag,mode,v,meta['detail'],flush=True)
        require(len(accepted)<=1,'contradiction')
        final[next(iter(accepted),'UNDECIDED')]+=1
    require(sum(base.values())==sum(final.values())==30,'missing cases')
    print('base',dict(base),'final',dict(final))
    print(total,'accepted,',mutations,'mutations refused,',checks,'integer comparisons')
    print('replay peak footprint MiB',footprint(),'max RSS MiB',rss())
if __name__=='__main__': run(Path(sys.argv[1] if len(sys.argv)>1 else 'data'))
