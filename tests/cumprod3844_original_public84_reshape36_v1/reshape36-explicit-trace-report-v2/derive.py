from pathlib import Path
import ast,hashlib,importlib.util,json,shutil
R=Path(__file__).resolve().parent
B=Path('/run/heptatorch-contract-cumprod3844-consumers-v1/prepared-source-v1/reshape36/package')
Q=Path('/run/heptatorch-optimizer-storage-growth3845-v1/admission-package-v1')
O=R/'package-v3'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def derive(before,edits):
 after=before
 for old,new,count in edits:
  need(after.count(old.encode())==count,'whole exact forward edit');after=after.replace(old.encode(),new.encode())
 x=after
 for old,new,count in reversed(edits):
  need(x.count(new.encode())==count,'whole exact reverse edit');x=x.replace(new.encode(),old.encode())
 need(x==before,'whole original recovered')
 return after,dict(original=pin(before),derived=pin(after),changes=[dict(before=a,after=b,count=n)for a,b,n in edits])
need(not O.exists(),'fresh versioned source stage')
shutil.copytree(B,O)
for name in ('runtime-binding.json','stage-lock.json'):
 (O/name).unlink();save(O/name,(R/('original-'+name)).read_bytes())
oldstage=json.loads((O/'stage-lock.json').read_bytes())
need(len(oldstage['files'])+1==173,'whole original bound173 stage')
for row in oldstage['files']:need(pin((O/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'complete old bound stage '+row['path'])
N=O/'native';before=(N/'run.py').read_bytes();oldcheck=(N/'successor_source_check.py').read_bytes()
save(N/'basis-run3844-v1.py',before);save(N/'basis-successor-source-check3844-v1.py',oldcheck)
save(N/'basis-source-lock3844-v1.json',(N/'source-lock.json').read_bytes())
for name in ('parent_reproduction.py','trace_controls.py'):save(N/name,(Q/name).read_bytes())
e1=" J=module(root/'admission.py','reshape113_entire_actual3838_admission');admitted=J.admit(a.source_root.resolve(),a.build_root.resolve(),a.basis.resolve(),read,source_package=a.source_package.resolve())"
n1=e1+"\n Q=module(HERE/'parent_reproduction.py','reshape36_explicit_trace_report_contract');C=module(HERE/'trace_controls.py','reshape36_trace_contract_controls');trace_controls=C.run(Q)\n trace_root=a.output.parent/(a.output.name+'-admission-reproduction');trace_root.mkdir(parents=True,exist_ok=False)\n before_api=Q.encode(admitted);before_boundary=Q.encode(dict(admitted,audit=dict(process_attempts=0,Torch_import_attempts=0)))\n for name,raw in [('admission-before-api.json',before_api),('admission-before-boundary.json',before_boundary)]:\n  with(trace_root/name).open('xb')as f:f.write(raw)\n  (trace_root/name).chmod(0o644)\n W.save(trace_root/'admission-boundary-scope.json',dict(schema='heptatorch.explicit-api-report-comparison.v1',before_api=pin(before_api),before_with_boundary_audit=pin(before_boundary),audit_origin='Explicit zero process/Torch execution facts at the read-only J API boundary; this is not a recovered standalone original.',original_standalone_report=False,native_observation_excluded_from_audit=True))"
e2=" after=J.admit(a.source_root.resolve(),a.build_root.resolve(),a.basis.resolve(),read,source_package=a.source_package.resolve());W.need(after==admitted,'both entire actual physical admissions exactly equal')"
n2=" after=J.admit(a.source_root.resolve(),a.build_root.resolve(),a.basis.resolve(),read,source_package=a.source_package.resolve())\n after_api=Q.encode(after)\n with(trace_root/'admission-after-api.json').open('xb')as f:f.write(after_api)\n (trace_root/'admission-after-api.json').chmod(0o644)\n reproduction=Q.compare_parent(after,before_boundary);W.need(reproduction['all_other_fields_identical']and reproduction['whole_original_inverse']and reproduction['whole_reexecuted_forward'],'explicit elapsed-only complete physical admission inverse')\n W.save(trace_root/'admission-reproduction.json',dict(**reproduction,before_api=pin(before_api),after_api=pin(after_api),trace_controls=trace_controls,zero_audit_origin='Explicit read-only API boundary, not a standalone original report'))"
e3="complete_image_admission=admitted,complete_after_admission=after,source_projections=proof"
n3="complete_image_admission=admitted,complete_after_admission=after,complete_admission_reproduction=reproduction,admission_trace_controls=trace_controls,source_projections=proof"
after,di=derive(before,[(e1,n1,1),(e2,n2,1),(e3,n3,1)])
(N/'run.py').unlink();save(N/'run.py',after);save(N/'elapsed-run-inverse.json',encode(di))
block=""" previous_current=json.loads(data['basis-source-lock3844-v1.json'])
 current_map={'run.py':'basis-run3844-v1.py','successor_source_check.py':'basis-successor-source-check3844-v1.py'}
 need(len(previous_current['files'])+1==34,'complete frozen3844 original observer34')
 for row in previous_current['files']:
  need(pin(data[current_map.get(row['path'],row['path'])])=={k:row[k]for k in('bytes','sha256')},'complete frozen3844 observer source '+row['path'])
 inverse(data['basis-run3844-v1.py'],data['run.py'],json.loads(data['elapsed-run-inverse.json']))
 inverse(data['basis-successor-source-check3844-v1.py'],data['successor_source_check.py'],json.loads(data['elapsed-source-check-inverse.json']))
 for node in ast.parse(data['basis-run3844-v1.py']).body:
  if isinstance(node,(ast.FunctionDef,ast.ClassDef))and node.name!='main':
   need(function(data['basis-run3844-v1.py'],node.name)==function(data['run.py'],node.name),'unchanged complete ordinary observer function '+node.name)
 need(pin(data['parent_reproduction.py'])==HELPER_PIN and pin(data['trace_controls.py'])==CONTROLS_PIN,'whole fixed explicit report inverse and18 controls')
 import importlib.util
 def load(name):
  s=importlib.util.spec_from_file_location('reshape36_'+name,root/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
 controls=load('trace_controls').run(load('parent_reproduction'));need(len(controls['rejected'])==18,'complete explicit report contract18 rejection controls')
""".replace('HELPER_PIN',repr(pin((Q/'parent_reproduction.py').read_bytes()))).replace('CONTROLS_PIN',repr(pin((Q/'trace_controls.py').read_bytes())))
check,ci=derive(oldcheck,[
 ("current_before,current_after=data['basis-run3840.py'],data['run.py']","current_before,current_after=data['basis-run3840.py'],data['basis-run3844-v1.py']",1),
 ("inverse(data['basis-successor-source-check3840.py'],data['successor_source_check.py'],json.loads(data['cumprod3844-source-check-inverse.json']))","inverse(data['basis-successor-source-check3840.py'],data['basis-successor-source-check3844-v1.py'],json.loads(data['cumprod3844-source-check-inverse.json']))",1),
 (" negative=[]\n",block+" negative=[]\n",1),
 ("original_cases_and_comparison_unchanged=True,native_executed=False","original_cases_and_comparison_unchanged=True,explicit_trace_controls=controls,complete_run_edits=3,whole_old3844_source_preserved=True,native_executed=False",1)])
(N/'successor_source_check.py').unlink();save(N/'successor_source_check.py',check);save(N/'elapsed-source-check-inverse.json',encode(ci))
lock=json.loads((N/'source-lock.json').read_bytes());lock['files']=[dict(path=p.relative_to(N).as_posix(),**pin(p.read_bytes()),mode=420)for p in sorted(N.rglob('*'))if p.is_file()and p.name!='source-lock.json']
(N/'source-lock.json').unlink();save(N/'source-lock.json',encode(lock))
C=O/'comparison';original=(C/'compare.py').read_bytes()
save(C/'basis-compare3844-v1.py',original);save(C/'basis-source-lock3844-v1.json',(C/'source-lock.json').read_bytes())
for name in ('parent_reproduction.py','trace_controls.py'):save(C/name,(Q/name).read_bytes())
old=" whole_inverse((HERE/'basis-compare3840.py').read_bytes(),(HERE/'compare.py').read_bytes(),json.loads((HERE/'cumprod3844-compare-inverse.json').read_bytes()))"
new=" whole_inverse((HERE/'basis-compare3840.py').read_bytes(),(HERE/'basis-compare3844-v1.py').read_bytes(),json.loads((HERE/'cumprod3844-compare-inverse.json').read_bytes()))"
source_extra=""" whole_inverse((HERE/'basis-compare3844-v1.py').read_bytes(),(HERE/'compare.py').read_bytes(),json.loads((HERE/'elapsed-compare-inverse.json').read_bytes()))
 old=json.loads((HERE/'basis-source-lock3844-v1.json').read_bytes());need(len(old['files'])+1==18,'complete frozen3844 pure reader18')
 for row in old['files']:
  path='basis-compare3844-v1.py'if row['path']=='compare.py'else row['path'];need(pin((HERE/path).read_bytes())=={k:row[k]for k in('bytes','sha256')},'whole original pure member '+row['path'])
 need(pin((HERE/'parent_reproduction.py').read_bytes())==HELPER_PIN and pin((HERE/'trace_controls.py').read_bytes())==CONTROLS_PIN,'fixed complete report inverse and18 controls')
 Q=module(HERE/'parent_reproduction.py','reshape36_strict_trace_contract');C=module(HERE/'trace_controls.py','reshape36_strict_trace_controls');need(len(C.run(Q)['rejected'])==18,'all18 explicit pure report controls')
 return lock
""".replace('HELPER_PIN',repr(pin((Q/'parent_reproduction.py').read_bytes()))).replace('CONTROLS_PIN',repr(pin((Q/'trace_controls.py').read_bytes())))
oldgate=" admitted=actual['complete_image_admission'];need(equal(admitted,actual['complete_after_admission'])and admitted['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and admitted['native']==image,'both complete actual image admissions')"
newgate=""" admitted=actual['complete_image_admission'];after=actual['complete_after_admission'];Q=module(HERE/'parent_reproduction.py','reshape36_actual_report_contract');C=module(HERE/'trace_controls.py','reshape36_actual_report_controls');controls=C.run(Q)
 trace=a.actual.parent/(a.actual.name+'-admission-reproduction');names={'admission-before-api.json','admission-before-boundary.json','admission-boundary-scope.json','admission-after-api.json','admission-reproduction.json'}
 need(not any(p.is_symlink()for p in trace.rglob('*'))and{p.relative_to(trace).as_posix()for p in trace.rglob('*')if p.is_file()}==names,'all exact persistent before/after API artifacts')
 artifacts={}
 for name in names:
  path=trace/name;raw=path.read_bytes();need(path.stat().st_mode&511==420,'complete API artifact0644');artifacts[name]=raw
 need(artifacts['admission-before-api.json']==Q.encode(admitted)and artifacts['admission-after-api.json']==Q.encode(after),'both persisted complete API dictionaries equal the original observation report')
 boundary=Q.encode(dict(admitted,audit=dict(process_attempts=0,Torch_import_attempts=0)));need(artifacts['admission-before-boundary.json']==boundary,'exact explicitly attached zero API-boundary audit')
 reproduction=Q.compare_parent(after,boundary);need(equal(reproduction,actual['complete_admission_reproduction'])and equal(controls,actual['admission_trace_controls']),'complete explicit report inverse and controls independently reexecuted')
 need(json.loads(artifacts['admission-reproduction.json'])==dict(**reproduction,before_api=pin(Q.encode(admitted)),after_api=pin(Q.encode(after)),trace_controls=controls,zero_audit_origin='Explicit read-only API boundary, not a standalone original report'),'whole separately persisted inverse proof')
 scope=json.loads(artifacts['admission-boundary-scope.json']);need(scope==dict(schema='heptatorch.explicit-api-report-comparison.v1',before_api=pin(Q.encode(admitted)),before_with_boundary_audit=pin(boundary),audit_origin='Explicit zero process/Torch execution facts at the read-only J API boundary; this is not a recovered standalone original.',original_standalone_report=False,native_observation_excluded_from_audit=True),'whole explicit audit provenance')
 need(admitted['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and admitted['native']==image,'both complete actual image admissions')"""
after,di=derive(original,[(old,new,1),(" return lock\n",source_extra,1),(oldgate,newgate,1)])
(C/'compare.py').unlink();save(C/'compare.py',after);save(C/'elapsed-compare-inverse.json',encode(di))
lockc=json.loads((C/'source-lock.json').read_bytes());lockc['files']=[dict(path=p.relative_to(C).as_posix(),**pin(p.read_bytes()),mode=420)for p in sorted(C.rglob('*'))if p.is_file()and p.name!='source-lock.json']
(C/'source-lock.json').unlink();save(C/'source-lock.json',encode(lockc))
spec=importlib.util.spec_from_file_location('actual_reshape36_pure_v2',C/'compare.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c);c.source()
stage=dict(schema='heptatorch.cumprod3844.reshape36.explicit-trace-report-stage.v2',files=[dict(path=p.relative_to(O).as_posix(),**pin(p.read_bytes()),mode=420)for p in sorted(O.rglob('*'))if p.is_file()and p.name!='stage-lock.json'])
(O/'stage-lock.json').unlink();save(O/'stage-lock.json',encode(stage))
spec=importlib.util.spec_from_file_location('actual_reshape36_source_v2',N/'run.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.source()
spec=importlib.util.spec_from_file_location('actual_reshape36_check_v2',N/'successor_source_check.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c);result=c.validate(N)
need((O/'guard.py').read_bytes()==(B/'guard.py').read_bytes(),'whole original6275 guard unchanged')
for name in ('flatten','tensor_diff','compare','negative_controls','equal'):
 old=(B/'comparison/compare.py').read_bytes();new=(O/'comparison/compare.py').read_bytes()
 nodes=[next(n for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)and n.name==name)for x in(old,new)]
 need(ast.get_source_segment(old.decode(),nodes[0])==ast.get_source_segment(new.decode(),nodes[1]),'whole original numerical comparison function '+name)
result.update(stage_files=len(stage['files'])+1,native_files=len(lock['files'])+1,whole_guard_unchanged=True,whole_numerical_comparison_functions_unchanged=True,whole_runtime_binding_unchanged=True,old97fe_two_API_reports_persisted=False,old97fe_not_reconstructed=True,original_child_seconds=1200,original_outer_seconds=3600)
save(R/'source-report-v3.json',encode(result));print(json.dumps(result,sort_keys=True))
