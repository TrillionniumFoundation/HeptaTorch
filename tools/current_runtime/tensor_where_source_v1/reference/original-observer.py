#!/usr/bin/env python3
"""Fixed-wheel where.self semantic observations only; original48 recipes, no expected layout, Version or opaque rawword result."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,itertools,json,sys,traceback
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
 return {name:snapshot(values[name]) for name in ('condition','self','other') if name in values}
def triple_relation(values):
 pairs={}
 for left,right in itertools.combinations(('condition','self','other'),2):
  if left in values and right in values:
   a,b=values[left],values[right]
   pairs[left+'--'+right]=dict(same_tensor=a is b,same_storage=a.untyped_storage()._cdata==b.untyped_storage()._cdata,
    left_version=a._version,right_version=b._version)
 return pairs
def diagnostic_make(torch,g):
 names={0:'float32',1:'bool',2:'int64',4:'float64',5:'float16',6:'bfloat16'}
 widths={0:4,1:1,2:8,4:8,5:2,6:2}
 need(type(g['dtype']) is int and g['dtype'] in names,'fixed recipe dtype')
 raw=bytes.fromhex(g['backing_hex'])
 need(len(raw)==g['backing_bytes'] and sha(raw)==g['backing_sha256'],'complete physical recipe backing')
 need(len(raw)>0 and len(raw)%widths[g['dtype']]==0,'whole typed backing extent')
 need(g['requires_grad'] is False,'fixed noAD recipe')
 geometry=dict(physical_hex=g['backing_hex'],dtype_name=names[g['dtype']],
  shape=g['shape'],strides=g['strides'],offset=g['storage_offset_elements'])
 return make_tensor(torch,geometry)
def observe(torch,spec):
 need(spec['operation']=='where.self','fixed diagnostic operator')
 values={};row=dict(spec=spec)
 for name in ('condition','self','other'):
  g=spec[name]
  try:
   if 'identity_of' in g:
    need(set(g)=={'identity_of'} and g['identity_of'] in values,'exact preceding Tensor identity binding')
    values[name]=values[g['identity_of']]
   else:values[name]=diagnostic_make(torch,g)
  except (RuntimeError,IndexError,TypeError,OverflowError,ValueError) as error:
   row.update(status='REJECTED',stage='construction:'+name,error_type=type(error).__name__,message=str(error),
    constructed_inputs=triple_snapshots(values),constructed_relationship=triple_relation(values))
   return row
 before=triple_snapshots(values);row.update(before=before,input_relationship=triple_relation(values))
 try:y=torch.where(values['condition'],values['self'],values['other'])
 except (RuntimeError,IndexError,TypeError,OverflowError,ValueError) as error:
  after=triple_snapshots(values)
  row.update(status='REJECTED',stage='operator',error_type=type(error).__name__,message=str(error),
   input_after=after,inputs_unchanged_by_operation=(after==before),relationship_after=triple_relation(values))
  return row
 after=triple_snapshots(values)
 row.update(status='SUCCESS',stage='operator',output=snapshot(y),input_after=after,
  inputs_unchanged_by_operation=(after==before),relationship_after=triple_relation(values),
  output_relationship={name:dict(same_tensor=y is value,same_storage=y.untyped_storage()._cdata==value.untyped_storage()._cdata)
   for name,value in values.items()})
 alias=y.detach();row['output_alias_before_mutation']=snapshot(alias)
 row['output_alias_relationship']=dict(same_tensor=alias is y,same_storage=alias.untyped_storage()._cdata==y.untyped_storage()._cdata)
 with torch.no_grad():filled=alias.fill_(2)
 row['fill_returns_same_alias']=filled is alias;del filled
 row['output_after_mutation']=snapshot(y);row['output_alias_after_mutation']=snapshot(alias)
 row['inputs_after_output_mutation']=triple_snapshots(values)
 if spec['index']%2:
  row['release_order']='alias_then_output';del alias;row['output_survivor']=snapshot(y);del y
 else:
  row['release_order']='output_then_alias';del y;row['output_survivor']=snapshot(alias);del alias
 row['inputs_after_output_release']=triple_snapshots(values)
 witnesses=[]
 for name in ('condition','self','other'):
  target=values[name];witness=torch.as_strided(target,(0,),(1,),0).detach();prior=snapshot(witness)
  with torch.no_grad():filled=witness.fill_(2)
  witnesses.append(dict(target=name,alias_before=prior,alias_after=snapshot(witness),fill_returns_same_tensor=filled is witness,
   inputs_after=triple_snapshots(values),relationship_after=triple_relation(values)))
  del target,filled,witness
 row['input_version_witnesses']=witnesses
 row['inputs_after_all_witness_releases']=triple_snapshots(values)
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
 need(diagnostic["schema"]=="heptatorch.where162.semantic-observation-inputs.v1","diagnostic input schema")
 recipe_source=diagnostic["recipe_source"];recipe_path=Path(recipe_source["path"])
 recipe_bytes=bind(recipe_path,recipe_source["sha256"])
 need(len(recipe_bytes)==recipe_source["bytes"],"complete fixed48 recipe module size")
 recipe_module=load(recipe_path,"where162_fixed48_recipes",recipe_source["sha256"])
 generated_rows=recipe_module.rows();generated_raw=recipe_module.canonical_rows()
 need(len(generated_raw)==diagnostic["canonical_cases"]["bytes"] and sha(generated_raw)==diagnostic["canonical_cases"]["sha256"],"exact pre-observation48 recipe bytes")
 rows=diagnostic["cases"]
 need(rows==generated_rows and json.loads(generated_raw)==rows,"complete fixed48 recipe generation equality")
 need(diagnostic["case_count"]==len(rows)==48 and [r["index"]for r in rows]==list(range(48)),"exact48 input order")
 need(all(r["operation"]=="where.self" and r["observations_only"] is True for r in rows),"only fixed where.self observations")
 need(diagnostic["numerical_expected_values"] is False and diagnostic["raw_Bool_and_initial_Version_hypotheses_not_asserted"] is True,
      "no guessed raw-Bool or Version expectation")
 summaries=[]
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","memory_format_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","memory_format_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","memory_format_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,observed=0,by_operation={"where.self":dict(success=0,rejected=0)},by_stage={})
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
     summaries.append(dict(index=spec["index"],label=spec["label"],domain=spec["domain"],status=row["status"],stage=row["stage"],
      error_type=row.get("error_type"),message=row.get("message"),
      output_initial_version=None if row["status"]!="SUCCESS" else row["output"]["version"],
      output_shape=None if row["status"]!="SUCCESS" else row["output"]["shape"],
      output_strides=None if row["status"]!="SUCCESS" else row["output"]["strides"],
      output_physical_hex=None if row["status"]!="SUCCESS" else row["output"]["physical_hex"],
      output_logical_hex=None if row["status"]!="SUCCESS" else row["output"]["logical_hex"],
      output_relationship=row.get("output_relationship"),inputs_unchanged_by_operation=row.get("inputs_unchanged_by_operation")))
     if counts["observed"]%2048==0:print(json.dumps(dict(observed=counts["observed"],total=len(rows),success=counts["success"],rejected=counts["rejected"])),flush=True)
   receipt=strict.finish_oracle(state,a.output)
  need(counts["observed"]==counts["success"]+counts["rejected"]==len(rows),"whole frozen input matrix observed")
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.where162.semantic-diagnostic.v1",status="PASS_FIXED_SEMANTIC_OBSERVATIONS_ONLY",
   cases=len(rows),counts=counts,scope=diagnostic["scope"],observed_summaries=summaries,
   parent_contract_sha256=a.expected_contract_sha256,diagnostic_script_sha256=a.expected_script_sha256,
   diagnostic_inputs_sha256=a.expected_inputs_sha256,diagnostic_derivation_sha256=a.expected_derivation_sha256,
   canonical_cases=diagnostic["canonical_cases"],recipe_source=diagnostic["recipe_source"],
   original48_recipe_domains=recipe_module.census()["domains"],
   candidate_semantics_not_frozen=True,opaque_copy_and_TensorIterator_layout_are_observations_only=True,
   original_parent_source_case_count=original_parent_input_case_count,original_parent_oracle_cases_reexecuted=0,
   observations=dict(bytes=len(obs),sha256=sha(obs)),custody=receipt,
   candidate_executed=False,native_executed=False,full_upstream_contract_qualified=False,
   full_qualification_matrix=False,outputs_observed_without_expected_layout_or_initial_version=True,
   all_three_inputs_full17_when_constructed=True,constructor_and_operator_refusals_recorded_separately=True,
   output_alias_mutation_and_interleaved_release=True,independent_input_Version_witnesses=True,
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
