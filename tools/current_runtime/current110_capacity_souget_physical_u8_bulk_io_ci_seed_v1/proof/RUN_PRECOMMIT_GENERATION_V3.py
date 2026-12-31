"""Generate the complete precommitted endpoint from frozen source, without native execution."""
from pathlib import Path
import hashlib,json,os,resource,shutil,subprocess,sys,time
W=Path('/workspace/heptatorch-physical-cursor-u8-bulk-ci-v3')
R=Path('/tmp/heptatorch-bulk-precommit-v3/repository')
O=Path('/tmp/heptatorch-bulk-precommit-v3/output')
C=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110')
FROZEN=Path('/workspace/heptatorch-owner-bulk-formal-v3/frozen-repository')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 O.mkdir(parents=True);raw=(W/'BOOTSTRAP.py').read_bytes();ns=dict(__name__='precommit_frozen_source_read_generation',__file__=str(W/'BOOTSTRAP.py'));exec(compile(raw,ns['__file__'],'exec'),ns)
 doc=json.loads((W/'BOOTSTRAP_INPUTS.json').read_bytes());need=ns['need'];put=ns['put'];read=ns['read'];run=ns['run']
 need(pin((W/'BOOTSTRAP_INPUTS.json').read_bytes())==ns['EXPECTED_INPUTS'],'whole frozen bootstrap recipe')
 source=ns['restore_source'](R,O,doc)
 profile=json.loads((R/ns['SEED']/'original/profile.txt').read_bytes());copied=[]
 for n,row in profile['files'].items():
  b=read(C/n,row);put(O/'canonical110'/n,b);copied.append(dict(path=n,**pin(b)))
 for n,row in [('PROFILE.json',None),(profile['builder']['path'],profile['builder']),(profile['stack_inspector']['path'],profile['stack_inspector'])]:
  source_path=(R/ns['SEED']/'original/activebuilder.txt')if n==profile['builder']['path']else((O/'v5-source/package'/n)if n==profile['stack_inspector']['path']else C/n)
  b=read(source_path,row);put(O/'canonical110'/n,b)
 need(len(copied)==110,'whole original canonical110 copy')
 controls=ns['derive_controls'](R,O,doc);(O/'work').mkdir()
 processes=[run(O,'precommit-generate-formal25',[sys.executable,'-I','-S','-B',str(O/'controllers/PREPARE_FORMAL_BULK_IO.py')],R)]
 prepared_raw=read(O/'work/formal-combined/REPORT.json');prepared=json.loads(prepared_raw);need(len(prepared['files'])==25,'complete formal25')
 processes.append(run(O,'precommit-finalize-checker',[sys.executable,'-I','-S','-B',str(O/'controllers/FINALIZE_FORMAL_BULK_IO.py'),'--prepared',str(O/'work/formal-combined'),'--originals',str(R/ns['SEED']/'original'),'--template',str(O/'controllers/CHECK_FORMAL_BULK_IO.template.py')],R))
 package=O/'work/formal-combined/package';prefix='runtime/current110_capacity_souget_physical_u8_bulk_io'
 for n,row in json.loads((O/'v5-source/package/PROFILE.json').read_bytes())['files'].items():
  b=read(O/'v5-source/package'/n,row);target=package/prefix/n
  if target.exists():need(read(target)==b,'existing formal source bytes')
  else:put(target,b)
 frozen=json.loads((R/ns['SEED']/'original/frozen.txt').read_bytes())
 for row in frozen['original'].values():put(package/row['path'],read(FROZEN/row['path'],row))
 for name,target in [('entry','tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io.py'),('supervisor','tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_supervised65.py')]:need(read(package/target)==read(W/'expected'/(name+'.py')),'whole independently expected '+name)
 need(read(package/'.github/workflows/current110-capacity-souget-physical-u8-bulk-io.yml')==read(W/'EXPECTED_FORMAL_WORKFLOW.json'),'whole independently expected workflow')
 processes.append(run(O,'precommit-source-preflight',[sys.executable,'-I','-S','-B',str(package/'tests/current110_capacity_souget_physical_u8_bulk_io/CHECK_FORMAL.py'),'--repo',str(package),'--output',str(O/'ACTUAL_SOURCE_PREFLIGHT.json')],package))
 proof=W/'precommit-proof-v3';proof.mkdir()
 for name in ['SOURCE_RESTORATION.json','CONTROL_DERIVATIONS.json','ACTUAL_SOURCE_PREFLIGHT.json']:
  put(proof/name,read(O/name))
 put(proof/'ACTUAL_FORMAL_PREPARATION.json',prepared_raw)
 for p in (O/'processes').rglob('*'):
  if p.is_file():put(proof/'processes'/p.relative_to(O/'processes'),read(p))
 rows=[];targets=[x['path']for x in prepared['files']]+['tests/current110_capacity_souget_physical_u8_bulk_io/CHECK_FORMAL.py']
 for n in targets:
  b=read(package/n);target=W/'precommitted-endpoint-v3'/n;put(target,b);rows.append(dict(name=n,path=str(target),install_target=n,**pin(b),git_blob_sha=ns['git'](b),encoding='base64'if n.endswith('.gz')else'utf-8'))
 result=dict(schema='heptatorch.bulk-io.actual-precommit-generation.v1',status='PASS_PRECOMMIT_COMPLETE26_AND_SOURCE_PREFLIGHT_ONLY',elapsed_seconds=time.monotonic()-start,bootstrap_code=pin(raw),source_capsule=source['compressed'],canonical110=copied,actual_processes=processes,files=rows,files_count=len(rows),preparation=pin(prepared_raw),preflight=pin(read(O/'ACTUAL_SOURCE_PREFLIGHT.json')),same_head_original_cat_file_bind_must_be_satisfied_by_publishing_all26=True,local_session26525_terminal='UNKNOWN',native_executed=False,formal_fresh65_qualification=None,formal_machine64_qualification=None,formal_original3043_qualification=None)
 put(W/'PRECOMMIT_DELIVERY_V3.json',enc(result));print(json.dumps(dict(status=result['status'],files=len(rows),preflight=result['preflight'],elapsed_seconds=result['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as error:
  W.mkdir(exist_ok=True);p=W/'PRECOMMIT_FAILURE_V3.json'
  if not p.exists():p.write_bytes(enc(dict(status='FAIL_NEW_PRECOMMIT_GENERATION',error_type=type(error).__name__,error=str(error),old_session26525_terminal='UNKNOWN',native_executed=False)))
  raise

