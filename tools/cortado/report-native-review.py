"""Summarize the bounded Cortado native action/cold-reload/render-timing logs.
Reads local evidence only; never launches a game or changes its state.
"""
from pathlib import Path
import argparse
import json
import statistics
import tempfile


def events(text):
    return [line.split('CORTADO_REVIEW\t',1)[1].split('\t')
            for line in text.splitlines() if 'CORTADO_REVIEW\t' in line]


def summarize(work):
    actions=json.loads((work/'interaction-results.json').read_text())
    assert actions['passed'] and len(actions['editions'])==3
    current=events((work/'final-console.txt').read_text())
    ready=next(e for e in current if e[:2]==['READY_Nightcap','Base.Cortado65Nightcap'])
    assert 'open=true' in ready, 'Cold restart lost the saved open door'
    assert any(e[:2]==['NATIVE_CLOSE','Base.Cortado65Nightcap'] and 'open=false' in e for e in current), 'Normal close after reload failed'
    assert not any(e[0] in ('PERF_INTERRUPTED','ASSERT_FAIL','AUTO_ERROR','START_ERROR') for e in current)
    assert any(e[0]=='PERF_COMPLETE' for e in current), 'Incomplete benchmark'
    configs=[e for e in current if e[0]=='PERF_CONFIG']
    assert len(configs)==12 and all(e[1:]==configs[0][1:] for e in configs), 'Benchmark settings changed'
    assert configs[0][1:]==['1280','800','zoom=2','warmup_ms=10000','sample_ms=20000','speed=1']
    runs={}
    for e in current:
        if e[0]!='PERF_RESULT':continue
        count,rep,mode=int(e[1]),int(e[2]),e[3]
        metrics={k:float(v) for k,v in (part.split('=') for part in e[4:])}
        assert metrics['n']>50 and 0<metrics['mean_ms']<=metrics['max']<=1000
        assert 0<metrics['p50']<=metrics['p95']<=metrics['p99']<=metrics['max']
        assert (count,rep,mode) not in runs, 'Repeated performance run'
        runs[count,rep,mode]=metrics
    expected={(n,r,m) for n in (1,3) for r in (1,2,3) for m in ('Reference','Candidate')}
    assert set(runs)==expected, 'Missing paired samples'
    summary=[]
    for n in (1,3):
        record={'vehicles':n}
        for mode in ('Reference','Candidate'):
            data=[runs[n,r,mode] for r in (1,2,3)]
            record[mode]={'median_run_mean_ms':statistics.median(d['mean_ms'] for d in data),
                          'run_p95_ms':[d['p95'] for d in data],
                          'run_p99_ms':[d['p99'] for d in data],
                          'samples':sum(int(d['n']) for d in data)}
        record['paired_mean_delta_percent']=[(runs[n,r,'Candidate']['mean_ms']/runs[n,r,'Reference']['mean_ms']-1)*100 for r in (1,2,3)]
        summary.append(record)
    result={'interactions':actions,'cold_reload_open_and_normal_close':True,'timing_completed':True,
            'settings':configs[0][1:],'summary':summary,
            'runs':[dict(vehicles=n,rep=r,mode=m,**metrics) for (n,r,m),metrics in runs.items()],
            'scope':'OnRenderTick wall intervals at a 60 FPS cap; matched scene only, no GPU timing or general performance certification'}
    desktop=work/'desktop-state.json'
    if desktop.exists():result['desktop_state']=json.loads(desktop.read_text())
    cleanup=work/'cleanup.json'
    if cleanup.exists():
        closure=json.loads(cleanup.read_text())
        assert all(closure[key] for key in ('normal_exit','temporary_helpers_removed','reference_assets_removed',
            'enabled_lists_unchanged','preferences_exact_backup','latest_save_exact_backup'))
        assert closure['payload_checksum_parity']=={'common':True,'42':True}
        result['cleanup']=closure
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--negative-controls',action='store_true')
    args=parser.parse_args();work=args.directory;result=summarize(work)
    if args.negative_controls:
        text=(work/'final-console.txt').read_text()
        controls={
            'incomplete benchmark': '\n'.join(l for l in text.splitlines() if 'CORTADO_REVIEW\tPERF_COMPLETE' not in l),
            'missing reference/candidate pair': '\n'.join(l for l in text.splitlines() if 'PERF_RESULT\t3\t3\tCandidate' not in l),
            'lost saved open door': text.replace('READY_Nightcap\tBase.Cortado65Nightcap\topen=true','READY_Nightcap\tBase.Cortado65Nightcap\topen=false'),
        }
        result['negative_controls']=[]
        with tempfile.TemporaryDirectory(prefix='cortado-log-controls-') as directory:
            test=Path(directory)
            (test/'interaction-results.json').write_bytes((work/'interaction-results.json').read_bytes())
            for label,broken in controls.items():
                (test/'final-console.txt').write_text(broken)
                try:summarize(test)
                except AssertionError:result['negative_controls'].append(label+' rejected')
                else:raise AssertionError('Invalid evidence accepted: '+label)
    (work/'native-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
