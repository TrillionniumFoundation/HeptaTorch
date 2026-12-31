"""Assemble a fixed same-job CI seed; no HIA/native/numerical process executes."""
import ast,copy,hashlib,json,re,subprocess
from pathlib import Path
W=Path('/workspace/heptatorch-physical-cursor-u8-bulk-ci-v3-final')
FORMAL=Path('/workspace/heptatorch-physical-cursor-u8-bulk-formal-v2')
ORIGINAL=Path('/workspace/heptatorch-owner-bulk-formal-v3/original')
PRIOR_FORMAL=Path('/workspace/heptatorch-physical-cursor-formal-v1')
PREFIX='tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_ci_seed_v1/'
WF='.github/workflows/current110-capacity-souget-physical-u8-bulk-io-from-frozen.yml'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole generated output')
def main():
 files=[]
 def add(path,target):
  b=path.read_bytes()
  if target.endswith('.py'):ast.parse(b);compile(b,target,'exec')
  files.append(dict(name=target,path=str(path),install_target=target,**pin(b),git_blob_sha=git(b),encoding='base64'if target.endswith('.gz')else'utf-8'));return b
 derivation=json.loads((FORMAL/'DERIVATION_REPORT.json').read_bytes())
 need(derivation['status']=='PASS_COMPLETE_SEVEN_CONTROLLER_DERIVATIONS'and len(derivation['files'])==7 and sum(x['edits']for x in derivation['files'])==124,'actual completed seven controllers')
 for p in sorted(FORMAL.rglob('*')):
  if p.is_file()and'actual-preparation'not in p.parts:add(p,PREFIX+'actual-controls/'+str(p.relative_to(FORMAL)))
 inputs_raw=(ORIGINAL/'INPUTS.json').read_bytes();inputs=json.loads(inputs_raw);need(len(inputs)==18,'original18 closed controller population')
 for row in inputs:
  raw=(ORIGINAL/(row['name']+'.txt')).read_bytes();need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and git(raw)==row['git_sha'],'whole original parent controller '+row['name'])
  add(ORIGINAL/(row['name']+'.txt'),PREFIX+'original/'+row['name']+'.txt')
 add(ORIGINAL/'INPUTS.json',PREFIX+'original/INPUTS.json')
 source=json.loads((W/'SOURCE_CAPSULE_FROZEN_COMPONENTS.json').read_bytes());need(len(source['files'])==16 and source['logical_files']==118 and source['unique_payloads']==107,'whole frozen v5 component population')
 for row in source['files']:files.append(dict(row,name=row['install_target'],path=None,encoding='utf-8',already_full_Git_readback=True))
 original={row['name']:(ORIGINAL/(row['name']+'.txt')).read_bytes()for row in inputs}
 prepare=(FORMAL/'PREPARE_FORMAL_BULK_IO.py').read_bytes();ns=dict(__name__='fixed_workflow_derivation_only',__file__=str(FORMAL/'PREPARE_FORMAL_BULK_IO.py'));exec(compile(prepare,ns['__file__'],'exec'),ns)
 entry=original['entry'];old=ns['value_source'](entry,'EXPECTED_PROFILE');new=repr(dict(bytes=28635,sha256='1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263')).encode()
 need(entry.count(old.encode())==1,'one entry profile');entry=entry.replace(old.encode(),new)
 sup=original['supervisor'];edits=[]
 def edit(a,b,count=1):
  nonlocal sup
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  need(sup.count(a)==count,'exact independently derived supervisor edit')
  for _ in range(count):
   before=sup;at=before.index(a);sup=before[:at]+b+before[at+len(a):];need(sup[:at]+a+sup[at+len(b):]==before,'entire supervisor inverse');edits.append(dict(offset=at,before=pin(before),after=pin(sup),old_utf8=a.decode(),new_utf8=b.decode()))
 edit(ns['value_source'](sup,'EXPECTED_ENTRY'),repr(pin(entry)))
 edit('with_name("current110.py")','with_name("current110_capacity_souget_physical_u8_bulk_io.py")')
 edit('dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")','dict(bytes=18797,sha256="96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051")')
 edit('dict(bytes=18797,sha256="1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717")','dict(bytes=18797,sha256="e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")')
 edit('assert imported_calls==26562','assert imported_calls==26588');edit('44441','44444',2);edit('210404','210372',2)
 need(ns['defs'](entry)==ns['defs'](original['entry'])and ns['defs'](sup)==ns['defs'](original['supervisor']),'all entry and supervisor algorithms retained')
 for name,raw in [('entry.py',entry),('supervisor.py',sup)]:write(W/'expected'/name,raw);add(W/'expected'/name,PREFIX+'expected/'+name)
 relation=enc(dict(before=dict(pin(original['supervisor']),whole_utf8=original['supervisor'].decode()),after=dict(pin(sup),whole_utf8=sup.decode()),steps=edits,entry=pin(entry),whole_algorithms_unchanged=True,actual_native_execution=False));write(W/'EXPECTED_SUPERVISOR_FULL_RELATION.json',relation);add(W/'EXPECTED_SUPERVISOR_FULL_RELATION.json',PREFIX+'EXPECTED_SUPERVISOR_FULL_RELATION.json')
 inner=ns['make_workflow'](json.loads(original['workflow']),dict(supervisor=sup));inner_raw=enc(inner)
 write(W/'EXPECTED_FORMAL_WORKFLOW.json',inner_raw);add(W/'EXPECTED_FORMAL_WORKFLOW.json',PREFIX+'EXPECTED_FORMAL_WORKFLOW.json')
 outer=copy.deepcopy(inner);outer['name']='Frozen bulk I/O complete source toolchain4 fresh65 machine64 original3043'
 outer['on']={'workflow_dispatch':{},'push':{'branches':['main'],'paths':[WF]}}
 steps=outer['jobs']['cold-build']['steps']
 checkout=next(s for s in steps if s.get('uses','').startswith('actions/checkout@'))
 checkout['with']['sparse-checkout']+='\n/'+PREFIX+'\n/tools/current_runtime/current110_physical_cursor_u8_bulk_io_candidate_v1/source-v5-capsule/\n/'+WF+'\n'
 bootstrap=dict(name='Restore frozen v5 source and derive complete same-head formal endpoint',id='prepare-bulk',**{'timeout-minutes':4},run='''set -euo pipefail
unit="heptatorch-current110-bulk-preparation-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
sudo systemd-run --unit="$unit" --service-type=exec --wait --pipe --collect --quiet \\
  --property=MemoryMax=2147483648 --property=MemoryAccounting=yes \\
  --property=RuntimeMaxSec=180s --property=TimeoutStopSec=5s --property=KillMode=control-group \\
  --property=LimitCPU=120 --property=Nice=19 \\
  --property="User=$(id -un)" --property="Group=$(id -gn)" \\
  --property="WorkingDirectory=$GITHUB_WORKSPACE" \\
  /usr/bin/python3 -I -S -B "$GITHUB_WORKSPACE/'''+PREFIX+'''BOOTSTRAP.py" \\
  --repo "$GITHUB_WORKSPACE" --head "$GITHUB_SHA" --output "$CURRENT110_CI_ROOT/bootstrap"
''')
 steps.insert(2,bootstrap)
 bridge=next(s for s in steps if s.get('id')=='original3043-tests');steps.remove(bridge);source_index=next(i for i,s in enumerate(steps)if s.get('id')=='source');steps.insert(source_index,bridge)
 outer['concurrency']={'group':'heptatorch-physical-u8-bulk-io-from-frozen-${{ github.ref }}','cancel-in-progress':False}
 inner_ids={s['id']:s for s in inner['jobs']['cold-build']['steps']if'id'in s};outer_ids={s['id']:s for s in steps if'id'in s}
 for name,s in inner_ids.items():need(outer_ids[name]==s,'all original identified stage commands/conditions/budgets unchanged '+name)
 need(outer['jobs']['cold-build']['timeout-minutes']==150 and len(steps)==14,'single job original150min plus one bounded preparation')
 for s in steps:
  if'run'in s:subprocess.run(['/usr/bin/bash','-n'],input=s['run'].encode(),check=True)
 write(W/'WORKFLOW.yml',enc(outer));add(W/'WORKFLOW.yml',WF)
 mapping=enc(dict(schema='heptatorch.bulk-io.same-job-workflow-relation.v1',generated_formal_workflow=pin(inner_raw),outer_workflow=pin(enc(outer)),all_original_identified_stages_byte_identical=True,original_bridge_moved_before_source=True,added_only_bootstrap_stage=bootstrap,original_job_timeout_minutes=150,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,new_preparation_memory_bytes=2147483648,new_preparation_cpu_seconds=120,new_preparation_wall_seconds=180,original_population=3043,original_batches=24,original_children=48));write(W/'WORKFLOW_STAGE_RELATION.json',mapping);add(W/'WORKFLOW_STAGE_RELATION.json',PREFIX+'WORKFLOW_STAGE_RELATION.json')
 precommit=json.loads(Path('/workspace/heptatorch-physical-cursor-u8-bulk-ci-v3/PRECOMMIT_DELIVERY_V3.json').read_bytes());need(precommit['status']=='PASS_PRECOMMIT_COMPLETE26_AND_SOURCE_PREFLIGHT_ONLY'and precommit['files_count']==26,'all26 complete precommitted endpoints')
 for row in precommit['files']:add(Path(row['path']),row['install_target'])
 r54=json.loads((PRIOR_FORMAL/'R54_FIXED_INPUTS.json').read_bytes())
 frozen=json.loads(original['frozen']);profile=json.loads(original['profile'])
 manifest=dict(schema='heptatorch.bulk-io.same-job-bootstrap-inputs.v1',files=files,actual_controller_derivation=derivation,source_components=source['files'],source_capsule=dict(compressed=source['complete_source_v5_gzip'],decoded_tar=source['decoded_tar']),source_profile=dict(bytes=28635,sha256='1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263'),r54_inputs=r54,all14_original_limits=profile['original14_limits'],original3043_frozen=pin(original['frozen']),original3043_population=3043,batches=24,children=48,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,known_parent_main='650e6e4e1ed21abe71e5bdca98d110dece06d6d5',local_session26525_terminal='UNKNOWN',precommitted_formal_endpoints=precommit['files'],historical_native_or_case_qualification_inherited=False,expected_entry=pin(entry),expected_supervisor=pin(sup),expected_formal_workflow=pin(inner_raw))
 mraw=enc(manifest);write(W/'BOOTSTRAP_INPUTS.json',mraw);add(W/'BOOTSTRAP_INPUTS.json',PREFIX+'BOOTSTRAP_INPUTS.json')
 template=(W/'BOOTSTRAP.template.py').read_bytes();need(template.count(b'__EXPECTED_INPUTS__')==1,'one whole bootstrap manifest marker');bootstrap_raw=template.replace(b'__EXPECTED_INPUTS__',repr(pin(mraw)).encode());ast.parse(bootstrap_raw);compile(bootstrap_raw,'BOOTSTRAP.py','exec')
 write(W/'BOOTSTRAP.py',bootstrap_raw);add(W/'BOOTSTRAP.py',PREFIX+'BOOTSTRAP.py');add(W/'BOOTSTRAP.template.py',PREFIX+'BOOTSTRAP.template.py');add(W/'PREPARE_CI_SEED.py',PREFIX+'PREPARE_CI_SEED.py')
 # No native qualification is inferred from source assembly or Bash/AST checks.
 report=dict(schema='heptatorch.bulk-io.same-job-ci-local-delivery.v1',status='CODE_AND_FIXED_INPUTS_READY_ACTUAL_CI_PENDING',files=files,files_count=len(files),total_bytes=sum(r['bytes']for r in files),workflow=WF,seed_prefix=PREFIX,manifest=pin(mraw),bootstrap=pin(bootstrap_raw),expected_entry=pin(entry),expected_supervisor=pin(sup),complete_original_controller_derivations=7,complete_original_derivation_steps=124,complete_source_capsule_components=16,source_logical_files=118,all14_original_limits=profile['original14_limits'],original3043_population=3043,batches=24,children=48,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,entire_single_job_continues_after_preparation=True,local_session26525_terminal='UNKNOWN',precommitted_formal_files=26,new_bootstrap_executed=False,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
 write(W/'LOCAL_DELIVERY.json',enc(report));print(json.dumps(dict(status=report['status'],files=len(files),bytes=report['total_bytes'],manifest=pin(mraw),bootstrap=pin(bootstrap_raw),expected_supervisor=pin(sup),workflow=WF),sort_keys=True))
if __name__=='__main__':main()

