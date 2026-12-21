"""Recover and reproduce the finite, complete Module assignment increment."""
import argparse, hashlib, importlib.util, json, os, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
IMAGE={'bytes':14041088,'sha256':'a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2'}
FINAL_NN={'bytes':30557,'sha256':'2e8f2b73bfcfbf116f673058dd5a6536ac2e03ad0ff67bbd8e8cc7af698defb1'}

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(p):
    raw=p.read_bytes();s=p.stat()
    return {**pin(raw),'physical':[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]}
def save(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def copy(source,target):
    raw=source.read_bytes();save(target,raw);target.chmod(source.stat().st_mode&0o777)
    assert target.read_bytes()==raw
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def inverse(root,report_path,before_path,after_path):
    record=json.loads((root/report_path).read_bytes())
    before=(root/before_path).read_bytes();after=(root/after_path).read_bytes()
    assert pin(before)==record['before'] and pin(after)==record['after']
    current=before.decode()
    for e in record['edits']:
        assert current.count(e['old'])==e.get('count',1)
        current=current.replace(e['old'],e['new'])
    assert current.encode()==after
    for e in reversed(record['edits']):
        assert current.count(e['new'])==e.get('count',1)
        current=current.replace(e['new'],e['old'])
    assert current.encode()==before

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--image',type=Path,help='Optionally execute the same fixed native image on the 47 new cases.')
    a=ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((HERE/'manifest.json').read_bytes())
    listed={r['path'] for r in manifest['files']}
    assert len(listed)==len(manifest['files'])
    actual={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    assert actual==listed|{'manifest.json'}
    public={}
    for r in manifest['files']:
        p=HERE/r['path'];assert not p.is_symlink()
        assert pin(p.read_bytes())=={k:r[k] for k in ('bytes','sha256')}
        assert p.stat().st_mode&0o777==r['mode'];public[str(p)]=identity(p)
    public[str(HERE/'manifest.json')]=identity(HERE/'manifest.json')
    inverse(HERE,'source/recover-derivation.json','source/recover-before.py','recover.py')
    root=out/'originals';recovery=load('module_assignment_recovery',HERE/'recover.py').recover(HERE,root)
    save(out/'recovery.json',encode(recovery))
    originals=[p for p in root.rglob('*') if p.is_file()]
    before={str(p):identity(p) for p in originals}
    commands=[]
    def python(script,*args):return [sys.executable,'-I','-S','-B',str(script)]+list(map(str,args))
    def execute(label,command,expected=0):
        control=out/'processes'/label
        invocation=python(root/'source/supervise.py','--control',control,'--timeout','300','--',*command)
        result=subprocess.run(invocation,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        save(out/'driver-streams'/(label+'.stdout.bin'),result.stdout)
        save(out/'driver-streams'/(label+'.stderr.bin'),result.stderr)
        assert result.returncode==expected,(label,result.returncode,expected)
        terminal=json.loads((control/'terminal.json').read_bytes())
        assert terminal['exit_code']==expected and terminal['process_stopped'] and not terminal['timed_out']
        assert terminal['stdout_eof'] and terminal['stderr_eof'] and terminal['stderr']['bytes']==0
        assert not result.stderr and (control/'stderr.bin').read_bytes()==b''
        commands.append({'label':label,'expected_exit':expected,'terminal':terminal,'argv':invocation})
    execute('generic-assignment-whole-source-inverse',python(root/'source/materialize.py'))
    execute('exact-upstream-forward-placeholder',python(root/'source/materialize_v2.py'))
    inverse(root,'delta/report.json','delta/before/nn.py','delta/after/nn.py')
    inverse(root,'delta-v2/report.json','delta-v2/before/nn.py','delta-v2/after/nn.py')
    inverse(root,'review/capture-derivation.json','review/capture-before.py','source/capture_native.py')
    inverse(root,'review/comparer-derivation.json','review/compare-before.py','source/compare_torch.py')
    inverse(root,'review/comparer-v2-derivation.json','source/compare_torch.py','source/compare_torch_v2.py')
    inverse(root,'review/replay-derivation.json','review/replay-native-before.py','source/replay_native.py')
    final=root/'candidate-v2/bindings/python/heptatorch/nn.py'
    assert pin(final.read_bytes())==FINAL_NN and final.read_bytes()==(HERE/'source/nn.py').read_bytes()
    assert len(json.loads((root/'delta/report.json').read_bytes())['unchanged_entire_classes_AST'])==10
    assert (root/'delta-v2/upstream-forward.py').read_bytes() in (root/'upstream/module.py').read_bytes()

    reference=out/'reference-recovery'
    for relative in ('source/recover_reference.py','source/torch_producer.py','source/probe.py','plans/frozen-plan-v1.json'):
        copy(root/relative,reference/relative)
    for p in sorted((root/'transport').glob('torch47-*-sdk.json.xz')):copy(p,reference/'transport'/p.name)
    assert len(list((reference/'transport').iterdir()))==4
    execute('unique-Torch-reference-full-SDK-recovery',python(reference/'source/recover_reference.py'))
    restored=reference/'torch-reference-v1/originals';assert len(list(restored.iterdir()))==6
    for p in restored.iterdir():
        old=root/'torch-reference-v1/originals'/p.name
        assert p.read_bytes()==old.read_bytes() and p.stat().st_mode&0o777==old.stat().st_mode&0o777
    execute('all-26-native-session-wire-records',python(root/'source/replay_native.py','--root',root,'--output',out/'wire-replay'))
    assert (out/'wire-replay/report.json').read_bytes()==(root/'replay-v1/report.json').read_bytes()
    for name,capture,expected in [('baseline','native-baseline-v1',1),('first','native-current-v1',1),('current','native-current-v2',0)]:
        target=out/(name+'-comparison')
        execute(name+'-comparison',python(root/'source/compare_torch_v2.py','--root',root,'--capture',capture,'--output',target),expected)
        original={'baseline':'comparison-baseline-v1','first':'comparison-current-v1','current':'comparison-current-v2'}[name]
        assert (target/'report.json').read_bytes()==(root/original/'report.json').read_bytes()
    result=json.loads((out/'current-comparison/report.json').read_bytes())
    assert result['status']=='PASS' and result['passed_api']==41 and result['passed_tensor']==6
    assert result['comparisons']==8886 and result['differences']==[]
    execute('all-257-legacy-container-API-cases',python(root/'source/regress_legacy_api.py','--root',root,
            '--bindings',final.parent,'--output',out/'legacy-api'))
    old_legacy=json.loads((root/'legacy-api-v1/report.json').read_bytes())
    new_legacy=json.loads((out/'legacy-api/report.json').read_bytes())
    for key in ('status','groups','cases','passed','differences'):assert old_legacy[key]==new_legacy[key]
    assert new_legacy['passed']==257 and new_legacy['differences']==[]
    for name in ('module-list','module-dict','parameter-containers'):
        assert (out/'legacy-api'/(name+'.json')).read_bytes()==(root/'legacy-api-v1'/(name+'.json')).read_bytes()
    execute('legacy-136-plus-8-exact-comparison',python(root/'legacy-inputs/parameter-containers/compare_torch_v2.py',
            '--root',root/'legacy-parameters-v1','--output',out/'legacy-parameter-comparison'))
    assert (out/'legacy-parameter-comparison/report.json').read_bytes()==(root/'legacy-parameters-comparison-v1/report.json').read_bytes()
    for directory in sorted(p for p in root.iterdir() if p.is_dir() and '-control-' in p.name):
        terminal=json.loads((directory/'terminal.json').read_bytes())
        assert terminal['process_stopped'] and not terminal['timed_out'] and terminal['stdout_eof'] and terminal['stderr_eof']
        expected=1 if directory.name in ('comparison-baseline-control-v1','comparison-current-control-v1') else 0
        assert terminal['exit_code']==expected and terminal['stderr']['bytes']==0
        assert pin((directory/'stdout.bin').read_bytes())==terminal['stdout']
        assert pin((directory/'stderr.bin').read_bytes())==terminal['stderr']
    optional=None
    if a.image is not None:
        image=a.image.resolve();image_before=identity(image);assert pin(image.read_bytes())==IMAGE
        fresh=out/'optional-native'
        for rel in ('plans/frozen-plan-v1.json','plans/reference-pin.json','torch-reference-v1/originals/report.json'):
            copy(root/rel,fresh/rel)
        execute('optional-fixed-native-47',python(root/'source/capture_native.py','--bindings',final.parent,
                '--image',image,'--probe',root/'source/probe.py','--plan',root/'plans/frozen-plan-v1.json',
                '--profile',root/'plans/native-profile-current-v2.json','--output',fresh/'native-current-v2'))
        execute('optional-fixed-native-47-comparison',python(root/'source/compare_torch_v2.py',
                '--root',fresh,'--output',fresh/'comparison'))
        optional=json.loads((fresh/'comparison/report.json').read_bytes())
        assert optional['status']=='PASS' and identity(image)==image_before
    assert before=={str(p):identity(p) for p in originals}
    assert public=={name:identity(Path(name)) for name in public}
    report={'status':'PASS_FINITE_MODULE_ASSIGNMENT_REPRODUCTION','originals':recovery['originals'],
            'original_bytes':recovery['original_bytes'],'final_nn':FINAL_NN,
            'new_API_cases':41,'new_Tensor_cases':6,'new_exact_comparisons':8886,
            'legacy_API_cases':257,'legacy_Parameter_Tensor_cases':8,'legacy_parameter_comparisons':6758,
            'recorded_native_sessions':26,'recorded_frames':2358,'differences':0,
            'baseline_33_API_4_Tensor_failure_preserved':True,'first_38_API_6_Tensor_failure_preserved':True,
            'complete_single_Torch_reference_recovered':True,'new_Torch_capture':False,
            'all_originals_and_public_files_stable':True,'commands':commands,'optional_native':optional,
            'acyclic_registration_domain_preserved':True,'global_hooks_and_Buffer_subclasses_not_added':True,
            'source33_qualified':False,'original35_qualified':False,'default_promoted':False,
            'complete_installed_distribution_qualification':False,'full_rewrite_complete':False}
    save(out/'report.json',encode(report))
    print(json.dumps({k:report[k] for k in ['status','originals','original_bytes','new_API_cases','new_Tensor_cases',
          'legacy_API_cases','legacy_Parameter_Tensor_cases','recorded_native_sessions','recorded_frames']}))
if __name__=='__main__':main()
