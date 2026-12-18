from pathlib import Path
import json,hashlib,types,traceback,shutil
R=Path('/dev/shm/heptatorch-joint50187419430-inputs-c10d-v1')
D=R/'original-inputs/controller-inputs'
P=Path('/workspace/scratch/c10d27f434b9/build-integration-recovery-v8/original33-execution-source-projection-v1/candidate')
O=R/'source-adapter-probe-v1'
O.mkdir(exist_ok=False)
C=O/'candidate'
C.mkdir()
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
prep=module(D/'tools/current_runtime/successor_image16_v1/prepare_full35_process_sources.py','fixed_remaining_source_only_probe')
for rel in prep.FIXED:
 dst=C/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(D/rel,dst)
rw=P/'tools/current_runtime/canonical972_admission/metadata/rewrite.py'
rewrite=module(rw,'fixed_complete_rewrite')
profile=json.loads((P/'tools/current_runtime/successor_admission/actual-profile.json').read_bytes())
records=json.loads((P/'tools/current_runtime/successor_admission/derivations.json').read_bytes())
config=json.loads((P/'tools/current_runtime/successor_admission/run-config.json').read_bytes())
inventory=json.loads((P/'tools/current_runtime/successor_admission/original-inputs.json').read_bytes())
expected=prep.registered(config,inventory)
prior={rel:(P/rel).read_bytes() for rel in prep.TARGETS}
original={}
for rel in set(prep.TARGETS)-{prep.CURRENT}:
 if rel in records['files']:original[rel]=prep.restore(prior[rel],records['files'][rel],expected[rel])
 else:original[rel]=prior[rel]
 assert hashlib.sha256(original[rel]).hexdigest()==expected[rel]
modules=prep.modules(C)
results=[]
def call(name,f):
 try:
  value=f()
  results.append(dict(name=name,status='PASS_EXACT_SOURCE_ADAPTER_ONLY',result_shapes=[len(x) if isinstance(x,(dict,bytes,list)) else None for x in value] if isinstance(value,tuple) else None))
 except BaseException:
  results.append(dict(name=name,status='FAIL_EXACT_SOURCE_ADAPTER_ONLY',error=traceback.format_exc()))
for rel in prep.LEGACY_TARGETS:
 call(rel,lambda rel=rel:modules['legacy'].derive(prior[rel],rel,rewrite,profile=profile,identity_path=C/prep.EXTRA/'full35_legacy_process_identity.py',capture_root=O/'future-legacy-capture'))
for rel in prep.PACKET_TARGETS:
 call(rel,lambda rel=rel:modules['packet'].derive(prior[rel],rel,rewrite,profile=profile,identity_path=C/prep.EXTRA/'full35_packet_process_identity.py',capture_root=O/'future-packet-capture',original_raw=original[rel],prior_stages=records['files'].get(rel,{'stages':[]})['stages']))
call('generator_three',lambda:modules['generator'].repository_sources({rel:prior[rel] for rel in prep.GENERATOR_TARGETS},prep.FIXED[prep.GENERATOR+'source.py']))
call('observer_constructor',lambda:prep.observer_stage(prior[prep.CONSTRUCTOR],rewrite,C,hashlib.sha256((D/prep.SELF).read_bytes()).hexdigest()))
report=dict(schema='heptatorch.joint501874.source-adapters-only-diagnostic.v1',source_only=True,not_the_hosted_failure_trace=True,original_full_preparation_reexecuted=False,native_or_Torch_executed=False,results=results)
(O/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
