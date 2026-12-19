"""Explicit whole physical bindings for fresh3837 source/projection reports.

Only actual report paths and complete report identities vary. Frozen source,
tools, budgets and mathematical gates do not. No producer runs in this module.
"""
from pathlib import Path
import hashlib,json,stat
SCHEMA='heptatorch.joint3837.portable-complete-input-binding.v1'
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
STAGE_LOCK=dict(bytes=8275,sha256='d7e1299b7f72bd0608407ad9847ad64d6b7650d6608058982c8f83a9694dfe0a')
PREPARER_LOCK=dict(bytes=1331,sha256='6dc250cdefce70886cd2e0b5abdc08d6db84dbbce13e3e619b325c2acd49b0dd')
PARENT_PROJECTION_LOCK=dict(bytes=2889,sha256='7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede')
ROOT_NAMES=('source_root','source_package','projection_package','preflight','basis','canonical','source_control','preparer_package','preparer_control')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole_inverse(before,after,d,edits='changes',implicit_one=False):
 need(pin(before)==d['original']and pin(after)==d['derived'],'whole portable inverse identities');value=before
 for e in d[edits]:
  need(not implicit_one or set(e)=={'before','after'},'exact original implicit-one edit schema');count=1 if implicit_one else e['count']
  a,b=e['before'].encode(),e['after'].encode();need(value.count(a)==count,'whole portable forward count');value=value.replace(a,b)
 need(value==after,'whole portable forward bytes')
 for e in reversed(d[edits]):
  count=1 if implicit_one else e['count'];a,b=e['before'].encode(),e['after'].encode();need(value.count(b)==count,'whole portable reverse count');value=value.replace(b,a)
 need(value==before,'whole original inverse bytes')
 return dict(original=pin(before),derived=pin(after),changes=len(d[edits]),whole_forward=True,whole_reverse=True)
def report_paths(roots):
 need(set(roots)==set(ROOT_NAMES),'all nine explicit roots and no extras');r={n:Path(v)for n,v in roots.items()}
 for n,p in r.items():need(p.is_absolute()and str(p.resolve(strict=True))==str(p),'canonical existing explicit root '+n)
 need(r['preflight']==r['projection_package'].parent/'actual-preflight/preflight/report.json','preflight belongs to selected projection output')
 result=dict(source_proof=r['source_root']/'source-admission.json',preflight=r['preflight'],supervised_preflight=r['preflight'].parent.parent/'report.json',adaptation=r['projection_package'].parent/'adaptation.json',original_supervisor_request=r['projection_package'].parent/'original-supervisor-request.json',old_admit_status_proof=r['projection_package'].parent/'old-admit-status-proof.json')
 for n,d in [('source',r['source_control']),('preparer',r['preparer_control'])]:
  for k,f in [('request','request-intent.json'),('terminal','terminal.json'),('runner','runner.json'),('stdout','runner.stdout'),('stderr','runner.stderr')]:result[n+'_phase_'+k]=d/f
 return result
def capture(**roots):
 roots={n:str(Path(v).resolve(strict=True))for n,v in roots.items()};paths=report_paths(roots);rows={}
 for n,p in paths.items():
  s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary single-link report mode '+n);b=p.read_bytes()
  need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'entire stable report capture '+n);rows[n]=dict(path=str(p),**pin(b),mode=0o644)
 return dict(schema=SCHEMA,roots=roots,reports=rows,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600)
def validate_shape(binding):
 need(type(binding)is dict and set(binding)=={'schema','roots','reports','original_phase_timeout_seconds','original_outer_timeout_seconds'},'closed complete binding')
 need(binding['schema']==SCHEMA and binding['original_phase_timeout_seconds']==1200 and binding['original_outer_timeout_seconds']==3600,'all original portable budgets');paths=report_paths(binding['roots'])
 need(set(binding['reports'])==set(paths),'every complete bound report and no extras')
 for n,p in paths.items():
  x=binding['reports'][n];need(type(x)is dict and set(x)=={'path','bytes','sha256','mode'},'closed bound report row '+n)
  need(x['path']==str(p)and type(x['bytes'])is int and x['bytes']>=0 and x['mode']==0o644,'exact report path length mode '+n)
  need(type(x['sha256'])is str and len(x['sha256'])==64 and all(c in '0123456789abcdef'for c in x['sha256']),'complete SHA256 '+n)
 return paths
def validate(binding,read):
 paths=validate_shape(binding);r={n:Path(v)for n,v in binding['roots'].items()};raw={n:read(p,binding['reports'][n])for n,p in paths.items()};docs={n:json.loads(b)for n,b in raw.items()if not n.endswith(('_stdout','_stderr'))}
 def closed(root,lock_name,want,count):
  lock=json.loads(read(root/lock_name,want));names={x['path']for x in lock['files']}|{lock_name}
  need(len(names)==count and len(lock['files'])==count-1 and not any(p.is_symlink()for p in root.rglob('*')),'whole declared source population')
  need({p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed whole source population')
  for x in lock['files']:read(root/x['path'],x)
  return lock
 stage_lock=closed(r['source_package'],'stage-lock.json',STAGE_LOCK,46);closed(r['preparer_package'],'source-lock.json',PREPARER_LOCK,8);stage=r['source_package'];prep=r['preparer_package']
 inverses=dict(source_original=whole_inverse(read(stage/'basis-source-stage.py'),read(stage/'basis-source_stage.py'),json.loads(read(stage/'source-stage-inverse.json')),edits='edits'),source_portable=whole_inverse(read(stage/'basis-source_stage.py'),read(stage/'source_stage.py'),json.loads(read(stage/'portable-stage-inverse.json'))),source_guard=whole_inverse(read(stage/'basis-guard.py'),read(stage/'guard.py'),json.loads(read(stage/'guard-inverse.json')),edits='edits',implicit_one=True))
 inverses['preparer_original']=whole_inverse(read(prep/'basis-prepare-reshape113.py'),read(prep/'basis-current-prepare.py'),json.loads(read(prep/'prepare-inverse.json')))
 inverses['preparer_portable']=whole_inverse(read(prep/'basis-current-prepare.py'),read(prep/'prepare.py'),json.loads(read(prep/'portable-prepare-inverse.json')))
 def phase(n):
  q=docs[n+'_phase_request'];t=docs[n+'_phase_terminal']
  need(set(q)=={'argv','cwd','timeout_seconds','original_supervisor'},'entire original phase request schema')
  need(q['timeout_seconds']==1200 and q['original_supervisor']==SUPERVISOR and Path(q['cwd']).is_absolute(),'same original supervisor and phase budget')
  need(t==docs[n+'_phase_runner']and t['argv']==q['argv'],'two complete identical phase terminal records')
  need(t['started']and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stderr_bytes']==0 and t['timeout_seconds']==1200 and not any(t.get(k)for k in BAD),'complete successful original phase terminal')
  for c in ('stdout','stderr'):need(pin(raw[n+'_phase_'+c])==dict(bytes=t[c+'_bytes'],sha256=t[c+'_sha256']),'entire original phase stream '+c)
  argv=q['argv'];need(type(argv)is list and all(type(x)is str for x in argv)and Path(argv[0]).is_absolute()and argv[1:4]==['-I','-S','-B'],'entire isolated phase argv');return argv
 argv=phase('source');names=['--parent-source-root','--parent-build-root','--parent-source-package','--basis','--current-body-capture','--output']
 need(len(argv)==17 and argv[4]==str(stage/'source_stage.py')and argv[5::2]==names,'entire source stage and six argument pairs');args=dict(zip(argv[5::2],argv[6::2]))
 need(args['--basis']==str(r['basis'])and args['--output']==str(r['source_root']),'source phase physically binds selected source and basis');read(stage/'basis-process.py',SUPERVISOR)
 proof=docs['source_proof'];parent_raw=read(r['source_root']/'parent-admission.json',proof['parent_original_admission']);parent=json.loads(parent_raw)
 expected=set(parent['inputs'])|{str(stage/x['path'])for x in stage_lock['files']}|{str(stage/'stage-lock.json'),args['--current-body-capture'],str(r['source_root']/'grafted/aggregate.hepta'),str(r['source_root']/'focused-source-report.json')}
 need(len(parent['inputs'])==654 and len(expected)==702 and set(proof['inputs'])==expected,'exact parent654 plus stage46 and direct source read union')
 parent_build=Path(args['--parent-build-root']);parent_outer=json.loads(read(parent_build.parent/'report.json'));parent_argv=parent_outer['process']['argv']
 need(len(parent_argv)==19 and parent_argv[15]=='--projection-package'and parent_argv[17]=='--canonical-source','whole parent cold adapter arguments');parent_adapter=Path(parent_argv[16]);closed(parent_adapter,'source-lock.json',PARENT_PROJECTION_LOCK,14)
 prepare_argv=phase('preparer')
 expected_argv=[argv[0],'-I','-S','-B',str(prep/'prepare.py'),'--basis',str(r['basis']),'--source-root',str(r['source_root']),'--parent-source',str(Path(args['--parent-source-root'])/'aggregate.hepta'),'--parent-original-projection',str(parent_build/'reachable/original-project/aggregate.hepta'),'--adapter',str(parent_adapter),'--canonical-source',str(r['canonical']),'--component',str(stage),'--source-proof-bytes',str(binding['reports']['source_proof']['bytes']),'--source-proof-sha256',binding['reports']['source_proof']['sha256'],'--output',str(r['projection_package'].parent)]
 need(prepare_argv==expected_argv,'all ten explicit preparer arguments and actual source proof identity');adapt=docs['adaptation']
 need(adapt['schema']=='heptatorch.joint3837.projection-policy-whole-inverse.v1'and adapt['status']=='PASS_POLICY_FULL_SOURCE_AND_PROJECTION_INVERSES_ONLY','entire portable policy adaptation outcome')
 need(adapt['source_proof']==pin(raw['source_proof'])and adapt['source']==proof['source']and adapt['parent']==proof['parent'],'whole actual source proof joins policy proof')
 need(adapt['all_original_budgets_unchanged']and adapt['whole_component_projections']and not adapt['native_executed']and not adapt['Torch_executed'],'unchanged source-only scope')
 inverses['policy']=whole_inverse(read(parent_adapter/'policy.json'),read(r['projection_package']/'policy.json'),adapt['whole_policy_inverse'])
 old_lock_raw=read(parent_adapter/'source-lock.json',adapt['whole_lock_inverse']['original']);new_lock_raw=read(r['projection_package']/'source-lock.json',adapt['whole_lock_inverse']['derived']);old_lock,new_lock=json.loads(old_lock_raw),json.loads(new_lock_raw)
 need(old_lock.keys()==new_lock.keys()and {k:v for k,v in old_lock.items()if k!='files'}=={k:v for k,v in new_lock.items()if k!='files'},'all non-row projection lock fields equal')
 need(len(old_lock['files'])==len(new_lock['files'])==13 and adapt['whole_lock_inverse']['only_changed_row']=='policy.json','only explicit whole policy lock row may change');changed=[]
 for old,new in zip(old_lock['files'],new_lock['files'],strict=True):
  need(old['path']==new['path'],'complete unchanged projection member order')
  if old!=new:
   changed.append(old['path']);need(old['path']=='policy.json'and {k:old[k]for k in ('bytes','sha256')}==pin(read(parent_adapter/'policy.json'))and {k:new[k]for k in ('bytes','sha256')}==pin(read(r['projection_package']/'policy.json')),'whole policy row matches complete bytes')
  else:need(read(parent_adapter/old['path'],old)==read(r['projection_package']/new['path'],new),'each complete original projection source unchanged')
 expected_unchanged=[{k:row[k]for k in ('path','bytes','sha256')}for row in old_lock['files']if row['path']!='policy.json']
 need(changed==['policy.json']and adapt['unchanged_12_files']==expected_unchanged,'exact twelve original adapter source records with producer path/bytes/SHA schema')
 for path,row in adapt['inputs'].items():
  read(Path(path),row,row['mode']);need(identity(Path(path).lstat())==row['physical'],'entire original preparer physical input identity retained')
 need(adapt['old_admission_status_proof']==pin(raw['old_admit_status_proof']),'whole original204 status proof joins adaptation')
 expected_supervisor=[argv[0],'-I','-S','-B',str(r['projection_package']/'run_supervised.py'),'--source',str(r['source_root']/'grafted/aggregate.hepta'),'--basis',str(r['basis']),'--canonical-source',str(r['canonical']),'--expected-source-lock-sha256',pin(new_lock_raw)['sha256'],'--output',str(r['preflight'].parent.parent)]
 need(docs['original_supervisor_request']==dict(argv=expected_supervisor,outer_timeout_seconds=3600,original_phase_seconds=1200),'entire original1200/3600 preflight supervisor request')
 return dict(source_args=args,source_python=argv[0],source_phase_request=docs['source_phase_request'],source_phase_terminal=docs['source_phase_terminal'],whole_portable_inverses=inverses,source_inputs_union_count=len(expected),source_package_files=46,preparer_package_files=8,binding_schema=SCHEMA,all_bound_reports_complete=True)
