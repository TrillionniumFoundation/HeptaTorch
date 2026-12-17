"""Materialize and supervise the complete original160 program on the exact combined2806 image."""
import ast,hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
R=Path('/data/heptatorch-native-combined2806-retained160-normal-v1')
CANDIDATE=Path('/data/heptatorch-native-combined2806-retained160-candidate-v1')
SOURCE_SHA='5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e'
ELF_SHA='94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac'
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def stable(path):
 b=path.lstat();need(stat.S_ISREG(b.st_mode) and not path.is_symlink(),'ordinary complete file')
 h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(b.st_size).encode()+b'\0');n=0
 with path.open('rb') as stream:
  while True:
   raw=stream.read(1048576)
   if not raw:break
   n+=len(raw);h.update(raw);g.update(raw)
 a=path.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')) and n==a.st_size,'full stable file bytes')
 return dict(bytes=n,sha256=h.hexdigest(),blob=g.hexdigest())
def save(p,value):
 with p.open('x') as out:out.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(sys.flags.isolated==1 and sys.flags.no_site==1 and sys.dont_write_bytecode,'actual -I -S -B')
payload=sys.stdin.buffer.read();request=json.loads(payload)
need(set(request)=={'files','source_manifest'},'complete exact request schema')
files=request['files'];manifest_raw=files['source-manifest.json'].encode()
need(pin(manifest_raw)==request['source_manifest'],'whole source manifest')
manifest=json.loads(manifest_raw)
need(set(files)==set(manifest['files'])|{'source-manifest.json'},'complete source population')
need(manifest['source']==SOURCE_SHA and manifest['native']==ELF_SHA,'new exact image pins')
for name,row in manifest['files'].items():
 need(name and not name.startswith('/') and '..' not in Path(name).parts,'safe relative source name')
 raw=files[name].encode();need(pin(raw)=={k:row[k] for k in ('bytes','sha256','blob')},'whole source '+name)
 if name.endswith('.py'):ast.parse(raw,filename=name)
prior_manifest_raw=files['basis2774/source-manifest.json'].encode()
need(pin(prior_manifest_raw)==dict(bytes=6278,sha256='2946557e02a71e617e1f5d2d0cd19af8c00e4b10aa00ae1d30c166eb5a8bee6b',blob='b604d4e57629ed8dee5127f2565032b88aa2ecbe'),'whole fixed2774 source manifest')
prior_manifest=json.loads(prior_manifest_raw)
prior={name:files['basis2774/'+name] for name in prior_manifest['files']}
for name,expected in prior_manifest['files'].items():
 need(pin(prior[name].encode())=={k:expected[k] for k in ('bytes','sha256','blob')},'whole complete fixed2774 source '+name)
prior_inverse=json.loads(prior['source-inverse.json'])
for row in prior_inverse['changed_files']:
 before=prior[row['basis']];after=prior[row['path']];current=before
 need(pin(before.encode())==row['original'] and pin(after.encode())==row['derived'],'complete prior source inverse endpoints')
 for edit in row['edits']:
  need(current.count(edit['before'])==edit['count'],'whole prior forward count');current=current.replace(edit['before'],edit['after'])
 need(current==after,'whole prior forward bytes')
 for edit in reversed(row['edits']):
  need(current.count(edit['after'])==edit['count'],'whole prior reverse count');current=current.replace(edit['after'],edit['before'])
 need(current==before,'whole fixed2774 inverse recovered')
inverse=json.loads(files['source-inverse.json'])
for row in inverse['changed_files']:
 before=files[row['basis']];after=files[row['path']]
 need(pin(before.encode())==row['original'] and pin(after.encode())==row['derived'],'complete inverse endpoints')
 derived=before
 for edit in row['edits']:
  need(derived.count(edit['before'])==edit['count'],'counted forward edit')
  derived=derived.replace(edit['before'],edit['after'])
 need(derived==after,'entire forward source')
 for edit in reversed(row['edits']):
  need(derived.count(edit['after'])==edit['count'],'counted reverse edit')
  derived=derived.replace(edit['after'],edit['before'])
 need(derived==before,'entire original restored')
for name in inverse['unchanged_runtime_files']:
 need(files['runtime/'+name]==files['predecessor/'+name],'whole unchanged original runtime '+name)
def body(text):
 return text.split('def main():\n',1)[1].split('    after=full_build();',1)[0]
need(body(files['runtime/run.py'])==body(files['predecessor/run.py']),'entire numerical Owner and lifetime body identical')
need(files['predecessor/original-native160-template.py'].replace('__PROFILE_SHA__',pin(files['predecessor/profile.py'].encode())['sha256'])==files['predecessor/run.py'],'whole old generated template')
provenance=json.loads(files['original-physical-read-provenance.json'])
originals={}
for name,row in provenance['files'].items():
 actual=stable(Path(row['origin']))
 need(actual=={k:row[k] for k in ('bytes','sha256','blob')},'complete old physical source '+name)
 originals[row['origin']]=actual
report_path=CANDIDATE/'paired/report.json'
need(stable(report_path)==dict(bytes=81999,sha256='57e8cc1db36e105a04581ab289bf2d35ab10b19b2ecec2f3cfaa3f30ad7205d5',blob='74a118b77744627dabbd3983e4bb0ab98c0b01d5'),'whole actual paired report')
paired=json.loads(report_path.read_bytes())
need(paired['status']=='PASS_TYPED_MATMUL2806_PAIRED_COLD_BUILD_ONLY' and paired['functions']==2806 and paired['source']['sha256']==SOURCE_SHA and paired['native_sha256']==ELF_SHA and paired['complete_products_identical'] and paired['all_inputs_unchanged'] and paired['complete_parent_inverse'],'exact actual independent cold pair')
need(stable(CANDIDATE/'paired/native-first/heptatorch')['sha256']==ELF_SHA,'whole actual ELF')
need(stable(CANDIDATE/'paired/composed/aggregate.hepta')['sha256']==SOURCE_SHA,'whole actual aggregate')
R.mkdir(parents=True,exist_ok=False)
package=R/'source';package.mkdir()
for name,text in sorted(files.items()):
 p=package/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(text.encode());p.chmod(0o644)
 with p.open('rb') as stream:os.fsync(stream.fileno())
 need(stable(p)==pin(text.encode()),'complete materialization '+name)
runtime=R/'retainedview160-current2806-v1/source';runtime.mkdir(parents=True)
for name,text in files.items():
 if name.startswith('runtime/'):
  p=runtime/name.split('/',1)[1];p.write_bytes(text.encode());p.chmod(0o644)
  need(stable(p)==pin(text.encode()),'runtime exact frozen bytes')
need(set(p.name for p in runtime.iterdir())==set(n.split('/',1)[1] for n in files if n.startswith('runtime/')),'exact runtime population')
(R/'launch-request.json').write_bytes(payload)
spec=importlib.util.spec_from_file_location('whole_original_process',package/'process.py');process=importlib.util.module_from_spec(spec);sys.modules[spec.name]=process;spec.loader.exec_module(process)
need(stable(package/'process.py')['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','exact original process supervisor')
command=[sys.executable,'-I','-S','-B',str(package/'bootstrap-native.py')]
out=R/'native-process';out.mkdir()
inspect.signature(process.execute).bind(command,out,3600,cwd=R)
save(R/'source-admission.json',dict(status='PASS_COMPLETE_SOURCE_INVERSE_AND_ACTUAL_COLD_ADMISSION',manifest=pin(manifest_raw),originals=originals,actual_paired=stable(report_path),native_executed=False,actual160_reference_reexecuted=False,whole_original_numerical_body_unchanged=True))
print(json.dumps(dict(status='SOURCE_READY_STARTING_COMPLETE160',root=str(R),source=SOURCE_SHA,native=ELF_SHA)),flush=True)
receipt=None;error=None;summary=None
try:
 receipt=process.execute(command,out,3600,cwd=R)
 need(receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup'),'complete original native160 supervisor terminal')
 native_path=runtime.parent/'native160-v1/report.json'
 report=json.loads(native_path.read_bytes())
 need(report['status']=='PASS_COMBINED2806_NORMAL160_NATIVE' and len(report['rows'])==len(report['sessions'])==160 and not report['failures'] and report['source']==SOURCE_SHA and report['native']==ELF_SHA,'complete native160 report')
 for row,session in zip(report['rows'],report['sessions']):
  need(not row['differences'] and row['complete_owner_reclamation'] and row['all_original_tensor_owner_predicates'] and row['exact_public_reference_census'] and session['exit_code']==0 and session['stdout_EOF'] and session['stderr_EOF'],'every normal numerical Owner and final release result')
 bootstrap=json.loads((runtime.parent/'bootstrap-outcome.json').read_bytes())
 need(bootstrap['status']=='PASS_NEW_COMBINED2806_RETAINED_VIEW160_NATIVE' and len(bootstrap['permitted_native_processes'])==160 and not bootstrap['audit_violations'] and bootstrap['whole_original_file_count']==2293 and bootstrap['whole_original_byte_count']==505889723 and bootstrap['frozen_input_census_unchanged'],'complete original source/transport census and audit')
 totals={k:sum(row[k] for row in report['rows']) for k in ('clone_calls','backward_calls','retention_calls','view_calls','view_retention_calls','standalone_view_backward')}
 totals['early_public_view_release']=sum(row['view_public_release'] is not None for row in report['rows'])
 expected=dict(clone_calls=288,backward_calls=640,retention_calls=576,view_calls=160,view_retention_calls=320,standalone_view_backward=16,early_public_view_release=96)
 need(totals==expected,'complete original160 case operation census')
 need(all(stable(Path(path))==identity for path,identity in originals.items()),'old physical original sources unchanged')
 summary=dict(status='PASS_NEW_COMBINED2806_COMPLETE_ORIGINAL160_NATIVE',cases=160,operations=totals,frames=sum(s['frames'] for s in report['sessions']),owners=sum(s['owner_observations'] for s in report['sessions']),source=SOURCE_SHA,native=ELF_SHA,report=stable(native_path),actual_torch_executed=False,independent_pure_executed=False)
 print(json.dumps(summary,sort_keys=True),flush=True)
except BaseException as exc:
 error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
 raise
finally:
 save(R/'outcome.json',dict(schema='heptatorch.combined2806.original160.new-desktop-authority.v1',status=summary['status'] if summary else 'FAIL_NEW_COMBINED2806_COMPLETE_ORIGINAL160_NATIVE',summary=summary,error=error,receipt=receipt,all_original_failures_preserved=True,new_memory_tampering_tests=False,prior_image_qualification_transferred=False))
