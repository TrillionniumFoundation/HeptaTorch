"""Compare complete frozen 4fac native observations to the fixed Torch 2.15 run."""
import hashlib,json,math,os,stat,struct,time
from pathlib import Path
R=Path('/tmp/HeptaTorch-functional-reductions-package-v2/full-recovery-v2/originals')
OUT=Path('/tmp/HeptaTorch-functional-reductions-package-v2/full-recovery-v2/comparison');OUT.mkdir(exist_ok=False)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
original={};records={}
def read(p):
 p=p.resolve();ph=physical(p);b=p.read_bytes();assert ph==physical(p)
 if str(p)in original:assert original[str(p)]==b and records[str(p)]["physical"]==ph
 original[str(p)]=b;records[str(p)]={"physical":ph,**pin(b)};return b
def save(n,obj):
 with(OUT/n).open("xb")as f:f.write(enc(obj));f.flush();os.fsync(f.fileno())
def norm(raw):
 if raw.get("status")=="fulfilled":raw=raw["value"]
 assert not raw.get("isError",False)
 if raw.get("structuredContent")is not None:return raw["structuredContent"]
 return json.loads("".join(c["text"]for c in raw["content"]if c["type"]=="text"))
at=time.monotonic();native_files={};retrieval=[]
for name in ("full-results-readback-sdk.json","selected-readback-sdk.json"):
 raw=norm(json.loads(read(R/"remote-native-v2"/name)));assert raw["truncated"]is False
 for f in raw["files"]:
  b=f["text"].encode();assert len(b)==f["size"]and hashlib.sha256(b).hexdigest()==f["sha256"]and f["eof"]is True
  if f["path"]in native_files:assert native_files[f["path"]]==b
  native_files[f["path"]]=b;retrieval.append({"path":f["path"],**pin(b),"version":f["version"]})
remote="/var/tmp/HeptaTorch-functional-reductions-native-root-v2/"
def nfile(name):return json.loads(native_files[remote+name])
nreport=nfile("actual/report.json");n=nfile("actual/cases-result.json");np=nfile("actual/probes-result.json")
t=json.loads(read(R/"remote-oracle-v2/cases-result.json"));tp=json.loads(read(R/"remote-oracle-v2/probes-result.json"));tr=json.loads(read(R/"remote-oracle-v2/report.json"))
fixture_raw=read(R/"cases-canonical-v1.json");fixture=json.loads(fixture_raw)
assert pin(fixture_raw)=={"bytes":43745,"sha256":"9298931f94a2465723828f7067fda093411eee5d2554c4ad017e60cfff0b083d"}
assert read(R/"remote-oracle-v2/cases.json")==fixture_raw
assert pin(read(R/"remote-oracle-v2/cases-result.json"))==tr["cases_result"]and pin(read(R/"remote-oracle-v2/probes-result.json"))==tr["probes_result"]
assert nreport["status"]=="PASS"and nreport["passed_cases"]==nreport["cases"]==74 and nreport["probes"]==18 and not nreport["failures"]
assert tr["status"]=="PASS_FROZEN_TORCH_OBSERVATIONS"and tr["passed_cases"]==74 and tr["passed_probes"]==18 and not tr["failures"]
assert tr["torch_version"]=="2.15.0+cpu"and tr["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
assert tr["complete_installed_distribution_qualified"]is False
assert nfile("actual/inputs-before.json")==nfile("actual/inputs-after.json")
assert read(R/"remote-oracle-v2/inputs-before.json")==read(R/"remote-oracle-v2/inputs-after.json")
nstatus=norm(json.loads(read(R/"remote-native-v2/status-sdk.json")));nstreams=norm(json.loads(read(R/"remote-native-v2/streams-sdk.json")))
assert nstatus["job_id"]=="1a294d4b1a9-d253-787"and nstatus["exit_code"]==0 and nstatus["state"]=="succeeded"
assert nstatus["output_complete"]and nstatus["output_durable"]and nstatus["terminal_publication_confirmed"]and not nstatus["timed_out"]
for stream in("stdout","stderr"):
 s=nstreams[stream];assert s["eof"]and s["offset"]==0 and s["next_offset"]==s["size"]
 assert bytes.fromhex(s["bytes_hex"])==s["text"].encode()and len(s["text"].encode())==s["size"]
 assert nstatus["log_bytes"][stream]["seen"]==nstatus["log_bytes"][stream]["stored"]==s["size"]
assert nstreams["stderr"]["size"]==0
terminal=nfile("terminal.json");assert terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and not terminal["timeout"]
for stream in("stdout","stderr"):assert pin(native_files[remote+stream+".txt"])==terminal[stream]
formats={"float32":("f",4),"float64":("d",8),"int64":("q",8),"bool":("?",1)}
checks=[];mismatches=[]
def check(label,condition,details=None):
 row={"label":label,"passed":bool(condition)}
 if details is not None:row["details"]=details
 checks.append(row)
 if not condition:mismatches.append(row)
def tensor(case_id,label,a,b):
 for k in("shape","strides","dtype","requires_grad","is_leaf"):
  check(case_id+"/"+label+"/"+k,a[k]==b[k],None if a[k]==b[k]else{"native":a[k],"torch":b[k]})
 fmt,width=formats[a["dtype"]];ab=bytes.fromhex(a["words"]);bb=bytes.fromhex(b["words"])
 check(case_id+"/"+label+"/byte-length",len(ab)==len(bb)and len(ab)%width==0)
 if len(ab)!=len(bb):return
 av=struct.unpack("<"+str(len(ab)//width)+fmt,ab);bv=struct.unpack("<"+str(len(bb)//width)+fmt,bb)
 tol=1e-6 if a["dtype"]=="float32"else 1e-13
 for i,(x,y)in enumerate(zip(av,bv)):
  ok=(math.isnan(x)and math.isnan(y))if isinstance(x,float)and(math.isnan(x)or math.isnan(y))else math.isclose(x,y,rel_tol=tol,abs_tol=tol)if isinstance(x,float)else x==y
  check(case_id+"/"+label+"/element/"+str(i),ok,None if ok else{"native":x,"torch":y})
 if"storage_offset_bytes"in a and"storage_offset"in b:check(case_id+"/"+label+"/storage-offset",a["storage_offset_bytes"]==width*b["storage_offset"])
assert [x["id"]for x in n]==[x["id"]for x in t]==[x["id"]for x in fixture["cases"]]
for spec,a,b in zip(fixture["cases"],n,t,strict=True):
 key=spec["id"];check(key+"/status",a["status"]==b["status"]=="PASS")
 if spec["op"]=="numel":check(key+"/integer",a["output_integer"]==b["output_integer"])
 else:
  tensor(key,"output",a["output"],b["output"])
  if spec["expected_gradient"]is not None:tensor(key,"gradient",a["gradient"],b["gradient"])
  if"seed_words_unchanged"in a:check(key+"/seed-unchanged",a["seed_words_unchanged"]and b["seed_words_unchanged"])
 check(key+"/native-audit",a["audit_after_case"]is True)
assert [x["id"]for x in np]==[x["id"]for x in tp]==[x["id"]for x in fixture["probes"]]
for a,b in zip(np,tp,strict=True):
 check(a["id"]+"/status",a["status"]==b["status"]=="PASS")
 check(a["id"]+"/exception-type",a["exception"]==b["exception"]=="TypeError")
save("checks.json",checks);save("mismatches.json",mismatches)
for p in list(original):read(Path(p))
save("complete-input-identities.json",records);save("remote-original-readbacks.json",retrieval)
report={"status":"PASS_COMPLETE_NATIVE_TORCH_FINITE_COMPARISON"if not mismatches else"FAIL_COMPLETE_NATIVE_TORCH_FINITE_COMPARISON",
"cases":74,"probes":18,"checks":len(checks),"mismatches":len(mismatches),"native_image":nreport["image"],
"native_sessions":92,"native_frames":1902,"native_outer_elapsed_seconds":terminal["elapsed_seconds"],
"torch_version":tr["torch_version"],"torch_git_version":tr["torch_git_version"],
"fixture":pin(fixture_raw),"all_reader_inputs_physically_unchanged":True,"native_executed_by_this_reader":False,"Torch_executed_by_this_reader":False,
"complete_installed_distribution_qualified":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False,"full_rewrite_complete":False,"elapsed_seconds":time.monotonic()-at}
save("report.json",report);print(json.dumps(report,sort_keys=True))
raise SystemExit(int(bool(mismatches)))
