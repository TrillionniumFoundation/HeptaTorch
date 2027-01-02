import base64,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));start=(time.process_time(),time.monotonic())
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-on2c2f-r74-v1");A=Q/"actual-native12-v1";D=Q/"actual-complete-capture-v1";D.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 return[str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
report=json.loads((A/"result/REPORT.json").read_bytes());term=json.loads((A/"process/TERMINAL.json").read_bytes())
assert report["status"]=="FAIL_COMPLETE_NATIVE_MEAN_BACKWARD_COHORT"and report["completed_cases"]==12 and report["passed_cases"]==6 and report["completed_stages"]==61 and report["differences"]==0
assert term["status"]=="FAIL"and term["exit_code"]==1 and term["stdout_EOF"]and term["stderr_EOF"]and term["cleanup_complete"]
q=json.loads((Q/"REQUEST.json").read_bytes());sources={"application/"+p.relative_to(A).as_posix():p for p in sorted(A.rglob("*"))if p.is_file()}
sources["controls/REQUEST.json"]=Q/"REQUEST.json";sources["controls/"+Path(q["worker"]["path"]).name]=Path(q["worker"]["path"])
for r in q["control_inputs"]:
 p=Path(r["path"]);assert pin(p.read_bytes())==r["content"];name="controls/"+p.name
 assert name not in sources or sources[name]==p;sources[name]=p
client=Path(q["client"]);manifest=json.loads(Path(q["client_manifest"]["path"]).read_bytes())
for name,w in manifest["files"].items():
 p=client/name;assert pin(p.read_bytes())==w;sources["client/"+name]=p
for c in report["cases"]:
 trace=A/"result"/("case-%02d"%c["case"])
 for name,w in c["complete_saved_files"].items():assert pin((trace/name).read_bytes())==w
rows=[]
with zipfile.ZipFile(D/"COMPLETE_ORIGINALS.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for name,p in sorted(sources.items()):
  v=phys(p);b=p.read_bytes();assert phys(p)==v
  rows.append(dict(path=name,original_path=str(p),content=pin(b),physical_decimal_strings=v));z.writestr(name,b)
 index=enc(dict(schema="heptatorch.meanback12.complete-original-custody-index.v1",input_root=str(Q),native_replayed=False,files=rows,application_file_count=sum(x.startswith("application/")for x in sources),file_count=len(rows),decoded_bytes=sum(r["content"]["bytes"]for r in rows)))
 z.writestr("INDEX.json",index)
put(D/"INDEX.json",index)
with zipfile.ZipFile(D/"COMPLETE_ORIGINALS.zip")as z:
 assert z.testzip()is None and set(z.namelist())==set(sources)|{"INDEX.json"}
 for r in rows:assert pin(z.read(r["path"]))==r["content"]and phys(Path(r["original_path"]))==r["physical_decimal_strings"]
 assert z.read("INDEX.json")==index
parts=[];zb=(D/"COMPLETE_ORIGINALS.zip").read_bytes();PD=D/"parts";PD.mkdir()
for i,off in enumerate(range(0,len(zb),49152)):
 raw=zb[off:off+49152];text=base64.b64encode(raw);name="%03d.b64"%i;put(PD/name,text)
 parts.append(dict(path="parts/"+name,offset=off,decoded=pin(raw),content=pin(text)))
r=dict(schema="heptatorch.meanback12.complete-original-capture.v1",status="PASS_COMPLETE_ORIGINAL_CAPTURE_AND_ZIP_INVERSE",actual_application_status=report["status"],native_replayed=False,files=len(rows),decoded_bytes=sum(x["content"]["bytes"]for x in rows),ZIP=pin(zb),INDEX=pin(index),parts=parts,CPU_seconds=time.process_time()-start[0],wall_seconds=time.monotonic()-start[1])
assert r["CPU_seconds"]<30 and r["wall_seconds"]<45
put(D/"REPORT.json",enc(r));print(json.dumps(r,sort_keys=True),flush=True)
