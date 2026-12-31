import ast,copy,hashlib,json
from pathlib import Path
BASE=Path('/workspace/heptatorch-precision-capacity-applications-v2/original')
ROOT=Path('/dev/shm/heptatorch-precision-capacity-applications-v2')
OUT=ROOT/'prepared';OUT.mkdir(exist_ok=True)
PREFIX='tools/current_runtime/current110_capacity_apps'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return dict(name=n,**pin(b),git_blob=git(b))
def functions(b):
 lines=b.splitlines(keepends=True)
 return {x.name:b''.join(lines[x.lineno-1:x.end_lineno])for x in ast.parse(b).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
class Edit:
 def __init__(self,name):self.name=name;self.before=(BASE/name).read_bytes();self.b=self.before;self.steps=[]
 def add(self,label,a,b):
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
  need(a!=b and self.b.count(a)==1,'unique edit '+self.name+': '+label)
  at=self.b.index(a);new=self.b[:at]+b+self.b[at+len(a):]
  self.steps.append(dict(label=label,offset=at,removed=a.decode(),inserted=b.decode(),before=pin(self.b),after=pin(new)));self.b=new
 def assignment(self,name,value):
  node=next(n for n in ast.parse(self.b).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets))
  lines=self.b.splitlines(keepends=True);old=b''.join(lines[node.lineno-1:node.end_lineno]);self.add('exact '+name,old,name+'='+repr(value)+'\n')
 def save(self,newname,allow):
  v=self.before
  for s in self.steps:
   a=s['removed'].encode();b=s['inserted'].encode();at=s['offset'];need(pin(v)==s['before']and v[at:at+len(a)]==a,'full forward');v=v[:at]+b+v[at+len(a):];need(pin(v)==s['after'],'forward pin')
  need(v==self.b,'entire forward')
  for s in reversed(self.steps):
   a=s['removed'].encode();b=s['inserted'].encode();at=s['offset'];need(pin(v)==s['after']and v[at:at+len(b)]==b,'full reverse');v=v[:at]+a+v[at+len(b):];need(pin(v)==s['before'],'reverse pin')
  need(v==self.before,'entire reverse');ast.parse(self.b);compile(self.b,newname,'exec',dont_inherit=True,optimize=0)
  old,new=functions(self.before),functions(self.b);changed={n for n in old if new.get(n)!=old[n]}
  need(changed<=set(allow),'unexpected changed definitions '+str(changed-set(allow)))
  inverse=dict(schema='heptatorch.capacity-applications.complete-source-inverse.v2',before=dict(**pin(self.before),whole_utf8=self.before.decode()),after=dict(**pin(self.b),whole_utf8=self.b.decode()),steps=self.steps,whole_forward_equal=True,whole_inverse_equal=True,changed_original_definitions=sorted(changed),unchanged_original_definitions={n:pin(b)for n,b in old.items()if n not in changed},new_definitions={n:pin(b)for n,b in new.items()if n not in old})
  rows.append(put(newname,self.b));rows.append(put('inverses/'+newname+'.json',enc(inverse)))
  return self.b
rows=[]
transition=(ROOT/'TRANSITION.py').read_bytes();need(pin(transition)=={"bytes":12004,"sha256":"721af7eb9eb7165f8ff432ea53dba763ebde27b13258935dcad15b0ff4364dcf"},'exact transition helper');rows.append(put('TRANSITION.py',transition))
candidate=Path('/workspace/heptatorch-precision-capacity-ci-v2')
controllers={k:pin((candidate/'derived'/n).read_bytes())for k,n in [('cold','current110_supervised65.py'),('machine','current110_machine64.py')]}
newprofile=(candidate/'PROFILE.candidate.json').read_bytes();profile=json.loads(newprofile)
counts=dict(functions=4470,blocks=44443,instructions=210257,external_calls=26562,unit_count=64)
gate=Edit('CI_ADMISSION.py')
gate.assignment('CI_CONTROLLER_PINS',controllers);gate.assignment('CI_PROFILE_PIN',pin(newprofile))
common=ast.literal_eval(next(n.value for n in ast.parse(gate.b).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='CI_FIXED_COMMON'for t in n.targets)))
common['counts']=counts;gate.assignment('CI_FIXED_COMMON',common)
extra=(ROOT/'ADMISSION_ADDITION.py.txt').read_text().replace('@@HELPER_PIN@@',repr(pin(transition)))
gate.add('explicit complete source transition',"def api_ident(row):\n",extra+'def api_ident(row):\n')
gate.add('explicit actual candidate execution signature','def api_execution(take,evidence,kind):','def api_execution(take,evidence,kind,repository):')
gate.add('separate candidate stage names',"stage='native'if kind=='cold'else'machine';root=", "stage='capacity-native'if kind=='cold'else'capacity-machine';root=")
gate.add('actual candidate outer statuses',"expected_status='PASS_INDEPENDENT_NATIVE_BUILD_ONLY'if kind=='cold'else'PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY'","expected_status='PASS_FRESH_CAPACITY_NATIVE65_BUILD_ONLY'if kind=='cold'else'PASS_COMPLETE_CAPACITY_MACHINE64_ONLY'")
gate.add('actual candidate outer schema',"outer['schema']==start['schema']=='heptatorch.current110.independent-ci-stage.v1'","outer['schema']==start['schema']=='heptatorch.current110.capacity-ci-stage.v2'")
gate.add('actual private package checkout cwd',"need(child['cwd']==str(Path(request['package']).parent.parent),'actual checkout working directory')","need(child['cwd']==repository and outer['ci_root']==str(root.parent)and outer['job']=='capacity'\n         and outer['execution_origin']=='new-independent-CI-capacity-execution','actual checkout working directory and independent candidate invocation')")
gate.add('full actual candidate producer result',"result=outer['native_result'if kind=='cold'else'machine_result']","result=outer['stage_result']")
gate.add('same candidate run names',"nr.name=='native'and mr.name=='machine'","nr.name=='capacity-native'and mr.name=='capacity-machine'")
gate.add('bind full source transformation lock',"    api_actual_declaration(actual)\n    return lock,actual","    api_actual_declaration(actual)\n    native_outer=parse(get(nr/'REPORT.json',actual['cold']['outer_report'])[1])\n    lock['capacity_transition']=api_capacity_declaration(observe,package,nr.parent,head,native_outer)\n    return lock,actual")
gate.add('recompute source relation before admission',"    seen={}\n    def take(row):","    transition=api_capacity_source(read,source_lock,actual_lock)\n    seen={}\n    def take(row):")
gate.add('exact candidate population',"{'functions':4470,'blocks':44441,'instructions':210404,'units_planned':64}","{'functions':4470,'blocks':44443,'instructions':210257,'units_planned':64}")
gate.add('bind candidate executions to real checkout',"cq,cs,ce=api_execution(take,actual_lock['cold'],'cold');mq,ms,me=api_execution(take,actual_lock['machine'],'machine')","cq,cs,ce=api_execution(take,actual_lock['cold'],'cold',source_lock['capacity_transition']['repository']);mq,ms,me=api_execution(take,actual_lock['machine'],'machine',source_lock['capacity_transition']['repository'])")
gate.add('retain complete source proof in admission',"watched_inputs=seen,native_execution=False,numerical_qualification=None)","watched_inputs=seen,capacity_transition=transition,native_execution=False,numerical_qualification=None)")
gate_raw=gate.save('CI_ADMISSION.py',['api_execution','ci_locks','api_verify_ci_endpoint'])
factory=Edit('FACTORY.py')
oldinputs=ast.literal_eval(next(n.value for n in ast.parse(factory.b).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='INPUT_PINS'for t in n.targets)))
inputs=copy.deepcopy(oldinputs);inputs['CI_ADMISSION.py']=pin(gate_raw);factory.assignment('INPUT_PINS',inputs)
factory.add('explicit real candidate checkout cwd','cwd=str(package.parent.parent),','cwd=lock[\'capacity_transition\'][\'repository\'],')
factory_raw=factory.save('FACTORY.py',['derive'])
api=Edit('current110_api112.py');api.assignment('INPUT_PINS',inputs);api.assignment('FACTORY_PIN',pin(factory_raw))
api.add('private candidate and independent API result',"package==repo/'runtime/current110'and out.name=='result'and out.parent.name=='api112'","package==out.parent.parent/'capacity-prepare/result/package'and out.name=='result'and out.parent.name=='capacity-api112'")
api.add('original controls and new fixed admission',"controls=Path(__file__).with_suffix('')\n        assets={}\n        for name,identity in INPUT_PINS.items():assets[name]=read(dict(path=str(controls/name),**identity))\n        factory_raw=read(dict(path=str(controls/'FACTORY.py'),**FACTORY_PIN))\n        F=module('_current110_api112_factory',factory_raw,controls/'FACTORY.py')","controls=repo/'tools/current_runtime/current110_api112'\n        candidate_controls=repo/'tools/current_runtime/current110_capacity_apps'\n        assets={}\n        for name,identity in INPUT_PINS.items():assets[name]=read(dict(path=str((candidate_controls if name=='CI_ADMISSION.py'else controls)/name),**identity))\n        factory_raw=read(dict(path=str(candidate_controls/'FACTORY.py'),**FACTORY_PIN))\n        F=module('_current110_api112_factory',factory_raw,candidate_controls/'FACTORY.py')")
api.add('actual candidate admission module location',"A=module('_current110_api112_ci_admission',assets['CI_ADMISSION.py'],controls/'CI_ADMISSION.py')","A=module('_current110_api112_ci_admission',assets['CI_ADMISSION.py'],candidate_controls/'CI_ADMISSION.py')")
api_raw=api.save('current110_capacity_api112.py',['main'])
frozen_original=(BASE/'COPY_FIXED_FROZEN_INPUTS.json').read_bytes();frozen=json.loads(frozen_original)
frozen['common_admission']=dict(path=PREFIX+'/CI_ADMISSION.py',**pin(gate_raw),git_blob_sha1=git(gate_raw))
entry=(candidate/'derived/current110.py').read_bytes()
frozen['canonical_entry']=dict(path='tools/current_runtime/current110_capacity_v2/derived/current110.py',**pin(entry),git_blob_sha1=git(entry))
frozen['canonical_profile']=dict(**pin(newprofile),git_blob_sha1=git(newprofile))
frozen_raw=enc(frozen);rows.append(put('COPY_FIXED_FROZEN_INPUTS.json',frozen_raw))
fo=json.loads(frozen_original)
need(all(fo[k]==frozen[k]for k in fo if k not in('common_admission','canonical_entry','canonical_profile')),'all original reference cases and budgets unchanged')
rows.append(put('inverses/COPY_FIXED_FROZEN_INPUTS.json.json',enc(dict(schema='heptatorch.capacity-applications.complete-metadata-relation.v2',before=dict(**pin(frozen_original),whole_utf8=frozen_original.decode()),after=dict(**pin(frozen_raw),whole_utf8=frozen_raw.decode()),edits=[dict(path=[k],before=fo[k],after=frozen[k])for k in('common_admission','canonical_entry','canonical_profile')],unchanged_original_subtrees=[k for k in fo if k not in('common_admission','canonical_entry','canonical_profile')]))))
copyfixed=Edit('current110_copy_fixed.py');copyfixed.assignment('FROZEN_IDENTITY',pin(frozen_raw))
copyfixed.add('separate executable and private candidate',"str(root/\"tools/current_runtime/current110_copy_fixed.py\")==str(clean(__file__))\n         and package==root/\"runtime/current110\"","str(root/\"tools/current_runtime/current110_capacity_copy_fixed.py\")==str(clean(__file__))\n         and package==O.parent.parent/\"capacity-prepare/result/package\"")
copyfixed.add('real candidate native stage','native_report.parent.parent.name=="native"','native_report.parent.parent.name=="capacity-native"')
copyfixed.add('real candidate machine stage','machine_report.parent.parent.name=="machine"','machine_report.parent.parent.name=="capacity-machine"')
copyfixed.add('independent original family output','O.name=="result" and O.parent.name==a.family','O.name=="result" and O.parent.name=="capacity-"+a.family')
copyfixed.add('new fixed input manifest only','root/"tests/current110_copy_fixed/FROZEN_INPUTS.json"','root/"tests/current110_capacity_apps/COPY_FIXED_FROZEN_INPUTS.json"')
copy_raw=copyfixed.save('current110_capacity_copy_fixed.py',['main'])
bridge=Edit('CI_BRIDGE.py');bridge.assignment('ADMISSION_PIN',pin(gate_raw))
bridge.add('exact private package and source proof',"package.name=='current110'and candidate.name=='candidate110'", "package==Path(q['source_lock']['capacity_transition']['ci_root'])/'capacity-prepare/result/package'and candidate.name=='candidate110'")
bridge.add('explicit checkout admission path',"package.parents[1]/'tools/current_runtime/current110_api112/CI_ADMISSION.py'","Path(q['source_lock']['capacity_transition']['repository'])/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py'")
bridge_raw=bridge.save('CI_BRIDGE.py',['request'])
sgd=Edit('current110_sgd_lifecycle.py')
fixed=ast.literal_eval(next(n.value for n in ast.parse(sgd.b).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='FIXED'for t in n.targets)))
fixed['bridge']=pin(bridge_raw);fixed['admission']=pin(gate_raw);sgd.assignment('FIXED',fixed);sgd.assignment('STAGE','capacity-sgd-lifecycle')
sgd.add('private candidate package',"package==repo/'runtime/current110'and out.name=='result'", "package==out.parent.parent/'capacity-prepare/result/package'and out.name=='result'")
sgd.add('retain original controls with explicit candidate bridge',"controls=Path(__file__).with_suffix('')\n        bridge_path=controls/'CI_BRIDGE.py'", "controls=repo/'tools/current_runtime/current110_sgd_lifecycle'\n        bridge_path=repo/'tools/current_runtime/current110_capacity_apps/CI_BRIDGE.py'")
sgd.add('candidate shared admission only',"admission_path=repo/'tools/current_runtime/current110_api112/CI_ADMISSION.py'", "admission_path=repo/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py'")
sgd_raw=sgd.save('current110_capacity_sgd_lifecycle.py',['main'])
source=Edit('CI_ADMISSION.py').before
start=source.index(b"    inspector=types.ModuleType('_api112_original_machine_inspector')")
end=source.index(b'    for row in list(seen.values()):take(row)',start)
core=source[start:end];need(gate_raw.count(core)==1,'complete original all64 inspector/stack/link/image body unchanged')
rows.append(put('ORIGINAL_COMPUTATION_AND_POPULATIONS.json',enc(dict(original_machine_computation=dict(**pin(core),whole_utf8=core.decode()),unchanged=True,application_populations=dict(API112=112,complex18=18,copy112=112,copy_raw_refusals=448,fixed208=208,SGD_named=112,lifecycle=52,SGD_groups=4),original_workers_and_comparators_modified=False,active_profile_modified=False,candidate_native=None,numerical_qualification=None))))
put('PREPARED_FILES.json',enc(rows));print(json.dumps(dict(files=len(rows),gate=pin(gate_raw),factory=pin(factory_raw),api=pin(api_raw),copy_fixed=pin(copy_raw),sgd=pin(sgd_raw),bridge=pin(bridge_raw)),sort_keys=True))
