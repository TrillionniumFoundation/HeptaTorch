"""Replay every selected Linear wire population and the unchanged comparisons."""
import json
from pathlib import Path

def run(S,originals,out,config,execute):
    v5=out/'v5-originals';data=S.checkpoint(originals/'history/v5-capture-checkpoint.json',v5)
    assert data['sessions']==46 and len(data['rows'])==355
    v5_root=v5/'HeptaTorch-linear-f64-successor-v5/execution-v5'
    groups=[]
    for row in config['f64_populations']:
        root=v5_root if row['kind']=='v5' else originals
        actual=root/row['actual'];profile=root/row['profile'];bindings=root/row['bindings']
        assert S.pin((actual/'report.json').read_bytes())==row['report_pin']
        assert S.pin(profile.read_bytes())==row['profile_pin']
        groups.append({'name':row['name'],'actual':str(actual),'profile':str(profile),'bindings':str(bindings),
                       'report_pin':row['report_pin'],'profile_pin':row['profile_pin'],'frames':row['frames']})
    S.put(out/'f64-groups.json',S.encode({'schema':'heptatorch.linear.recorded-populations.v1','populations':groups}))
    execute('all-recorded-F64-Linear-populations',S.python(originals/'readers/replay_f64_v1.py',
        '--root',originals/'f64','--groups',out/'f64-groups.json','--output',out/'f64-replay'))
    replay=json.loads((out/'f64-replay/report.json').read_bytes())
    assert replay['sessions']==46*len(groups) and replay['frames']==sum(r['frames'] for r in groups)
    failures=[]
    for row,group in zip(config['f64_populations'],groups):
        destination=out/'comparisons'/row['name']
        execute('compare-'+row['name'],S.python(originals/'f64/source/compare_v1.py',
            '--native',Path(group['actual'])/'report.json','--reference',originals/'f64/reference-v1/report.json',
            '--plan',originals/'f64/plans/frozen-plan-v1.json','--output',destination),0 if row['passed']==46 else 1)
        result=json.loads((destination/'report.json').read_bytes())
        root=v5_root if row['kind']=='v5' else originals;saved=json.loads((root/row['comparison']).read_bytes())
        assert S.semantic(result)==S.semantic(saved) and result['cases']==46 and result['passed']==row['passed']
        if row['passed']!=46:failures.append({'name':row['name'],'passed':row['passed'],'failed':46-row['passed']})
    assert config['f64_populations'][-1]['passed']==46
    f32=originals/'post-reset';profile=f32/'profile.json';actual=f32/'f32-native44'
    group={'name':'post-reset-v6-f32-44','actual':str(actual),'profile':str(profile),
           'bindings':str(f32/'frozen-client-v4/heptatorch'),'frames':3125,
           'profile_pin':S.pin(profile.read_bytes()),'report_pin':S.pin((actual/'report.json').read_bytes())}
    S.put(out/'f32-groups.json',S.encode({'schema':'heptatorch.linear.recorded-populations.v1','populations':[group]}))
    execute('complete-F32-44-records',S.python(originals/'f32-inputs/source/replay_linear_v1.py',
        '--root',originals/'f32-inputs','--groups',out/'f32-groups.json','--output',out/'f32-replay'))
    execute('strict-F32-42-comparison',S.python(originals/'f32-inputs/source/compare_v1.py','--native',actual/'report.json',
        '--reference',originals/'f32-inputs/reference-v1/report.json','--plan',originals/'f32-inputs/plans/frozen-plan-v1.json',
        '--output',out/'f32-comparison'))
    comparison=json.loads((out/'f32-comparison/report.json').read_bytes())
    assert comparison['passed']==42 and comparison['failed']==0
    assert S.semantic(comparison)==S.semantic(json.loads((f32/'f32-compare44/report.json').read_bytes()))
    assert all(x['status']=='PASS' for x in comparison['separate_F64_scope_diagnostics'])
    replay32=json.loads((out/'f32-replay/report.json').read_bytes())
    assert replay32['sessions']==44 and replay32['frames']==3125
    return {'F64_Linear_cases':46,'F64_Linear_failed':0,'F32_Linear_cases':42,'F32_Linear_failed':0,
            'separate_F64_scope_diagnostics':2,'historical_F64_failures_reproduced':failures,
            'all_F64_recorded_sessions':replay['sessions'],'all_F64_recorded_frames':replay['frames'],
            'F32_recorded_sessions':44,'F32_recorded_frames':3125}
