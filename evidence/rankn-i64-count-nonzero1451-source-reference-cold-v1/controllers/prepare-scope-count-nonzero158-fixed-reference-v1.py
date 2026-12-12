#!/usr/bin/env python3
"""Freeze independent count_nonzero inputs and complete parent observer/cases inverses; never import Torch."""
from pathlib import Path
import ast,collections,hashlib,importlib.util,itertools,json,math,os,stat,sys
CFG=json.loads("{\"B\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"R\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"Q\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1\",\"output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero-reference-source-v1\",\"local\":{\"cases.py\":{\"bytes\":6725,\"sha256\":\"1f397c0224e910c28084aba80ad5d486dabdf7a743232009e6b91661a856c36e\"},\"reference.py\":{\"bytes\":8801,\"sha256\":\"c936eb43b56f5031a00d7b3a8f91b9a241a3901f8585494be9610f91bc8f043e\"},\"cases-derivation.json\":{\"bytes\":8191,\"sha256\":\"6c09860a6454314fc2cd4987c523661bf7713f55887c8fac2ec79f1cc5d8cd9b\"},\"observer-derivation.json\":{\"bytes\":5516,\"sha256\":\"cccb1e9fdf7fe886db1071882f09ea7e4f3de62cba29d6a0e542d99480e8256d\"},\"before-158/cases.py\":{\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"before-158/reference.py\":{\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"before-158/reference-contract.json\":{\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"before-158/observer-derivation.json\":{\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"},\"before-158/clone-reference.py\":{\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"},\"README.md\":{\"bytes\":1707,\"sha256\":\"0d9bb9c690ce948b1d85f938fa4471def213f81369eac5318689582adea0b548\"}},\"template\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_reference_v1/reference.py\",\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"lock\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-oracle-lock.json\",\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"parents\":{\"cases.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_reference_v1/cases.py\",\"bytes\":5723,\"sha256\":\"f303b6ffb2a565e0c316358affa9b2f414ab40c3191727db1dbce298bbe48b85\"},\"reference.py\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_reference_v1/reference.py\",\"bytes\":7515,\"sha256\":\"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e\"},\"reference-contract.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_reference_v1/reference-contract.json\",\"bytes\":4282,\"sha256\":\"7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543\"},\"observer-derivation.json\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_reference_v1/observer-derivation.json\",\"bytes\":8860,\"sha256\":\"92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b\"}},\"clone\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_memory_format_clone/reference.py\",\"bytes\":6603,\"sha256\":\"944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050\"}}")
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
d=json.loads(source["observer-derivation.json"]);current=source["reference.py"]
need(d["original_sha256"]==sha(old) and d["derived_sha256"]==sha(current) and len(d["edits"])==4,"actual complete observer derivation")
reverse=current
for e in reversed(d["edits"]):
 before=e["before"].encode();after=e["after"].encode()
 need(e["count"]==1 and reverse.count(after)==1,"whole reverse occurrence")
 reverse=reverse.replace(after,before,1)
need(reverse==old,"full reverse to frozen original custody observer")
forward=old
for e in d["edits"]:
 before=e["before"].encode();after=e["after"].encode()
 need(forward.count(before)==1,"whole forward occurrence")
 forward=forward.replace(before,after,1)
need(forward==current,"full forward observer identity")
for name,pin in CFG["parents"].items():
 original_parent=read(pin["path"],pin)
 need(source["before-158/"+name]==original_parent,"complete original parent file and copy "+name)
parent_derivation=json.loads(source["before-158/observer-derivation.json"])
ancestor=read(CFG["clone"]["path"],CFG["clone"]);need(source["before-158/clone-reference.py"]==ancestor,"whole fixed ancestor copy")
parent_inverse=old
for edit in reversed(parent_derivation["edits"]):
 need(edit["count"]==1 and parent_inverse.count(edit["after"].encode())==1,"original parent inverse occurrence")
 parent_inverse=parent_inverse.replace(edit["after"].encode(),edit["before"].encode(),1)
need(parent_inverse==ancestor,"whole original parent observer to fixed clone custody")
case_derivation=json.loads(source["cases-derivation.json"]);case_inverse=source["cases.py"]
need(case_derivation["original_sha256"]==sha(source["before-158/cases.py"]) and case_derivation["derived_sha256"]==sha(case_inverse),"whole cases derivation pins")
for edit in reversed(case_derivation["edits"]):
 need(edit["count"]==1 and case_inverse.count(edit["after"].encode())==1,"case inverse occurrence")
 case_inverse=case_inverse.replace(edit["after"].encode(),edit["before"].encode(),1)
need(case_inverse==source["before-158/cases.py"],"whole original dimension-reduction case generator inverse")
old_functions=functions(old);new_functions=functions(current)
for name in ("sha","need","dump","load","snapshot"):need(old_functions[name]==new_functions[name],"original utility unchanged "+name)
for token in ("strict.start_oracle(state,a.output)","strict.finish_oracle(state,a.output)","fcntl.flock(lock,fcntl.LOCK_EX)","q.witness.source_inventory"):
 need(old.count(token.encode())==current.count(token.encode()),"complete original custody operation preserved "+token)
module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("rankn_i64_fixed_cases",Q/"cases.py"))
exec(compile(source["cases.py"],str(Q/"cases.py"),"exec",dont_inherit=True,optimize=0),module.__dict__)
need("torch" not in sys.modules,"no Torch imported during input freeze")
rows=module.rows();geometries=module.geometries();matrix=module.census(rows);digest=module.digest(rows)
need(len(rows)==matrix["cases"] and 0<len(rows)<500000,"bounded finite premeasurement matrix")
need([x["index"] for x in rows]==list(range(len(rows))),"exact consecutive case identities")
need([x["index"] for x in geometries]==list(range(len(geometries))),"exact consecutive geometries")
need(set(x["rank"] for x in geometries)==set(range(65)),"all ranks zero through 64")
for g in geometries:
 need(g["dtype"]==2 and g["dtype_name"]=="int64" and g["element_width"]==8,"fixed CPU I64")
 need(len(g["shape"])==len(g["strides"])==g["rank"] and all(type(x) is int and x>=0 for x in g["shape"]+g["strides"]),"rank and nonnegative geometry")
 need(math.prod(g["shape"])==g["numel"] and 0<=g["numel"]<=24,"bounded actual logical cardinality")
 raw=bytes.fromhex(g["physical_hex"]);need(len(raw)==g["storage_elements"]*8,"complete raw storage")
 high=g["offset"]+sum((n-1)*s for n,s in zip(g["shape"],g["strides"])) if g["numel"] else g["offset"]
 need(0<=g["offset"]<=high<g["storage_elements"],"complete reachable storage bounds")
 need(not set(g)&{"expected","output","result","native"},"inputs contain no generated expectation")
dims={str(rank):module.dimensions(rank) for rank in range(65)}
for rank in range(5):
 seen={tuple(x["axes"]) for x in dims[str(rank)] if x["kind"]=="tuple"}
 expected={tuple(i for i in range(rank) if mask&(1<<i)) for mask in range(1<<rank)}
 need(expected<=seen,"every low-rank axis subset "+str(rank))
 need((0,) in seen and (-1,) in seen and (1,) in seen if rank==0 else (0,-rank) in seen,"scalar plus/minus one or canonical duplicate")
for rank in range(65):need(any(x["kind"]=="list" and x["axes"]==[] for x in dims[str(rank)]),"explicit empty dim list")
def validate_spec(row):
 need(set(row)=={"index","geometry","operation","dim"},"exact case fields")
 need(type(row["index"])is int and row["index"]>=0 and row["operation"]=="count_nonzero","case identity and operation")
 g=row["geometry"];d=row["dim"]
 need(set(d)=={"kind","axes","category"} and d["kind"]in("none","int","tuple","list") and type(d["axes"])is list,"dimension representation")
 need(type(d["category"])is str and all(type(x)is int and -(1<<63)<=x<(1<<63)for x in d["axes"]),"signed I64 axes")
 need((d["kind"]!="none"or not d["axes"])and(d["kind"]!="int"or len(d["axes"])==1),"None and integer dimension arity")
 need(set(g)=={"index","rank","shape_case","layout","pattern","dtype","dtype_name","element_width","shape","strides","offset","numel","physical_hex","storage_elements"},"exact input geometry fields")
 need(type(g["rank"])is int and 0<=g["rank"]<=64 and len(g["shape"])==len(g["strides"])==g["rank"],"actual rank and vector lengths")
 need(type(g["offset"])is int and 0<=g["offset"]<=(1<<30)//8 and all(type(x)is int and 0<=x<=262144 for x in g["shape"])and all(type(x)is int and 0<=x<(1<<63)for x in g["strides"]),"bounded nonnegative geometry")
 need(g["dtype"]==2 and g["dtype_name"]=="int64"and g["element_width"]==8,"fixed I64 input")
 need(type(g["numel"])is int and math.prod(g["shape"])==g["numel"]and 0<=g["numel"]<=24,"bounded physical fixture count")
 raw=bytes.fromhex(g["physical_hex"]);need(type(g["storage_elements"])is int and len(raw)==g["storage_elements"]*8 and len(raw)>0,"complete nonempty physical backing")
 high=g["offset"]+sum((n-1)*s for n,s in zip(g["shape"],g["strides"]))if g["numel"]else g["offset"]
 need(g["offset"]<=high<g["storage_elements"],"complete reachable Storage extent")
for row in rows:validate_spec(row)
combos={(row["geometry"]["index"],row["dim"]["kind"],tuple(row["dim"]["axes"]))for row in rows}
need(len(combos)==len(rows),"no duplicate case identity")
need(set(matrix["dimension_representations"])=={"none","int","tuple","list"} and all(matrix["dimension_representations"].values()),"all optional and list dimension forms")
need(matrix["explicit_none_cases"]==len(geometries)and matrix["empty_axis_tuple_cases"]==len(geometries)and matrix["empty_axis_list_cases"]==len(geometries),"all None and both empty-axis spellings")
need(set(matrix["operations"])=={"count_nonzero"}and matrix["operations"]["count_nonzero"]==len(rows),"no inherited reduction results")
need(set(matrix["patterns"])>=set(("all_zero","alternating_zero","all_nonzero")) and all(matrix["patterns"][n]>0 for n in ("all_zero","alternating_zero","all_nonzero")),"fixed zero and nonzero patterns")
original_cases=type(sys)("count_reference_original_cases");exec(compile(source["before-158/cases.py"],str(Q/"before-158/cases.py"),"exec",dont_inherit=True,optimize=0),original_cases.__dict__)
normalized=lambda g:json.dumps({k:v for k,v in g.items()if k!="index"},sort_keys=True,separators=(",",":"))
need({normalized(g)for g in original_cases.geometries()}<={normalized(g)for g in geometries},"every original physical geometry retained")
mutations=[
 ("extra_result_field",lambda x:x.update(output={})),
 ("wrong_operation",lambda x:x.update(operation="sum")),
 ("wrong_case_type",lambda x:x.update(index=True)),
 ("unknown_dim_kind",lambda x:x["dim"].update(kind="unknown")),
 ("none_with_axis",lambda x:x["dim"].update(kind="none",axes=[0])),
 ("int_empty",lambda x:x["dim"].update(kind="int",axes=[])),
 ("int_multiple",lambda x:x["dim"].update(kind="int",axes=[0,1])),
 ("bool_axis",lambda x:x["dim"].update(kind="tuple",axes=[True])),
 ("unsigned_axis",lambda x:x["dim"].update(kind="tuple",axes=[1<<63])),
 ("negative_axis_overflow",lambda x:x["dim"].update(kind="tuple",axes=[-(1<<63)-1])),
 ("rank65",lambda x:x["geometry"].update(rank=65)),
 ("rank_vector_mismatch",lambda x:x["geometry"].update(shape=[1])),
 ("negative_offset",lambda x:x["geometry"].update(offset=-1)),
 ("negative_extent",lambda x:x["geometry"].update(rank=1,shape=[-1],strides=[1])),
 ("negative_stride",lambda x:x["geometry"].update(rank=1,shape=[1],strides=[-1])),
 ("wrong_dtype",lambda x:x["geometry"].update(dtype=0)),
 ("wrong_logical_count",lambda x:x["geometry"].update(numel=2)),
 ("truncated_storage",lambda x:x["geometry"].update(physical_hex="00")),
 ("unbacked_offset",lambda x:x["geometry"].update(offset=x["geometry"]["storage_elements"])),
 ("extra_native_expectation",lambda x:x["geometry"].update(expected=1))]
control_results=[]
for name,mutate in mutations:
 sample=json.loads(json.dumps(rows[0]));mutate(sample)
 try:validate_spec(sample)
 except (AssertionError,ValueError,TypeError,KeyError)as error:control_results.append(dict(name=name,rejected=True,error_type=type(error).__name__,message=str(error)))
 else:raise AssertionError("input control was accepted: "+name)
need(len(control_results)==20 and all(x["rejected"]for x in control_results),"all20 actual input-shape controls")
need("torch" not in sys.modules,"source-only preparer never executes Torch")
O.mkdir(parents=True,exist_ok=False)
inputpin=write(O/"premeasurement-inputs.json",dict(schema="heptatorch.rankn-i64-count-nonzero.normalized-inputs.v1",geometries=geometries,dimensions_by_rank=dims,operations=list(module.OPERATIONS),order="geometry then dimension representation and axes",expanded_cases_sha256=digest,expanded_cases=len(rows)))
matrixpin=write(O/"matrix.json",matrix)
contract=dict(schema="heptatorch.rankn-i64-count-nonzero.fixed-reference-inputs.v1",cases=len(rows),cases_sha256=digest,matrix=matrix,
 local_inputs={name:CFG["local"][name]["sha256"] for name in CFG["local"]},
 observer_derivation_sha256=CFG["local"]["observer-derivation.json"]["sha256"],template=CFG["template"],
 target_upstream_commit=lock["inventory_commit"],oracle_lock_sha256=CFG["lock"]["sha256"],
 actual_wheel_version=lock["oracle"]["version"],actual_wheel_build_commit=lock["oracle"]["git_commit"],actual_wheel_sha256=lock["oracle"]["wheel"]["sha256"],
 target_schema=["torch.count_nonzero(input:int64, dim:None|int|tuple[int]|list[int])"],
 oracle_inputs_fixed_before_observation=True,source_models_may_generate_expected=False,native_expected_values_used=False,new_HIA_executed=False,
 reference_records_actual_exceptions=True,full_upstream_API_qualified=False,
 finite_matrix_manifest=inputpin)
contractpin=write(Q/"reference-contract.json",contract)
filelist={str(Q/name):pin for name,pin in CFG["local"].items()}
filelist[CFG["template"]["path"]]=CFG["template"];filelist[CFG["lock"]["path"]]=CFG["lock"]
report=dict(schema="heptatorch.rankn-i64-count-nonzero.reference-source-preparation.v1",status="PASS_FIXED_INPUTS_AND_WHOLE_OBSERVER_INVERSE_ONLY",matrix=matrix,cases_sha256=digest,
 contract=contractpin,inputs=inputpin,matrix_file=matrixpin,whole_files=filelist,
 observer_edits=len(d["edits"]),cases_edits=len(case_derivation["edits"]),whole_observer_reverse_and_forward=True,complete_original4_parent_files=True,whole_cases_inverse=True,snapshot17_unchanged=True,source_control_refusals=len(control_results),
 original_strict_custody_and_exclusive_lock_preserved=True,torch_imported=False,candidate_executed=False,native_executed=False,
 expanded_inputs_json_bytes=len(json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode()))
write(O/"source-controls.json",control_results)
pin=write(O/"report.json",report)
print(json.dumps(dict(status=report["status"],cases=len(rows),geometries=len(geometries),cases_sha256=digest,contract=contractpin,report=pin,expanded_inputs_json_bytes=report["expanded_inputs_json_bytes"]),sort_keys=True),flush=True)
