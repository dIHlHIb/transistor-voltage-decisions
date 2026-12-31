"""Render the decisions from exact replay, and recount the saved sampling batches."""
import csv, io, json, math, sys
from pathlib import Path
from alpha30 import Deck, F
from verify30 import MODES, cases

def as_csv(records):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
    w.writeheader()
    for r in records:
        w.writerow({k:float(v) if isinstance(v,F) else v for k,v in r.items()})
    return f.getvalue()

def decisions(results):
    md=['# All 30 voltage decisions', '',
        '**23 proved, 7 refuted, 0 open.** Each row concerns one [scenario](PLAN.md) under the [square law](METHOD.md). Select a cell for its circuit, a requirement for its input ranges, or a verdict for the certificate.', '',
        'For a proof, the margin is a lower bound on clearance throughout the closed window. For a refutation, it is a lower bound on the violation at the listed witness time. All margins are rounded down. The time column reports the tightest checked bound, with 0 denoting a stationary bound on an infinite hold.', '',
        '| Cell | Required (V) | Window (ps) | Decision | Margin (mV) | Time (ps) | Method |',
        '|---|---|---:|---|---:|---:|---|']
    records=[]
    for d,runs,outcome,path,margin,at in results:
        row={'cell':d.tag}
        for mode in MODES:
            for field in ('verdict','seconds','cpu_s','footprint_MiB','maxrss_MiB','detail'):
                row[mode+'_'+field]=runs.get(mode,{}).get(field,'')
        primary=[m for key,m in runs.items() if key in MODES]
        before=next((m['verdict'] for m in primary if m['verdict']!='UNDECIDED'),'UNDECIDED')
        last=runs.get('charge',{})
        timed=primary.copy()
        row['before_charge']=before
        row['charge_verdict']=last.get('verdict','')
        for phase in ('proposal','check'):
            if last: timed.append(last[phase])
            for k in ('seconds','cpu_s','footprint_MiB','maxrss_MiB'):
                row[f'charge_{phase}_{k}']=last.get(phase,{}).get(k,'')
        method='charge' if last else path.parent.name
        row.update(states=len(d.nodes),mos=len(d.devices),final=outcome,certificate=str(path),
                   method=method,margin_V=str(margin),at_ps=str(at),
                   wall_sum_s=round(float(sum(m['seconds'] for m in timed)),6),
                   peak_MiB=max(m['footprint_MiB'] or m['maxrss_MiB'] for m in timed))
        records.append(row)
        kind,*_,target,lo,hi=d.test
        expression={'below':'y <','above':'y >','order':'y − yb >'}[kind]+f' {float(target):g}'
        window='0–∞' if hi=='inf' else str(lo) if lo==hi else f'{lo}–{hi}'
        m=margin*10**9//1
        slack=f'{m//10**6}.{m%10**6:06d}'
        md.append(f'| [{d.tag}](cells/{d.tag}.sp) | [{expression}](cells/{d.tag}.json) | {window} | [{outcome}]({path}) | {slack} | {at} | {method} |')
    md+=['','## What changed','',
         '| Cumulative stage | Proved | Refuted | Open |',
         '|---|---:|---:|---:|']
    for label,modes in [('Original search',MODES[:1]),('Finer grids, damping and witness search',MODES[:3]),
                        ('First splits',MODES[:4]),('Deeper splits',MODES[:5]),
                        ('Targeted splits',MODES),('Charge sums',(*MODES,'charge'))]:
        counts=[sum(any(r[k+'_verdict']==v for k in modes) for r in records)
                for v in ('PROVED','REFUTED')]
        md.append(f'| {label} | {counts[0]} | {counts[1]} | {len(records)-sum(counts)} |')
    md+=['',
        'The [search history](results.csv) includes unsuccessful attempts and duplicate successes. The table uses the first success in column order. Five cases succeeded on both retry and relax. Early inconclusive bounds say nothing about electrical failure. See the [six search stages](METHOD.md) and the [charge comparison](next/ARGUMENT.md).','',
        'The CSV gives exact margins in V, time in ps, elapsed and CPU seconds, and peak memory in MiB. The elapsed sum includes every recorded attempt. The first six stages include parsing, search, serialization and acceptance. The charge columns separate proposal and check, excluding input setup. They do not include the final independent replay. Timing and lifetime peak physical footprint come from the original runs on a shared machine.','',
        '[Sampling comparison](SAMPLING.md) · [Scope and offline replay](README.md)']
    return {'results.csv':as_csv(records),'RESULTS.md':'\n'.join(md)+'\n'}

def sampling(root):
    records=[]
    for tag,expected in zip(('01_INV_X1','03_NAND2','06_NOR2','17_MUX2','28_LEVEL_KEEPER','01_conditional'),
                            (2,70,1067,232,687,1024),strict=True):
        conditional=tag=='01_conditional'
        folder=root/('rare' if conditional else 'mc')
        d=Deck('01_INV_X1',folder/'corner.json') if conditional else Deck(tag)
        kind,out,limit,lo,hi=d.test
        assert lo==hi==90 and not any(d.budget.values())
        f=folder/(tag+'.json')
        rec=json.loads(f.read_bytes())
        rk=json.loads((root/'rk4'/f.name).read_bytes())
        assert rec['tag']==tag and rec['binding']==d.binding
        assert rec['seed']==(20261231 if conditional else 123100+int(tag[:2]))
        assert not rec['changed'] and not rk['changed']
        m=[]
        with f.with_suffix('.csv').open() as stream:
            for i,row in enumerate(csv.DictReader(stream)):
                v=float(row['y_V'])
                margin=float(row['margin_V'])
                assert math.isfinite(v) and int(row['draw'])==i
                assert (v-float(limit))*(1 if kind=='above' else -1)==margin
                m.append(margin)
        n=len(m)
        k=sum(x<=0 for x in m)
        assert n==rec['draws']==10000 and k==rec['failures']==rk['failures']==expected
        assert min(m)==rec['min_margin_V']==m[rec['worst']]
        fine=rec['fine_margin_V']
        ids=set(sorted(range(n),key=lambda i:abs(m[i]))[:20])|{rec['worst']}
        assert all((fine[str(i)]<=0)==(m[i]<=0) for i in ids)
        if not conditional: assert fine['witness']<0
        p=k/n
        z=1.959963984540054
        scale=1+z*z/n
        center=(p+z*z/(2*n))/scale
        half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/scale
        records.append(dict(tag=tag,n=n,failures=k,estimate=p,lo95=max(0,center-half),
                            hi95=min(1,center+half),min_sample_margin_mV=1000*min(m),
                            witness_margin_mV=1000*fine['witness'] if 'witness' in fine else '',
                            max_RK4_diff_uV=rk['max_dev_V']*1e6,max_fine_diff_uV=rec['max_shift_V']*1e6))
        print(tag,k,'failures in',n,'recorded draws')
    return as_csv(records)

if __name__=='__main__':
    # Generate tables in a working copy. The release replay checks them read-only.
    root=Path(sys.argv[1])
    cuts=Path(sys.argv[2]) if len(sys.argv)>2 else Path('next/a')
    files=decisions(cases(root,cuts,check_bands=(cuts==Path('next/a'))))
    files['sampling.csv']=sampling(root)
    for name,body in files.items(): Path(name).write_text(body)
