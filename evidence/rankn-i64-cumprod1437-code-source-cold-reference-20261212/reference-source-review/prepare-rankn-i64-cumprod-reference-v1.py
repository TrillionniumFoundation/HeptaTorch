#!/usr/bin/env python3
"""Freeze required-axis cumulative-product inputs and original custody before measurements."""
import argparse,hashlib,importlib.util,json,math,stat,sys
from pathlib import Path,PurePosixPath
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
Q=R/"tools/current_runtime/rankn_i64_cumprod_reference_v1";O=B/"rankn-i64-cumprod-reference-source-v1"
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin):
 p=Path(p)
 for x in(p,*p.parents):need(not x.is_symlink(),"no symlink")
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular input")
 raw=p.read_bytes();z=p.lstat();ident=lambda a:(a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_nlink)
 need(ident(s)==ident(z)and len(raw)==s.st_size and sha(raw)==pin,"whole stable input "+str(p));return raw
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644)
def encoded(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.dont_write_bytecode,"pure isolated preparation")
 self_bytes=read(Path(__file__).resolve(),a.expected_self_sha256);payload_bytes=read(a.input,a.expected_input_sha256);p=json.loads(payload_bytes)
 predecessor=read(p["preparer_template"]["path"],p["preparer_template"]["sha256"])
 derivation=json.loads(p["files"]["preparer-derivation.json"]["text"]);restored=self_bytes.decode()
 need(len(predecessor)==p["preparer_template"]["bytes"]and sha(predecessor)==derivation["before_sha256"]and sha(self_bytes)==derivation["after_sha256"],"whole original preparation source endpoints")
 for edit in reversed(derivation["edits"]):
  need(edit["count"]==1 and restored.count(edit["after"])==1,"unique whole preparer inverse");restored=restored.replace(edit["after"],edit["before"],1)
 need(restored.encode()==predecessor,"complete former preparation controller recovered")
 need(p["root"]==str(Q)and not Q.exists()and not O.exists(),"fresh independent roots")
 template=read(p["template"]["path"],p["template"]["sha256"]);need(len(template)==p["template"]["bytes"],"whole observer")
 oldcases=read(R/"tools/current_runtime/rankn_i64_cumsum_reference_v1/cases.py",p["base_cases_sha256"])
 lock=read(R/"compatibility/pytorch-oracle-lock.json",p["parent_contract"]["oracle_lock_sha256"])
 parent_root=R/"tools/current_runtime/rankn_i64_cumsum_reference_v1"
 parent_contract_raw=read(parent_root/"reference-contract.json",p["parent_contract_sha256"])
 need(json.loads(parent_contract_raw)==p["parent_contract"],"complete immutable cumsum input contract")
 expected_parent=dict(p["parent_contract"]["local_inputs"]);expected_parent["reference-contract.json"]=p["parent_contract_sha256"]
 need(p["parent_files"]==expected_parent and {x.relative_to(parent_root).as_posix()for x in parent_root.rglob("*")if x.is_file()}==set(expected_parent),"all23 original source inputs")
 for parent_name,pin in expected_parent.items():
  copied_name="origins/cumsum-inputs/"+parent_name;need(copied_name not in p["files"],"no copied-source collision")
  copied=read(parent_root/parent_name,pin);p["files"][copied_name]=dict(text=copied.decode(),bytes=len(copied),sha256=sha(copied))
 Q.mkdir();O.mkdir()
 for name,row in p["files"].items():
  path=PurePosixPath(name);need(str(path)==name and not path.is_absolute()and ".."not in path.parts,"bounded source")
  raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole new source")
  write(Q/name,raw)
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 for name,derivation,original in(("cases.py","cases-derivation.json",oldcases),("reference.py","observer-derivation.json",template)):
  d=json.loads((Q/derivation).read_bytes());raw=(Q/name).read_bytes()
  need(sha(original)==d["before_sha256"]and sha(raw)==d["after_sha256"],"whole derivation endpoints");text=raw.decode()
  for e in reversed(d["edits"]):
   need(e["count"]==1 and text.count(e["after"])==1,"exact inverse");text=text.replace(e["after"],e["before"],1)
  need(text.encode()==original,"entire original source recovered")
 need((Q/"origins/cumsum-inputs/cases.py").read_bytes()==oldcases,"whole original geometry recipes")
 spec=importlib.util.spec_from_file_location("fixed_cumprod_inputs",Q/"cases.py");cases=importlib.util.module_from_spec(spec)
 sys.modules[spec.name]=cases;exec(compile((Q/"cases.py").read_bytes(),str(Q/"cases.py"),"exec",dont_inherit=True,optimize=0),cases.__dict__)
 rows=cases.rows();need(0<len(rows)<=250000 and all(x["index"]==i for i,x in enumerate(rows)),"bounded consecutive input census")
 geometries=cases.geometries();need([x["index"]for x in geometries]==list(range(len(geometries))),"all exact geometries")
 need({x["rank"]for x in geometries}==set(range(65))and set(cases.OPERATIONS)=={"cumprod"},"complete requested matrix")
 for x in geometries:
  need(x["dtype"]==2 and x["element_width"]==8 and x["numel"]==math.prod(x["shape"])and x["numel"]<=8192,"fixed bounded I64 scan geometry")
  need(len(bytes.fromhex(x["physical_hex"]))==8*x["storage_elements"],"whole physical bytes")
 for row in rows:
  d=row["dim"];need("keepdim"not in row and row["operation"]=="cumprod","fixed scan operation")
  need(d["kind"]=="int"and type(d["value"])is int and -(1<<63)<=d["value"]<(1<<63),"complete required signed dimensions")
 digest=cases.digest(rows);matrix=cases.census(rows)
 pre=dict(schema="heptatorch.cumprod.frozen-premeasurement-inputs.v1",geometries=geometries,dimensions_by_rank={str(r):cases.dimensions(r)for r in range(65)},row_nesting_order=["geometry","dimension","operation"],operations=list(cases.OPERATIONS),required_single_signed_axis=True,case_count=len(rows),complete_case_digest_sha256=digest,matrix=matrix,native_or_reference_outputs_used=False)
 raw=encoded(pre);write(O/"premeasurement-inputs.json",raw)
 c=dict(p["parent_contract"]);c.update(schema="heptatorch.rankn-i64-cumprod.fixed-reference-inputs.v1",cases=len(rows),cases_sha256=digest,matrix=matrix,local_inputs={n:r["sha256"]for n,r in p["files"].items()},observer_derivation_sha256=p["files"]["observer-derivation.json"]["sha256"],template=p["template"],target_schema=["torch.cumprod(input:int64, dim:int)"],finite_matrix_manifest=dict(path=str(O/"premeasurement-inputs.json"),bytes=len(raw),sha256=sha(raw)))
 c.pop("whole_tensor_keepdim_true_is_invalid_overload",None)
 c["required_single_signed_axis"]=True;c["dtype_conversion_out_and_AD_qualified"]=False
 craw=encoded(c);write(Q/"reference-contract.json",craw)
 for name,row in p["files"].items():read(Q/name,row["sha256"])
 for parent_name,pin in expected_parent.items():need(read(parent_root/parent_name,pin)==read(Q/("origins/cumsum-inputs/"+parent_name),pin),"whole old inputs unchanged")
 need(read(p["template"]["path"],p["template"]["sha256"])==template and read(R/"compatibility/pytorch-oracle-lock.json",c["oracle_lock_sha256"])==lock,"existing custody unchanged")
 need({x.relative_to(Q).as_posix()for x in Q.rglob("*")if x.is_file()}==set(p["files"])|{"reference-contract.json"},"whole fresh source census")
 report=dict(schema="heptatorch.cumprod.fixed-reference-source.v1",status="PASS_FROZEN_CUMPROD_SOURCE_AND_INPUTS_ONLY",cases=len(rows),geometries=len(geometries),case_digest_sha256=digest,matrix=matrix,contract_path=str(Q/"reference-contract.json"),contract_bytes=len(craw),contract_sha256=sha(craw),premeasurement_bytes=len(raw),premeasurement_sha256=sha(raw),whole_original_cases_and_reference_inverses=True,all11_and12567_original_custody_checks_preserved=True,original_lock_unchanged=True,source_files=len(p["files"])+1,native_executed=False,Torch_executed=False,HIA_interpreted=False,full_upstream_API_qualified=False,preparer_sha256=sha(self_bytes),preparation_input_sha256=sha(payload_bytes))
 write(O/"report.json",encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--expected-input-sha256",required=True);p.add_argument("--expected-self-sha256",required=True);main(p.parse_args())
