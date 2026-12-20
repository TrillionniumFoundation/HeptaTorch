"""Preserve complete bytes for every declared producer/test input; no numerical execution."""
import hashlib,json,os,pathlib,stat
R=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-nested-view-v1")
D=R/"reference/declared-inputs-v1";D.mkdir(parents=True)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 before=ph(p);raw=p.read_bytes();assert before==ph(p)
 return raw,dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),physical=before)
index={}
for p in sorted(R.rglob("*")):
 if p.is_file():
  raw,row=read(p);key=(row["bytes"],row["sha256"],stat.S_IMODE(row["physical"][2]));index.setdefault(key,p)
receipts=[];declared={}
paths=sorted(set(R.glob("*/inputs-before.json"))|set(R.glob("*/original-inputs-before.json"))|set(R.glob("*/copied-inputs-before.json")))
for path in paths:
 if path.is_relative_to(D):continue
 raw,pin=read(path);rows=json.loads(raw)
 if isinstance(rows,dict):rows=[dict(path=key,**value)for key,value in rows.items()]
 assert isinstance(rows,list)
 count=0
 for row in rows:
  assert set(["path","bytes","sha256","physical"])<=set(row),str(path)
  key=row["path"]
  if key in declared:assert declared[key]==row,(key,str(path))
  declared[key]=row;count+=1
 receipts.append(dict(path=str(path.relative_to(R)),rows=count,**pin))
new_bytes=0;closure=[]
for oldpath,row in sorted(declared.items()):
 source=pathlib.Path(oldpath);raw,current=read(source)
 assert current=={k:row[k]for k in ["bytes","sha256","physical"]},oldpath
 mode=stat.S_IMODE(current["physical"][2]);key=(current["bytes"],current["sha256"],mode)
 if source==pathlib.Path("/usr/bin/python3.14"):
  target=R/"reference/interpreter/python3.14"
  if not target.exists():write(target,raw,mode);new_bytes+=len(raw);index[key]=target
 elif key in index:target=index[key]
 else:
  target=D/(str(len(closure)).zfill(4)+"-"+source.name)
  assert new_bytes+len(raw)<67108864
  write(target,raw,mode);new_bytes+=len(raw);index[key]=target
 restored,copy=read(target)
 assert restored==raw and stat.S_IMODE(copy["physical"][2])==mode
 assert read(source)[1]==current
 closure.append(dict(original_path=oldpath,recovery_member=str(target.relative_to(R)),bytes=current["bytes"],sha256=current["sha256"],mode=mode,original_physical=current["physical"],recovery_physical=copy["physical"],same_physical_object=source==target,preservation_copy_does_not_inherit_identity=source!=target))
report=dict(status="PASS_COMPLETE_DECLARED_INPUT_BYTE_MODE_RECOVERY",receipt_files=len(receipts),declared_unique_paths=len(closure),new_copy_bytes=new_bytes,receipts=receipts,rows=closure,all_original_current_physical_identities_unchanged=True,
 scope="Declared producer and test input files only; installed Torch dependency distribution is not fully inventoried or qualified.",source33_qualified=False,original35_qualified=False,default_promoted=False,complete_installed_distribution_qualified=False)
write(D/"closure.json",enc(report))
summaries={}
for name in ["focused-new-v2","selection-new-v2","regression226-new-v2","root-regressions-new-v2"]:
 rows=[]
 for p in sorted((R/name).rglob("transport.json")):
  x=json.loads(p.read_bytes());assert x["exit_code"]==0 and x["clean_eof"]and x["process_stopped"]and not x["cleanup_errors"]
  assert x["binary_before"]==x["binary_after"]==dict(bytes=13881344,sha256="daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0")
  rows.append(dict(path=str(p.relative_to(R)),frames=x["completed_frames"]))
 summaries[name]=dict(sessions=len(rows),frames=sum(x["frames"]for x in rows),rows=rows)
write(D/"final-session-census.json",enc(summaries))
print(json.dumps({"status":report["status"],"receipt_files":len(receipts),"unique_paths":len(closure),"new_copy_bytes":new_bytes,"sessions":{k:{j:v[j]for j in ["sessions","frames"]}for k,v in summaries.items()}},sort_keys=True))
