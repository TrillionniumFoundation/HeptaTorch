import hashlib,json,os,subprocess,sys,traceback
from pathlib import Path
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def read(p,want=None):
 p=Path(p);a=p.stat();b=p.read_bytes();z=p.stat();ph={k:str(getattr(a,k))for k in F};assert ph=={k:str(getattr(z,k))for k in F};v={**pin(b),"physical":ph}
 if want is not None:assert pin(b)=={k:want[k]for k in("bytes","sha256")},str(p)
 assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
q=json.load(sys.stdin);P=Path(q["payload"]);B=Path(q["cold"]);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.json",enc(q));expected=json.loads(read(P/"expected.json"))
r={"status":"RUNNING","full_copy_contract_complete":False,"saved_error_text_parity":False,"phases":[]}
try:
 cold=json.loads(read(Path(q["cold_report"]["path"])));prod=json.loads(read(Path(q["source_report"]["path"])))
 assert cold["status"]=="PASS_ONE_COLD_BUILD" and cold["native_compiler_and_linker_processes"]==43
 assert pin(read(Path(q["image"])))==expected["image"]
 assert prod["status"]=="PASS_SOURCE_ONLY" and prod["complete60_inverse"] and prod["whole_function_inverse"]
 for phase in expected["phase_order"]:
  D=P/"phases"/phase;t=json.loads(read(D/"template.json"));new=dict(t)
  new.update(basis=str(Path(q["candidate"])),client=str(Path(q["client"])),producer={"path":str(Path(q["source_report"]["path"])),**pin(read(Path(q["source_report"]["path"])))},cold={"path":str(Path(q["cold_report"]["path"])),**pin(read(Path(q["cold_report"]["path"])))},image=str(Path(q["image"])),output=str(O/phase))
  new["reference"]={**t["reference"],"path":str(D/"reference.json")};new["original_request"]=str(D/"original_request.json");new["helpers"]=[{**x,"path":str(P/"helpers"/Path(x["path"]).name)}for x in t["helpers"]]
  changed={"basis","client","producer","cold","image","output","reference","original_request","helpers"}
  assert set(t)==set(new) and {k:v for k,v in t.items()if k not in changed}=={k:v for k,v in new.items()if k not in changed}
  for k in("controller","program"):assert new[k].encode()==read(D/("controller.py"if k=="controller"else"probe.py"))
  assert {k:v for k,v in t["reference"].items()if k!="path"}=={k:v for k,v in new["reference"].items()if k!="path"}
  assert [{k:v for k,v in x.items()if k!="path"}for x in t["helpers"]]==[{k:v for k,v in x.items()if k!="path"}for x in new["helpers"]]
  restored=dict(new)
  for k in changed:restored[k]=t[k]
  assert restored==t
  prefix=O/"processes"/phase;prefix.mkdir(parents=True)
  put(prefix/"REQUEST.json",enc(new));put(prefix/"BINDING_DERIVATION.json",enc({"before":t,"after":new,"changed_keys":sorted(changed),"full_inverse":True,"program_cases_reference_and_comparisons_unchanged":True}))
  argv=[sys.executable,"-I","-S","-B",str(D/"controller.py")];p=subprocess.run(argv,input=enc(new),capture_output=True,timeout=1800)
  so=put(prefix/"stdout",p.stdout);se=put(prefix/"stderr",p.stderr);put(prefix/"PROCESS.json",enc({"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":so,"stderr":se}))
  raw=read(O/phase/"REPORT.json");v=json.loads(raw);e=expected["phases"][phase]
  assert p.returncode==e["exit_code"] and v["status"]==e["status"] and v["cases"]==e["cases"] and v["passed"]==e["passed"] and v["failed"]==e["failed"],phase
  assert all(x["lifetime"]and x["wire_owner_replay"]for x in v["comparisons"]),phase
  differences={x["id"]:x["differences"]for x in v["comparisons"]if not x["pass"]}
  assert differences==e["differences"],phase
  if phase in ("extra26","saved16","positive16"):
   evidence=sorted((O/phase/"actual").rglob("saved-failure-frames.json"));assert len(evidence)==e["cases"]
   failed_frames=0
   for f in evidence:
    z=json.loads(read(f));assert z["count"]==len(z["records"]) and z["count"]in(0,1),str(f)
    for row in z["records"]:assert row["opcode"]==57 and row["status"]==6 and row["same_pointer"]and row["all_owner_bytes_equal"]and row["all84_all8_preserved"],str(f)
    failed_frames+=z["count"]
   assert failed_frames==({"extra26":8,"saved16":16,"positive16":0}[phase])
  r["phases"].append({"name":phase,"cases":v["cases"],"passed":v["passed"],"failed":v["failed"],"all_lifetime_and_full_wire_owner_replay":True,"report":{"path":str(O/phase/"REPORT.json"),**pin(raw)},"exit_code":p.returncode})
  print(json.dumps(r["phases"][-1],sort_keys=True),flush=True)
 for p in list(watch):read(p)
 assert sum(x["cases"]for x in r["phases"])==168 and sum(x["passed"]for x in r["phases"])==168
 D=P/"protocol36";template=json.loads(read(D/"REQUEST.json"));new=dict(template)
 new.update(client=str(Path(q["client"])),image=str(Path(q["image"])),output=str(O/"protocol36"),owner_path=str(P/"helpers/owner_observer.py"),replay_path=str(P/"helpers/run.py"))
 changed={"client","image","output","owner_path","replay_path"};assert {k:v for k,v in new.items()if k not in changed}=={k:v for k,v in template.items()if k not in changed}
 restored=dict(new)
 for k in changed:restored[k]=template[k]
 assert restored==template
 prefix=O/"processes/protocol36";prefix.mkdir(parents=True);put(prefix/"REQUEST.json",enc(new));put(prefix/"BINDING_DERIVATION.json",enc({"before":template,"after":new,"changed_keys":sorted(changed),"full_inverse":True,"all_protocol_predicates_unchanged":True}))
 argv=[sys.executable,"-I","-S","-B",str(D/"probe.py")];p=subprocess.run(argv,input=enc(new),capture_output=True,timeout=1800)
 so=put(prefix/"stdout",p.stdout);se=put(prefix/"stderr",p.stderr);put(prefix/"PROCESS.json",enc({"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":so,"stderr":se}));assert p.returncode==0
 raw=read(O/"protocol36/REPORT.json");v=json.loads(raw)
 assert v["status"]=="PASS36_READONLY_QUERY_AND_FAILED57"and v["passed"]==36 and not v["failed"]and not v["cleanup_errors"]and not v.get("observer_error")
 assert v["wire_replay"]["equal"]and v["wire_replay"]["full_owner_equal"]and v["wire_replay"]["readonly"]["all_bytes_and_failed_pointer_equal"]and v["wire_replay"]["readonly"]["count"]==36
 r["protocol"]={"cases":36,"passed":36,"all_owner_bytes_equal":True,"all_rejections_and_failed57_exact_pointer_preserved":True,"success_pointers_recorded":True,"fresh_wire_frames":v["wire_replay"]["frames"],"report":{"path":str(O/"protocol36/REPORT.json"),**pin(raw)}}
 print(json.dumps(r["protocol"],sort_keys=True),flush=True)
 for p in list(watch):read(p)
 r.update(status="PASS_ALL204_SAVED_COPY_CONTROLS",torch_cases=168,protocol_controls=36,passed=204,saved_error_text_parity=True,all168_lifetime_and_wire_owner_replay=True,failed57_raw_and_base_pointer_rollback=24,all_inputs_full_bytes_and_nine_fields_stable=True,inputs=watch)
except BaseException as e:r.update(status="FAIL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
receipt=put(O/"REPORT.json",enc(r));print(json.dumps({"status":r["status"],"report":receipt,"full_copy_contract_complete":False},sort_keys=True));sys.exit(r["status"]=="FAIL")
