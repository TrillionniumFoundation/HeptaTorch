"""Materialize the whole original pure160 reader and supervise its zero-child replay."""
import ast,hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
R=Path('/data/heptatorch-native-combined2806-retained160-pure-v1')
NATIVE_ROOT=Path('/data/heptatorch-native-combined2806-retained160-normal-v1')
NEW=NATIVE_ROOT/'retainedview160-current2806-v1'
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def identity(path):
 before=path.stat();need(path.is_file() and not path.is_symlink(),'ordinary frozen input')
 h=hashlib.sha256();n=0
 with path.open('rb') as source:
  while True:
   b=source.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 after=path.stat();need(n==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input')
 return dict(bytes=n,sha256=h.hexdigest())
def save(path,value):
 with path.open('x') as out:out.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual -I -S -B')
request_raw=sys.stdin.buffer.read();request=json.loads(request_raw)
need(set(request)=={'files','manifest'},'full source request')
files=request['files'];manifest_raw=files['source-manifest.json'].encode()
need(pin(manifest_raw)==request['manifest'],'whole pure source manifest')
manifest=json.loads(manifest_raw)
need(set(files)==set(manifest['files'])|{'source-manifest.json'},'complete pure source population')
for name,row in manifest['files'].items():
 need(name and not name.startswith('/') and '..' not in Path(name).parts,'safe relative package source')
 need(pin(files[name].encode())==row,'whole frozen reader file '+name)
 if name.endswith('.py'):ast.parse(files[name],filename=name)
prior_manifest_raw=files['basis2774/source-manifest.json'].encode()
need(pin(prior_manifest_raw)==dict(bytes=1663,sha256='1dd57cde8ff6247046f129ec26591e24657264ae6556dfa58eac434af289c9b6',blob='fa5c2f28a7e1e3dac363bf35655996d18fab4267'),'whole fixed2774 pure source manifest')
prior_manifest=json.loads(prior_manifest_raw)
prior={name:files['basis2774/'+name] for name in prior_manifest['files']}
for name,expected in prior_manifest['files'].items():
 need(pin(prior[name].encode())==expected,'whole original pure source '+name)
prior_inverse=json.loads(prior['whole-source-inverse.json'])
for row in prior_inverse['changed_files']:
 before=prior[row['basis']];after=prior[row['path']];value=before
 need(pin(before.encode())==row['original'] and pin(after.encode())==row['derived'],'whole prior pure endpoints')
 for edit in row['edits']:
  need(value.count(edit['before'])==edit['count'],'whole prior pure forward count');value=value.replace(edit['before'],edit['after'])
 need(value==after,'whole prior pure forward')
 for edit in reversed(row['edits']):
  need(value.count(edit['after'])==edit['count'],'whole prior pure reverse count');value=value.replace(edit['after'],edit['before'])
 need(value==before,'entire prior pure source restored')
inverse=json.loads(files['whole-source-inverse.json'])
for row in inverse['changed_files']:
 original=files[row['basis']];derived=files[row['path']]
 need(pin(original.encode())==row['original'] and pin(derived.encode())==row['derived'],'whole original and successor endpoints')
 value=original
 for edit in row['edits']:
  need(value.count(edit['before'])==edit['count'],'counted whole pure source edit')
  value=value.replace(edit['before'],edit['after'])
 need(value==derived,'entire pure source derivation')
 for edit in reversed(row['edits']):
  need(value.count(edit['after'])==edit['count'],'counted whole pure source inverse')
  value=value.replace(edit['after'],edit['before'])
 need(value==original,'entire original pure source restored')
report_path=NEW/'native160-v1/report.json';native=json.loads(report_path.read_bytes())
need(native['status']=='PASS_COMBINED2806_NORMAL160_NATIVE' and len(native['rows'])==len(native['sessions'])==160 and not native['failures'],'all original160 actual new native successes')
need(native['source']=='5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e' and native['native']=='94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac','exact combined2806 whole source and ELF')
native_receipt=json.loads((NATIVE_ROOT/'native-process/runner.json').read_bytes())
need(native_receipt['exit_code']==0 and native_receipt['stdout_EOF'] and native_receipt['stderr_EOF'] and native_receipt['stderr_bytes']==0 and not native_receipt.get('timed_out') and not native_receipt.get('forced_cleanup') and not native_receipt.get('cleanup_errors') and not native_receipt.get('running_descendants_after_cleanup'),'complete successful actual native terminal')
native_bootstrap=json.loads((NEW/'bootstrap-outcome.json').read_bytes())
need(native_bootstrap['status']=='PASS_NEW_COMBINED2806_RETAINED_VIEW160_NATIVE' and len(native_bootstrap['permitted_native_processes'])==160 and not native_bootstrap['audit_violations'] and native_bootstrap['frozen_input_census_unchanged'],'actual full original2293 native admission')
native_before=identity(report_path);source_before=identity(NEW/'source/run.py')
R.mkdir(parents=True,exist_ok=False);source=R/'source';source.mkdir()
for name,text in sorted(files.items()):
 p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(text.encode());p.chmod(0o644)
 need(pin(p.read_bytes())==pin(text.encode()),'all pure source materialized')
(R/'launch-request.json').write_bytes(request_raw)
spec=importlib.util.spec_from_file_location('whole_original_process_pure160',source/'process.py');process=importlib.util.module_from_spec(spec);sys.modules[spec.name]=process;spec.loader.exec_module(process)
need(identity(source/'process.py')['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','whole original process supervisor')
directory=R/'pure-process';directory.mkdir()
command=[sys.executable,'-I','-S','-B',str(source/'bootstrap-pure.py')]
inspect.signature(process.execute).bind(command,directory,3600,cwd=R)
save(R/'source-admission.json',dict(status='PASS_COMPLETE_PURE160_SOURCE_INVERSE',manifest=pin(manifest_raw),actual_native_report=native_before,actual_native_source=source_before,complete_original_numerical_Owner_lifetime_predicates_unchanged=True,pure_executed=False))
receipt=None;summary=None;error=None
try:
 receipt=process.execute(command,directory,3600,cwd=R)
 need(receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup'),'whole pure160 supervisor terminal')
 pure_path=R/'pure160-v1/complete-readback.json';pure=json.loads(pure_path.read_bytes())
 need(pure['status']=='PASS_COMPLETE_COMBINED2806_RETAINED_VIEW160_RAW_REPLAY' and pure['cases']==160 and pure['source']==native['source'] and pure['native']==native['native'],'complete pure160 report')
 need(pure['children_started']==0 and not pure['native_executed'] and not pure['Torch_executed'] and not pure['original_evidence_modified'] and pure['all_original_owners_and_blocks_consumed'] and pure['complete_original_frame_EOF'] and pure['all_original_normal_outcomes_identical'],'all raw/Owner/EOF consumed without process execution')
 bootstrap=json.loads((R/'bootstrap-outcome.json').read_bytes())
 need(bootstrap['status']=='PASS_NEW_COMBINED2806_COMPLETE_NORMAL_RAW_REPLAY_WITHOUT_CHILDREN' and not bootstrap['permitted_native_processes'] and not bootstrap['audit_violations'] and bootstrap['whole_original_file_count']==2293 and bootstrap['whole_original_byte_count']==505889723 and bootstrap['frozen_input_census_unchanged'],'all complete original2293 census unchanged and zero process audit')
 need(identity(report_path)==native_before and identity(NEW/'source/run.py')==source_before,'complete native report and source unchanged')
 summary=dict(status='PASS_NEW_COMBINED2806_ORIGINAL160_NATIVE_AND_INDEPENDENT_PURE',cases=160,frames=pure['frames'],owners=pure['owners'],complete_logical_owner_bytes=pure['complete_logical_owner_bytes'],complete_original_files=pure['complete_original_files'],complete_original_bytes=pure['complete_original_bytes'],source=native['source'],native=native['native'],pure_report=identity(pure_path),native_report=native_before,children_started=0,Torch_executed=False)
 print(json.dumps(summary,sort_keys=True),flush=True)
except BaseException as exc:
 error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:
 save(R/'outcome.json',dict(schema='heptatorch.combined2806.original160.independent-pure-authority.v1',status=summary['status'] if summary else 'FAIL_NEW_COMBINED2806_ORIGINAL160_PURE',summary=summary,error=error,receipt=receipt,old_native112PASS48FAIL_preserved=True,old_unknowns_not_reexecuted=True))
