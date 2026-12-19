"""Reconstruct3838 with the complete unchanged published source gates."""
from pathlib import Path
import base64,hashlib,json,os,stat,subprocess,sys,time,traceback
R=Path('/tmp/HeptaTorch-joint3838-public-source-H-v1')
G=Path('/tmp/HeptaTorch-joint3836-retain800-public-Make-v1/repository')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,b):
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete saved record')
raw=sys.stdin.buffer.read()
need(pin(raw)==dict(bytes=16532,sha256='8b576c5581503e6abb8cd25cbefc62fd73de5e32124858c62d9c772a6d7701d2'),'complete frozen source-input catalogue')
config=json.loads(raw);need(len(config['files'])==51,'whole51 public inputs')
R.mkdir(exist_ok=False);save('request-inputs.json',raw)
parent=Path(config['parent_root']);existing=Path(config['existing_repository'])
env=dict(os.environ,GIT_TERMINAL_PROMPT='0')
def git(args):
 p=subprocess.run(['git',*args],cwd=G,env=env,capture_output=True,timeout=1200)
 if p.returncode or args[0]=='fetch':
  tag='git-'+args[0];save(tag+'.stdout',p.stdout);save(tag+'.stderr',p.stderr);save(tag+'.json',encode(dict(exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr))))
 need(p.returncode==0,'fixed public git '+args[0]);return p.stdout
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original interpreter')
 parent_raw=(parent/'report.json').read_bytes();need(pin(parent_raw)==config['parent_report'],'complete current physical parent public report')
 proof=json.loads(parent_raw);need(proof['status']=='PASS_COMPLETE_FRESH_PORTABLE_PAIRED_BUILD'and proof['functions']==3836 and proof['units']==31 and proof['paired_products']==66 and proof['all_original800_definitions_retained']and proof['all_inputs_unchanged'],'complete parent reconstruction')
 save('parent-public-report.json',parent_raw)
 git(['fetch','--filter=blob:none','--no-tags','--depth=1','origin',config['commit']])
 need(git(['rev-parse','FETCH_HEAD']).decode().strip()==config['commit'],'exact public input commit')
 repository=R/'repository';repository.mkdir();seen=set()
 for row in config['files']:
  rel=Path(row['path']);need(not rel.is_absolute()and '..'not in rel.parts and row['path']not in seen,'closed unique source input');seen.add(row['path'])
  b=git(['cat-file','blob',config['commit']+':'+row['path']])
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'whole public source bytes and Git blob')
  p=repository/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  p.chmod(row['mode']);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and p.read_bytes()==b,'new complete source input')
 save('materialization.json',encode(dict(status='PASS_COMPLETE51_PUBLIC_SOURCE_INPUTS',commit=config['commit'],files=config['files'])))
 cold=repository/'tools/current_runtime/joint3837_fill_reshape_v1/evidence/complete-cold-J-originals-v2'
 index=json.loads((cold/'archive-index.json').read_bytes());pieces=[]
 for row in index['parts']:
  b=(cold/row['path']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and b.endswith(b'\n')and b.count(b'\n')==1,'whole historical archive text part')
  pieces.append(b[:-1])
 packed=base64.b64decode(b''.join(pieces),validate=True)
 need(pin(packed)==index['archive']==dict(bytes=892307,sha256='b47f69583a1a642fb53230f9dfdef8715235fb410751d67405027d654825792c'),'whole original historical archive')
 save('historical-J.tar.gz',packed)
 supervisor=existing/'tools/current_runtime/combined_scalar67_ad3836_v1/source-package/basis-process.py'
 runner=repository/'tools/current_runtime/joint3837_fill_reshape_v1/portable-source-v1/run_original_phase.py'
 def phase(name,argv):
  command=[sys.executable,'-I','-S','-B',str(runner),'--supervisor',str(supervisor),'--control',str(R/(name+'-control')),'--cwd',str(R),'--',*map(str,argv)]
  save(name+'-outer-request.json',encode(dict(argv=command,timeout_seconds=1260,original_phase_timeout_seconds=1200)))
  t=time.monotonic();p=subprocess.run(command,capture_output=True,timeout=1260);elapsed=time.monotonic()-t
  save(name+'-outer.stdout',p.stdout);save(name+'-outer.stderr',p.stderr)
  save(name+'-outer-terminal.json',encode(dict(exit_code=p.returncode,elapsed_seconds=elapsed,timeout_seconds=1260,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True)))
  need(p.returncode==0,'original phase '+name+' failed; all actual streams preserved')
  terminal=json.loads((R/(name+'-control')/'terminal.json').read_bytes())
  need(terminal['started']and terminal['exit_code']==0 and terminal['timeout_seconds']==1200 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0,'whole original successful phase terminal')
  need(not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'original process cleanup checks')
  return terminal
 history=phase('historical-J-recovery',[sys.executable,'-I','-S','-B',cold/'recover.py','--archive',R/'historical-J.tar.gz','--output',R/'historical-J/original'])
 original=R/'historical-J/original/admission-v2/admission.json'
 need(pin(original.read_bytes())==dict(bytes=1970697,sha256='4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b'),'entire original frozen source-function reference')
 run=repository/'tools/current_runtime/f32_saved_fill_incoming3838_v1/evidence/primary-full-source-v1/run_source.py'
 source_phase=phase('source',[sys.executable,'-I','-S','-B',run,'--parent',parent/'source/aggregate.hepta','--parent-source-package',parent/'inputs/package','--joint-package',existing/'tools/current_runtime/joint3837_fill_reshape_v1/source-stage-package','--incoming-package',repository/'tools/current_runtime/f32_saved_fill_incoming3838_v1/source-package','--verifier-package',repository/'tools/current_runtime/joint3837_fill_reshape_v1/admission-package-v1','--parent-admission-original',original,'--output',R/'actual'])
 result_raw=(R/'actual/source-report.json').read_bytes();result=json.loads(result_raw)
 need(result['status']=='PASS_COMPLETE_GRAFT_AND_ORIGINAL_SOURCE_GATES_ONLY'and result['functions']==3838 and result['source']==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')and result['all_inputs_rechecked']and result['audit']==dict(process_attempts=0,Torch_import_attempts=0),'whole current source result')
 report=dict(status='PASS_FRESH3838_COMPLETE_PUBLIC_SOURCE_GATES',source=result['source'],source_report=pin(result_raw),functions=3838,complete_public_inputs=len(seen),historical_reference_restoration=history,source_phase=source_phase,original_source_gate_unchanged=True,current_physical_J_pending=True,projection_capacity_pending=True,paired_native_pending=True,numerical_qualification_granted=False)
 save('report.json',encode(report));print(json.dumps({k:report[k]for k in('status','source','source_report','functions','complete_public_inputs')},sort_keys=True),flush=True)
except BaseException:
 save('failure.json',encode(dict(status='FAIL_FRESH3838_PUBLIC_SOURCE_GATES',error=traceback.format_exc())));raise
