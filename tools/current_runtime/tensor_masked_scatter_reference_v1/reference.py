#!/usr/bin/env python3
"""Independent fixed-wheel CPU masked_scatter; actual three-input observations, no HIA expectations."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,itertools,json,sys,traceback
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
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
def make_geometry(torch,g,construction):
 if construction=='as_strided':return make_tensor(torch,g)
 need(construction=='expand','fixed construction kind')
 raw=bytearray.fromhex(g['physical_hex']);root=torch.frombuffer(raw,dtype=getattr(torch,g['dtype_name']))
 one=torch.as_strided(root,[1]*g['rank'],[1]*g['rank'],g['offset'])
 return one.expand(g['shape']).detach()
def observe(torch,spec):
 need(spec['operation']=='masked_scatter','fixed independent operator')
 values={};row=dict(spec=spec)
 for name in ('self','mask','source'):
  g=spec[name];binding=spec['bindings'][name]
  try:
   if binding['kind']=='new':values[name]=make_geometry(torch,g,spec['construction'][name])
   elif binding['kind']=='same':values[name]=values[binding['of']]
   elif binding['kind']=='detached':
    values[name]=torch.as_strided(values[binding['of']],g['shape'],g['strides'],g['offset']).detach()
   else:raise AssertionError('fixed binding kind')
  except (RuntimeError,IndexError,TypeError,OverflowError,ValueError) as error:
   row.update(status='REJECTED',stage='construction:'+name,error_type=type(error).__name__,message=str(error),
    constructed_inputs=triple_snapshots(values),constructed_relationship=triple_relation(values))
   return row
 before=triple_snapshots(values);row.update(before=before,input_relationship=triple_relation(values))
 try:y=torch.masked_scatter(values['self'],values['mask'],values['source'])
 except (RuntimeError,IndexError,TypeError,OverflowError,ValueError) as error:
  after=triple_snapshots(values)
  need(after==before,'actual rejection leaves all three complete inputs unchanged')
  row.update(status='REJECTED',stage='operator',error_type=type(error).__name__,message=str(error),
   input_after=after,inputs_unchanged_by_operation=(after==before),relationship_after=triple_relation(values))
  return row
 after=triple_snapshots(values)
 need(after==before,'actual scatter leaves all three complete inputs unchanged')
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
 need(row['inputs_after_output_mutation']==before,'actual output alias mutation leaves all three complete inputs unchanged')
 if spec['index']%2:
  row['release_order']='alias_then_output';del alias;row['output_survivor']=snapshot(y);del y
 else:
  row['release_order']='output_then_alias';del y;row['output_survivor']=snapshot(alias);del alias
 row['inputs_after_output_release']=triple_snapshots(values)
 need(row['inputs_after_output_release']==before,'releasing both result references leaves all three complete inputs unchanged')
 witnesses=[]
 for name in ('self','mask','source'):
  target=values[name];witness=torch.as_strided(target,(0,),(1,),0).detach();prior=snapshot(witness)
  with torch.no_grad():filled=witness.fill_(2)
  current=triple_snapshots(values)
  witnesses.append(dict(target=name,alias_before=prior,alias_after=snapshot(witness),fill_returns_same_tensor=filled is witness,
   inputs_after=current,relationship_after=triple_relation(values)))
  for role in ('self','mask','source'):
   no_version=dict(current[role]);no_version['version']=before[role]['version']
   need(no_version==before[role],'empty Version witness preserves all other observed input fields')
  del target,filled,witness
 row['input_version_witnesses']=witnesses
 row['inputs_after_all_witness_releases']=triple_snapshots(values)
 return row

SNAPSHOT_FIELDS=frozenset(('shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','grad_fn','physical_hex','logical_hex','contiguous','channels_last','dtype','element_width','is_view','base_is_none'))
def snapshot_count(value):
 if isinstance(value,dict):
  if set(value)==SNAPSHOT_FIELDS:return 1
  return sum(snapshot_count(child)for child in value.values())
 if isinstance(value,list):return sum(snapshot_count(child)for child in value)
 return 0
def main(a):
 common=load(COMMON,"memory_format_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","memory_format_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 derivation=json.loads(bind(HERE/"observer-derivation.json",c["observer_derivation_sha256"]))
 original=bind(Path(c["template"]["path"]),c["template"]["sha256"]);restored=Path(__file__).read_bytes()
 for edit in reversed(derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored.count(after)==1,"complete observer inverse occurrence")
  restored=restored.replace(after,before,1)
 need(restored==original and len(original)==c["template"]["bytes"],"complete original custody wrapper inverse")
 masked_contract=json.loads(bind(HERE/"before-161/reference-contract.json",c["local_inputs"]["before-161/reference-contract.json"]))
 masked_derivation=json.loads(bind(HERE/"before-161/observer-derivation.json",c["local_inputs"]["before-161/observer-derivation.json"]))
 masked_parent=bind(Path(masked_contract["template"]["path"]),masked_contract["template"]["sha256"])
 masked_restored=original
 for masked_edit in reversed(masked_derivation["edits"]):
  masked_before=masked_edit["before"].encode();masked_after=masked_edit["after"].encode()
  need(masked_edit["count"]==1 and masked_restored.count(masked_after)==1,"whole masked_select observer ancestry occurrence")
  masked_restored=masked_restored.replace(masked_after,masked_before,1)
 need(masked_restored==masked_parent and len(masked_parent)==masked_contract["template"]["bytes"],"complete masked_select observer restores original count observer")
 original=masked_parent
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
 case_original=bind(HERE/"before-161/cases.py",c["local_inputs"]["before-161/cases.py"]);case_restored=bind(HERE/"cases.py",c["local_inputs"]["cases.py"])
 for case_edit in reversed(case_derivation["edits"]):
  before=case_edit["before"].encode();after=case_edit["after"].encode()
  need(case_edit["count"]==1 and case_restored.count(after)==1,"whole input-generator inverse occurrence")
  case_restored=case_restored.replace(after,before,1)
 need(case_restored==case_original,"complete original fixed input generator restored")
 masked_case_derivation=json.loads(bind(HERE/"before-161/cases-derivation.json",c["local_inputs"]["before-161/cases-derivation.json"]))
 masked_case_original=bind(HERE/"before-160/cases.py",c["local_inputs"]["before-160/cases.py"]);masked_case_restored=case_original
 for masked_case_edit in reversed(masked_case_derivation["edits"]):
  before=masked_case_edit["before"].encode();after=masked_case_edit["after"].encode()
  need(masked_case_edit["count"]==1 and masked_case_restored.count(after)==1,"whole masked_select input-generator ancestry occurrence")
  masked_case_restored=masked_case_restored.replace(after,before,1)
 need(masked_case_restored==masked_case_original,"complete masked_select input generator restores original count inputs")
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
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","memory_format_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","memory_format_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","memory_format_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,observed=0,operator_invocations=0,constructor_refusals=0,operator_refusals=0,reference_snapshots=0,by_stage={},error_types={},by_operation={name:dict(success=0,rejected=0) for name in cases.OPERATIONS})
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["observed"]+=1
     stage=row["stage"];counts["by_stage"][stage]=counts["by_stage"].get(stage,0)+1
     need(row["status"] in ("SUCCESS","REJECTED") and (stage=="operator" or stage in ("construction:self","construction:mask","construction:source")),"exact actual observation stage")
     counts["operator_invocations"]+=int(stage=="operator")
     counts["constructor_refusals"]+=int(stage!="operator")
     counts["operator_refusals"]+=int(stage=="operator" and row["status"]=="REJECTED")
     counts["reference_snapshots"]+=snapshot_count(row)
     if row["status"]=="REJECTED":
      key=stage+":"+row["error_type"];counts["error_types"][key]=counts["error_types"].get(key,0)+1
     else:need(stage=="operator" and snapshot_count(row)==35,"complete three-input success snapshot denominator")
     counts["by_operation"][spec["operation"]]["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     if counts["observed"]%2048==0:print(json.dumps(dict(observed=counts["observed"],total=len(rows),success=counts["success"],rejected=counts["rejected"])),flush=True)
   receipt=strict.finish_oracle(state,a.output)
  need(counts["observed"]==counts["success"]+counts["rejected"]==len(rows),"whole frozen input matrix observed")
  need(counts["operator_invocations"]==counts["success"]+counts["operator_refusals"],"actual operator invocation denominator")
  need(counts["rejected"]==counts["constructor_refusals"]+counts["operator_refusals"],"construction versus operator refusals")
  need(counts["observed"]==counts["operator_invocations"]+counts["constructor_refusals"],"all fixed fixtures accounted for")
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.masked-scatter161.fixed-reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
   source_contract_sha256=a.expected_contract_sha256,cases_sha256=c["cases_sha256"],matrix=c["matrix"],observations=dict(bytes=len(obs),sha256=sha(obs)),custody=receipt,
   candidate_executed=False,native_executed=False,full_upstream_contract_qualified=False,
   outputs_observed_without_expected_layout_or_initial_version=True,self_mask_source_full17=True,output_full17=True,
   construction_and_operator_refusals_separate=True,source_logical_order_inputs_frozen_before_measurement=True,
   output_alias_mutation_and_interleaved_release=True,independent_input_Version_witnesses=True)
  dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  cleanup=None
  if "wheel" in state:
   try:cleanup=strict.finish_oracle(state,a.output)
   except BaseException:cleanup=traceback.format_exc()
  dump(a.output/"failure.json",dict(status="FAIL_FIXED_REFERENCE",traceback=traceback.format_exc(),custody=cleanup));raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--oracle-lock",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--expected-contract-sha256",required=True);main(p.parse_args())
