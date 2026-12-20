"""Whole typed HIA mutations must break semantic pairing checks, without hash gating."""
import gzip,json,os,traceback
from pathlib import Path
import descriptor_slot_pairs as M
from ssa_paths import Trace,type_proof,need,pin,linked
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def stable_semantics(rows,schema):
 return dict(schema=schema,complete_semantic_controls=[{k:v for k,v in row.items()if k!='traceback'}for row in rows],excluded_process_fields=['traceback'],complete_original_tracebacks_retained=True,native_executed=False,source33_admitted=False)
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
 semantic=enc(stable_semantics(rows,'heptatorch.pair-original24-stable-semantics.v1'));put(out/'semantic-proof.json',semantic)
 report=dict(status=result['status'],count=len(rows),proof=pin(raw),semantic_proof=pin(semantic),native_executed=False,source33_admitted=False);put(out/'report.json',enc(report));return report

def run_discovered(native_raw,manifest_raw,counterexamples,out):
 """Re-link every compiled unit around each complete frozen or new body mutation."""
 out=Path(out);out.mkdir(parents=True,exist_ok=False);counterexamples=Path(counterexamples)
 definitions,resolutions,exports,units,calls=linked(native_raw,manifest_raw)
 table=json.loads((counterexamples/'manifest.json').read_bytes());need(table['original_population']==3 and len(table['cases'])==3,'all three original discovered counterexamples')
 specs=[]
 for row in table['cases']:
  root=counterexamples/row['label'];loaded={name:(root/name).read_bytes()for name in row['files']}
  need(all(pin(loaded[n])==p for n,p in row['files'].items()),'complete frozen counterexample input bytes')
  name=row['function'];key=exports[name];unit=key[0]
  need(loaded['original.hepta']==definitions[key]and loaded['original-unit.hepta']==native_raw[unit],'counterexample basis is the complete original native source')
  need(native_raw[unit].count(loaded['original.hepta'])==1 and native_raw[unit].replace(loaded['original.hepta'],loaded['changed.hepta'])==loaded['changed-unit.hepta'],'counterexample changes exactly one complete function')
  specs.append(dict(label=row['label'],function=name,changed=loaded['changed.hepta'],changed_unit=loaded['changed-unit.hepta'],changed_manifest=loaded['changed-manifest.json'],origin='frozen-v5-discovery'))
 def extra(label,name,old,new):
  b=definitions[exports[name]].decode();need(b.count(old)==1,'one exact extra-control source site');specs.append(dict(label=label,function=name,changed=b.replace(old,new).encode(),origin='v2-explicit-effect-guard'))
 old='  ret(v128)\n'
 new='  peer_192:u64 = const() {"value":192}\n  peer_at:u64 = int.add.wrap(v107,peer_192)\n  peer_handle:u64 = call(v104,peer_at) {"function":"getw"}\n  peer_one:u64 = const() {"value":1}\n  peer_drop:u64 = call(v104,peer_one,peer_handle) {"function":"so_slot_drop"}\n'+old
 extra('alias-direct-slot-retirement','bind_alias',old,new)
 extra('alias-unmodeled-descriptor-field','bind_alias','"value":576}','"value":584}')
 extra('alias-wrong-descriptor-for-nonpair-write','bind_alias','  v124:u64 = int.add.wrap(v107,v123)\n','  v124:u64 = int.add.wrap(v108,v123)\n')
 old='  ret(v167)\n';new='  peer_one:u64 = const() {"value":1}\n  peer_drop:u64 = call(v158,peer_one,v167) {"function":"so_slot_drop"}\n'+old
 extra('retained-extra-retirement-after-publication','retained_publish_original',old,new)
 name='retained_publish_original';body=definitions[exports[name]].decode()
 moved='  v152:u64 = const() {"value":48}\n  v153:u64 = int.add.wrap(v132,v152)\n  v154:u64 = call(v128,v153,v129) {"function":"so_uput"}\n'
 marker='  v157:u64 = call(v128,v156,v137) {"function":"putw"}\n'
 need(body.count(moved)==body.count(marker)==1,'complete back-reference reorder control')
 specs.append(dict(label='retained-back-reference-after-handle-publication',function=name,changed=body.replace(moved,'').replace(marker,marker+moved).encode(),origin='v2-explicit-effect-guard'))
 rows=[]
 for spec in specs:
  label=spec['label'];name=spec['function'];key=exports[name];unit=key[0];original=definitions[key];changed=spec['changed'];case=out/label
  changed_unit=native_raw[unit].replace(original,changed);need(native_raw[unit].count(original)==1,'one whole mutation body in compiled unit')
  if 'changed_unit'in spec:need(spec['changed_unit']==changed_unit,'exact frozen changed unit')
  changed_manifest=json.loads(manifest_raw)
  for row in changed_manifest['units']:
   if row['path'].split('/',1)[1]==unit:
    row['sha256']=pin(changed_unit)['sha256']
    if 'bytes'in row:row['bytes']=len(changed_unit)
  changed_manifest=enc(changed_manifest)
  if 'changed_manifest'in spec:need(spec['changed_manifest']==changed_manifest,'exact frozen whole linked manifest')
  for filename,b in [('original.hepta',original),('changed.hepta',changed),('original-unit.hepta',native_raw[unit]),('changed-unit.hepta',changed_unit),('changed-manifest.json',changed_manifest)]:put(case/filename,b)
  complete=dict(native_raw);complete[unit]=changed_unit;ds,rs,es,us,cs=linked(complete,changed_manifest)
  typed=type_proof(es[name],changed,ds,rs);put(case/'whole-type-proof.json',enc(typed));put(case/'whole-link-proof.json',enc(dict(compiled_units=us,complete_calls=cs,definitions=len(ds),changed_function=list(es[name]))))
  try:result=component(ds,rs,es,name)
  except ValueError as error:
   observation=dict(label=label,function=name,origin=spec['origin'],status='REJECTED_BY_SEMANTIC_PAIR_CHECK',whole_body_type_check_passed=True,all31_units_linked=True,type=type(error).__name__,reason=str(error),traceback=traceback.format_exc(),original=pin(original),changed=pin(changed),hash_gate_used_for_semantic_decision=False)
   put(case/'observation.json',enc(observation));rows.append(observation)
  else:
   put(case/'unexpected-accepted-proof.json',enc(result));raise ValueError('whole linked counterexample incorrectly accepted: '+label)
 need(len(rows)==8,'all three discovered and five explicit effect guard controls')
 result=dict(schema='heptatorch.pair-discovered-and-effect-controls.v1',status='PASS_ALL_8_WHOLE_LINKED_TYPED_CONTROLS',original_discovered_count=3,new_effect_guard_count=5,complete_controls=rows,native_executed=False,source33_admitted=False)
 raw=enc(result);put(out/'proof.json',raw);put(out/'proof.json.gz',gzip.compress(raw,mtime=0));semantic=enc(stable_semantics(rows,'heptatorch.pair-linked-controls-stable-semantics.v1'));put(out/'semantic-proof.json',semantic)
 report=dict(status=result['status'],count=len(rows),proof=pin(raw),semantic_proof=pin(semantic),native_executed=False,source33_admitted=False);put(out/'report.json',enc(report));return report

