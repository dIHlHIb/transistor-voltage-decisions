"""Optional exhaustive binary partition of the *parameters*. No search imports.
Each node is either an ordinary positive certificate or two closed half boxes.
"""
from copy import copy
from net import Q,require,keys,Circuit
from gridcheck import replay as single
from check import load,summary
import sys

def halves(c,k):
    require(c.law=='alpha' and type(k)==str and k in c.ranges,'split parameter')
    l,h=c.ranges[k]
    require(l<h,'degenerate split')
    mid=(l+h)/2
    for interval in ((l,mid),(mid,h)):
        child=copy(c)
        child.ranges={**c.ranges,k:interval}
        yield child

def replay(c,cert,ledger=None):
    if type(cert)!=dict or 'branch' not in cert: return single(c,cert,ledger)
    def visit(cell,q,depth):
        require(depth<=15 and type(q)==dict,'malformed tree')
        require(q.get('verdict')=='PROVED','positive leaves only')
        if 'branch' not in q: return single(cell,q,ledger)
        keys(q,['branch','left','right','binding','verdict'],'partition fields',True)
        require(q['binding']==c.binding,'partition binding')
        left,right=halves(cell,q['branch'])
        a=visit(left,q['left'],depth+1)
        b=visit(right,q['right'],depth+1)
        return {j:min(a[j],b[j]) for j in a}
    return visit(c,cert,0)

if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('boxcheck.py input.sp claim.json certificate.json')
    try:
        c=Circuit(*sys.argv[1:3])
        cert=load(sys.argv[3])
        print(cert['verdict'],summary(replay(c,cert)))
    except Exception as e:
        raise SystemExit('REFUSED '+str(e))
