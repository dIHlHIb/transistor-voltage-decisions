"""Additional experiment in RARE-PLAN.md. Every voltage verdict is a normal
AnyCell universal claim, checked on its own exact input files.
"""
import sys,json,math
from pathlib import Path
from measure import inputs, space
from net import Circuit, require, Q
from check import load,summary
from gridcheck import replay

deck,spec=inputs('01_INV_X1')
full=Circuit(deck,spec)
pmos,=[k for k,(n,g) in full.parts['m'].items() if g[0]<0]
names=('rail','temperature','shift','failure','corner')

def boxes(folder,write):
    out={}
    for name in names:
        d=json.loads(spec.read_text())
        if name=='rail': d['supply']['vdd'][0]=.944
        if name=='temperature': d['temperature'][0]=15
        if name=='shift': d['mismatch'][pmos]=[-.04,.020]
        if name=='failure':
            d['supply']['vdd'][1]=.9409
            d['temperature'][1]=-12
            d['mismatch'][pmos]=[.0352,.04]
            d['claims'][0][0]='below'
        if name=='corner':
            d['supply']['vdd'][1]=.944
            d['temperature'][1]=15
            d['mismatch'][pmos]=[.020,.04]
        file=folder/(name+'.json')
        blob=json.dumps(d,indent=2)+'\n'
        if write: file.write_text(blob)
        require(file.read_text()==blob,'unexpected subclaim '+name)
        out[name]=Circuit(deck,file)
    return out

def volume(c):
    mass=Q(1)
    for k,(l,h) in full.ranges.items():
        a,b=c.ranges[k]
        require(l<=a<=b<=h,'outside original box')
        if l!=h: mass*=(b-a)/(h-l)
    return mass

def run(mode,folder):
    folder.mkdir(parents=True,exist_ok=True)
    cs=boxes(folder,mode=='solve')
    proved=[]
    for name in names[:-1]:
        space()
        c=cs[name]
        cert=folder/(name+'.cert.json')
        if mode=='solve':
            from solve import universal
            from refine import attempt,verify
            for depth in [1,2,4,8]:
                try:
                    wire,why=verify(c,universal(c) if depth==1 else attempt(c,depth))
                except ValueError as e:
                    print(name,depth,e,flush=True)
                    continue
                cert.write_text(wire)
                break
        if cert.exists():
            prop=load(cert)
            require(prop['verdict']=='PROVED','expected universal result')
            print(name,summary(replay(c,prop)),flush=True)
            proved.append(name)
        else: print(name,'UNDECIDED')
    if 'failure' in proved: print('exact lower mass',volume(cs['failure']))
    if set(names[:3])<=set(proved):
        corner=cs['corner']
        for k,name in zip(('@v','T',pmos),names):
            for j,rng in full.ranges.items():
                safe,rare=cs[name].ranges[j],corner.ranges[j]
                if k==j:
                    require((safe[0]==rng[0] and safe[1]==rare[0] and rare[1]==rng[1])
                            or (safe[1]==rng[1] and safe[0]==rare[1] and rare[0]==rng[0]),
                            'cut misses part of range')
                else: require(safe==rng,'safe test narrowed an unrelated range')
        require(all(corner.ranges[k]==r for k,r in full.ranges.items()
                    if k not in ('@v','T',pmos)),'missing dimension')
        weight=volume(corner)
        print('exact upper mass',weight,flush=True)
        if mode=='sample':
            from samples import Spice,run
            run('01_conditional',folder,Spice(),corner,20261231)
        file=folder/'01_conditional.json'
        if file.exists():
            data=json.loads(file.read_text())
            require(data['binding']==corner.binding and not data['changed'],'conditional MC mismatch')
            p=weight*Q(data['failures'],data['draws'])
            print(data['failures'],'in',data['draws'],'conditional estimate',float(p),
                  'estimated miss chance',math.exp(10000*math.log1p(-float(p))))
if __name__=='__main__':
    run(sys.argv[1],Path(sys.argv[2]))
