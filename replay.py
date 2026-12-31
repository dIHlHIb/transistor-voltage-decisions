"""Offline acceptance test for the entire release. Python 3.11+, no dependencies."""
import csv
import os
import re
from pathlib import Path
from alpha30 import digest
from verify30 import cases, probability
from tables import decisions, sampling

def integrity():
    paths=set()
    for line in Path('SHA256SUMS').read_text().splitlines():
        expected,name=line.split('  ',1)
        p=Path(name)
        assert not p.is_absolute() and '..' not in p.parts and not p.is_symlink()
        assert p not in paths and digest(p)==expected, name
        paths.add(p)
    # Check completeness for the fixed release inputs. Ignore local build outputs.
    for directory in ('cells','data','next','proof','review'):
        for p in Path(directory).rglob('*'):
            if p.is_file() and p.suffix not in ('.olean','.ilean','.pyc'):
                assert p in paths, p
    for name in ('README.md','LICENSE','RESULTS.md','results.csv','sampling.csv','FROZEN.sha256',
                 'replay.py','verify30.py','verifycuts.py','alpha30.py','tables.py'):
        assert Path(name) in paths,name
    print(len(paths),'file hashes OK',flush=True)

def wiring(results):
    # Necessary conditions only. Compare to both the saved audit and its Lean witnesses.
    with Path('next/legacy.csv').open() as f: records=list(csv.DictReader(f))
    pins=re.findall(r'⟨"([^"]+)","([^"]+)","([^"]+)","([^"]+)","([^"]+)","([^"]+)"⟩',
                    Path('proof/Legacy.lean').read_text())
    count=moving=0
    for (d,*_),rec,witness in zip(results,records,pins,strict=True):
        mos={}
        for line in Path('cells',d.tag+'.sp').read_text().lower().splitlines():
            if not line.startswith('m'): continue
            key,a,g,b,body,typ,width,length=line.split()
            assert length=='l=100n' and key not in mos
            mos[key]=(a,g,b,body)
        moving_g={k for k,(a,g,b,h) in mos.items() if g not in ('0','v')}
        moving_s={k for k,(a,g,b,h) in mos.items() if b not in ('0','v')}
        wrong_s={k for k,(a,g,b,h) in mos.items() if b!=h}
        for key,items in [('mos',mos),('wrong_size',mos),('nonDC_G',moving_g),
                          ('nonDC_S',moving_s),('S_not_B',wrong_s),('bad_wiring',wrong_s|moving_g)]:
            assert int(rec[key])==len(items)
        assert rec['cell']==d.tag
        part=rec['witness']
        a,g,b,h=mos[part]
        assert witness==(d.tag,part,a,g,b,h)==tuple(rec[k] for k in ('cell','witness','D','G','S','B'))
        assert part in moving_g or (a!=h and b!=h)
        count+=len(mos)
        moving+=bool(moving_g)
    assert (len(pins),count,moving)==(30,182,28)
    print('45 nm adapter: 30 wiring obstructions, 182 length mismatches, 0 voltage decisions')

def main():
    os.chdir(Path(__file__).resolve().parent)
    integrity()
    results=cases()
    for name,body in decisions(results).items():
        assert Path(name).read_text()==body,name
    assert Path('sampling.csv').read_text()==sampling(Path('data'))
    wiring(results)
    probability()
    print('PASS  30/30 alpha claims decided  |  23 proved  |  7 refuted  |  0 open')

if __name__=='__main__': main()
