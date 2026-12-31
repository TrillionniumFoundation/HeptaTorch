import ast,copy,hashlib,json
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-precision-capacity-applications-v2')
OUT=ROOT/'prepared'
ORIGINAL=Path('/workspace/heptatorch-precision-capacity-applications-v2/original')
INTEGRATION=Path('/workspace/heptatorch-precision-capacity-integration-v2/prepared')
OLD_DRIVER=Path('/workspace/heptatorch-precision-capacity-integration-v2/original/current110_ci.py')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,raw):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);return dict(name=name,**pin(raw),git_blob=git(raw))
def functions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])+b'\n'for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def constant(raw,name):return ast.literal_eval(next(n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)))
def metadata_relation(old,new):
 a=json.loads(old);b=json.loads(new);edits=[]
 def walk(x,y,path):
  if type(x)is dict and type(y)is dict and set(x)==set(y):
   for k in sorted(x):walk(x[k],y[k],path+[k])
  elif type(x)is not type(y)or x!=y:edits.append(dict(path=path,before=x,after=y))
 walk(a,b,[])
 for reverse in(False,True):
  v=copy.deepcopy(b if reverse else a)
  for e in reversed(edits)if reverse else edits:
   x,y=(e['after'],e['before'])if reverse else(e['before'],e['after'])
   if not e['path']:need(v==x,'root metadata');v=copy.deepcopy(y);continue
   d=v
   for k in e['path'][:-1]:d=d[k]
   need(d[e['path'][-1]]==x,'whole metadata field');d[e['path'][-1]]=copy.deepcopy(y)
  need(v==(a if reverse else b),'entire metadata reverse')
 return dict(schema='heptatorch.capacity-applications.whole-metadata-inverse.v2',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),edits=edits,whole_forward_equal=True,whole_inverse_equal=True)

new_paths={n:'tools/current_runtime/'+n for n in('current110_capacity_api112.py','current110_capacity_copy_fixed.py','current110_capacity_sgd_lifecycle.py')}
for n in('TRANSITION.py','CI_ADMISSION.py','FACTORY.py','CI_BRIDGE.py'):new_paths[n]='tools/current_runtime/current110_capacity_apps/'+n
new_paths['COPY_FIXED_FROZEN_INPUTS.json']='tests/current110_capacity_apps/COPY_FIXED_FROZEN_INPUTS.json'
runtime={path:dict(**pin((OUT/n).read_bytes()),git_blob=git((OUT/n).read_bytes()))for n,path in new_paths.items()}
api_inputs=constant((ORIGINAL/'current110_api112.py').read_bytes(),'INPUT_PINS')
api_original={'tools/current_runtime/current110_api112/'+n:p for n,p in api_inputs.items()if n!='CI_ADMISSION.py'}
copy_frozen=json.loads((ORIGINAL/'COPY_FIXED_FROZEN_INPUTS.json').read_bytes())
copy_original={r['path']:{k:r[k]for k in('bytes','sha256')}for r in copy_frozen['original'].values()}
copy_refs={f:{r['path']:{k:r[k]for k in('bytes','sha256')}for r in h['files'].values()}for f,h in copy_frozen['historical'].items()}
sgd_fixed=constant((ORIGINAL/'current110_sgd_lifecycle.py').read_bytes(),'FIXED')
sgd_original={'tools/current_runtime/current110_sgd_lifecycle/original/'+n:p for n,p in sgd_fixed['original_files'].items()}
for n,k in(('SGD_RUN.py','worker'),('SGD_RUN_WHOLE_INVERSE.json','inverse')):sgd_original['tools/current_runtime/current110_sgd_lifecycle/'+n]=sgd_fixed[k]
families={
 'api112':dict(entry=new_paths['current110_capacity_api112.py'],cases=112,memory_max_bytes=536870912,timeout_seconds=130,nice=19),
 'copy112':dict(entry=new_paths['current110_capacity_copy_fixed.py'],cases=112,memory_max_bytes=4294967296,timeout_seconds=420,nice=19),
 'fixed208':dict(entry=new_paths['current110_capacity_copy_fixed.py'],cases=208,memory_max_bytes=4294967296,timeout_seconds=420,nice=19),
 'sgd-lifecycle':dict(entry=new_paths['current110_capacity_sgd_lifecycle.py'],cases=164,memory_max_bytes=4294967296,timeout_seconds=900,nice=19)}
manifest=dict(schema='heptatorch.capacity-applications.fixed-assets.v2',runtime=runtime,
 original=dict(api112=api_original,copy112={**copy_original,**copy_refs['copy112']},fixed208={**copy_original,**copy_refs['fixed208']},**{'sgd-lifecycle':sgd_original}),
 families=families,base_driver=dict(path='tools/current_runtime/current110_capacity_ci.py',**pin((INTEGRATION/'current110_capacity_ci.py').read_bytes())),
 active_PROFILE_modified=False,candidate_application_results=None,numerical_qualification=None)
manifest_raw=enc(manifest);rows=[save('APPLICATION_ASSETS.json',manifest_raw)]
source=OLD_DRIVER.read_bytes();fn=functions(source)
observer=fn['observe_limits'];old=observer
observer=observer.replace(b'def observe_limits(',b'def observe_application_limits(',1)
a=b'heptatorch-current110-(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical)-[0-9]+-[0-9]+'
b=b'heptatorch-current110-capacity-(?:api112|copy112|fixed208|sgd-lifecycle)-[0-9]+-[0-9]+'
need(observer.count(a)==1,'whole original resource regex');observer=observer.replace(a,b,1)
start=source.index(b'        elif args.stage == "api112":\n')
end=source.index(b'        elif args.stage.startswith("original3043-"):\n',start)
body=source[start:end]
validation=b'def validate_application(args,output,native_result,machine_result,native_report,machine_report,bind):\n    report={}\n    if True:\n        if args.stage is None:raise ValueError("explicit original application family")\n'+body+b'        else:raise ValueError("unsupported original application family")\n    return result,report\n\n'
header=(ROOT/'OUTER_HEADER.py.txt').read_bytes().replace(b'@@MANIFEST_PIN@@',repr(pin(manifest_raw)).encode())
helpers=b'\n\n'.join(fn[n]for n in('need','identity','plain_path','version','read','parse','save','duration_seconds','child'))
driver=header+b'\n'+helpers+b'\n'+observer+b'\n'+validation+(ROOT/'OUTER_MAIN.py.txt').read_bytes()
ast.parse(driver);compile(driver,'current110_capacity_apps_ci.py','exec',dont_inherit=True,optimize=0)
need(driver.count(body)==1 and all(driver.count(fn[n])==1 for n in('need','identity','plain_path','version','read','parse','save','duration_seconds','child')),'whole original observers/process/result blocks retained')
rows.append(save('current110_capacity_apps_ci.py',driver))
rows.append(save('ORIGINAL_OUTER_BLOCK_RELATION.json',enc(dict(schema='heptatorch.capacity-applications.whole-original-blocks.v2',original=dict(**pin(source),git_blob=git(source)),derived=dict(**pin(driver),git_blob=git(driver)),original_functions={n:dict(**pin(fn[n]),whole_utf8=fn[n].decode())for n in('need','identity','plain_path','version','read','parse','save','duration_seconds','child')},whole_original_application_validation=dict(**pin(body),whole_utf8=body.decode()),original_resource_observer=dict(**pin(old),whole_utf8=old.decode()),derived_resource_observer=dict(**pin(observer),whole_utf8=observer.decode()),only_resource_name_and_exact_service_pattern_changed=True))))
collector=(INTEGRATION/'current110_capacity_collect.py').read_bytes();old_collector=collector
stage_node=next(n for n in ast.parse(collector).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='STAGES'for t in n.targets));oldstage=collector.splitlines(keepends=True)[stage_node.lineno-1]
stages=constant(collector,'STAGES');collector=collector.replace(oldstage,('STAGES='+repr(stages+tuple('capacity-'+f for f in families))+'\n').encode(),1)
need(functions(collector)==functions(old_collector),'all original collector functions byte equal')
rows.append(save('current110_capacity_apps_collect.py',collector));rows.append(save('COLLECTOR_WHOLE_RELATION.json',enc(dict(schema='heptatorch.capacity-applications.whole-source-relation.v2',before=dict(**pin(old_collector),whole_utf8=old_collector.decode()),after=dict(**pin(collector),whole_utf8=collector.decode()),edits=[dict(offset=old_collector.index(oldstage),removed=oldstage.decode(),inserted=('STAGES='+repr(stages+tuple('capacity-'+f for f in families))+'\n'))],all_original_functions_equal=True))))
workflow_raw=(INTEGRATION/'current110-capacity.yml').read_bytes();workflow=json.loads(workflow_raw);steps=workflow['jobs']['capacity']['steps']
checkout=next(s for s in steps if s.get('uses','').startswith('actions/checkout@'))
extra_paths=['tools/current_runtime/current110_capacity_apps/','tests/current110_capacity_apps/','tools/current_runtime/current110_api112/','tools/current_runtime/current110_sgd_lifecycle/','tests/current110_copy_fixed/','tools/current_runtime/r54_page_stack_probe_chain_v1/actual_complete/copy112_torch/','tools/current_runtime/r54_page_stack_probe_chain_v1/actual_complete/fixed208_torch/']
for p in extra_paths:
 checkout['with']['sparse-checkout']+='/'+p+'\n'
 workflow['on']['push']['paths'].append(p+'**')
checkout['with']['sparse-checkout']+='/.github/workflows/current110-capacity-applications.yml\n'
workflow['on']['push']['paths'].append('.github/workflows/current110-capacity-applications.yml')
workflow['concurrency']['group']='heptatorch-current110-capacity-applications-${{ github.ref }}'
syntax=next(s for s in steps if s['name']=='Parse all complete Python sources and workflow commands')
syntax['run']=syntax['run'].replace("Path('tests/current110_capacity')]","Path('tests/current110_capacity'),Path('tests/current110_capacity_apps'),Path('tools/current_runtime/current110_capacity_apps'),Path('tools/current_runtime/current110_api112'),Path('tools/current_runtime/current110_sgd_lifecycle'),Path('tests/current110_copy_fixed')]")
syntax['run']=syntax['run'].replace('.github/workflows/current110-capacity.yml','.github/workflows/current110-capacity-applications.yml')
control=dict(id='capacity-application-controls',name='Verify exact original application populations and independent candidate boundaries',run='set -euo pipefail\npython3 -I -S -B tests/current110_capacity_apps/test_applications.py --repo "$GITHUB_WORKSPACE" --output "$CURRENT110_CI_ROOT/capacity-application-controls.json" 2>&1 | tee "$CURRENT110_CI_ROOT/capacity-application-controls.log"\n',**{'timeout-minutes':5})
at=next(i for i,s in enumerate(steps)if s.get('id')=='source');steps.insert(at,control)
template=next(s for s in steps if s.get('id')=='capacity-machine')['run']
appsteps=[]
for family,policy in families.items():
 stage='capacity-'+family
 run=template.replace('capacity-machine',stage).replace('current110_capacity_ci.py','current110_capacity_apps_ci.py')
 run=run.replace('MemoryMax=4294967296','MemoryMax='+str(policy['memory_max_bytes'])).replace('RuntimeMaxSec=600s','RuntimeMaxSec='+str(policy['timeout_seconds'])+'s')
 appsteps.append(dict(id=stage,name='Execute complete original '+family+' on the private candidate',
  **{'if':"${{ !cancelled() && steps.capacity-readback.outcome == 'success' && steps.capacity-application-controls.outcome == 'success' }}"},run=run))
at=next(i for i,s in enumerate(steps)if s.get('id')=='capacity-collection');steps[at:at]=appsteps
collect=next(s for s in steps if s.get('id')=='capacity-collection');collect['run']=collect['run'].replace('current110_capacity_collect.py','current110_capacity_apps_collect.py')
workflow['name']='Isolated current110 capacity build and complete original applications'
artifact=next(s for s in steps if s.get('uses','').startswith('actions/upload-artifact@'))
artifact['with']['name']='current110-capacity-applications-complete-${{ github.run_id }}-${{ github.run_attempt }}'
newworkflow=enc(workflow);rows.append(save('current110-capacity-applications.yml',newworkflow));rows.append(save('WORKFLOW_WHOLE_INVERSE.json',enc(metadata_relation(workflow_raw,newworkflow))))
rows.append(save('OUTER_FILES.json',enc(rows)));print(json.dumps(dict(files=len(rows),driver=pin(driver),collector=pin(collector),workflow=pin(newworkflow),steps=len(steps),manifest=pin(manifest_raw)),sort_keys=True))
