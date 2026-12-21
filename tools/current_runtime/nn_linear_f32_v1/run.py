"""Restore and reproduce the bounded F32 Linear implementation and records."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
SOURCE={'bytes':12227040,'sha256':'0bbd358364a455984d73e8300c478c696668fd368a6cc52eabf7ec93ce9d10fe'}
IMAGE={'bytes':14155776,'sha256':'b35e31bdbf4565daacf25f12adac6951fb312128dd7a211892f782df4878867b'}
BASIS={'bytes':12209103,'sha256':'7a0cdc0214b34de98621567605010a518e9e48d48e27f85983082b13e3b7313d'}


def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def physical(path):
    s=path.lstat();assert path.is_file() and not path.is_symlink()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def semantic(report):return {k:v for k,v in report.items() if k not in ('inputs_before','inputs_after')}


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--cold',action='store_true',help='Run one complete original-limit native cold build.')
    ap.add_argument('--native',action='store_true',help='With --cold or --image, run the fixed 42+2 native population.')
    ap.add_argument('--image',type=Path,help='An existing exact final native image; never substitutes a different build.')
    a=ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert not (a.cold and a.image is not None)
    assert not a.native or a.cold or a.image is not None
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((HERE/'manifest.json').read_bytes())
    files=manifest['files'];assert len({r['path'] for r in files})==len(files)
    assert {p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}=={r['path'] for r in files}|{'manifest.json'}
    public={}
    for row in files:
        path=HERE/row['path'];before=physical(path);raw=path.read_bytes()
        assert physical(path)==before and pin(raw)=={k:row[k] for k in ('bytes','sha256')}
        assert path.stat().st_mode&0o777==row['mode'];public[str(path)]={'pin':pin(raw),'physical':before}
    public[str(HERE/'manifest.json')]={'pin':pin((HERE/'manifest.json').read_bytes()),'physical':physical(HERE/'manifest.json')}
    originals=out/'originals'
    recovery=load('linear_capsule_recovery',HERE/'recover.py').recover(HERE,originals)
    put(out/'recovery.json',encode(recovery))
    stable={str(p):{'pin':pin(p.read_bytes()),'physical':physical(p)} for p in originals.rglob('*') if p.is_file()}
    work=originals/'work';basis=originals/'basis';commands=[]
    def python(script,*args):return [sys.executable,'-I','-S','-B',str(script),*map(str,args)]
    def execute(label,argv,expected=0,timeout=300):
        control=out/'processes'/label
        invocation=python(work/'source/supervise.py','--control',control,'--timeout',str(timeout),'--',*argv)
        process=subprocess.run(invocation,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        put(out/'driver-streams'/(label+'.stdout.bin'),process.stdout)
        put(out/'driver-streams'/(label+'.stderr.bin'),process.stderr)
        terminal=json.loads((control/'terminal.json').read_bytes())
        assert process.returncode==terminal['exit_code']==expected,(label,terminal,process.stderr)
        assert terminal['process_stopped'] and not terminal['timed_out'] and terminal['stdout_eof'] and terminal['stderr_eof']
        assert terminal['stderr']['bytes']==0 and not process.stderr
        assert pin((control/'stdout.bin').read_bytes())==terminal['stdout']
        assert pin((control/'stderr.bin').read_bytes())==terminal['stderr']
        commands.append({'label':label,'argv':invocation,'expected_exit':expected,'terminal':terminal})
        put(out/('commands-through-'+label+'.json'),encode(commands))

    # Both changed client files are reproduced through their complete old/new edits.
    delta=json.loads((work/'delta-v3/report.json').read_bytes())
    before=(work/'baseline/bindings/python/heptatorch/nn.py').read_bytes()
    current=before.decode()
    for edit in delta['nn_edits']:
        assert current.count(edit['old'])==1;current=current.replace(edit['old'],edit['new'],1)
    nn=current.encode();assert nn==(work/'candidate-v3/bindings/python/heptatorch/nn.py').read_bytes()==(HERE/'source/nn.py').read_bytes()
    for edit in reversed(delta['nn_edits']):
        assert current.count(edit['new'])==1;current=current.replace(edit['new'],edit['old'],1)
    assert current.encode()==before
    classes=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)}
    old_classes=classes(before);new_classes=classes(nn)
    assert len(old_classes)==12 and new_classes.keys()==old_classes.keys()|{'Linear'}
    assert all(new_classes[k]==v for k,v in old_classes.items())
    previous=(work/'baseline/bindings/python/heptatorch/_functional.py').read_bytes()
    functional=previous+delta['functional_suffix'].encode()
    assert functional==(work/'candidate-v3/bindings/python/heptatorch/_functional.py').read_bytes()==(HERE/'source/_functional.py').read_bytes()
    for row in delta['files']:
        old=(work/'baseline/bindings/python/heptatorch'/row['name']).read_bytes()
        new=(work/'candidate-v3/bindings/python/heptatorch'/row['name']).read_bytes()
        assert pin(old)==row['before'] and pin(new)==row['after']
        if not row['changed']:assert old==new

    # Reconstruct the complete native program; untouched bodies remain equal.
    raw=(basis/'candidate/tools/current_runtime/source/runtime.hepta').read_bytes();assert pin(raw)==BASIS
    G=load('linear_complete_function_parser',work/'source/generate_native_delta_v3.py')
    bodies=G.functions(raw);assert len(bodies)==3804
    changes=json.loads((work/'native-delta-v5/report.json').read_bytes())
    assert changes['basis']==BASIS and changes['actual']==SOURCE and len(changes['changed'])==4
    reconstructed=raw;modified={}
    for row in changes['changed']:
        name=row['name'];old=(work/'native-delta-v5/before'/(name+'.hepta')).read_bytes()
        new=(work/'native-delta-v5/after'/(name+'.hepta')).read_bytes()
        assert old==bodies[name] and pin(old)==row['before'] and pin(new)==row['after']
        assert reconstructed.count(old)==1;reconstructed=reconstructed.replace(old,new,1)
        modified[name]={'before_sha256':row['before']['sha256'],'path':str(work/'native-delta-v5/after'/(name+'.hepta')),'sha256':row['after']['sha256']}
    assert pin(reconstructed)==SOURCE
    parsed=G.functions(reconstructed);assert parsed.keys()==bodies.keys()
    assert all(parsed[n]==body for n,body in bodies.items() if n not in modified)
    inverse=reconstructed
    for row in reversed(changes['changed']):
        name=row['name'];assert inverse.count(parsed[name])==1;inverse=inverse.replace(parsed[name],bodies[name],1)
    assert inverse==raw
    for name in ('gradient_accumulate','history_accumulate_source'):assert parsed[name]==bodies[name]
    request={'basis_runtime_sha256':BASIS['sha256'],'name':'component-dag-fused-v5','moves':[],'added':{},'modified':modified}
    old_request=json.loads((work/'plans/native-fused-request-v5.json').read_bytes())
    request_inverse=json.loads(json.dumps(request))
    for name in modified:request_inverse['modified'][name]['path']=old_request['modified'][name]['path']
    assert encode(request_inverse)==(work/'plans/native-fused-request-v5.json').read_bytes()
    put(out/'native-request.json',encode(request))
    materialized=out/'materialized'
    execute('complete-31-unit-source-reconstruction',python(work/'source/materialize_native_fused_v1.py',
        '--basis',basis/'candidate','--toolchain',basis/'toolchain','--request',out/'native-request.json','--output',materialized))
    summary=json.loads((materialized/'report.json').read_bytes())
    assert summary['runtime']==SOURCE and summary['functions']==3804 and summary['external_calls']==32247
    assert len(summary['limits'])==14 and summary['whole_manifest_inverse'] and summary['whole_runtime_inverse']
    assert summary['whole_unit_inverse'] and summary['call_graph_acyclic'] and summary['all_inputs_unchanged']
    products=json.loads((originals/'final-source-products.json').read_bytes())
    source_root=materialized/'candidate/tools/current_runtime/source'
    assert len(products)==33
    for row in products:
        path=source_root/row['path'];assert pin(path.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
        assert path.stat().st_mode&0o777==row['mode']

    # A new physical replay consumes all old successes and failures unchanged.
    execute('six-complete-Linear-record-populations',python(work/'source/replay_linear_v1.py',
        '--root',work,'--groups',work/'plans/record-populations-v3.json','--output',out/'linear-record-replay'))
    replay=json.loads((out/'linear-record-replay/report.json').read_bytes())
    old_replay=json.loads((work/'record-replay-v3/report.json').read_bytes())
    for key in ('status','groups','sessions','frames'):assert replay[key]==old_replay[key]
    assert replay['sessions']==264 and replay['frames']==17283
    populations=[('native-current-v1','comparison-v1',25),('native-current-v2','comparison-v2',26),
        ('native-fused-v1','fused-comparison-v1',41),('native-fused-v2','fused-comparison-v2',25),
        ('native-fused-v3','fused-comparison-v3',41),('native-fused-v4','fused-comparison-v4',42)]
    failures=[]
    for capture,original_comparison,passed in populations:
        target=out/'comparisons'/capture
        execute('compare-'+capture,python(work/'source/compare_v1.py','--native',work/capture/'report.json',
            '--reference',work/'reference-v1/report.json','--plan',work/'plans/frozen-plan-v1.json','--output',target),0 if passed==42 else 1)
        result=json.loads((target/'report.json').read_bytes());saved=json.loads((work/original_comparison/'report.json').read_bytes())
        assert semantic(result)==semantic(saved) and result['passed']==passed and result['cases']==42
        assert result['inputs_before']==result['inputs_after']
        if passed!=42:failures.append({'capture':capture,'passed':passed,'failed':42-passed})
    final=json.loads((out/'comparisons/native-fused-v4/report.json').read_bytes())
    assert final['status']=='PASS' and final['comparison_nodes']==6202 and final['failed']==0
    assert len(final['separate_F64_scope_diagnostics'])==2 and all(r['status']=='FAIL' for r in final['separate_F64_scope_diagnostics'])
    execute('complete-14-legacy-Tensor-records',python(work/'source/replay_legacy_v1.py','--root',work,'--output',out/'legacy-record-replay'))
    legacy=json.loads((out/'legacy-record-replay/report.json').read_bytes())
    assert legacy['api_cases']==177 and legacy['sessions']==14 and legacy['frames']==1628
    for name in ('module-assignment','parameter-containers'):
        target=out/'legacy-comparisons'/name
        execute('legacy-'+name,python(work/'legacy-regressions-v1'/name/'source/compare_torch_v2.py',
            '--root',work/'legacy-regressions-v1'/name,'--output',target))
        assert (target/'report.json').read_bytes()==(work/'legacy-regressions-v1'/name/'comparison/report.json').read_bytes()

    # Optional execution is a new identity, never inherited from saved receipts.
    new_cold=None;new_native=None;image=a.image.resolve(strict=True) if a.image else None
    if a.cold:
        cold=out/'cold/native'
        execute('new-original-limit-cold',python(work/'source/cold_driver_v1.py','--materialized',materialized,
            '--output',cold,'--control',out/'cold/control'),timeout=1200)
        execute('new-cold-complete-66-product-reader',python(work/'review/product-reader-v5/after.py','--native',cold,'--output',out/'cold/product-readback'))
        new_cold=json.loads((out/'cold/product-readback/report.json').read_bytes());assert new_cold['product_count']==66
        image=cold/'heptatorch'
    if a.native:
        assert pin(image.read_bytes())==IMAGE
        image_before=physical(image)
        execute('new-native-profile',python(work/'source/bind_native_profile_v1.py','--root',work,
            '--native',image.parent,'--source-report',materialized/'report.json',
            '--profile',out/'new-native-profile.json','--receipt',out/'new-native-profile-inverse.json'))
        execute('new-frozen-42-plus-2-native',python(work/'source/capture_native_v1.py',
            '--bindings',work/'candidate-v3/bindings/python/heptatorch','--image',image,
            '--probe',work/'source/probe_v1.py','--plan',work/'plans/frozen-plan-v1.json',
            '--profile',out/'new-native-profile.json','--output',out/'new-native'))
        execute('new-native-exact-42-comparison',python(work/'source/compare_v1.py','--native',out/'new-native/report.json',
            '--reference',work/'reference-v1/report.json','--plan',work/'plans/frozen-plan-v1.json','--output',out/'new-native-comparison'))
        new_native=json.loads((out/'new-native-comparison/report.json').read_bytes())
        assert new_native['passed']==42 and new_native['failed']==0 and physical(image)==image_before
    for mapping in (public,stable):
        for name,row in mapping.items():
            path=Path(name);assert physical(path)==row['physical'] and pin(path.read_bytes())==row['pin']
    report={'status':'PASS_BOUNDED_F32_LINEAR_PUBLIC_REPRODUCTION','source':SOURCE,'image':IMAGE,
        'recovery':{'originals':recovery['originals'],'original_bytes':recovery['original_bytes']},
        'source_functions':3804,'source_units':31,'source_external_calls':32247,'all_14_original_limits':True,
        'changed_native_bodies':4,'unchanged_native_bodies':3800,'old12_client_classes_AST_unchanged':True,
        'F32_cases':42,'F32_comparison_nodes':6202,'F32_failed':0,'separate_F64_diagnostics_failed':2,
        'historical_Linear_failures_preserved':failures,'recorded_native_sessions':278,'recorded_frames':18911,
        'legacy_API_cases':177,'legacy_Tensor_cases':14,'legacy_comparisons':15644,
        'original_reference_recaptured':False,'all_originals_and_public_files_physically_stable':True,
        'new_cold_product_readback':new_cold,'new_native_comparison':new_native,'commands':commands,
        'complete_historical_cold_objects_embedded':False,'historical_cold_objects_sealed_separately':True,
        'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'full_rewrite_complete':False}
    put(out/'report.json',encode(report))
    print(json.dumps({k:report[k] for k in ('status','recovery','F32_cases','F32_failed','separate_F64_diagnostics_failed','recorded_native_sessions','recorded_frames')}))


if __name__=='__main__':main()
