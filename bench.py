"""Run from public/. Re-run with same output path to resume between cells."""
import sys, json
from pathlib import Path
from measure import inputs, tags, space, now, next_process, timed
from net import Circuit
from solve import solve

def main():
    mode,out=sys.argv[1:3]
    assert mode in ('base','retry')
    root=Path(out)
    dest=root/mode
    dest.mkdir(exist_ok=True,parents=True)
    space()
    for tag in tags():
        if len(sys.argv)>3 and tag[:2] not in sys.argv[3:]: continue
        rec=dest/(tag+'.log')
        if rec.exists(): continue
        if mode=='retry':
            if json.loads((root/'base'/(tag+'.log')).read_text())['verdict']!='UNDECIDED': continue
            from refine import retry
        meta=dict(tag=tag,start=now())
        def attempt():
            c=Circuit(*inputs(tag))
            meta.update(nodes=len(c.nodes),mos=len(c.parts['m']),binding=c.binding)
            if mode=='base': return solve(c)
            return retry(c,meta)
        (wire,detail),cost=timed(attempt)
        verdict='UNDECIDED'
        if wire:
            verdict=json.loads(wire)['verdict']
            (dest/(tag+'.json')).write_text(wire)
        meta.update(cost,verdict=verdict,detail=detail)
        tmp=rec.with_suffix('.partial')
        tmp.write_text(json.dumps(meta,indent=2)+'\n')
        tmp.replace(rec)
        print(now(),tag,verdict,cost,detail,flush=True)
        next_process()
    print(now(),mode,'complete')
if __name__=='__main__': main()
