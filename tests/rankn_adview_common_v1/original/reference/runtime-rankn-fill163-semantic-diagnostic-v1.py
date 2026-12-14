#!/usr/bin/env python3
"""Fixed-wheel rank-N fill_ semantic observations only; 48 frozen cases, no expected Version, overlap or conversion result."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,itertools,json,sys,traceback,weakref,gc
ROOT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch");HERE=ROOT/"tools/current_runtime/tensor_masked_select_reference_v1"
def sha(x):return hashlib.sha256(x).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def dump(p,x):
 with p.open("x") as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(p,n,h):
 b=p.read_bytes();need(sha(b)==h,"whole pinned source "+str(p))
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);sys.modules[n]=m;exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
COMMON=ROOT/"tools/current_runtime/nan_to_num_f32_qualification/common.py"
COMMON_SHA="5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da"
def snapshot(x):
 raw=bytes(x.untyped_storage());w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
 logical=b"".join(raw[(offset+sum(i*s for i,s in zip(ix,strides)))*w:(offset+sum(i*s for i,s in zip(ix,strides)))*w+w] for ix in itertools.product(*(range(n) for n in shape)))
 return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset*w,storage_bytes=len(raw),version=x._version,
  requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__,
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=__import__("torch").channels_last),
  dtype=str(x.dtype),element_width=w,is_view=x._is_view(),base_is_none=x._base is None)
def make_tensor(torch,geometry):
 raw=bytearray.fromhex(geometry['physical_hex'])
 root=torch.frombuffer(raw,dtype=getattr(torch,geometry['dtype_name']))
 return torch.as_strided(root,geometry['shape'],geometry['strides'],geometry['offset']).detach()
def pair_snapshots(x,mask):return dict(input=snapshot(x),mask=snapshot(mask))
def pair_relation(x,mask):
 return dict(same_tensor=x is mask,same_storage=x.untyped_storage()._cdata==mask.untyped_storage()._cdata,
  input_version=x._version,mask_version=mask._version)
def triple_snapshots(values):
 return {name:snapshot(values[name]) for name in ('self','mask','source') if name in values}
def triple_relation(values):
 pairs={}
 for left,right in itertools.combinations(('self','mask','source'),2):
  if left in values and right in values:
   a,b=values[left],values[right]
   pairs[left+'--'+right]=dict(same_tensor=a is b,same_storage=a.untyped_storage()._cdata==b.untyped_storage()._cdata,
    left_version=a._version,right_version=b._version)
 return pairs
def diagnostic_make(torch,g,construction):
 if construction=='as_strided':return make_tensor(torch,g)
 need(construction=='expand','fixed construction kind')
 raw=bytearray.fromhex(g['physical_hex']);root=torch.frombuffer(raw,dtype=getattr(torch,g['dtype_name']))
 one=torch.as_strided(root,[1]*g['rank'],[1]*g['rank'],g['offset'])
 return one.expand(g['shape']).detach()
def fill_snapshots(values):
 return {name:snapshot(value) for name,value in values.items()}
def fill_relations(values):
 return {left+'--'+right:dict(same_tensor=values[left] is values[right],
  same_storage=values[left].untyped_storage()._cdata==values[right].untyped_storage()._cdata,
  left_version=values[left]._version,right_version=values[right]._version)
  for left,right in itertools.combinations(values,2)}
def fill_scalar(spec):
 kind=spec['kind'];text=spec['text']
 if kind=='int':return int(text)
 if kind=='float':return float(text)
 need(kind=='bool' and text in ('true','false'),'fixed scalar kind')
 return text=='true'
def fill_construct(torch,spec):
 g=spec['input']
 if spec['construction']=='empty':
  need(g['storage_elements']==0 and g['physical_hex']=='','empty construction has no backing data')
  base=torch.empty((0,),dtype=getattr(torch,g['dtype_name']))
  value=torch.as_strided(base,g['shape'],g['strides'],g['offset']).detach()
 else:value=diagnostic_make(torch,g,spec['construction'])
 if spec['autograd'] in ('leaf','view'):
  value.requires_grad_(True)
  if spec['autograd']=='view':value=torch.as_strided(value,g['shape'],g['strides'],g['offset'])
 else:need(spec['autograd']=='none','fixed AD kind')
 return value
def fill_release(values,refs,index):
 order=['input','alias_a','alias_b','control'] if index%2==0 else ['alias_a','input','alias_b','control']
 events=[]
 for name in order:
  if name not in values:continue
  del values[name];gc.collect()
  events.append(dict(released=name,tensor_wrapper_alive={key:ref() is not None for key,ref in refs.items()},
   survivors=fill_snapshots(values),survivor_relations=fill_relations(values)))
 return events
def observe(torch,spec):
 need(spec['operation']=='fill_','fixed diagnostic operator')
 values={};refs={};row=dict(spec=spec,fill_steps=[])
 try:
  values['input']=fill_construct(torch,spec);refs['input']=weakref.ref(values['input'])
  values['alias_a']=values['input'].detach();refs['alias_a']=weakref.ref(values['alias_a'])
  values['alias_b']=torch.as_strided(values['input'],values['input'].shape,values['input'].stride(),values['input'].storage_offset()).detach()
  refs['alias_b']=weakref.ref(values['alias_b'])
  values['control']=values['input'].detach().clone();refs['control']=weakref.ref(values['control'])
 except (RuntimeError,IndexError,TypeError,OverflowError,ValueError) as error:
  row.update(status='REJECTED',stage='construction',error_type=type(error).__name__,message=str(error),
   constructed=fill_snapshots(values),constructed_relations=fill_relations(values))
  row['release_events']=fill_release(values,refs,spec['index'])
  return row
 row['before']=fill_snapshots(values);row['initial_relations']=fill_relations(values)
 for step_index,step in enumerate(spec['steps']):
  before=fill_snapshots(values);record=dict(index=step_index,spec=step,before=before,relations_before=fill_relations(values))
  try:
   scalar=fill_scalar(step['scalar'])
  except (RuntimeError,IndexError,TypeError,OverflowError,ValueError) as error:
   record.update(status='REJECTED',stage='scalar_construction',error_type=type(error).__name__,message=str(error))
  else:
   try:
    with (torch.no_grad() if step['no_grad'] else torch.enable_grad()):
     result=values['input'].fill_(scalar)
    record.update(status='SUCCESS',stage='operator',return_is_input=result is values['input'])
    del result
   except (RuntimeError,IndexError,TypeError,OverflowError,ValueError) as error:
    record.update(status='REJECTED',stage='operator',error_type=type(error).__name__,message=str(error))
   del scalar
  after=fill_snapshots(values);record['after']=after;record['relations_after']=fill_relations(values)
  record['physical_unchanged_by_name']={name:after[name]['physical_hex']==before[name]['physical_hex'] for name in values}
  record['version_delta_by_name']={name:after[name]['version']-before[name]['version'] for name in values}
  record['observed_first_element_word_hex']=None if not after['input']['numel'] else after['input']['logical_hex'][:2*after['input']['element_width']]
  row['fill_steps'].append(record)
 first=row['fill_steps'][0]
 row.update(status=first['status'],stage=first['stage'],error_type=first.get('error_type'),message=first.get('message'),
  after_all_fills=fill_snapshots(values),final_relations=fill_relations(values),
  classification='case status is first fill result; all frozen steps have individual actual status')
 row['release_events']=fill_release(values,refs,spec['index'])
 row['all_tensor_wrappers_released_observed']={name:ref() is None for name,ref in refs.items()}
 return row
def main(a):
 common=load(COMMON,"memory_format_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha((HERE/"reference.py").read_bytes())==c["local_inputs"]["reference.py"],"whole immutable parent observer")
 own=Path(__file__).read_bytes();need(sha(own)==a.expected_script_sha256,"whole fixed diagnostic source")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 bind(Path(__file__),a.expected_script_sha256)
 own_derivation=json.loads(bind(a.derivation,a.expected_derivation_sha256))
 parent_bytes=bind(HERE/"reference.py",c["local_inputs"]["reference.py"]);restored_own=own
 need(own_derivation["original_sha256"]==sha(parent_bytes) and own_derivation["derived_sha256"]==sha(own),"whole diagnostic inverse identities")
 for edit in reversed(own_derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored_own.count(after)==1,"whole diagnostic inverse occurrence")
  restored_own=restored_own.replace(after,before,1)
 need(restored_own==parent_bytes,"whole diagnostic restores original masked-select custody wrapper")
 forward=parent_bytes
 for edit in own_derivation["edits"]:
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and forward.count(before)==1,"whole diagnostic forward occurrence")
  forward=forward.replace(before,after,1)
 need(forward==own,"whole diagnostic forward equality")
 cases=load(HERE/"cases.py","memory_format_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 derivation=json.loads(bind(HERE/"observer-derivation.json",c["observer_derivation_sha256"]))
 original=bind(Path(c["template"]["path"]),c["template"]["sha256"]);restored=parent_bytes
 for edit in reversed(derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored.count(after)==1,"complete observer inverse occurrence")
  restored=restored.replace(after,before,1)
 need(restored==original and len(original)==c["template"]["bytes"],"complete original custody wrapper inverse")
 count_contract=json.loads(bind(HERE/"before-160/reference-contract.json",c["local_inputs"]["before-160/reference-contract.json"]))
 count_derivation=json.loads(bind(HERE/"before-160/observer-derivation.json",c["local_inputs"]["before-160/observer-derivation.json"]))
 count_parent=bind(Path(count_contract["template"]["path"]),count_contract["template"]["sha256"])
 count_restored=original
 for count_edit in reversed(count_derivation["edits"]):
  count_before=count_edit["before"].encode();count_after=count_edit["after"].encode()
  need(count_edit["count"]==1 and count_restored.count(count_after)==1,"whole count observer ancestry occurrence")
  count_restored=count_restored.replace(count_after,count_before,1)
 need(count_restored==count_parent,"complete count observer restores original dimension observer")
 original=count_parent
 case_derivation=json.loads(bind(HERE/"cases-derivation.json",c["local_inputs"]["cases-derivation.json"]))
 case_original=bind(HERE/"before-160/cases.py",c["local_inputs"]["before-160/cases.py"]);case_restored=bind(HERE/"cases.py",c["local_inputs"]["cases.py"])
 for case_edit in reversed(case_derivation["edits"]):
  before=case_edit["before"].encode();after=case_edit["after"].encode()
  need(case_edit["count"]==1 and case_restored.count(after)==1,"whole input-generator inverse occurrence")
  case_restored=case_restored.replace(after,before,1)
 need(case_restored==case_original,"complete original fixed input generator restored")
 parent_contract=json.loads(bind(HERE/"before-158/reference-contract.json",c["local_inputs"]["before-158/reference-contract.json"]))
 parent_derivation=json.loads(bind(HERE/"before-158/observer-derivation.json",c["local_inputs"]["before-158/observer-derivation.json"]))
 ancestor=bind(Path(parent_contract["template"]["path"]),parent_contract["template"]["sha256"])
 ancestor_restored=original
 for edit in reversed(parent_derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and ancestor_restored.count(after)==1,"whole original parent observer inverse occurrence")
  ancestor_restored=ancestor_restored.replace(after,before,1)
 need(ancestor_restored==ancestor,"whole original parent observer restored to fixed clone custody wrapper")
 need(c["target_upstream_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","fixed inventory target")
 need(sha(bind(ROOT/"compatibility/pytorch-oracle-lock.json",c["oracle_lock_sha256"]))==c["oracle_lock_sha256"],"full fixed wheel/inventory lock")
 need(cases.census(rows)==c["matrix"],"all premeasurement finite matrix denominators")
 original_parent_input_case_count=len(rows)
 diagnostic=json.loads(bind(a.inputs,a.expected_inputs_sha256))
 need(diagnostic["schema"]=="heptatorch.rankn-fill163.semantic-observation-inputs.v1","diagnostic input schema")
 rows=diagnostic["cases"]
 need(diagnostic["case_count"]==len(rows)==48 and [r["index"]for r in rows]==list(range(48)),"exact48 input order")
 need(all(r["operation"]=="fill_" for r in rows),"only fixed fill_ observations")
 need(sum(len(r["steps"]) for r in rows)==diagnostic["planned_fill_calls"]==112,"all fixed fill calls planned")
 need(diagnostic["numerical_expected_values"] is False and diagnostic["raw_Bool_and_initial_Version_hypotheses_not_asserted"] is True,
      "no guessed raw-Bool or Version expectation")
 summaries=[]
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","memory_format_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","memory_format_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","memory_format_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,observed=0,by_operation={"fill_":dict(success=0,rejected=0)},by_stage={},fill_calls=0,fill_success=0,fill_rejected=0,construction_rejections=0)
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["observed"]+=1
     counts["by_operation"][spec["operation"]]["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["by_stage"][row["stage"]]=counts["by_stage"].get(row["stage"],0)+1
     steps=row["fill_steps"];counts["fill_calls"]+=len(steps)
     counts["fill_success"]+=sum(step["status"]=="SUCCESS" for step in steps)
     counts["fill_rejected"]+=sum(step["status"]=="REJECTED" for step in steps)
     counts["construction_rejections"]+=row["stage"]=="construction"
     need(row["stage"]=="construction" or [step["index"] for step in steps]==list(range(len(spec["steps"]))),"every constructed case retains every fill step")
     summaries.append(dict(index=spec["index"],label=spec["label"],status=row["status"],stage=row["stage"],
      error_type=row.get("error_type"),message=row.get("message"),candidate_domain=spec["candidate_domain"],
      initial_version=None if "before" not in row else row["before"]["input"]["version"],
      observed_fill_steps=[dict(index=step["index"],status=step["status"],stage=step["stage"],
       error_type=step.get("error_type"),message=step.get("message"),return_is_input=step.get("return_is_input"),
       input_version_before=step["before"]["input"]["version"],input_version_after=step["after"]["input"]["version"],
       version_delta_by_name=step["version_delta_by_name"],physical_unchanged_by_name=step["physical_unchanged_by_name"],
       observed_first_element_word_hex=step["observed_first_element_word_hex"]) for step in steps],
      tensor_wrapper_release_observations=row.get("all_tensor_wrappers_released_observed")))
     if counts["observed"]%2048==0:print(json.dumps(dict(observed=counts["observed"],total=len(rows),success=counts["success"],rejected=counts["rejected"])),flush=True)
   receipt=strict.finish_oracle(state,a.output)
  need(counts["observed"]==counts["success"]+counts["rejected"]==len(rows),"whole frozen input matrix observed")
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.rankn-fill163.semantic-diagnostic.v1",status="PASS_FIXED_SEMANTIC_OBSERVATIONS_ONLY",
   cases=len(rows),planned_fill_calls=diagnostic["planned_fill_calls"],counts=counts,scope=diagnostic["scope"],observed_summaries=summaries,
   parent_contract_sha256=a.expected_contract_sha256,diagnostic_script_sha256=a.expected_script_sha256,
   diagnostic_inputs_sha256=a.expected_inputs_sha256,diagnostic_derivation_sha256=a.expected_derivation_sha256,
   original_parent_source_case_count=original_parent_input_case_count,original_parent_oracle_cases_reexecuted=0,
   observations=dict(bytes=len(obs),sha256=sha(obs)),custody=receipt,
   candidate_executed=False,native_executed=False,full_upstream_contract_qualified=False,
   full_qualification_matrix=False,outputs_observed_without_expected_layout_or_initial_version=True,
   input_two_aliases_and_independent_control_full17=True,constructor_and_operator_refusals_recorded_separately=True,
   repeated_inplace_fill_and_interleaved_release_observed=True,shared_and_independent_Versions_observed=True,
   Tensor_wrapper_weakrefs_are_not_native_Owner_proof=True,AD_cases_outside_candidate_noAD_domain=True,
   scalar_conversion_is_observation_not_new_wire_conversion_API=True,
   source_custody_counts_unchanged=[11,12567])
  dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  cleanup=None
  if "wheel" in state:
   try:cleanup=strict.finish_oracle(state,a.output)
   except BaseException:cleanup=traceback.format_exc()
  dump(a.output/"failure.json",dict(status="FAIL_SEMANTIC_DIAGNOSTIC",traceback=traceback.format_exc(),custody=cleanup));raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--oracle-lock",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--expected-contract-sha256",required=True);p.add_argument("--expected-script-sha256",required=True);p.add_argument("--inputs",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--expected-inputs-sha256",required=True);p.add_argument("--derivation",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--expected-derivation-sha256",required=True);main(p.parse_args())
