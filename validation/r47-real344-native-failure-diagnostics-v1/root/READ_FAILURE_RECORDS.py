import base64,hashlib,json,os,resource,sys,time,zlib
from pathlib import Path
start=time.monotonic();p=json.loads("".join(sys.argv[1:]))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def same(raw,e):assert pin(raw)=={k:e[k]for k in("bytes","sha256")},e
index_raw=Path(p["index"]["path"]).read_bytes();same(index_raw,p["index"]);index=json.loads(index_raw)
parts=[]
for e in index["parts"]:
 raw=Path(e["path"]).read_bytes();same(raw,e);parts.append(raw.strip())
packed=base64.b64decode(b"".join(parts),validate=True);same(packed,index["compressed"])
decoded=zlib.decompress(packed);same(decoded,index["decoded"])
outer=json.loads(decoded);collection=outer["files"]
assert set(collection)==set(index["files"]) and len(collection)==28
records={}
for name,e in index["files"].items():
 row=collection[name]
 if isinstance(row,str):text=row
 else:
  options=[v for k,v in row.items()if k in("whole_utf8","text","content_utf8","raw_utf8","utf8")and isinstance(v,str)]
  assert len(options)==1,(name,list(row));text=options[0]
 raw=text.encode();same(raw,e);records[name]=raw
assert sum(map(len,records.values()))==index["logical_bytes"]==40648234
def obj(name):return json.loads(records[name])
prefix="native-v1/canonical/"
r=obj(prefix+"REPORT.json")
assert r["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"
expected=dict(cases=344,observed=344,matched=120,mismatched=224,fields=224,values=120,errors=224)
assert r["counts"]==expected
assert r["batch_size"]==128 and r["expected_native_sessions"]==3
assert len(r["batches"])==3 and len(r["actual_children"])==6
assert all(b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for b in r["batches"])
assert "failure"not in r and "cleanup_failure"not in r
assert r["Python_numerical_fallback"]is False and r["Torch_executed"]is False and r["historical_native_results_inherited"]is False
assert r["native"]["bytes"]==16748544 and r["native"]["sha256"]=="82b33d85b2a0803c0cb61e197baaa53011b2730212b184973f1804a85b149aa5"
observations=obj(prefix+"OBSERVATIONS.json");differences=obj(prefix+"DIFFERENCES.json");evidence=obj(prefix+"EVIDENCE.json")
assert len(observations)==len(evidence)==344 and len(differences)==224
assert [x["case_id"]for x in observations]==p["fixed_ids"]==[x["case_id"]for x in evidence]
partition=r["original344_partition"]
assert sorted(partition["low224"]+partition["high120"])==sorted(p["fixed_ids"])
assert len(partition["low224"])==224 and len(partition["high120"])==120
assert {d["case"]["id"]for d in differences}==set(partition["low224"])
byid={o["case_id"]:o for o in observations}
for d in differences:
 assert d["actual"]==byid[d["case"]["id"]]
 assert d["actual"]["kind"]=="error"and d["actual"]["stage"]=="to"
 assert d["actual"]["error"]["type"]=="NativeError"and"status 7:"in d["actual"]["error"]["message"]
 assert len(d["fields"])==1 and d["fields"][0]["path"]==""and d["fields"][0]["reason"]=="keys"
assert all(byid[i]["kind"]=="value"for i in partition["high120"])
classify=obj("canonical-classification-v1/REPORT.json")
assert classify["counts"]==expected and classify["complete344_cases_checked"]and classify["complete224_differences_checked"]
assert classify["comparer_modified"]is False and classify["reference_rerun"]is False
def verify_operator(files,elapsed):
 assert len(files)==17
 raw={k:(v if isinstance(v,bytes)else v.encode())for k,v in files.items()}
 get=lambda k:json.loads(raw[k])
 req=get("REQUEST.json");receipt=get("RECEIPT.json");obs=get("OBSERVED_CGROUP.json");launch=get("LAUNCH.json");final=get("FINAL_REPORT.json")
 assert receipt["exit_code"]==1 and receipt["error"]is None and not receipt["cleanup"]and receipt["output_complete"]
 assert receipt["supervisor_timeout"]is False and receipt["observation_check"]is True
 assert abs(receipt["elapsed_seconds"]-elapsed)<1e-6
 assert receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296
 assert req["timeout_seconds"]==1200 and req["memory_max_bytes"]==4294967296
 assert obs["runtime_max_seconds"]==1200 and obs["memory_max"]=="4294967296"
 assert obs["systemd_properties"]["MemoryMax"]=="4294967296"and obs["systemd_properties"]["RuntimeMaxUSec"]=="20min"
 assert "--property=MemoryMax=4294967296"in launch["argv"]and"--property=RuntimeMaxSec=1200"in launch["argv"]
 assert receipt["command"]==req["command"]==obs["actual_command"]
 for key,name in(("request","REQUEST.json"),("launch","LAUNCH.json"),("observed_cgroup","OBSERVED_CGROUP.json"),("stdout","stdout.log"),("stderr","stderr.log"),("stdin","stdin.bin"),("unit_before","UNIT_BEFORE.json"),("unit_after","UNIT_AFTER.json")):
  same(raw[name],receipt[key])
 assert not raw["stderr.log"]and final["actual_exit_code"]==1 and final["original_process_success"]is False
 same(raw["ORIGINAL_CONTROLLER.py"],dict(bytes=28014,sha256="481a5e47ea4c5d53a0568c99bbd9d12eb02c1b59e21b99ecba945a9683b290ff"))
 lines=raw["stdout.log"].decode().splitlines();last=json.loads(lines[-1])
 assert last["counts"]==expected and last["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"and last["failure"]is None
 batches=[json.loads(line)for line in lines[:-1]]
 assert [x["observed"]for x in batches]==[128,256,344]
 assert [x["matched"]for x in batches]==[42,84,120]and[x["mismatched"]for x in batches]==[86,172,224]
 return dict(elapsed_seconds=receipt["elapsed_seconds"],exit_code=1,timeout_seconds=1200,memory_max_bytes=4294967296,pid=obs["pid"],all17_original_records_checked=True,receipt=pin(raw["RECEIPT.json"]),stdout=pin(raw["stdout.log"]),three_batches_complete=True)
canonical_files={k.split("/")[-1]:v for k,v in records.items()if k.startswith("operator-native-v1/canonical/")}
canonical=verify_operator(canonical_files,474.59354945097584)
matching_raw=p["matching_whole_utf8"].encode();same(matching_raw,p["matching_pin"]);matching=json.loads(matching_raw)
match_files={}
for name,row in matching["files"].items():
 raw=row["whole_utf8"].encode();same(raw,row["pin"]);match_files[name]=raw
matching_result=verify_operator(match_files,631.8271898829844)
result=dict(schema="heptatorch.real344.failed-gates.root-record-reader.v1",status="PASS_COMPLETE_DIAGNOSTIC_RECORD_VERIFICATION_WITH_ORIGINAL_NATIVE_FAILURE_PRESERVED",
elapsed_seconds=time.monotonic()-start,pid=os.getpid(),archive_input=pin(index_raw),compressed=pin(packed),decoded=pin(decoded),logical_files=28,logical_bytes=40648234,full_record_pins={k:pin(v)for k,v in records.items()},canonical=canonical,matching=matching_result,original_native_status="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES",counts=expected,low224_ids=partition["low224"],high120_ids=partition["high120"],fixed344_ids_exact=True,all224_errors_at_to_with_status7=True,full_match_operator_records=len(match_files),native_executed=False,comparer_modified=False,raw_owner_wire_full_collection=False)
out=Path(p["output"]);out.mkdir(parents=True,exist_ok=False)
(out/"READ_RECORDS.py").write_text(p["reader_source"])
(out/"REPORT.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=result["status"],report=dict(path=str(out/"REPORT.json"),**pin((out/"REPORT.json").read_bytes())),elapsed_seconds=result["elapsed_seconds"],original_native_status=result["original_native_status"],counts=expected),sort_keys=True),flush=True)
