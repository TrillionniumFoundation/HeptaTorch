"""Freeze the entire pure reader and preserve the original fourteen-field comparator and physical replay."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'whole ordinary pure source')
    b=path.read_bytes();z=path.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'complete stable pure source');return b
def inverse(old,new,rule,count):
    need(pin(old)==rule["original"] and pin(new)==rule["derived"] and len(rule["edits"])==count and rule["whole_original_inverse"] is True,"complete pure schema-reader inverse pins")
    forward=old.decode()
    for e in rule["edits"]:
        need(forward.count(e["before"])==e["count"],"whole pure schema forward cardinality");forward=forward.replace(e["before"],e["after"])
    back=new.decode()
    for e in reversed(rule["edits"]):
        need(back.count(e["after"])==e["count"],"whole pure schema inverse cardinality");back=back.replace(e["after"],e["before"])
    need(forward.encode()==new and back.encode()==old,"every original pure source byte restored")
def verify(root,exercise_audit=True):
    root=Path(root);index_raw=read(root/'source-index.json');index=json.loads(index_raw)
    files={p.name:read(p) for p in root.iterdir()}
    need(set(files)==set(index['files'])|{'source-index.json'},'entire pure source population')
    def locked(candidate):
        need(set(candidate)==set(files),'whole pure source membership')
        for n,want in index['files'].items():need(pin(candidate[n])==want,'whole pure source '+n)
        for n,raw in candidate.items():
            if n.endswith('.py'):ast.parse(raw)
    locked(files)
    need(pin(files['pure_replay.py'])==dict(bytes=7995,sha256='1ef5aeb68445cc8acb3e5996424b31284ff20532daa77c8737bf4bbc8a712bb8'),'entire original physical replay without changed frame/Owner predicates')
    need(pin(files['compare.py'])==dict(bytes=5264,sha256='eb9034b61812f751093e357eb7c61b750c19241f2fea059fa465f903676e899b'),'entire original exact fourteen-field comparator')
    need(pin(files['reference-lock.json'])==dict(bytes=6188,sha256='b4b2d86cbe6be9378d7f4c8ee4f497219cdfd488e5408b905a76b1b5d850fa38'),'whole original30 reference evidence pins and modes')
    need(pin(files['resource.py'])==dict(bytes=7709,sha256='20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3') and pin(files['current_runtime_process.py'])==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original sampled resource and process sources')
    config=json.loads(files['config.json']);need(config['schema']=='heptatorch.class-index-ce.complete-pure-config.v1' and config['native_job']=='1a28951479a-774e-56d4' and config['native_key']=='heptatorch-class-index-ce-joint3471-complete203-native12-H-v1','new actual native identity without predecessor transfer')
    need(config['source']==dict(bytes=11316532,sha256='5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f') and config['native']==dict(bytes=12734464,sha256='06c37b7cd5300cbd17e0b13b734ee9f2d98c6b367a11b93a650c093fbd745f6f') and config['pair']==dict(bytes=35298,sha256='5587640030643d50ce8296951293ea7dc0ce2443c13477ba2d9b62b3c18770e5'),'whole actual current source, native and paired pins')
    for key in ('native_outer','native_report','native_summary'):
        row=config[key];need(type(row) is dict and set(row)=={'bytes','sha256'} and type(row['bytes']) is int and row['bytes']>0 and len(row['sha256'])==64 and all(c in '0123456789abcdef' for c in row['sha256']),'complete actual report pin '+key)
    controls=[]
    for name in ('compare.py','pure_replay.py','native_execution_admission.py','fixed_reference_admission.py','run.py','config.json','resource.py','current_runtime_process.py','audit_guard.py'):
        broken=dict(files);broken[name]+=b'\n'
        try:locked(broken)
        except ValueError:controls.append(dict(name=name,whole_source_corruption_rejected=True))
        else:raise ValueError('damaged whole pure source admitted: '+name)
    inverse(files['basis-fixed-reference-admission-v1.py'],files['fixed_reference_admission.py'],json.loads(files['fixed-reference-inverse-v2.json']),2)
    inverse(files['basis-pure-source-check-v1.py'],files['basis-pure-source-check-v2.py'],json.loads(files['pure-source-check-inverse-v2.json']),3)
    inverse(files['basis-native-execution-admission-v2.py'],files['basis-native-execution-admission3432-v4.py'],json.loads(files['native-execution-inverse-v4.json']),3)
    inverse(files['basis-pure-source-check-v2.py'],files['basis-pure-source-check3432-v4.py'],json.loads(files['pure-source-check-inverse-v4.json']),4)
    native_request=json.loads(files['native-exact-request.json']);native_payload=json.loads(native_request['stdin'])
    need(native_request['idempotency_key']==config['native_key'] and native_payload['root']==config['native_root'] and len(native_payload['files'])==66,'exact deterministic actual66-source producer')
    need(native_payload['files']['driver.py']['pin']==dict(bytes=12850,sha256='14d7de2fee8e56e96007a5ffe510f711260a0b0b252c0ed2777dbc5e832023bf') and native_payload['files']['basis-driver-v4.py']['pin']==dict(bytes=12826,sha256='fd1f16e0c5e563f1dc8067760273e3c948295f5841dda4fa81211420e1c7bce1'),'complete three-sorted-iterations driver and exact original basis')
    deterministic_controls=[]
    for name in ('basis-native-execution-admission-v2.py','native-execution-inverse-v4.json','basis-pure-source-check-v2.py','pure-source-check-inverse-v4.json'):
        broken=dict(files);broken[name]+=b'\n'
        try:locked(broken)
        except ValueError:deterministic_controls.append(dict(name=name,whole_source_corruption_rejected=True))
        else:raise ValueError('damaged deterministic reader inverse admitted: '+name)
    need(pin(files['basis-fixed-eleven-report.json'])==dict(bytes=17108,sha256='9b7bcb608ecc0e2316a874daa3ee0965897bd99254e36388370fc66abffe29e4'),'complete original actual eleven-predicate fixture')
    inverse(files['basis-native-execution-admission3432-v4.py'],files['native_execution_admission.py'],json.loads(files['native-execution-inverse-joint3471.json']),4)
    inverse(files['basis-pure-source-check3432-v4.py'],files['source_check.py'],json.loads(files['pure-source-check-inverse-joint3471.json']),7)
    joint_controls=[]
    for name in ('basis-native-execution-admission3432-v4.py','native-execution-inverse-joint3471.json','basis-pure-source-check3432-v4.py','pure-source-check-inverse-joint3471.json'):
        broken=dict(files);broken[name]+=b'\n'
        try:locked(broken)
        except ValueError:joint_controls.append(dict(name=name,whole_source_corruption_rejected=True))
        else:raise ValueError('damaged complete joint native reader admitted: '+name)
    original_provenance=json.loads(files['basis-fixed-eleven-report.json'])
    sp=importlib.util.spec_from_file_location('ce_pure_original_provenance_schema',root/'fixed_reference_admission.py');schema=importlib.util.module_from_spec(sp);sp.loader.exec_module(schema)
    original_scope=schema.original_environment_predicates(original_provenance,files['basis-fixed-observe.py'],need,pin)
    need(not bool(original_provenance['oracle_provenance'] and original_provenance['mathematical_cases']),'actual prior incorrect nonzero-environment-case assumption reproduces the preserved5426 rejection')
    provenance_controls=[]
    for name in ('invented_environment_case','false_original_predicate','omitted_original_predicate'):
        damaged=json.loads(files['basis-fixed-eleven-report.json'])
        if name=='invented_environment_case':damaged['mathematical_cases']=1
        elif name=='false_original_predicate':damaged['oracle_provenance']['checks']['direct_url_matches']=False
        else:del damaged['oracle_provenance']['checks']['direct_url_matches']
        try:schema.original_environment_predicates(damaged,files['basis-fixed-observe.py'],need,pin)
        except ValueError:provenance_controls.append(dict(name=name,original_provenance_corruption_rejected=True))
        else:raise ValueError('original provenance schema corruption admitted')
    audit_controls=[]
    if exercise_audit:
        sp=importlib.util.spec_from_file_location('ce_pure_source_guard_test',root/'audit_guard.py');guard=importlib.util.module_from_spec(sp);sp.loader.exec_module(guard)
        for event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec','os.spawn'):
            try:sys.audit(event,'synthetic-complete-source-negative-control-no-process')
            except RuntimeError:audit_controls.append(dict(event=event,process_attempt_prevented=True))
            else:raise ValueError('original process audit event was not rejected')
        try:sys.audit('import','torch',None,None,None,None)
        except RuntimeError:audit_controls.append(dict(event='import torch',Torch_import_prevented=True))
        else:raise ValueError('Torch import audit event was not rejected')
        need(guard.COUNTS==dict(process_attempts=7,Torch_import_attempts=1),'all eight synthetic audit controls prevented without real execution')
    return dict(schema='heptatorch.class-index-ce.complete-pure-source.v1',status='PASS_COMPLETE_PHYSICAL_REPLAY_SOURCE_ONLY',
        source_inputs={n:pin(b) for n,b in files.items()},source_index=pin(index_raw),source_corruptions=controls,audit_corruptions=audit_controls,
        original_provenance_scope=original_scope,provenance_schema_controls=provenance_controls,whole_reader_inverse_preserved=True,
        deterministic_source_corruptions=deterministic_controls,deterministic_original_watched_iterations=3,whole_native_execution_reader_inverse_preserved=True,
        joint_source_corruptions=joint_controls,whole_joint_native_reader_inverse=True,
        cases=203,rejection_cases=12,reference_snapshots=2667,reference_cycles=387,original_tensor_fields=14,complete_descriptor_words=84,complete_Owner_tables=8,
        native_executed=False,Torch_executed=False,reference_recollected=False,numerical_qualification_granted=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated complete pure source gate')
    report=verify(Path(__file__).resolve().parent)
    with a.report.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','cases','rejection_cases','reference_snapshots','reference_cycles','original_tensor_fields')}),flush=True)
if __name__=='__main__':main()
