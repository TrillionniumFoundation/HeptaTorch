import hashlib,importlib.util,json,stat,sys
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/HeptaTorch-adam-default-step3695-source-H-v1")
TRANSPORT=Path('/tmp/HeptaTorch-adam-default-step3695-source-transport-v1.json')
WANT={"bytes":113731,"sha256":"b9923f64b10aefde655ff7b36d4e895e82ffd919dd1dd758f7a43e6992603237"}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path):
 b=path.lstat();need(stat.S_ISREG(b.st_mode) and b.st_nlink==1 and not path.is_symlink(),'ordinary complete input')
 raw=path.read_bytes();a=path.lstat();need(len(raw)==b.st_size and all(getattr(b,k)==getattr(a,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable input');return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source execution')
raw=read(TRANSPORT);need(pin(raw)==WANT,'entire frozen source transport')
data=json.loads(raw);need(data['schema']=='heptatorch.adam-default-step3695.source-transport.v1' and len(data['files'])==12 and len({r['path'] for r in data['files']})==12,'exact complete source transport inventory')
need(not ROOT.exists(),'fresh independent Adam3695 source output');ROOT.mkdir(mode=0o700)
package=ROOT/'source-package';package.mkdir()
for row in data['files']:
 n=PurePosixPath(row['path']);need(not n.is_absolute() and '..' not in n.parts and str(n)==row['path'],'ordinary source path')
 value=row['content'].encode();need(pin(value)=={k:row[k] for k in ('bytes','sha256')},'whole source transport row')
 target=package/str(n);target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as stream:stream.write(value)
 target.chmod(0o644);need(read(target)==value,'whole written source')
supervisor=Path('/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package/native-basis-process.py')
need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'complete original process supervisor')
spec=importlib.util.spec_from_file_location('adam3695_original_process',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
command=[sys.executable,'-I','-S','-B',str(package/'compose.py'),'--parent','/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta','--basis-package','/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package/source-package','--actual-parent','/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/source/aggregate.hepta','--output',str(ROOT/'source')]
logs=ROOT/'process';logs.mkdir()
def save(path,value):
 with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
save(logs/'request.json',dict(argv=command,cwd=str(ROOT),timeout_seconds=1200))
terminal=P.execute(command,logs,1200,cwd=ROOT,mirror_stderr=True)
save(logs/'terminal.json',terminal)
bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
for channel in ('stdout','stderr'):
 need(pin(read(logs/('runner.'+channel)))==dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']),'whole original phase stream')
need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in bad),'complete original source terminal')
proof=read(ROOT/'source/source-admission.json');report=json.loads(proof)
need(report['status']=='PASS_COMPLETE_ADAM_DEFAULT_STEP3695_SOURCE_ONLY' and report['functions']==3695 and report['unchanged_parent_functions']==3689 and report['whole_common3692_source_inverse'] and report['all_original_source_controls_reexecuted'],'whole actual source proof')
need(read(TRANSPORT)==raw,'whole source transport unchanged')
result=dict(schema='heptatorch.adam3695.source-execution.v1',status='PASS_COMPLETE_ACTUAL_SOURCE_ONLY',source=report['source'],source_proof=pin(proof),transport=pin(raw),source_files=12,original_basis_files=353,terminal=terminal,native_executed=False,numerical_qualification_transferred=False,full_PyTorch_rewrite_complete=False)
save(ROOT/'report.json',result)
print(json.dumps({k:result[k] for k in ('status','source','source_proof','source_files','original_basis_files')}),flush=True)
