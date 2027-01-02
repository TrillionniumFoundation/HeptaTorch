import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
t=time.monotonic();c=time.process_time()
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-on6fa-r76-v1");O=Q/"complete-custody-v1"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phy(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"ordinary file");return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only write")
 need(p.read_bytes()==b,"whole output readback")
qraw=(Q/"REQUEST.json").read_bytes();need(pin(qraw)["sha256"]=="ac02ee8f8cbda636a4a7d66b465dba6d3979f727d31362f673ce8977a376d413","exact original request");q=json.loads(qraw)
rr=Path(q["worker_report_path"]);tr=Q/"actual-native12-v1"/"process"/"TERMINAL.json";r=json.loads(rr.read_bytes());term=json.loads(tr.read_bytes())
need(r["status"]=="PASS_COMPLETE_NATIVE_MEAN_BACKWARD_COHORT"and r["completed_cases"]==r["passed_cases"]==12 and r["completed_stages"]==96,"actual full result")
need(term["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and term["exit_code"]==0 and term["stdout_EOF"]and term["stderr_EOF"]and term["cleanup_complete"],"actual complete terminal")
paths={}
for p in sorted((Q/"actual-native12-v1").rglob("*")):
 if p.is_file():paths["actual/"+p.relative_to(Q/"actual-native12-v1").as_posix()]=p
actual_count=len(paths)
for p in sorted((Q/"controls").rglob("*")):
 if p.is_file():paths["prepared/controls/"+p.relative_to(Q/"controls").as_posix()]=p
paths["prepared/REQUEST.json"]=Q/"REQUEST.json";paths["prepared/preflight/REPORT.json"]=Q/"preflight-v1"/"REPORT.json"
for key in("image_binding","machine","client_manifest"):
 paths["qualification/"+key+".json"]=Path(q[key]["path"])
client=Path(q["client"]);cm=json.loads(Path(q["client_manifest"]["path"]).read_bytes())
need(len(cm["files"])==16,"whole16 client")
for rel,w in cm["files"].items():
 p=client/rel;need(pin(p.read_bytes())==w,"whole fixed client");paths["client/"+rel]=p
need(len(set(paths.values()))==len(paths),"unique original paths")
rows=[];total=0
for name,p in paths.items():
 before=phy(p);raw=p.read_bytes();need(phy(p)==before,"stable original");total+=len(raw);need(total<=67108864 and len(raw)<=33554432,"explicit original byte cap")
 z=zlib.compress(raw,9);d=zlib.decompressobj();back=d.decompress(z)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and back==raw,"complete zlib round trip")
 rows.append(dict(name=name,original_path=str(p),content=pin(raw),physical_decimal_strings=before,encoding="zlib+base64",encoded=pin(z),data_base64=base64.b64encode(z).decode()))
for row in rows:
 p=Path(row["original_path"]);need(phy(p)==row["physical_decimal_strings"]and pin(p.read_bytes())==row["content"],"all complete originals unchanged")
carrier=dict(schema="heptatorch.6fa-mean12.complete-originals.v1",native_job="1a2d82b20e2-2493-364e",original_file_count=len(rows),actual_file_count=actual_count,original_total_bytes=total,files=rows,physical_values_are_exact_decimal_strings=True,new_native_or_VM_or_reference_executed=False)
cb=enc(carrier);need(len(cb)<=8388608,"bounded encoded carrier");O.mkdir(exist_ok=False);put(O/"COMPLETE_ORIGINALS.zlib-base64.json",cb)
report=dict(schema="heptatorch.6fa-mean12.complete-originals-capture.v1",status="PASS_COMPLETE_NEW_MEAN12_ORIGINALS_READONLY_CAPTURE",native_job=carrier["native_job"],original_file_count=len(rows),actual_file_count=actual_count,original_total_bytes=total,files=[{k:v for k,v in x.items()if k!="data_base64"}for x in rows],carrier=dict(path=str(O/"COMPLETE_ORIGINALS.zlib-base64.json"),content=pin(cb)),native_REPORT=dict(path=str(rr),content=pin(rr.read_bytes())),native_TERMINAL=dict(path=str(tr),content=pin(tr.read_bytes())),limits=dict(CPU_seconds=30,alarm_seconds=45,outer_seconds=60,AS_bytes=268435456,nice=19),CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,new_native_or_VM_or_reference_executed=False)
rb=enc(report);put(O/"REPORT.json",rb)
print(json.dumps(dict(status=report["status"],files=len(rows),actual_files=actual_count,raw_bytes=total,carrier=report["carrier"],REPORT=dict(path=str(O/"REPORT.json"),content=pin(rb)),native_REPORT=report["native_REPORT"],native_TERMINAL=report["native_TERMINAL"],CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
