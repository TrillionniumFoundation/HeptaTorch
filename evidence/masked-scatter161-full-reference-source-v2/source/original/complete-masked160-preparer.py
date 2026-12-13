#!/usr/bin/env python3
"""Freeze independent two-input masked_select cases and full custody inverses; never import Torch."""
from pathlib import Path
import ast,collections,hashlib,importlib.util,itertools,json,math,os,stat,sys
CFG=json.loads("{\"B\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"R\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"Q\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_reference_v1\",\"output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select160-reference-source-v1\",\"local\":{\"before-160/cases.py\":{\"bytes\":6725,\"sha256\":\"1f397c0224e910c28084aba80ad5d486dabdf7a743232009e6b91661a856c36e\"},\"before-160/reference.py\":{\"bytes\":8801,\"sha256\":\"c936eb43b56f5031a00d7b3a8f91b9a241a3901f8585494be9610f91bc8f043e\"},\"before-160/cases-derivation.json\":{\"bytes\":8191,\"sha256\":\"6c09860a6454314fc2cd4987c523661bf7713f55887c8fac2ec79f1cc5d8cd9b\"},\"before-160/observer-derivation.json\":{\"bytes\":5516,\"sha256\":\"cccb1e9fdf7fe886db1071882f09ea7e4f3de62cba29d6a0e542d99480e8256d\"},\"before-160/before-158/cases.py\":{\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-160/before-158/reference.py\":{\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-160/before-158/reference-contract.json\":{\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-160/before-158/observer-derivation.json\":{\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-160/before-158/clone-reference.py\":{\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"before-160/README.md\":{\"bytes\":1707,\"sha256\":\"0d9bb9c690ce948b1d85f938fa4471def213f81369eac5318689582adea0b548\"},\"before-160/reference-contract.json\":{\"bytes\":5293,\"sha256\":\"384f3ce2b467bff846a2f5bd2c3fa57889009e5a41c9da61cdc6a6e8f9222962\"},\"before-158/cases.py\":{\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-158/reference.py\":{\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-158/reference-contract.json\":{\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-158/observer-derivation.json\":{\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-158/clone-reference.py\":{\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"cases.py\":{\"bytes\":8159,\"sha256\":\"8c21a58252beecb253c4aaaf981d2518bddeaf6a38f5cbd8b0bdb5617fbf88c4\"},\"cases-derivation.json\":{\"bytes\":15472,\"sha256\":\"40f8dd03ca965e4fe4c0a43163dda101f384e497c458fc06a336b46d407d474c\"},\"reference.py\":{\"bytes\":12401,\"sha256\":\"8ad29c815a22bf4dac831a0de4f9b6a6a8318099a801edbbbeb4086611daec21\"},\"observer-derivation.json\":{\"bytes\":8636,\"sha256\":\"173314bd01b29a13c533b6de2f927b3d2b0e79cee06ee3b06ad4d58de6fe5810\"},\"upstream/TensorAdvancedIndexing.cpp\":{\"bytes\":106748,\"sha256\":\"bce828b8fb478afd7c7328b597252eb3046ce3de0e750d48c65711257de6466a\"},\"upstream/native_functions.yaml\":{\"bytes\":632729,\"sha256\":\"dd78cc3d4095976ef4d2d25ae3507313a02e0b4fd073a49735b1380709896d73\"},\"upstream/derivatives.yaml\":{\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\"},\"upstream/IndexKernel.cpp\":{\"bytes\":32018,\"sha256\":\"e41bf8bd9c66e7fe65b84886c54af82bea79295bc12fb9cfa6d381073b22b31a\"},\"README.md\":{\"bytes\":1531,\"sha256\":\"e9d004a7c6a412904b78dcf8e0f6b1fabc5bb1fd8aa59389783662b41a720ca8\"},\"source-semantics.json\":{\"bytes\":1897,\"sha256\":\"5bc01f28790fc1e16112d068a57db6face2f45821541a51b551b5e47c50c0f88\"}},\"template\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/reference.py\",\"bytes\":8801,\"sha256\":\"c936eb43b56f5031a00d7b3a8f91b9a241a3901f8585494be9610f91bc8f043e\"},\"lock\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-oracle-lock.json\",\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"parents\":{\"cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/cases.py\",\"bytes\":6725,\"sha256\":\"1f397c0224e910c28084aba80ad5d486dabdf7a743232009e6b91661a856c36e\"},\"reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/reference.py\",\"bytes\":8801,\"sha256\":\"c936eb43b56f5031a00d7b3a8f91b9a241a3901f8585494be9610f91bc8f043e\"},\"cases-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/cases-derivation.json\",\"bytes\":8191,\"sha256\":\"6c09860a6454314fc2cd4987c523661bf7713f55887c8fac2ec79f1cc5d8cd9b\"},\"observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/observer-derivation.json\",\"bytes\":5516,\"sha256\":\"cccb1e9fdf7fe886db1071882f09ea7e4f3de62cba29d6a0e542d99480e8256d\"},\"before-158/cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/cases.py\",\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-158/reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/reference.py\",\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-158/reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/reference-contract.json\",\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-158/observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/observer-derivation.json\",\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-158/clone-reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/before-158/clone-reference.py\",\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"README.md\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/README.md\",\"bytes\":1707,\"sha256\":\"0d9bb9c690ce948b1d85f938fa4471def213f81369eac5318689582adea0b548\"},\"reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1/reference-contract.json\",\"bytes\":5293,\"sha256\":\"384f3ce2b467bff846a2f5bd2c3fa57889009e5a41c9da61cdc6a6e8f9222962\"}},\"preparer_ancestor\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-scope-count-nonzero158-fixed-reference-v1.py\",\"bytes\":17498,\"sha256\":\"1db9ad0dede1ca3612fd9684cb1bce8c2f70965bbe8e86adf52a1fab512307bc\"}}")
Q=Path(CFG["Q"]);O=Path(CFG["output"])
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"one regular immutable source "+str(p))
 b=p.read_bytes();z=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable source "+str(p))
 need(len(b)==pin["bytes"] and sha(b)==pin["sha256"],"complete source pin "+str(p));return b
def write(p,x):
 b=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with Path(p).open("xb") as f:f.write(b)
 return dict(path=str(p),bytes=len(b),sha256=sha(b))
def functions(b):
 tree=ast.parse(b);lines=b.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
source={name:read(Q/name,pin) for name,pin in CFG["local"].items()}
for name,b in source.items():
 if name.endswith(".py"):compile(b,str(Q/name),"exec",dont_inherit=True,optimize=0)
old=read(CFG["template"]["path"],CFG["template"])
lock=json.loads(read(CFG["lock"]["path"],CFG["lock"]))
need(lock["inventory_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","exact inventory release")
need(lock["oracle"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and lock["oracle"]["version"]=="2.15.0+cpu","exact actual wheel identity")
need(lock["oracle"]["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","full wheel SHA")
need(lock["release_source_equivalence"]["changed_paths"]==["pyproject.toml"],"explicit fixed lint-only release equivalence")
def restore(current,proof,original,label):
 need(proof["original_sha256"]==sha(original) and proof["derived_sha256"]==sha(current),label+" complete pins")
 inverse=current
 for e in reversed(proof["edits"]):
  before=e["before"].encode();after=e["after"].encode()
  need(e["count"]==1 and inverse.count(after)==1,label+" full inverse occurrence")
  inverse=inverse.replace(after,before,1)
 need(inverse==original,label+" whole inverse")
 forward=original
 for e in proof["edits"]:
  before=e["before"].encode();after=e["after"].encode()
  need(e["count"]==1 and forward.count(before)==1,label+" full forward occurrence")
  forward=forward.replace(before,after,1)
 need(forward==current,label+" full forward")
for name,pin in CFG["parents"].items():need(source["before-160/"+name]==read(pin["path"],pin),"all complete original count reference files "+name)
ancestor_preparer=read(CFG["preparer_ancestor"]["path"],CFG["preparer_ancestor"])
d=json.loads(source["observer-derivation.json"]);current=source["reference.py"]
restore(current,d,old,"observer to count")
case_derivation=json.loads(source["cases-derivation.json"])
restore(source["cases.py"],case_derivation,source["before-160/cases.py"],"complete case generator")
count_derivation=json.loads(source["before-160/observer-derivation.json"])
restore(old,count_derivation,source["before-158/reference.py"],"count to original dimensions")
parent_derivation=json.loads(source["before-158/observer-derivation.json"])
restore(source["before-158/reference.py"],parent_derivation,source["before-158/clone-reference.py"],"original dimensions to clone custody")
for name,b in source.items():
 if name.startswith("before-158/"):need(b==source["before-160/"+name],"whole older ancestor copy "+name)
old_functions=functions(old);new_functions=functions(current)
for name in ("sha","need","dump","load","snapshot"):need(old_functions[name]==new_functions[name],"original utility unchanged "+name)
for token in ("strict.start_oracle(state,a.output)","strict.finish_oracle(state,a.output)","fcntl.flock(lock,fcntl.LOCK_EX)","q.witness.source_inventory"):
 need(old.count(token.encode())==current.count(token.encode()),"original strict custody operation preserved "+token)
module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("masked_select_fixed_cases",Q/"cases.py"))
exec(compile(source["cases.py"],str(Q/"cases.py"),"exec",dont_inherit=True,optimize=0),module.__dict__)
need("torch" not in sys.modules,"no Torch imported during fixed input freeze")
rows=module.rows();matrix=module.census(rows);digest=module.digest(rows)
need(len(rows)==matrix["cases"]==20640,"whole fixed finite case denominator")
need([r["index"]for r in rows]==list(range(len(rows))),"complete deterministic order")
need(set(r["input"]["rank"]for r in rows)==set(range(65)) and set(r["mask"]["rank"]for r in rows)==set(range(65)),"all input and mask ranks0..64")
need(set(r["input"]["dtype"]for r in rows)=={0,1,2,4,5,6},"all six public input dtypes")
def validate_geometry(g):
 need(set(g)=={'rank','dtype','dtype_name','element_width','shape','strides','offset','numel','storage_elements','physical_hex','layout','pattern','requires_grad'},'exact geometry fields')
 need(type(g['rank'])is int and 0<=g['rank']<=64,'rank0..64')
 need(type(g['dtype'])is int and g['dtype']in module.PUBLIC_DTYPES,'public dtype')
 name,width=module.DTYPES[g['dtype']]
 need(g['dtype_name']==name and type(g['element_width'])is int and g['element_width']==width,'dtype width and name')
 need(g['requires_grad'] is False,'fixed noAD inputs')
 need(type(g['shape'])is list and type(g['strides'])is list and len(g['shape'])==len(g['strides'])==g['rank'],'complete shape and stride arrays')
 need(all(type(x)is int and 0<=x<=262144 for x in g['shape']),'nonnegative bounded sizes')
 need(all(type(x)is int and 0<=x<(1<<63)for x in g['strides']),'nonnegative signed strides')
 need(type(g['offset'])is int and 0<=g['offset']<=(1<<30)//width,'nonnegative bounded offset')
 need(type(g['numel'])is int and g['numel']==math.prod(g['shape']) and 0<=g['numel']<=18,'fixed finite logical cardinality')
 need(type(g['storage_elements'])is int and 0<g['storage_elements']<=280,'fixed physical backing extent')
 need(type(g['physical_hex'])is str,'actual raw storage text')
 raw=bytes.fromhex(g['physical_hex']);need(raw.hex()==g['physical_hex'] and len(raw)==g['storage_elements']*width,'complete canonical physical bytes')
 high=g['offset']+sum((n-1)*s for n,s in zip(g['shape'],g['strides']))if g['numel']else g['offset']
 need(g['offset']<=high<g['storage_elements'],'reachable physical storage bound')
 need(g['layout']in module.LAYOUTS and g['pattern']in ('data',*module.MASK_WORDS),'frozen layout and raw pattern labels')
def validate_spec(row):
 need(set(row)=={'index','operation','category','input','mask','relation'},'exact case fields')
 need(type(row['index'])is int and row['index']>=0 and row['operation']=='masked_select','case identity and operation')
 need(type(row['category'])is str and bool(row['category']),'case category')
 need(row['relation']in ('independent','same_tensor','detached_alias'),'two-input relation')
 for role in ('input','mask'):validate_geometry(row[role])
 if row['relation']!='independent':
  a=row['input'];b=row['mask']
  need(a['dtype']==b['dtype']==1 and a['physical_hex']==b['physical_hex'] and a['storage_elements']==b['storage_elements'],'shared Bool storage backing')
  if row['relation']=='same_tensor':need(a==b,'same Tensor has identical full geometry')
def input_controls(rows):
 mutations=[
  ('extra_expected_result',lambda r:r.update(expected={})),
  ('wrong_operation',lambda r:r.update(operation='nonzero')),
  ('boolean_index',lambda r:r.update(index=True)),
  ('negative_index',lambda r:r.update(index=-1)),
  ('empty_category',lambda r:r.update(category='')),
  ('unknown_relationship',lambda r:r.update(relation='view')),
  ('missing_mask',lambda r:r.pop('mask')),
  ('unknown_input_dtype',lambda r:r['input'].update(dtype=3)),
  ('boolean_input_dtype',lambda r:r['input'].update(dtype=True)),
  ('unknown_mask_dtype',lambda r:r['mask'].update(dtype=3)),
  ('wrong_width',lambda r:r['input'].update(element_width=2)),
  ('boolean_width',lambda r:r['input'].update(element_width=True)),
  ('wrong_dtype_name',lambda r:r['input'].update(dtype_name='int64')),
  ('requires_grad',lambda r:r['input'].update(requires_grad=True)),
  ('integer_requires_grad',lambda r:r['input'].update(requires_grad=0)),
  ('rank65',lambda r:r['input'].update(rank=65)),
  ('boolean_rank',lambda r:r['input'].update(rank=False)),
  ('rank_shape_mismatch',lambda r:r['input'].update(shape=[1])),
  ('rank_stride_mismatch',lambda r:r['input'].update(strides=[1])),
  ('negative_offset',lambda r:r['input'].update(offset=-1)),
  ('boolean_offset',lambda r:r['input'].update(offset=False)),
  ('negative_size',lambda r:r['input'].update(rank=1,shape=[-1],strides=[1])),
  ('negative_stride',lambda r:r['input'].update(rank=1,shape=[1],strides=[-1])),
  ('boolean_size',lambda r:r['input'].update(rank=1,shape=[True],strides=[1])),
  ('boolean_stride',lambda r:r['input'].update(rank=1,shape=[1],strides=[True])),
  ('size_beyond_domain',lambda r:r['input'].update(rank=1,shape=[262145],strides=[0],numel=262145)),
  ('wrong_logical_count',lambda r:r['input'].update(numel=2)),
  ('boolean_logical_count',lambda r:r['input'].update(numel=True)),
  ('empty_backing',lambda r:r['input'].update(storage_elements=0,physical_hex='')),
  ('truncated_backing',lambda r:r['input'].update(physical_hex='00')),
  ('invalid_raw_hex',lambda r:r['input'].update(physical_hex='gg')),
  ('noncanonical_hex_text',lambda r:r['input'].update(physical_hex=' '+r['input']['physical_hex'])),
  ('unbacked_offset',lambda r:r['input'].update(offset=r['input']['storage_elements'])),
  ('extra_geometry_result',lambda r:r['input'].update(result=1)),
  ('unknown_layout',lambda r:r['input'].update(layout='untrusted')),
  ('unknown_pattern',lambda r:r['mask'].update(pattern='untrusted')),
  ('same_tensor_wrong_dtype',lambda r:r.update(relation='same_tensor')),
  ('alias_different_backing',lambda r:r.update(relation='detached_alias'))]
 results=[]
 for name,change in mutations:
  value=json.loads(json.dumps(rows[0]));change(value)
  try:validate_spec(value)
  except (AssertionError,ValueError,TypeError,KeyError)as error:results.append(dict(name=name,rejected=True,error_type=type(error).__name__,message=str(error)))
  else:raise AssertionError('source fixture was accepted: '+name)
 need(len(results)==38 and all(r['rejected']for r in results),'all38 actual source-shape refusals')
 positives=[]
 for name,predicate in (
  ('two_independent_inputs',lambda r:r['relation']=='independent'),
  ('same_tensor',lambda r:r['relation']=='same_tensor'),
  ('detached_shared_storage',lambda r:r['relation']=='detached_alias'),
  ('actual_wrong_mask_dtype_input',lambda r:r['category']=='non_bool_mask'),
  ('noncanonical_bool_actual_observation',lambda r:r['category']=='noncanonical_bool_data')):
  row=next(r for r in rows if predicate(r));validate_spec(row);positives.append(dict(name=name,index=row['index'],accepted=True))
 return dict(refusals=results,positive=positives)

for row in rows:validate_spec(row)
control_results=input_controls(rows)
small=[r for r in rows if r["category"]=="complete_small_shapes"]
need(len(small)==441*6*3,"complete low-rank shape pair/dtype/pattern product")
need({(tuple(r["input"]["shape"]),tuple(r["mask"]["shape"]),r["input"]["dtype"],r["mask"]["pattern"])for r in small}==
 {(a,b,t,p)for a in [tuple(x)for rank in range(3)for x in itertools.product(range(4),repeat=rank)]for b in [tuple(x)for rank in range(3)for x in itertools.product(range(4),repeat=rank)]for t in module.PUBLIC_DTYPES for p in("false","true","alternating")},"all original small shape-pair tuples exact")
need("torch" not in sys.modules,"source-only preparer never imports Torch")
O.mkdir(parents=True,exist_ok=False)
inputpin=write(O/"premeasurement-inputs.json",dict(schema="heptatorch.masked-select160.fixed-inputs.v1",rows=rows,order="frozen deterministic cases.rows order",expanded_cases_sha256=digest,expanded_cases=len(rows)))
matrixpin=write(O/"matrix.json",matrix)
contract=dict(schema="heptatorch.masked-select160.fixed-reference-inputs.v1",cases=len(rows),cases_sha256=digest,matrix=matrix,
 local_inputs={name:CFG["local"][name]["sha256"]for name in CFG["local"]},observer_derivation_sha256=CFG["local"]["observer-derivation.json"]["sha256"],template=CFG["template"],
 target_upstream_commit=lock["inventory_commit"],oracle_lock_sha256=CFG["lock"]["sha256"],actual_wheel_version=lock["oracle"]["version"],actual_wheel_build_commit=lock["oracle"]["git_commit"],actual_wheel_sha256=lock["oracle"]["wheel"]["sha256"],
 target_schema=["masked_select(Tensor self, Tensor mask) -> Tensor"],
 oracle_inputs_fixed_before_observation=True,source_models_may_generate_expected=False,native_expected_values_used=False,new_HIA_executed=False,
 reference_records_actual_exceptions=True,full_upstream_API_qualified=False,finite_matrix_manifest=inputpin,
 frozen_parent_files=len(CFG["parents"]),both_inputs_full17=True,output_full17=True,result_release_orders=["output_then_alias","alias_then_output"],
 actual_initial_versions_and_storage_relationships=True,raw_Bool_encoding_characterization_not_automatic_qualification=True,
 HIA_scope=dict(rank_max=64,public_input_dtypes=[0,1,2,4,5,6],mask_dtype=1,requires_grad=False,dimension_size_max=262144,broadcast_numel_max=16777216,selected_numel_max=262144),
 finite_reference_has_resource_allocation_point_proof=False,autograd_qualified=False,source_custody_counts_unchanged=[11,12567])
contractpin=write(Q/"reference-contract.json",contract)
filelist={str(Q/name):pin for name,pin in CFG["local"].items()}
for pin in CFG["parents"].values():filelist[pin["path"]]=pin
filelist[CFG["lock"]["path"]]=CFG["lock"];filelist[CFG["preparer_ancestor"]["path"]]=CFG["preparer_ancestor"]
report=dict(schema="heptatorch.masked-select160.reference-source-preparation.v1",status="PASS_FIXED_INPUTS_AND_WHOLE_OBSERVER_INVERSE_ONLY",matrix=matrix,cases_sha256=digest,
 contract=contractpin,inputs=inputpin,matrix_file=matrixpin,whole_files=filelist,observer_edits=len(d["edits"]),cases_edits=len(case_derivation["edits"]),
 complete_count_parent_files=len(CFG["parents"]),whole_count_and_dims_and_clone_custody_inverses=True,snapshot17_unchanged=True,
 source_control_refusals=len(control_results["refusals"]),source_control_positive=len(control_results["positive"]),
 original_strict_custody_and_exclusive_lock_preserved=True,torch_imported=False,candidate_executed=False,native_executed=False,
 full_schema_qualification=False,expanded_inputs_json_bytes=len(json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode()))
write(O/"source-controls.json",control_results)
reportpin=write(O/"report.json",report)
print(json.dumps(dict(status=report["status"],cases=len(rows),cases_sha256=digest,contract=contractpin,report=reportpin,source_control_refusals=report["source_control_refusals"],source_control_positive=report["source_control_positive"],expanded_inputs_json_bytes=report["expanded_inputs_json_bytes"]),sort_keys=True),flush=True)
