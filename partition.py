"""Additional experiments on unresolved rows only. Try closed parameter splits.
One failed leaf leaves the whole claim unresolved. Positive answers need full replay.
"""
import json,sys
from pathlib import Path
from net import Circuit,read_json
from relax import Guess
from boxcheck import halves,replay
from check import summary
from measure import inputs,tags,now,space,timed,next_process

def rank(c):
    # Series device nearest a switching pin can be used with opposite
    # extremes on the two faces joined by its channel.
    channels=[k for k,((d,g,s,b),v) in c.parts['m'].items() if d in c.nodes and s in c.nodes and g in c.waves]
    if not channels:
        channels=[k for k,((d,g,s,b),v) in c.parts['m'].items() if g in c.waves]
    return (channels[:1]+['T','@v']+channels[:1]+['T','@v']+channels[1:]+['@v','T'])[:7]

def deep_order(c,focus=False):
    # For a stack, the second internal channel also drives two state faces.
    # Prefer channels of the polarity charging the observed output.
    p=1 if c.claims[0][0]=='below' else -1
    channels=[k for k,((d,g,s,b),v) in c.parts['m'].items()
              if d in c.nodes and s in c.nodes]
    channels.sort(key=lambda k:c.parts['m'][k][1][0]!=p)
    if len(channels)<2: return rank(c)
    first,second=channels[:2]
    if focus:
        if len(channels)>=3 and c.parts['m'][channels[2]][1][0]==p:
            return [first,'T',second,'@v',channels[2]]*3
        return [first,'T',second]*5
    return [first,'T',second,'@v']*3

def partition(c,meta,deep=False,focus=False):
    order=deep_order(c,focus) if deep else rank(c)
    paths=meta['paths']=[]
    def build(cell,trail):
        space()
        path=dict(branches=trail)
        paths.append(path)
        for depth in ((4,8,16) if deep else (2,4,8,16)):
            try:
                cert=Guess(cell,None).tube(depth)
                path['factor']=depth
                return cert
            except ValueError as e:
                path['last']=str(e)
                if deep and depth==8 and path['last'].startswith('candidate short by '):
                    if float(path['last'].split()[3])>25: break
        limit=199 if focus else (159 if deep else 62)
        if len(trail)>=len(order) or len(paths)>limit: raise ValueError(path['last'])
        k=order[len(trail)]
        a,b=halves(cell,k)
        # Check the weak direction first to bound the cost of negative outcomes.
        upper_first=k in c.parts['m'] and c.parts['m'][k][1][0]<0
        if upper_first:
            right=build(b,trail+'1')
            left=build(a,trail+'0')
        else:
            left=build(a,trail+'0')
            right=build(b,trail+'1')
        return dict(branch=k,left=left,right=right,verdict='PROVED',binding=c.binding)
    meta.update(order=order)
    try:
        tree=build(c,'')
        wire=json.dumps(tree,separators=(',',':'))+'\n'
        if len(wire)>=8*1024**2: raise ValueError('too large')
        msg=summary(replay(c,read_json(wire)))
        meta.update(leaves=sum('factor' in p for p in paths))
        return wire,msg
    except ValueError as e: return None,str(e)

if __name__=='__main__':
    root=Path(sys.argv[1])
    focus='--focus' in sys.argv
    deep=focus or '--deep' in sys.argv
    folder=root/('focus' if focus else 'deep' if deep else 'partition')
    folder.mkdir(parents=True,exist_ok=True)
    space()
    for tag in tags():
        rec=folder/(tag+'.log')
        if rec.exists(): continue
        if focus and (root/'deep'/(tag+'.json')).exists(): continue
        if deep and (root/'partition'/(tag+'.json')).exists(): continue
        if any((root/mode/(tag+'.json')).exists() for mode in ('base','retry','relax')): continue
        meta=dict(tag=tag,start=now())
        def go():
            c=Circuit(*inputs(tag))
            meta.update(binding=c.binding,mos=len(c.parts['m']),nodes=len(c.nodes))
            return partition(c,meta,deep,focus)
        (wire,why),cost=timed(go)
        if wire: rec.with_suffix('.json').write_text(wire)
        meta.update(cost,detail=why,verdict='PROVED' if wire else 'UNDECIDED')
        rec.write_text(json.dumps(meta,indent=2)+'\n')
        print(now(),tag,meta['verdict'],why,cost['seconds'],flush=True)
        next_process()
