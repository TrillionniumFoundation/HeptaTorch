from pathlib import Path
import base64,gzip,hashlib,json,os,stat
R=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2")
O=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2-records-v2")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"ordinary original report")
 b=p.read_bytes();t=p.lstat();again=p.read_bytes();u=p.lstat()
 need(identity(s)==identity(t)==identity(u)and b==again and len(b)==s.st_size,"whole stable original report")
 return b,identity(s)
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete archive readback")
outer_raw,_=read(R/"report.json");outer=json.loads(outer_raw)
actual_raw,_=read(R/"actual/report.json");actual=json.loads(actual_raw)
need(pin(outer_raw)==dict(bytes=980,sha256="2b7bba30ba643526b909e1ca1595c858dc59f630eb95141db7e1d9d86137301e"),"fixed complete outer result")
need(pin(actual_raw)==outer["actual_report"] and actual["status"]=="PASS_COMPLETE_FRESH_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION","full public result")
need(len(actual["phases"])==8 and all(p["terminal"]["exit_code"]==0 and p["terminal"]["stdout_EOF"] and p["terminal"]["stderr_EOF"] and not p["terminal"]["forced_cleanup"] and not p["terminal"]["cleanup_errors"] and not p["terminal"]["terminated_process_groups"] and not p["terminal"]["running_descendants_after_cleanup"]for p in actual["phases"]),"all eight complete direct phases")
paths=[R/x for x in ("report.json","entry-request.json","entry-terminal.json","entry.stdout","entry.stderr","repository-inputs.json","materialization.json","resources-before.json","git-fetch.stdout","git-fetch.stderr","git-fetch.json","git-commit-check.json","actual/report.json","actual/previous3837/report.json","actual/source/source-report.json","actual/projection/actual-preflight/report.json","actual/projection/adaptation.json","actual/projection/original-supervisor-request.json","actual/native/build/paired.json","actual/native/build/native-first/build.json","actual/native/build/native-second/build.json","actual/previous3837-admission/admission.json","actual/admission/admission.json","actual/native/portable-admission-inputs.json")]
binding=json.loads(read(R/"actual/native/portable-admission-inputs.json")[0])
paths.append(Path(binding["roots"]["preflight"]))
for phase in actual["phases"]:
 control=R/"actual/native/control" if phase["name"]=="native" else R/"actual"/(phase["name"]+"-control")
 names={p.name for p in control.iterdir()}
 need({"request-intent.json","runner.json","terminal.json","runner.stdout","runner.stderr"}<=names,"all original phase controls")
 paths.extend(sorted(control.iterdir()))
unique={str(p.relative_to(R)):p for p in paths}
files=[];rows=[]
for name,p in sorted(unique.items()):
 raw,physical=read(p);row=dict(path=name,mode=0o644,**pin(raw))
 files.append(dict(**row,data_base64=base64.b64encode(raw).decode()))
 rows.append(dict(**row,original_physical_identity=physical))
for name,key in (("actual/admission/admission.json","current_admission_report"),("actual/previous3837-admission/admission.json","previous_admission_report"),("actual/previous3837/report.json","previous_public_entry_report"),("actual/source/source-report.json","source_report"),("actual/native/build/paired.json","paired_report")):
 row=next(r for r in rows if r["path"]==name);need({k:row[k]for k in("bytes","sha256")}==actual[key],"complete original result binding "+name)
for phase in actual["phases"]:
 rel="actual/native/control" if phase["name"]=="native"else"actual/"+phase["name"]+"-control"
 terminal=phase["terminal"]
 for stream in("stdout","stderr"):
  row=next(r for r in rows if r["path"]==rel+"/runner."+stream)
  need(row["bytes"]==terminal[stream+"_bytes"]and row["sha256"]==terminal[stream+"_sha256"],"original complete phase stream")
envelope=encoded(dict(schema="heptatorch.public3838.entry-original-records.v1",files=files))
packed=gzip.compress(envelope,mtime=0)
need(gzip.decompress(packed)==envelope,"complete gzip original envelope")
O.mkdir(exist_ok=False)
save(O/"complete-records.json.gz",packed)
index=dict(schema="heptatorch.public3838.entry-record-index.v1",source_root=str(R),original_job="1a28f246484-774e-91e3",files=rows,archive=pin(packed),envelope=pin(envelope),original_files=len(rows),original_bytes=sum(r["bytes"]for r in rows),all_eight_direct_phase_controls=True,all_full_parent_and_current_admission_reports=True,native_product_files_archived=False,native_product_files_remain_under=str(R/"actual"),new_native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
save(O/"index.json",encoded(index))
report=dict(status="PASS_COMPLETE_PUBLIC3838_DIRECT_PHASE_AND_ADMISSION_RECORD_ARCHIVE",files=len(rows),original_bytes=index["original_bytes"],archive=index["archive"],index=pin(encoded(index)),all_original_raw_bytes_preserved=True,new_native_executed=False)
save(O/"report.json",encoded(report))
print(json.dumps(report,sort_keys=True),flush=True)
