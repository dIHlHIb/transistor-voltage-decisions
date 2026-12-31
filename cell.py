"""Search a finite alpha case and replay before accepting any result."""
import sys
from net import Circuit,read_json,require
from boxcheck import replay
from check import summary
from solve import solve
from refine import retry
from relax import search
from partition import partition

def run(c):
    require(c.law=='alpha','this package uses the alpha law')
    wire,why=solve(c)
    if wire: return wire,why
    # The fast finite path covers all unresolved cases in this suite.
    simple=(c.times[-1] is not None and all(test[0]!='order' for test in c.claims)
            and all('0' in ns for ns,x in c.parts['c'].values()) and '@v' in c.ranges)
    if simple:
        wire,why=search(c,{})
        if wire: return wire,why
    else:
        wire,why=retry(c,{})
    if not wire and simple: wire,why=partition(c,{})
    if not wire and simple: wire,why=partition(c,{},True)
    if not wire and simple: wire,why=partition(c,{},True,True)
    return wire,why

if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('cell.py deck.sp claim.json fresh.json')
    try:
        deck,spec,path=sys.argv[1:]
        c=Circuit(deck,spec)
        wire,why=run(c)
        if wire:
            cert=read_json(wire)
            msg=summary(replay(Circuit(deck,spec),cert))
            require(len(wire.encode())<8*1024**2,'file limit')
            with open(path,'x') as f: f.write(wire)
            print(cert['verdict'],msg)
        else: print('UNDECIDED',why)
    except (ValueError,OSError) as e: raise SystemExit('REFUSED '+str(e))
