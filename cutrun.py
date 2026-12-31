"""One tree-free proposal and exact replay per input."""
from cutsearch import Trial
from cutcheck import replay
from measure import inputs,tags,space,now,timed
from net import Circuit,read_json,require
from check import summary
from pathlib import Path
import sys,json

def one(tag,dest):
    space()
    c=Circuit(*inputs(tag))
    path=dest/(tag+'.json')
    meta=dict(tag=tag,utc=now(),mesh=8)
    def propose():
        cert,raw=Trial(c).run(8)
        return json.dumps(cert,separators=(',',':'))+'\n'
    wire,meta['proposal']=timed(propose)
    ledger=[]
    result,meta['check']=timed(lambda:replay(c,read_json(wire),ledger))
    margin,time=result[0]
    meta.update(verdict='PROVED',slack_V=str(margin),at_ps=str(time),comparisons=len(ledger),bytes=len(wire))
    path.write_text(wire)
    path.with_suffix('.log').write_text(json.dumps(meta,indent=2)+'\n')
    print(tag,summary(result),meta,flush=True)

if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True)
    for i in (19,5,8,12): one(tags()[i-1],dest)
