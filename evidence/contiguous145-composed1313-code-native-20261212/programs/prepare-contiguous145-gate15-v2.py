#!/usr/bin/env python3
from pathlib import Path
import hashlib,importlib.util,json,stat,struct,sys,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";D=B/"tensor-contiguous-memory-format-draft-v1"
P=B/"continuation-inputs/contiguous145-gate15-draft-v2.json";O=D/"gate15-preparation-v2"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,h):
 p=Path(p);st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not p.is_symlink(),"whole regular source")
 b=p.read_bytes();need(sha(b)==h,"whole pinned file "+str(p));return b
def jraw(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def module(p,n,h):
 raw=read(p,h);sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sys.modules[n]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
bundle=json.loads(read(P,"4c4277c512911dd950e685fe4830cce9214dbb85e15f8959ef939d0aae4696ba"));N=Path(bundle["directory"]);files={n:t.encode()for n,t in bundle["files"].items()};der=json.loads(files["derivation.json"])
for name,r in bundle["origins"].items():files[name]=read(Path(r["path"]),r["sha256"])
for name,r in der["files"].items():
 original=read(Path(r["origin"]),r["original_sha256"]);new=files[name];need(sha(new)==r["derived_sha256"],"derived whole bytes "+name);rev=new.decode()
 for e in reversed(r["edits"]):need(rev.count(e["after"])==e["count"]==1,"unique complete inverse");rev=rev.replace(e["after"],e["before"],1)
 need(rev.encode()==original,"entire original helper preserved "+name)
for name,b in files.items():
 if name.endswith(".py"):compile(b,str(N/name),"exec",dont_inherit=True,optimize=0)
refdir=D/"reference15-v2";r13=read(D/"reference-v1/observations.jsonl","b6d5175f55e7e4fe6defa08e468d41a062a811aec647900e0b578526a39e2604")
r15=read(refdir/"observations.jsonl","6c402be1338b63ebf9e1e90b6996e3a3f01093da9dde0dafb5a6aa624a4cd99e")
comparison=read(refdir/"original13-complete-comparison.json","f7c6163d28b894a87eb3771b46d475a187fdcd872209f05c17e8e9f0f13196cd")
report=read(refdir/"report.json","042506796023355dd721722880ccfa61667e3d788a572e11177984aa7614c236")
authority=read(refdir/"actual-authority-raw-v1.json","9560b4ace8a7f4202587bc108ae94586003d4baf1744052cc7e7490f8ff0e04a")
a=json.loads(authority);st=json.loads(a["terminal"]["content"][0]["text"]);out=json.loads(a["output"]["content"][0]["text"])
need(st["job_id"]==a["job_id"]=="1a2679ddad6-10ced-b2b4" and st["state"]=="succeeded" and st["exit_code"]==0 and st["output_complete"] and st["output_durable"] and st["terminal_publication_confirmed"] and not st["cancelled"] and not st["timed_out"],"actual fixed reference authoritative success")
for stream in ("stdout","stderr"):
 row=out[stream];need(row["eof"] and row["offset"]==0 and row["next_offset"]==row["size"] and bytes.fromhex(row["bytes_hex"])==row["text"].encode() and row["size"]==st["log_bytes"][stream]["seen"]==st["log_bytes"][stream]["stored"],"complete original reference stream")
need(json.loads(out["stdout"]["text"].splitlines()[-1])==json.loads(report),"actual reference report exactly emitted")
need(not N.exists() and not O.exists(),"new source/control directories")
N.mkdir(parents=True);O.mkdir(parents=True)
for name,b in files.items():write(N/name,b)
q=module(R/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","contiguous15_original_helpers","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7");ctx=q.helpers()
decoder=module(N/"owner_decoder.py","half_logical.contiguous145_owner_decoder_v2",sha(files["owner_decoder.py"]))
gate=module(N/"gate.py","contiguous145_gate15_v2",sha(files["gate.py"]))
old=ctx["Memory"];new=decoder.Memory
f=json.loads(read(D/"model-v1/case-0000/failure.json","6f4a3dd0b482d10a7b69cd70167c9e0a7c60f32ef0a10f5fc25ae393ace0ab61"));c=f["last_owner"]
packed=read(D/"model-v1"/c["path"],c["packed_sha256"]);raw=zlib.decompress(packed)
need(len(raw)==c["bytes"] and sha(raw)==c["sha256"] and len(packed)==c["packed_bytes"],"complete real original model Owner")
mem=new(raw);tokens=[]
for slot in range(mem.slots):
 off=139264+128+slot*64;generation,live=struct.unpack_from("<2Q",raw,off)
 if live==1:
  token=(generation<<32)|(1<<24)|(slot+1);node=mem.node(token)
  if node[25]==(1<<32)|2:tokens.append(token)
need(len(tokens)==1,"unique actual double-reference result");token=tokens[0];node=mem.node(token)
try:old(raw).node(token)
except Exception:old_rejected=True
else:old_rejected=False
need(old_rejected,"original observer refuses actual encoded2 unchanged")
index=mem.row(1,token)[6];address=mem.q(4096+(index>>8)*8);at=mem.start+(address&((1<<63)-1))+(index&255)*672
accepted=[];rejected=[]
for value in (1,(1<<32)|2,(1<<32)|3,(1<<32)|0xffffffff):
 r=bytearray(raw);struct.pack_into("<Q",r,at+200,value);actual=new(bytes(r)).node(token);need(actual[:25]==node[:25] and actual[26:]==node[26:] and actual[25]==value,"valid public counts preserve every other actual descriptor word");accepted.append(value)
for value in (0,2,3,0xffffffff,1<<32,(1<<32)|1,(2<<32)|2,(0xffffffff<<32)|2,0xffffffffffffffff):
 r=bytearray(raw);struct.pack_into("<Q",r,at+200,value)
 try:new(bytes(r)).node(token)
 except Exception:rejected.append(value)
 else:raise AssertionError(("illegal public encoding accepted",value))
for field,value in ((24,0),(30,0),(38,0)):
 r=bytearray(raw);struct.pack_into("<Q",r,at+8*field,value)
 try:new(bytes(r)).node(token)
 except Exception:pass
 else:raise AssertionError(("old live-object guard weakened",field))
rows=[json.loads(x)for x in r15.splitlines()];old_rows=[json.loads(x)for x in r13.splitlines()]
def strip(x):
 if isinstance(x,list):return [strip(v)for v in x]
 if not isinstance(x,dict):return x
 return {k:strip(v)for k,v in x.items()if k not in ("is_view","base_is_none")}
need(len(rows)==1428 and strip(rows)==old_rows,"entire actual independent reference preserves every old case and13 fields")
cap=rows[0]["before"];need(len(cap)==15,"exact actual fifteen observed fields");gate.compare(cap,cap,"actual unmodified positive")
metadata_rejections=[]
for key in sorted(cap):
 bad=dict(cap);v=bad[key]
 if type(v)is bool:bad[key]=not v
 elif type(v)is int:bad[key]=v+1
 elif type(v)is str:bad[key]=v+"00"
 elif v is None:bad[key]="forged"
 elif isinstance(v,list):bad[key]=v+[991]
 else:raise AssertionError("unhandled actual field type")
 try:gate.compare(bad,cap,"altered actual "+key)
 except Exception:metadata_rejections.append(key)
 else:raise AssertionError("changed field accepted "+key)
for bad in ({k:v for k,v in cap.items()if k!="is_view"},dict(cap,extra=0)):
 try:gate.compare(bad,cap,"wrong exact field census")
 except Exception:pass
 else:raise AssertionError("incomplete metadata accepted")
contract=dict(schema="heptatorch.contiguous145.fixed1428.input-contract.v2",candidate_source_binding_pending=True,native_execution_performed=False,
 local_inputs={n:sha(b)for n,b in sorted(files.items())},reference=dict(path=str(refdir/"observations.jsonl"),bytes=len(r15),sha256=sha(r15),original13_sha256=sha(r13),comparison_sha256=sha(comparison),report_sha256=sha(report),actual_authority_sha256=sha(authority)),
 cases=1428,success=749,rejected=679,backward=214,identity=490,copies=259,captured_fields=sorted(cap),input_constructor="typed97 -> strided111 -> real detach19 -> release temporary view -> F32 requires90",
 same_gate_for_model_native_and_pure=True,strict_public_encoding=der["public_reference_domain"],original13_unchanged=True,
 future_candidate_requires_full_source_build_and_H_authority=True,budgets=dict(model_outer_seconds=7200,native_outer_seconds=7200,compiler_per_unit_seconds=120))
write(N/"input-contract.json",jraw(contract))
result=dict(status="PASS_COMPLETE_GATE_DECODER_INVERSES_AND_PHYSICAL_CONTROLS_ONLY",directory=str(N),input_contract_sha256=sha(jraw(contract)),
 original_model_case0_failure_preserved=True,actual_encoded2_owner_sha256=sha(raw),original_decoder_rejects_encoded2=True,
 valid_public_counts=accepted,invalid_public_encodings_rejected=rejected,three_original_live_object_guards_preserved=True,
 all15_actual_metadata_field_tampers_rejected=metadata_rejections,two_field_census_tampers_rejected=True,
 original1428_case_dictionaries_equal_after_removing_only_two_fields=True,whole_original_gate_and_decoder_inverse=True,
 HIA_executed=False,native_executed=False,Torch_executed=False,old13_model_continues_independently=True)
write(O/"report.json",jraw(result));print(json.dumps(result,sort_keys=True),flush=True)
