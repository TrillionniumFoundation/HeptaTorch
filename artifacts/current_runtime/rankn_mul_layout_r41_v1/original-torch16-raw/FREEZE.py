from pathlib import Path
import gzip,hashlib,json,os,stat
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");P=R/"tools/current_runtime/rankn_mul_layout_r41_v1"
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==raw
 else:
  with path.open("xb") as f:f.write(raw)
 assert path.read_bytes()==raw
original=R/"build/mul-layout16-actual-torch-v1";wrapper=R/"build/mul-layout16-torch-supervision-v1"
reference=(original/"case-results.json").read_bytes()
assert pin(reference)=={"bytes":1700355,"sha256":"5c119b9fbe297629e11c18d675a08733b7f053a4af141c69319abcb618afa2a4"}
rows=json.loads(reference);assert len(rows)==16 and all(row["status"]=="PASS" for row in rows)
put(P/"torch-reference.json.gz",gzip.compress(reference,compresslevel=9,mtime=0))
assert gzip.decompress((P/"torch-reference.json.gz").read_bytes())==reference
names=["observe.py","torch_observer.py","plan.json","SCOPE.json","torch-reference.json.gz"]
for name in ("report.json","request.json","inputs-before.json","inputs-after.json"):
 put(P/"oracle"/name,(original/name).read_bytes());names.append("oracle/"+name)
for name in ("invocation.json","report.json","supervision.json","stdout","stderr","previous-error16-inputs-before.json","previous-error16-inputs-after.json"):
 put(P/"oracle-supervision"/name,(wrapper/name).read_bytes());names.append("oracle-supervision/"+name)
index={"schema":"heptatorch.mul-layout.frozen-actual-torch16-inputs.r41.v1",
 "files":{name:pin((P/name).read_bytes()) for name in names},
 "uncompressed_reference":pin(reference),
 "selfmul_case_ids":[row["id"] for row in rows if row["case"]["right_source"]=="same_object"],
 "distinct_operand_control_case_ids":[row["id"] for row in rows if row["case"]["right_source"]!="same_object"],
 "current_native_qualification":False,"reference_bytes_unmodified":True,
 "scope":"Six same-object selfmul references plus ten separate operand controls; complete original sixteen cases and both backward observations preserved. Native support is not inferred from an actual Torch observation."}
put(P/"LAYOUT16_SOURCE_INPUTS.json",enc(index))
print(json.dumps({"index":pin((P/"LAYOUT16_SOURCE_INPUTS.json").read_bytes()),"reference_gzip":pin((P/"torch-reference.json.gz").read_bytes()),"files":index["files"],"source":"actual Torch 2.15.0+cpu d0f2af8"},sort_keys=True),flush=True)
