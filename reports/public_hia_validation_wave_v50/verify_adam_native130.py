from pathlib import Path
import hashlib,json,struct
ROOT=Path("/run/heptatorch-root-workbench")
A=ROOT/"adam16-native130-originals"
E=ROOT/"wave49-evidence/checkout/tests/adam_default_step3695_public16_v1/evidence/actual-native-complete-v1"
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(path):return json.loads(path.read_bytes())
def norm(d):
 if d.get("structuredContent") is not None:return d["structuredContent"]
 return json.loads(next(x["text"] for x in d["content"] if x["type"]=="text"))
def authority(a,s,job,stdout=None,stderr=None):
 a=norm(js(a));s=norm(js(s))
 assert a["job_id"]==s["job_id"]==job and a["state"]=="succeeded" and a["exit_code"]==0
 assert a["output_complete"] and a["output_durable"] and a["terminal_publication_confirmed"]
 out={}
 for name,file in (("stdout",stdout),("stderr",stderr)):
  row=s[name];raw=bytes.fromhex(row["bytes_hex"])
  assert raw==row["text"].encode() and row["offset"]==0 and row["size"]==row["next_offset"]==len(raw) and row["eof"]
  if file is not None:assert file.read_bytes()==raw
  assert a["log_bytes"][name]==dict(seen=len(raw),stored=len(raw))
  assert a["log_synced"][name] and not a["log_truncated"][name] and a["log_errors"][name] is None
  out[name]=pin(raw)
 return dict(job=job,exit_code=0,whole_durable_streams=out)
archive=js(E/"archive/original-archive-report.json")
members=archive["members"];assert len(members)==130
for rel,wanted in members.items():
 p=A/rel
 assert p.is_file() and not p.is_symlink() and pin(p.read_bytes())=={k:wanted[k] for k in ("bytes","sha256")}
 assert p.stat().st_mode&0o777==wanted["original_mode"]
assert sum(x["bytes"] for x in members.values())==14588344
native=js(A/"native/report.json")
strict_raw=(ROOT/"adam-order3700/original-strict-fail.json").read_bytes();strict=json.loads(strict_raw)
ref_raw=(ROOT/"adam-order3700/original-reference.json").read_bytes();reference=json.loads(ref_raw)
assert pin(strict_raw)==dict(bytes=253208,sha256="6810c20d5cc26431882c45f24daee91729e5f1d482f2a4e92e83aebca6bce101")
assert pin(ref_raw)==dict(bytes=2234928,sha256="afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1")
assert pin((A/"native/report.json").read_bytes())==strict["native_observation"]==dict(bytes=2140300,sha256="c3116d504b471ce277293a972c7c21fb41405bd1b5547a3c0ac4ed2680e46b75")
base=archive["source_root"];joined=0
for rel,wanted in members.items():
 key=base+"/"+rel
 assert key in strict["inputs"] and strict["inputs"][key]=={k:wanted[k] for k in ("bytes","sha256")}
 joined+=1
omitted=archive["whole_source_aggregates_omitted_from_transport"]
assert len(omitted)==7
for name,wanted in omitted.items():assert strict["inputs"][name]==wanted
assert len([p for p in strict["inputs"] if p.startswith(base+"/")])==137
fields={"dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex"}
def tensors(value,path=()):
 if isinstance(value,dict):
  if "logical_hex" in value and "dtype" in value:
   yield path,value;return
  for key,item in value.items():yield from tensors(item,path+(key,))
 elif isinstance(value,list):
  for i,item in enumerate(value):yield from tensors(item,path+(str(i),))
counts=dict(snapshots=0,field_comparisons=0,float32_words=0,exact_float32_words=0,float64_words=0,exact_float64_words=0,frames=0,cycles=0)
differences=[];per_case=[]
assert len(native["rows"])==len(reference["rows"])==16
for i,(row,ref) in enumerate(zip(native["rows"],reference["rows"])):
 root=A/"native"/format(i,"02d")
 assert js(root/"report.json")==row and row["name"]==ref["name"] and row["spec"]==ref["spec"]
 transport=js(root/"transport.json");frames=js(root/"frames.json")
 assert row["transport"]==transport and row["status"]=="PASS_PUBLIC_NATIVE_OBSERVATION" and row["error"] is None
 assert row["actual_pid"]==transport["pid"] and transport["exit_code"]==0
 assert transport["stdin_closed_normally"] and transport["stdout_EOF"] and transport["stderr_EOF"]
 assert row["only_public_protocol_used"] and row["normal_public_releases_complete"] and not row["process_memory_accessed"]
 assert len(frames)==row["frames"]==transport["frames"]
 for name,file in (("stderr","stderr.bin"),("stdout_after_final_response","stdout-after-eof.bin")):
  raw=(root/file).read_bytes();assert not raw and pin(raw)==transport[name]
 for side,magic in (("request",b"HTOWNR01"),("response",b"HTOWNS01")):
  raw=(root/(side+"s.frames.bin")).read_bytes();assert pin(raw)==transport[side+"s"];offset=0
  for j,frame in enumerate(frames,1):
   assert frame["frame"]==j and frame["pid"]==row["actual_pid"]
   size=frame[side]["bytes"];piece=raw[offset:offset+size]
   assert pin(piece)==frame[side] and piece[:8]==magic and struct.unpack("<Q",piece[8:16])[0]==size-16
   offset+=size
  assert offset==len(raw)
 actual=dict(tensors(row));expected=dict(tensors(ref))
 assert actual.keys()==expected.keys() and len(actual)==row["snapshots"]==ref["snapshots"]
 start=len(differences)
 for path,t in actual.items():
  r=expected[path];assert set(t)==fields and len(r)==14
  for field in fields-{"logical_hex"}:assert t[field]==r[field],(row["name"],path,field)
  size=t["element_size"]*2;assert size in (8,16) and len(t["logical_hex"])==len(r["logical_hex"])==size*t["numel"]
  dtype="float32" if size==8 else "float64"
  for index in range(t["numel"]):
   x=t["logical_hex"][index*size:(index+1)*size];y=r["logical_hex"][index*size:(index+1)*size]
   counts[dtype+"_words"]+=1
   if x==y:counts["exact_"+dtype+"_words"]+=1
   else:differences.append(dict(dtype=t["dtype"],native_hex=x,reference_hex=y,where="/".join((row["name"],*path,"logical_hex",str(index)))))
  counts["snapshots"]+=1;counts["field_comparisons"]+=12
 counts["frames"]+=len(frames);counts["cycles"]+=len(row["cycles"])
 per_case.append(dict(name=row["name"],snapshots=len(actual),frames=len(frames),word_differences=len(differences)-start))
assert counts==dict(snapshots=3104,field_comparisons=37248,float32_words=6608,exact_float32_words=6536,float64_words=256,exact_float64_words=256,frames=12512,cycles=128)
sort=lambda rows:sorted(rows,key=lambda v:(v["where"],v["dtype"],v["native_hex"],v["reference_hex"]))
assert sort(differences)==sort(strict["differences"]) and len(differences)==strict["difference_count"]==72
assert [x["word_differences"] for x in per_case]==[1]*4+[17]*4+[0]*8
term=js(A/"control/terminal.json");resources=js(A/"control/resource-report.json")
assert term["started"] and term["exit_code"]==0 and term["timeout_seconds"]==1200
assert not term["forced_cleanup"] and not term["cleanup_errors"] and not term["running_descendants_after_cleanup"]
for name in ("stdout","stderr"):
 raw=(A/("control/runner."+name)).read_bytes()
 assert term[name+"_EOF"] and pin(raw)==dict(bytes=term[name+"_bytes"],sha256=term[name+"_sha256"])
assert resources["sample_count"]==90 and resources["actual_process_resource_violation"] is None and resources["final_resource_violation"] is None
native_authority=authority(E/"original-sdk/authority-recovered.json",E/"original-sdk/streams-recovered.json","1a28c154f72-774e-6f4d",E/"original/process.stdout",E/"original/process.stderr")
archive_authority=authority(E/"archive/authority-sdk.json",E/"archive/streams-sdk.json","1a28c48995a-774e-71c2")
result=dict(schema="heptatorch.root-adam16-complete-native-and-original-strict-failure.v1",status="PASS_COMPLETE130_ORIGINAL_EVIDENCE_AND_EXACT_FAIL72_REPRODUCTION",archive=archive["archive"],original_archive_report=pin((E/"archive/original-archive-report.json").read_bytes()),original_member_bytes=14588344,full_original_members=130,strict_input_records_in_native_scope=137,complete_original_members_joined_to_strict=joined,seven_source_aggregate_bytes_not_transported=True,native_report=pin((A/"native/report.json").read_bytes()),original_reference=pin(ref_raw),original_strict_failure=pin(strict_raw),public_fields=12,reference_original_fields=14,case_results=per_case,counters=counts,word_differences=72,full_native_traffic_request_response_pairs=12512,all_full_snapshot_bytes_joined=True,root_all72_original_differences_exactly_reproduced=True,native_authority=native_authority,archive_authority=archive_authority,original_native_timeout_seconds=1200,resource_samples=90,root_native_or_Torch_executed=False,corrected_native_qualification=False,original14_qualification=False,full_pytorch_acceptance="HOLD")
out=ROOT/"wave49-evidence/adam-native130-root-review.json";out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps(result,sort_keys=True))
