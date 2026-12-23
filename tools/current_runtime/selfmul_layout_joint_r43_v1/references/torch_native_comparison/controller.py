import hashlib,json,os,stat,sys
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
 v={**pin(b),"physical":ph}
 if str(p)in watch:assert watch[str(p)]==v
 watch[str(p)]=v;return b
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,b):
 p=O/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return{"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q))
native=json.loads(read(q["native_report"]["path"],q["native_report"]));reference=json.loads(read(q["reference"]["path"],q["reference"]));capture=json.loads(read(q["capture_report"]["path"],q["capture_report"]))
assert capture["status"]=="PASS_INDEPENDENT_ACTUAL_TORCH20"and capture["process"]["exit_code"]==0 and capture["reference"]==q["reference"]
assert native["status"]=="PASS"and native["cases"]==native["passed"]==20 and native["failed"]==0 and native["complete_population"]
assert reference["status"]=="PASS_ACTUAL_TORCH20"and reference["cases"]==reference["passed"]==20 and reference["failed"]==0 and reference["torch_executed"]and reference["torch_version"]=="2.15.0+cpu"
driver=read(q["driver"]);assert hashlib.sha1(b"blob "+str(len(driver)).encode()+b"\0"+driver).hexdigest()==q["driver_git_blob"]and native["runner"]==pin(driver)
plan=json.loads(read(Path(q["native_report"]["path"]).parent/"plan.json"));assert plan==[r["case"]for r in reference["results"]]==[r["case"]for r in native["results"]]
rows=[];layouts=[];failures=[];created=0;mutations=0
fields=("shape","dtype","requires_grad","is_leaf","version","offset_bytes","storage_bytes","raw_hex")
input_fields=("shape","strides","dtype","requires_grad","is_leaf","version","offset_bytes","storage_bytes","raw_hex")
for case,t,row in zip(plan,reference["results"],native["results"],strict=True):
 assert t["status"]=="PASS"and row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["wire_replay"]and t["restored_gradient_mode"]
 path=Path(q["native_report"]["path"]).parent/"cases"/case["id"]/"result.json";raw=read(path);actual=json.loads(raw);assert actual["status"]=="PASS"and actual["case"]==case and actual["lifetime"]["status"]=="PASS"and actual["wire_replay"]and actual["transport"]["clean_eof"]and actual["transport"]["exit_code"]==0
 obs=actual["observation"];a=obs["output"];b=t["output"];ni=obs["input"];ti=t["input"]
 mismatches=[{"field":"output."+k,"native":a[k],"torch":b[k]}for k in fields if a[k]!=b[k]]+[{"field":"input."+k,"native":ni[k],"torch":ti[k]}for k in input_fields if ni[k]!=ti[k]]
 assert obs["logical_input"]==t["logical_input_hex"]and obs["restored_gradient_mode"]
 assert a["storage_id"]!=ni["storage_id"]and a["version_id"]!=ni["version_id"]and b["storage_identity"]!=ti["storage_identity"]and b["base_is_none"]
 assert not a["requires_grad"]and a["is_leaf"]and a["version"]==0 and a["offset_bytes"]==0
 assert len(t["created_owned_roots"])==2
 for creation in t["created_owned_roots"]:
  x=creation["metadata"];assert x["base_is_none"]and x["is_leaf"]and x["requires_grad"]and x["version"]==0 and x["offset_bytes"]==0;created+=1
 if case["kind"]=="ownership":
  z=t["ownership_mutation"];assert z["input_weakrefs_dead"]and z["input_version_increment"]==1 and z["output_version_unchanged"]and all(z["output_after"][k]==b[k]for k in fields);mutations+=1
 else:assert t["nested_gradients"]["original_leaf_grad_is_none"]and t["nested_gradients"]["retains_grad"]
 if a["strides"]!=b["strides"]:layouts.append({"id":case["id"],"native":a["strides"],"torch":b["strides"],"status":"OPEN_FORWARD_LAYOUT_MISMATCH"})
 rows.append({"id":case["id"],"status":"PASS_QUALIFIED_FIELDS"if not mismatches else"FAIL","compared_output_fields":list(fields),"compared_input_fields":list(input_fields),"mismatches":mismatches,"independent_storage_and_version":True,"native_case":{"path":str(path),**pin(raw)},"torch_output":b,"native_output":a})
 failures.extend({"id":case["id"],**x}for x in mismatches)
for p in list(watch):read(p)
put("inputs.json",enc(watch));assert created==40 and mutations==10
report={"schema":"heptatorch.nograd.actual-torch-native20.r42.v1","status":"PASS20_VALUES_MODE_OWNER_VERSION_WITH_LAYOUT_OPEN"if not failures else"FAILURES_PRESERVED","cases":20,"passed":sum(x["status"]=="PASS_QUALIFIED_FIELDS"for x in rows),"failures":failures,"compared_original_native_program_unchanged":True,"torch_reference":q["reference"],"capture_report":q["capture_report"],"native_report":q["native_report"],"native_image":native["image"],"native_client":native["client"],"qualified_fields":list(fields),"input_geometry_complete":True,"owned_torch_creation_records":created,"independent_version_mutation_cases":mutations,"forward_layout_mismatches":layouts,"forward_stride_parity_qualified":not layouts,"full_pytorch_rewrite_complete":False,"native_reexecuted":False,"all_input_bytes_and_nine_fields_unchanged":True,"results":rows}
rp=put("REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"cases":20,"passed":report["passed"],"qualified_field_failures":len(failures),"layout_mismatches":layouts}),flush=True);raise SystemExit(0 if not failures else 2)
