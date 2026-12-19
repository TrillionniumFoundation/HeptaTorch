#!/usr/bin/env python3
"""Check the complete source-only same-parent3619 factory before physical admission."""
from pathlib import Path
import argparse,ast,hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parent
SUPPLEMENT_LOCK={'bytes':16924,'sha256':'1ed4e0a0328bbd91088e6112a294fdfd0e71ad7f9ac6947ae368cd8a48472f1f'}
FACTORY_PIN={'bytes':17284,'sha256':'8748734e31a5deb673fd9cfcb4266127060ca5d357b5bda24e47c0d365abac5a'}
CHECKER_PIN={'bytes':4347,'sha256':'ad7636d5bae7420073c740d21e6a51da247917448a513bd5e1296d16b64b131e'}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def namespace(raw,path,name):
    ns={'__name__':name,'__file__':str(path)};exec(compile(raw,str(path),'exec'),ns);return ns
def check(files):
    lock=json.loads(files['source-lock.json'])
    need(set(files)==set(lock['files'])|{'source-lock.json'},'exact complete factory source census')
    for name,want in lock['files'].items():
        need(pin(files[name])==want,'whole producer input '+name)
        if name.endswith('.py'):ast.parse(files[name],filename=name)
    old={p.removeprefix('basis-supplement/'):raw for p,raw in files.items() if p.startswith('basis-supplement/')}
    need(len(old)==110 and pin(old['source-lock.json'])==SUPPLEMENT_LOCK,'entire frozen63 source cohort')
    U=namespace(old['check_source.py'],HERE/'basis-supplement/check_source.py','original_same_parent_source')
    basis=U['check'](old)
    need(basis['cases']==63 and basis['cycles']==126 and basis['snapshots']==756 and basis['fields']==9072 and basis['frames']==2646 and basis['candidate_ready'] is False,'all original63 scope unchanged')
    need(pin(files['basis-current-factory/factory.py'])==FACTORY_PIN and pin(files['basis-current-factory/source_check.py'])==CHECKER_PIN,'entire original3619 factory and source reader')
    F=namespace(files['factory.py'],HERE/'factory.py','same_parent3619_factory_source')
    need(F['SOURCE']==dict(bytes=11677336,sha256='6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34') and F['IMAGE_SHA']=='0170a74788ff9857267fe8a0c5aff5b63ed07cb540218089f9936c0621d2ca65','actual3619 candidate identity')
    text=files['factory.py'].decode()
    need(text.count("F.prepare(HERE/'basis-supplement/basis/native',build,out/'whole-current3619',own['basis-current-factory/source_check.py'])")==1,'whole physical cold admission precedes derivation')
    need(text.count("(block(original),block(current))")==1 and text.count("current_process=child('whole-current3619-source'")==1,'whole current admission block and original source checker retained')
    need("native,ni=expected_native(old['native/native.py'],current['native.py'])" in text and "compare,ci=expected_compare(old['pure/compare.py'],current['native.py'],manifest_raw)" in text,'whole original63 observation and comparator derivations')
    need("for path,want in json.loads(current['actual-cold-admission.json'])['inputs'].items():need(pin(read(Path(path)))==want" in text,'all physical cold inputs rechecked')
    need("os.execv" not in text and "'--execute'" not in text,'source factory does not run the native image')
    return dict(files=len(files),basis=basis,original_factory=FACTORY_PIN,original_checker=CHECKER_PIN,
        source=F['SOURCE'],native_sha256=F['IMAGE_SHA'],original_reference_unchanged=True,
        complete_cold_admission_executed=False,generated_native_source_checked=False,native_executed=False,Torch_executed=False,numerical_qualification=False)
def reindex(files):
    files=dict(files);lock=json.loads(files['source-lock.json'])
    for p in lock['files']:lock['files'][p]=pin(files[p])
    files['source-lock.json']=(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode();return files
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete source check')
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--source-lock-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    files={str(p.relative_to(HERE)):p.read_bytes() for p in HERE.rglob('*') if p.is_file()}
    need(pin(files['source-lock.json'])['sha256']==a.source_lock_sha256,'explicit complete factory lock')
    result=check(files);rejected=[]
    controls=[
      ('old_cases_changed','basis-supplement/native/cases.json',b'"same_parent": true',b'"same_parent": false'),
      ('old_observer_changed','basis-supplement/native/native.py',b'target=x;',b"target=make(spec['target']);"),
      ('original_factory_changed','basis-current-factory/factory.py',b'pair["units"]==32',b'pair["units"]==31'),
      ('original_checker_changed','basis-current-factory/source_check.py',b'len(files)==31',b'len(files)==30'),
      ('cold_admission_bypassed','factory.py',b'F.prepare(',b'F.make_controller('),
      ('historical_admission_reused','factory.py',b'(block(original),block(current))',b'(block(original),block(original))'),
      ('whole_original_checker_removed','factory.py',b"current_process=child('whole-current3619-source'",b"current_process=child('not-the-whole-current-source'"),
    ]
    for name,path,before,after in controls:
        bad=dict(files);need(before in bad[path],'control reaches complete source '+name);bad[path]=bad[path].replace(before,after,1)
        try:check(reindex(bad))
        except (ValueError,AssertionError,KeyError):rejected.append(name)
        else:raise ValueError('accepted changed factory '+name)
    need(len(rejected)==len(controls),'all source controls reject')
    a.output.mkdir(parents=True,exist_ok=False);receipts=[]
    commands=[('complete-original63',[sys.executable,'-I','-S','-B',str(HERE/'basis-supplement/check_source.py'),'--source-lock-sha256',SUPPLEMENT_LOCK['sha256'],'--output',str(a.output/'original63')]),
      ('factory-help',[sys.executable,'-I','-S','-B',str(HERE/'factory.py'),'--help']),
      ('generated-checker-help',[sys.executable,'-I','-S','-B',str(HERE/'check_generated.py'),'--help'])]
    for label,argv in commands:
        r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200 if label=='complete-original63' else 60)
        for stream,raw in [('stdout',r.stdout),('stderr',r.stderr)]:
            with (a.output/(label+'.'+stream)).open('xb') as f:f.write(raw)
        receipts.append(dict(name=label,argv=argv,exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr)))
        need(r.returncode==0 and r.stderr==b'','complete source/help child '+label)
    for name,raw in files.items():need((HERE/name).read_bytes()==raw,'all source inputs unchanged')
    result.update(status='PASS_COMPLETE_SAME_PARENT3619_FACTORY_SOURCE_ONLY',source_lock=pin(files['source-lock.json']),
        negative_controls_rejected=rejected,processes=receipts,all_inputs_unchanged=True)
    with (a.output/'report.json').open('x') as f:json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
