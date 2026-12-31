"""Independent replay. Split each finite slab into a bounded number of equal
parts, with rational endpoints. The original checker sees the original claim
and the entire new time list. It still reconstructs domain, rates and readout.
"""
import copy, sys
from net import Circuit, require, integer, Q
from check import check, summary, load

def expanded(c,splits):
    require(type(splits)==list and len(splits)==len(c.times)-1,'partition coverage')
    refined=copy.copy(c)
    times=refined.times=[0]
    for a,b,d in zip(c.times,c.times[1:],splits):
        n=integer(d)
        require(n in (1,2,4,8,16,32) and len(times)+n<=10001,'subdivision limit')
        if b is None:
            require(n==1,'no tail split')
        elif n>1:
            times.extend(a+Q((b-a)*j,n) for j in range(1,n))
        times.append(b)
    return refined

def unpack(c,cert):
    require(type(cert)==dict,'expected object')
    if 'splits' in cert:
        cert=cert.copy()
        c=expanded(c,cert.pop('splits'))
    return c,cert

def replay(c,cert,ledger=None):
    return check(*unpack(c,cert),ledger=ledger)

if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('gridcheck.py input.sp claim.json certificate.json')
    try:
        c=Circuit(*sys.argv[1:3])
        cert=load(sys.argv[3])
        print(cert['verdict'],summary(replay(c,cert)))
    except Exception as e:
        raise SystemExit('REFUSED '+str(e))
