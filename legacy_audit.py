"""Fail closed before calibration. Two readers of the fixed, flat corpus.
The original solver's first operation is System(c), independent of thresholds.
No model file is required to reproduce these particular refusals.
"""
import csv, hashlib, json, sys
from pathlib import Path
from net import Circuit, Q, fixed, require
from measure import inputs, tags, timed, now
from solve import solve
from physics import System

# Independent structural test of the actual SPICE lines. All 30 have the
# same two DC nodes. Identify one irreducible offending MOS per deck.
def flat(sp):
    statements=[s.lower().split() for s in sp.read_text().splitlines() if s.strip()]
    require(all(w[0][0] in '*mrciv' or w==['.end'] for w in statements),'flat corpus only')
    dc=['0']+[w[1] for w in statements if w[0][0]=='v' and len(w)==4 and w[2:]==['0','1']]
    require(dc==['0','v'],'unexpected DC pins')
    return {w[0]:w[1:] for w in statements if w[0][0]=='m'}

def attempt(c,nominal):
    c.law='legacy'
    # Make use of any threshold impossible, even if a preflight changes.
    del c.claims
    if nominal:
        for k,(a,b) in c.ranges.items():
            c.ranges[k]=fixed(Q(27) if k=='T' else c.parts['c'][k][1] if k in c.parts['c'] else (a+b)/2)
        c.budget=[Q(0)]*len(c.nodes)
    try:
        if nominal: System(c)
        else: solve(c)
    except ValueError as e:
        require(str(e) in ('legacy needs fixed G,S,B','legacy geometry, rail or temperature'),str(e))
        return str(e)
    raise ValueError('preflight changed, must calibrate before proceeding')

def audit():
    rows=[]
    for tag in tags():
        sp,spec=inputs(tag)
        mos=flat(sp)
        c=Circuit(sp,spec)
        require(set(c.dc)=={'0','v'} and list(c.parts['m'])==list(mos),'parser disagreement')
        moving=[]; badsrc=[]; geom=[]; badrail=[]; wit=[]
        for k,(d,g,s,b,p,w,l) in mos.items():
            (dd,gg,ss,bb),(pol,W,L)=c.parts['m'][k]
            require((d,g,s,b)==(dd,gg,ss,bb) and p==('n' if pol==1 else 'p')
                    and w=='w='+str(int(W*10**9))+'n' and l=='l='+str(int(L*10**9))+'n','MOS mismatch')
            require(d in c.nodes and b==('0' if p=='n' else 'v'),'terminal')
            if g not in ('0','v'): moving.append(k)
            if s not in ('0','v'): badsrc.append(k)
            if s!=b: badrail.append(k)
            if W!=Q(1,10**6) or L!=Q(45,10**9): geom.append(k)
            if g not in ('0','v') or s!=b: wit.append(k)
        require(wit and len(geom)==len(mos),'missing witness')
        k=wit[0]; d,g,s,b,p,w,l=mos[k]
        nom=attempt(c,True)
        rng=attempt(Circuit(sp,spec),False)
        rows.append(dict(cell=tag,mos=len(mos),wrong_size=len(geom),nonDC_G=len(moving),
                    nonDC_S=len(badsrc),S_not_B=len(badrail),bad_wiring=len(wit),
                    witness=k,D=d,G=g,S=s,B=b,nominal=nom,range_check=rng))
    return rows

def lean(rows):
    entries=',\n  '.join('⟨"'+r['cell']+'","'+r['witness']+'","'+r['D']+'","'+r['G']+'","'+r['S']+'","'+r['B']+'"⟩' for r in rows)
    return '''-- One physical MOS per deck, copied by legacy_audit.py from the hashed inputs.
-- 0 and v are the only DC nodes. The weaker test even allows a channel swap.
namespace Legacy
structure Pin where
  cell : String
  mos : String
  d : String
  g : String
  s : String
  b : String

def necessary (p : Pin) : Bool :=
  (p.g == "0" || p.g == "v") && (p.s == p.b || p.d == p.b)

def witnesses : List Pin := [
  '''+entries+''']

set_option maxHeartbeats 4000000 in
theorem distinct : (witnesses.map Pin.cell).Nodup := by decide +kernel

theorem audit : witnesses.length = 30 ∧
    witnesses.all (fun p => !necessary p) = true := by decide +kernel

theorem refuses {p : Pin} (hp : p ∈ witnesses) {A : Type} (resized : A → Prop)
    (required : ∀ x, resized x → necessary p = true) : ¬∃ x, resized x := by
  intro h
  obtain ⟨x,hx⟩ := h
  have bad := (List.all_eq_true.mp audit.2) p hp
  simp [required x hx] at bad

#print axioms distinct
#print axioms audit
#print axioms refuses
end Legacy
'''

if __name__=='__main__':
    start=now()
    for line in Path('FROZEN.sha256').read_text().splitlines():
        h,name=line.split()
        require(hashlib.sha256(Path(name).read_bytes()).hexdigest()==h,'changed input')
    rows,cost=timed(audit)
    require(len(rows)==30,'missing inputs')
    import io
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n'); w.writeheader(); w.writerows(rows)
    for path,expected in [('next/legacy.csv',f.getvalue()),('proof/Legacy.lean',lean(rows))]:
        if '--emit' in sys.argv: Path(path).write_text(expected)
        else: require(Path(path).read_text()==expected,path)
    print(start,len(rows),'REFUSED at nominal, same count in original ranges.')
    for field in list(rows[0])[1:7]:
        print(field,sum(r[field]>0 for r in rows),'decks',sum(r[field] for r in rows),'devices')
    print('Combined read, two preflights and independent checks',cost)
