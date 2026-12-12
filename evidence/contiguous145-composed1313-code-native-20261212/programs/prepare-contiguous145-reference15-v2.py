#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");P=B/"continuation-inputs/contiguous145-reference15-draft-v2.json"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,h):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,"whole regular input "+str(p))
 b=p.read_bytes();need(sha(b)==h,"whole input hash "+str(p));return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
def jsonraw(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
raw=read(P,"89bf289dcc49e16188d760ca6f79a7a776605074ab0cbfde94fc183381107312");d=json.loads(raw);Q=Path(d["old_directory"]);N=Path(d["new_directory"])
old_raw=read(Q/"reference-contract.json",d["old_contract_sha256"]);old=json.loads(old_raw)
old_files={n:read(Q/n,h) for n,h in old["local_inputs"].items()}
new=d["reference"].encode();der=json.loads(d["derivation"]);rev=new.decode()
need(sha(old_files["reference.py"])==der["original_sha256"] and sha(new)==der["derived_sha256"],"whole observer pair")
for e in reversed(der["edits"]):
 need(rev.count(e["after"])==e["count"]==1,"unique reverse observer edit");rev=rev.replace(e["after"],e["before"],1)
need(rev.encode()==old_files["reference.py"],"entire original observer recovered")
nc=json.loads(d["contract"]);need(sha(d["contract"].encode())==d["contract_sha256"],"new complete frozen contract")
need(nc["cases"]==old["cases"]==1428 and nc["cases_sha256"]==old["cases_sha256"],"no cases changed")
original=read(Path(nc["original13_observations"]["path"]),nc["original13_observations"]["sha256"])
need(len(original)==nc["original13_observations"]["bytes"]==3306688 and len(original.splitlines())==1428,"complete original reference")
files=dict(old_files);files["reference.py"]=new;files["reference15-derivation.json"]=d["derivation"].encode()
files["original13/reference.py"]=old_files["reference.py"];files["original13/reference-contract.json"]=old_raw
need(set(files)==set(nc["local_inputs"]),"entire exact new input census")
for name,b in files.items():
 need(sha(b)==nc["local_inputs"][name],"whole new local file "+name)
 if name.endswith(".py"):compile(b,str(N/name),"exec",dont_inherit=True,optimize=0)
ns={};exec(compile(files["cases.py"],str(N/"cases.py"),"exec",dont_inherit=True,optimize=0),ns)
rows=ns["rows"]();need(len(rows)==1428 and ns["digest"](rows)==nc["cases_sha256"],"unchanged complete actual case generator")
need(not N.exists(),"independent new reference source directory")
N.mkdir(parents=True)
for name,b in files.items():write(N/name,b)
write(N/"reference-contract.json",d["contract"].encode())
O=B/"tensor-contiguous-memory-format-draft-v1/reference15-preparation-v2";O.mkdir(parents=True,exist_ok=False)
report=dict(schema="heptatorch.contiguous145.reference15.source-preparation.v2",status="PASS_COMPLETE_SOURCE_INVERSE_ONLY",directory=str(N),
 cases=1428,old_fields=13,new_fields=15,new_actual_fields=["is_view","base_is_none"],old_observations_sha256=sha(original),
 contract_sha256=sha(d["contract"].encode()),complete_original_observer_inverse=True,original_case_generator_unchanged=True,
 local_inputs=[dict(path=name,bytes=len(b),sha256=sha(b)) for name,b in sorted(files.items())],torch_or_native_executed=False)
write(O/"report.json",jsonraw(report));print(json.dumps(report,sort_keys=True),flush=True)
