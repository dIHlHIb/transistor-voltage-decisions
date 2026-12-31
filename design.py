"""Original flat netlists for PLAN.md. Widths in nm, capacitance in fF, time in ps.
This script writes inputs only. Refuse to overwrite any frozen input.
"""
from pathlib import Path
import json, sys
ROOT = Path(sys.argv[1]) if len(sys.argv)>1 else Path('cells')
ROOT.mkdir(exist_ok=True)
H, L = [.94,1.04], [0,.02]
NAMES = []
def start(tag):
    global lines, idx, initial, loads
    idx = len(NAMES)+1
    NAMES.append(f'{idx:02}_{tag}')
    lines = ['* '+NAMES[-1], 'Vdd v 0 1']
    initial, loads = {}, {}

def cap(n, value, launch):
    assert n not in initial
    initial[n] = launch
    loads['c'+n] = [round(value*a,6) for a in (.85,1.15)]
    lines.append(f'C{n} {n} 0 {value}f')

def mos(k,d,g,s,w):
    b = '0' if k=='n' else 'v'
    lines.append(f'M{len(lines)} {d} {g} {s} {b} {k} W={w}n L=100n')

def inv(a,y,w=1000):
    mos('n',y,a,'0',w)
    mos('p',y,a,'v',2*w)

def tg(x,y,on,off,w=1000):
    mos('n',y,on,x,w)
    mos('p',y,off,x,2*w)

def edge(pin,rise=True,delay=2,slew=6):
    a,b = (0,1) if rise else (1,0)
    lines.append(f'V{pin} {pin} 0 PWL(0 {a} {delay}p {a} {delay+slew}p {b})')

def done(high,t,end=None,ua=None,diff=False):
    if ua:
        direction = 'y 0' if high else '0 y'
        lines.append(f'Iload {direction} {ua}u')
    end = t if end is None else end
    pred = ['order','y','yb',.70] if diff else (['above','y',.8] if high else ['below','y',.2])
    charge = 0 if ua else (.04 if idx in (25,26,27,29,30) else .005)
    spec = dict(law='alpha',supply={'vdd':[.94,1.06]},temperature=[-20,85],
                mismatch={'*':[-.04,.04]},loads=loads,initial=initial,
                window=10,budget=dict.fromkeys(initial,charge),phases=[end],
                step=1,claims=[pred+[t,end]])
    for suffix,data in (('.sp','\n'.join(lines+['.end'])),('.json',json.dumps(spec,indent=2))):
        with (ROOT/(NAMES[-1]+suffix)).open('x') as f: print(data,file=f)

start('INV_X1')
lines.append('Rdrive a 0 500')
cap('a',1.5,L)
inv('a','y')
cap('y',5,H)
done(True,90,ua=82.5)

start('INV_X4')
edge('a')
inv('a','z',4000)
cap('z',6,H)
lines.append('Rwire z y 180')
cap('y',11,H)
done(False,32,45)

def stack(kind,pins,out,launch,w,ci,prefix='x'):
    """Series path from output to rail, first pin nearest output."""
    last=out
    for i,pin in enumerate(pins):
        if i+1==len(pins): n='0' if kind=='n' else 'v'
        else:
            n=prefix+str(i)
            cap(n,ci,launch)
        mos(kind,last,pin,n,w)
        last=n

def basic(nor,pins,out='y'):
    kind,other,rail=('p','n','0') if nor else ('n','p','v')
    for g in pins: mos(other,out,g,rail,1000 if nor else 2000)
    size={2:1600,3:2100,4:2400}[len(pins)]
    stack(kind,pins,out,H if nor and len(pins)>2 else L,
          size*(2 if nor else 1),.35 if len(pins)==2 else .28)

for nor in (False,True):
    for k in (2,3,4):
        start(('NOR' if nor else 'NAND')+str(k))
        if k==2:
            basic(nor,['0','v'])
            cap('y',5,L if nor else H)
            done(not nor,90,ua=129 if nor else 87)
        else:
            edge('a',not nor)
            basic(nor,['a']+(['0'] if nor else ['v'])*(k-1))
            cap('y',5,L if nor else H)
            done(nor,*{4:(64,80),5:(78,94),7:(68,82),8:(88,100)}[idx])

# Dual complementary networks. Groups are parallel paths, each a series stack.
for form in ('21','22','211'):
    for dual in (False,True):
        start(('OAI' if dual else 'AOI')+form)
        slow=form=='211'
        edge('a',not dual,2,38 if slow else 6)
        yes,no=('0','v') if dual else ('v','0')
        paths=[['a',yes]]+{'21':[[no]],'22':[[yes,no]],'211':[[yes],[no]]}[form]
        k,r=('p','n') if dual else ('n','p')
        for j,group in enumerate(paths):
            # Second stack of 22 has its rail device off at launch.
            launch=([.20,.40] if dual else [.60,.80]) if j else (H if dual else L)
            w=1500 if len(group)>1 else 950
            stack(k,group,'y',launch,w*(2 if dual else 1),.32,'x'+str(j))
        prev='y'
        for j,group in enumerate(paths):
            n=('0' if dual else 'v') if j==len(paths)-1 else 'z'+str(j)
            if n not in ('0','v'): cap(n,.38,(H if dual else L) if slow and j==0 else (L if dual else H))
            for g in group: mos(r,prev,g,n,1550 if dual else 3100)
            prev=n
        cap('y',5,(H if dual else L) if slow else (L if dual else H))
        done(dual,*{9:(54,68),10:(56,70),11:(60,74),12:(65,78),13:(0,60),14:(0,60)}[idx])

for xnor in (False,True):
    start('XNOR2' if xnor else 'XOR2')
    a='0' if xnor else 'v'
    edge('b')
    inv('b','bb',800)
    inv(a,'ab',800)
    cap('bb',2,H)
    cap('ab',2,H if xnor else L)
    d0,d1=('ab',a) if xnor else (a,'ab')
    tg(d0,'y','bb','b',700)
    tg(d1,'y','b','bb',700)
    cap('y',4,H)
    done(False,50 if xnor else 48,62 if xnor else 60)

for invert in (False,True):
    start('MUXI2' if invert else 'MUX2')
    if invert: edge('s')
    sel='s' if invert else 'v'
    inv(sel,'sb',850)
    cap('sb',2,H if invert else L)
    z='x' if invert else 'y'
    tg('v',z,sel,'sb')
    tg('0',z,'sb',sel)
    if invert:
        cap('x',2,L)
        inv('x','y')
        cap('y',5,H)
        done(False,55,68)
    else:
        cap('y',5,H)
        done(True,90,ua=91)

def tristate(d,out,en,enb,cn,cp):
    # Clock devices next to the output. Internal data devices face rails.
    stack('n',[en,d],out,cn,1450,.45,'n')
    stack('p',[enb,d],out,cp,2900,.45,'p')

for buf in (False,True):
    start('TBUF' if buf else 'TINV')
    edge('e')
    edge('eb',False)
    if buf:
        inv('v','db')
        cap('db',2,L)
    tristate('db' if buf else 'v','y','e','eb',L,H)
    cap('y',5,L if buf else H)
    done(buf,58 if buf else 50,70 if buf else 62)

for w in (2,4):
    start('BUF_X'+str(w))
    edge('a',w==2,2,24 if w==2 else 5)
    inv('a','x',w*500)
    cap('x',1.2,H if w==2 else L)
    inv('x','y',w*1000)
    cap('y',4*w,L if w==2 else H)
    done(w==2,55 if w==2 else 40,70 if w==2 else 55)

for nor in (False,True):
    start('OR3' if nor else 'AND2')
    edge('a',not nor)
    basic(nor,['a','0','0'] if nor else ['a','v'],'x')
    cap('x',2,L if nor else H)
    inv('x','y',1300)
    cap('y',6,H if nor else L)
    done(not nor,72 if nor else 57,88 if nor else 68)

start('TG_LATCH')
edge('d',False)
tg('d','x','0','v',800)
inv('x','b',700)
inv('b','y',900)
tg('y','x','v','0',550)
cap('x',1.8,H)
cap('b',2,L)
cap('y',4,H)
done(True,0,100)

start('C2MOS_LATCH')
edge('d',False)
tristate('d','y','0','v',L,H)
cap('y',4,L)
done(False,0,35)

start('FF_MASTER')
edge('d')
edge('clk',True,36,4)
edge('clkb',False,36,4)
tristate('d','x','clkb','clk',H,H)
inv('x','y')
inv('y','fb',550)
tg('fb','x','clk','clkb',550)
cap('x',2,H)
cap('fb',2,H)
cap('y',4,L)
done(True,55,95)

start('LEVEL_KEEPER')
inv('y','b',650)
mos('p','y','b','v',500)
mos('n','y','0','0',1000)
cap('y',3,H)
cap('b',2,L)
done(True,90,ua=25)

start('SRAM6T')
for q,b,x in [('y','yb',H),('yb','y',L)]:
    mos('n',q,b,'0',1100)
    mos('p',q,b,'v',850)
    mos('n',q,'0','v',550)
    cap(q,1.4,x)
done(True,0,'inf',diff=True)

start('BUS_HOLD')
inv('y','b',900)
inv('b','y',260)
cap('y',7,L)
cap('b',1.5,H)
done(False,0,'inf')
assert len(NAMES)==30
