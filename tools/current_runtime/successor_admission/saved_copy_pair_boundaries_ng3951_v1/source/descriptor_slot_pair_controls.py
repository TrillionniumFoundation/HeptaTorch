"""Whole typed HIA mutations must break semantic pairing checks, without hash gating."""
import gzip,json,os,traceback
from pathlib import Path
import descriptor_slot_pairs as M
from ssa_paths import Trace,type_proof,need,pin
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def component(definitions,resolutions,exports,name):
 vm=Trace(definitions,resolutions);key=exports[name]
 if name in('scalar_previous_typed_descriptor','mse3608_capacity_descriptor','public_f64_empty_descriptor'):
  ri=2 if name=='public_f64_empty_descriptor'else 1;traces=[M.selected(vm,key,{ri:i})for i in range(5)];M.S.complete(traces,definitions[key]);return[M.constructor(t)for t in traces]
 t=M.selected(vm,key);M.S.complete([t],definitions[key])
 if name in M.RETAINED:return M.retained(t)
 return M.alias_update(t,name!='bind_alias')
def run(definitions,resolutions,exports,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 specs=[]
 def constant(label,name,a,b):specs.append((label,name,'"value":'+str(a)+'}','"value":'+str(b)+'}'))
 for a,b,label in[(192,200,'tensor-handle'),(216,217,'partial-storage-word'),(224,232,'version-word'),(240,248,'active-word'),(672,664,'incomplete-zero')]:
  constant('scalar-'+label,'scalar_previous_typed_descriptor',a,b)
 for a,b,label in[(216,224,'storage-version-overlap'),(672,664,'incomplete-zero')]:constant('mse-'+label,'mse3608_capacity_descriptor',a,b)
 for a,b,label in[(192,200,'tensor-handle'),(240,248,'active-word'),(672,664,'incomplete-zero')]:constant('f64-'+label,'public_f64_empty_descriptor',a,b)
 constant('bind-partial-storage-word','bind_alias',216,217)
 constant('bind-missing-version','bind_alias',224,216)
 constant('shape-partial-version-word','shape_fresh_alias_version',224,225)
 constant('shape-wrong-tensor-handle','shape_fresh_alias_version',192,200)
 constant('data-alias-wrong-version','scalar_previous_data_alias',224,232)
 constant('data-alias-wrong-handle','scalar_previous_data_alias',192,200)
 for i,name in enumerate(M.RETAINED):constant('retained-'+str(i)+'-wrong-back-reference',name,48,56)
 specs.append(('bind-wrong-physical-writer','bind_alias','"function":"putw"','"function":"so_uput"'))
 rows=[]
 for label,name,old,new in specs:
  key=exports[name];original=definitions[key];before=original.decode();need(old in before,'real full-source mutation occurrence');changed=before.replace(old,new).encode();need(changed!=original,'changed actual source')
  case=out/label;put(case/'original.hepta',original);put(case/'changed.hepta',changed)
  altered=dict(definitions);altered[key]=changed
  typed=type_proof(key,changed,altered,resolutions);put(case/'whole-type-proof.json',enc(typed))
  try:
   result=component(altered,resolutions,exports,name)
  except ValueError as error:
   observation=dict(status='REJECTED_BY_SEMANTIC_PAIR_CHECK',function=name,whole_body_type_check_passed=True,type=type(error).__name__,reason=str(error),traceback=traceback.format_exc(),original=pin(original),changed=pin(changed),hash_gate_used=False)
   put(case/'observation.json',enc(observation));rows.append(dict(label=label,**observation))
  else:
   put(case/'unexpected-accepted-proof.json',enc(result));raise ValueError('semantic mutation was incorrectly accepted: '+label)
 result=dict(schema='heptatorch.descriptor-slot-pair-controls.v1',status='PASS_ALL_24_WHOLE_TYPED_SEMANTIC_MUTATIONS',count=len(rows),complete_controls=rows,all_full_bodies_retained=True,all_changed_bodies_typed=True,hash_gate_used=False,source33_admitted=False,native_executed=False)
 need(len(rows)==24,'complete planned control population')
 raw=enc(result);put(out/'proof.json',raw);put(out/'proof.json.gz',gzip.compress(raw,mtime=0))
 report=dict(status=result['status'],count=len(rows),proof=pin(raw),native_executed=False,source33_admitted=False);put(out/'report.json',enc(report));return report

