#!/usr/bin/env python3
"""Create-only product qualifier, whole previous101 inverse and frozen reference census."""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
T=B/"HeptaTorch/tools/current_runtime";P=T/"rankn_i64_argextrema_qualification_v1"
Q=T/"rankn_i64_prod_qualification_v1";F=B/"rankn-i64-prod-reference-v1";REFQ=T/"rankn_i64_prod_reference_v1"
O=B/"rankn-i64-prod1425-qualification-preparation-v1"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"complete regular single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(key(a)==key(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable pinned source "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"unchanged bound source")
 WATCH[str(path)]=row;return raw
def hashed(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"complete regular reference")
 h=hashlib.sha256();n=0
 with path.open("rb")as f:
  for block in iter(lambda:f.read(1048576),b""):h.update(block);n+=len(block)
 b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(key(a)==key(b)and n==a.st_size,"full stable reference")
 return dict(bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode))
def write(path,data,mode=0o644):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(data)
 path.chmod(mode);need(path.read_bytes()==data,"full create-only output")
def inverse(text,edits,original):
 back=text
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"whole inverse occurrence");back=back.replace(e["after"],e["before"])
 need(back==original,"entire previous bytes recovered")
 forward=original
 for e in edits:
  need(forward.count(e["before"])==e["count"],"whole forward occurrence");forward=forward.replace(e["before"],e["after"])
 need(forward==text,"entire new bytes reconstructed")
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated mode")
 own=read(__file__,a.expected_self_sha256)
 inp=json.loads(read(a.input,a.expected_input_sha256))
 need(inp["schema"]=="heptatorch.prod154.qualification-install.v1"and Path(inp["root"])==Q and Path(inp["previous_root"])==P,"exact new independent package")
 need(not Q.exists()and not O.exists(),"new source and output only")
 oldraw=read(P/"source-contract.json",inp["previous_contract_sha256"]);old=json.loads(oldraw)
 need(len(old["local_inputs"])==100 and {x.relative_to(P).as_posix()for x in P.rglob("*")if x.is_file()}==set(old["local_inputs"])|{"source-contract.json"},"all original101 files")
 files={};modes={}
 for name,row in old["local_inputs"].items():
  data=read(P/name,row["sha256"]);need(len(data)==row["bytes"],"complete old byte count");files[name]=data;modes[name]=WATCH[str(P/name)]["mode"]
 deriv=dict(schema="heptatorch.prod154.complete-qualification-inverse.v1",previous_root=str(P),
  previous_contract_sha256=inp["previous_contract_sha256"],previous_modes=modes.copy(),files={},
  original_native_Run_gzip_CAS_unchanged=True,original17_snapshot_predicates_unchanged=True,
  no_native_qualification_transferred=True)
 for name,row in inp["files"].items():
  need(name in files and sha(files[name])==row["original_sha256"],"whole real previous module")
  new=row["text"].encode();need(len(new)==row["bytes"]and sha(new)==row["sha256"],"whole new module identity")
  inverse(row["text"],row["edits"],files[name].decode())
  if name.endswith(".py"):compile(new,str(Q/name),"exec",dont_inherit=True,optimize=0)
  origin="before-154/"+name;files[origin]=files[name];modes[origin]=modes[name]
  files[name]=new;deriv["files"][name]=dict(origin=origin,original_sha256=row["original_sha256"],
      derived_sha256=row["sha256"],edits=row["edits"])
 need(files["native.py"]==read(P/"native.py","4e47e48d5704f643752073189650294e2f8e7253b2422e3c6123f4c4faece44b")
  and files["arena.py"]==read(P/"arena.py","9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45"),"entire unchanged physical and transport framework")
 need(files["cases.py"]==read(REFQ/"cases.py","e6c75f76559c1b84da676b2256833f079ac64c5d584804fb283ac36cfbd47414"),"whole fixed independent cases")
 recipes=type(sys)("fixed_product_recipes");recipes.__file__=str(REFQ/"cases.py")
 exec(compile(files["cases.py"],recipes.__file__,"exec",dont_inherit=True,optimize=0),recipes.__dict__)
 expected=recipes.rows();rc=json.loads(read(REFQ/"reference-contract.json","efcfd43c8ca5682f2bd403efe108cc48e7973a46ae46312b7b43ad2ce0b10021"))
 rr=json.loads(read(F/"report.json","07cd29de3aa8f3aebe74d1aa0cc5978d45393b21ccd6aa3dd58591bc4dee1272"))
 need(len(expected)==43100 and recipes.digest(expected)==rr["cases_sha256"]=="59dd3c2d34fbfcb7b019283869016fb83e856290e1f47ded5a02a529cdc8b2db"and recipes.census(expected)==rr["matrix"]==rc["matrix"],"full43100 fixed recipe order/matrix")
 reference_files={p.relative_to(F).as_posix():hashed(p)for p in sorted(F.rglob("*"))if p.is_file()}
 need(reference_files["observations.jsonl"]["bytes"]==128575472 and reference_files["observations.jsonl"]["sha256"]=="9f019fa965b30395975e883a53c9831f8e7f5ec3faf0e80c41b93d528a168e80","full fixed observation stream")
 rows=[];errors={"IndexError":0,"TypeError":0};seen=0;versions={};first_errors={};h=hashlib.sha256();size=0
 with (F/"observations.jsonl").open("rb")as f:
  for raw in f:
   h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"whole observed row")
   row=json.loads(raw);need(row["spec"]==expected[seen]and row["before"]==row["input_after"],"full actual expected input and immutable observation")
   spec=row["spec"];g=spec["geometry"]["index"]
   if g==len(rows):rows.append(dict(index=g,rank=spec["geometry"]["rank"],cases=0,success=0,rejected=0,conditional_next_index=2,conditional_pages=1))
   need(g==len(rows)-1,"consecutive original geometries");item=rows[g];item["cases"]+=1
   need(row["status"]in("SUCCESS","REJECTED"),"observed status")
   if row["status"]=="SUCCESS":
    item["success"]+=1;version=str(row["output"]["version"]);versions[version]=versions.get(version,0)+1
    need(row["same_tensor"]is False and row["same_storage"]is False,"fixed fresh reference object")
   else:
    item["rejected"]+=1;kind=row["error_type"];need(kind in errors,"only real frozen exception classes");errors[kind]+=1;first_errors.setdefault(kind,row)
    if kind=="TypeError":need(spec["dim"]["kind"]=="none"and spec["dim"]["value"]is None and spec["keepdim"]is True,"exact unsupported whole-input keepdim overload")
    else:
     axis=spec["dim"]["value"];extent=max(spec["geometry"]["rank"],1)
     need(spec["dim"]["kind"]=="int"and type(axis)is int and -(1<<63)<=axis<(1<<63)and(axis < -extent or axis >= extent),"actual out-of-range signed axis")
   seen+=1
 need(seen==43100 and size==128575472 and h.hexdigest()==reference_files["observations.jsonl"]["sha256"]and len(rows)==1492
  and sum(r["success"]for r in rows)==29672 and sum(r["rejected"]for r in rows)==13428
  and errors=={"IndexError":11936,"TypeError":1492}and versions=={"0":29672},"all real observations and result versions")
 for row in rows:row.update(conditional_next_index=row["success"]+2,conditional_pages=(row["success"]+1)//256+1)
 census=dict(schema="heptatorch.prod154.actual-reference-descriptor-highwater.v1",cases=43100,geometries=1492,
  reference_sha256=reference_files["observations.jsonl"]["sha256"],rows=rows,
  maximum_success=max(x["success"]for x in rows),geometries_above254=sum(x["success"]>254 for x in rows),
  conditional_max_pages=max(x["conditional_pages"]for x in rows),source_only=True,native_executed=False,Torch_executed=False)
 need(census["maximum_success"]==33 and census["geometries_above254"]==0,"exact finite reference maximum; no native-adaptive window")
 name="descriptor-highwater-census.json";prior=files[name];new=js(census);origin="before-154/"+name
 files[origin]=prior;modes[origin]=modes[name];files[name]=new
 ed=[dict(before=prior.decode(),after=new.decode(),count=1)];inverse(new.decode(),ed,prior.decode())
 deriv["files"][name]=dict(origin=origin,original_sha256=sha(prior),derived_sha256=sha(new),edits=ed)
 files["before-154/source-contract.json"]=oldraw;modes["before-154/source-contract.json"]=WATCH[str(P/"source-contract.json")]["mode"]
 files["prod-successor-derivation.json"]=js(deriv);modes["prod-successor-derivation.json"]=0o644
 scope=dict(schema="heptatorch.prod154.qualification-scope-analysis.v1",candidate_source_sha256="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661",
  whole_previous_files=101,changed_observer_files=sorted(deriv["files"]),unchanged_original_Run=True,
  all17_snapshot_and_input_Owner_comparisons_retained=True,exception_counts=errors,exception_to_abi={"IndexError":2,"TypeError":7},
  original_reference_observations_sha256=reference_files["observations.jsonl"]["sha256"],
  protocol_refusals=154,late_failure_transactions=8,native_executed=False,qualifier_results_not_inferred_from_HIA=True)
 files["prod-source-scope-analysis.json"]=js(scope);modes["prod-source-scope-analysis.json"]=0o644
 contract=copy.deepcopy(old)
 contract.update(schema="heptatorch.rankn-i64-prod1425.native-qualification-contract.v1",
  candidate=dict(source_sha256="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661",
    source_contract_sha256="4313bce6f34eb83bf908de433273c97c559c165ad682b506168509892bdb1974",
    functions=1425,units=27,build_sha256="e62718f7404fe172915d9968c353a91f2a6456c8af373f8c2440f84a95540f9a",
    native_sha256="adf92450f63eb816dcc9122870a5429190fb860e71aa4e9480e81d1532d5c4ce"),
  cases=43100,geometries=1492,successful_reference_cases=29672,rejected_reference_cases=13428,
  previous_complete_source_files=101,previous_qualification_contract_sha256=inp["previous_contract_sha256"],
  reference_observations_sha256=reference_files["observations.jsonl"]["sha256"],reference_files=reference_files,
  reference_exception_to_abi={"IndexError":dict(cases=11936,status=2,domain="explicit out-of-range signed axis"),
    "TypeError":dict(cases=1492,status=7,domain="whole input with keepdim=True")},
  source_negative_controls=73,protocol_refusals=154,late_failure_transactions=8,
  source_scope_analysis_sha256=sha(files["prod-source-scope-analysis.json"]),
  previous_source_independent_review_sha256=old["source_independent_review_sha256"])
 del contract["source_independent_review_sha256"]
 growth=contract["descriptor_page_growth"]
 growth["previous153_reference_counts_independently_rechecked_by_SOURCE"]=growth.pop("new_153_reference_counts_independently_rechecked_by_SOURCE")
 growth["new154_reference_counts_independently_rechecked_by_SOURCE"]=True
 growth["reference_census"]=dict(path=str(Q/"descriptor-highwater-census.json"),bytes=len(new),sha256=sha(new))
 growth["source_control_counts"]["original"]=73
 contract["local_inputs"]={n:dict(bytes=len(b),sha256=sha(b))for n,b in sorted(files.items())}
 O.mkdir(parents=True);Q.mkdir(parents=True)
 for n,b in sorted(files.items()):write(Q/n,b,modes[n])
 write(Q/"source-contract.json",js(contract))
 write(O/"input-census.json",js(WATCH));write(O/"reference-file-census.json",js(reference_files))
 write(O/"complete-reference-error-domain.json",js(dict(counts=errors,first_actual_errors=first_errors)))
 wrapper_path=C/"run-rankn-i64-prod1425-qualification-source-v1.py"
 parent_wrapper=C/"run-rankn-i64-argextrema1419-qualification-source-v1.py"
 original=read(parent_wrapper,"8ef5ac6d7a598af5299d6c33d6ec60207063c08851d840be49a089322b10050d").decode()
 wrapper=original;edits=[]
 def replace(before,after):
  nonlocal wrapper
  count=wrapper.count(before);need(count>0,"real original source wrapper occurrence")
  edits.append(dict(before=before,after=after,count=count));wrapper=wrapper.replace(before,after)
 for before,after in(
  ("rankn_i64_argextrema_qualification_v1","rankn_i64_prod_qualification_v1"),
  ("rankn-i64-argextrema1419","rankn-i64-prod1425"),
  ("i64-argextrema1419","i64-prod1425"),
  ("87649f69a4e2e58b57722a88d6a2cb431d0a48b128b3bb715815b1513e5b1d4e",sha(js(contract))),
  ("original65","original73"),("==65","==73"),("source_controls=65","source_controls=73"),
  ("SOURCE65","SOURCE73"),("85072","43100"),("1462","1492"),
  ('maximum_successful_outputs_per_geometry"]==68','maximum_successful_outputs_per_geometry"]==33'),
  ("7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910","16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661"),
  ("0ef1f1459f766336205a768b64249b33ec9f0933f9d29eab74fed956272d013e","adf92450f63eb816dcc9122870a5429190fb860e71aa4e9480e81d1532d5c4ce")):
  replace(before,after)
 replace('assert b["negative_controls"]==45 and b["all_original_135_owner_observations"]==135',
  'assert b["negative_controls"]==45 and b["all_original_135_owner_observations"]==135\nassert a["reference_exception_counts"]=={"IndexError":11936,"TypeError":1492} and a["exception_status_map"]=={"IndexError":2,"TypeError":7}\nassert a["planned_protocol_refusals"]==154 and a["planned_late_transactions"]==8')
 replace("original_source_controls=73,arena_controls=45,actual_owner_observations=135,",
  'original_source_controls=73,arena_controls=45,actual_owner_observations=135,\n exception_to_abi={"IndexError":2,"TypeError":7},reference_exception_counts={"IndexError":11936,"TypeError":1492},\n planned_protocol_refusals=154,planned_late_failures=8,')
 inverse(wrapper,edits,original);compile(wrapper,str(wrapper_path),"exec",dont_inherit=True,optimize=0)
 wrapper_derivation=dict(schema="heptatorch.prod154.complete-source-wrapper-inverse.v1",
  original_path=str(parent_wrapper),original_sha256=sha(original.encode()),derived_path=str(wrapper_path),
  derived_sha256=sha(wrapper.encode()),edits=edits,original_stage_timeout_seconds=600,original_outer_timeout_seconds=600)
 write(wrapper_path,wrapper.encode());write(wrapper_path.with_name(wrapper_path.stem+"-derivation.json"),js(wrapper_derivation))
 write(O/"original-source-wrapper.py",original.encode());write(O/"source-wrapper.py",wrapper.encode());write(O/"source-wrapper-derivation.json",js(wrapper_derivation))
 for path,row in list(WATCH.items()):need(read(path,row["sha256"])and WATCH[path]==row,"all original bytes/modes unchanged")
 for name,row in reference_files.items():need(hashed(F/name)==row,"complete reference files unchanged by preparation")
 need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(files)|{"source-contract.json"},"exact final source census")
 for name,row in contract["local_inputs"].items():need(sha((Q/name).read_bytes())==row["sha256"],"whole final source leaf")
 result=dict(schema="heptatorch.prod154.qualification-preparation.v1",status="PASS_COMPLETE_SOURCE_INSTALL_AND_PREVIOUS101_INVERSE_ONLY",
  root=str(Q),source_contract_sha256=sha(js(contract)),source_contract_bytes=len(js(contract)),production_files=len(files)+1,
  changed_previous_files=len(deriv["files"]),complete_previous_files=101,source_sha256=contract["candidate"]["source_sha256"],
  native_sha256=contract["candidate"]["native_sha256"],cases=43100,geometries=1492,success=29672,rejected=13428,
  exception_to_abi={"IndexError":2,"TypeError":7},exception_counts=errors,protocol_refusals=154,late_failure_transactions=8,
  maximum_success_outputs=census["maximum_success"],qualifier_sha256=sha(files["qualify.py"]),
  gate_sha256=sha(files["gate.py"]),admit_sha256=sha(files["admit.py"]),
  source_wrapper=dict(path=str(wrapper_path),bytes=len(wrapper.encode()),sha256=sha(wrapper.encode())),
  all_complete_input_bytes_modes_unchanged=True,Torch_executed=False,native_executed=False,
  source_controls_executed=False,native_qualification_transferred=False)
 write(O/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--expected-input-sha256",required=True);p.add_argument("--expected-self-sha256",required=True);main(p.parse_args())
