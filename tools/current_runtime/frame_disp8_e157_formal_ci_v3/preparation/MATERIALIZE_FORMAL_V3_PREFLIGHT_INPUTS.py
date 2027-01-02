#!/usr/bin/env python3
import hashlib,json,os,resource,signal,stat,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NEW=ROOT/"formal-ci-v4"
OUT=Path("/dev/shm/heptatorch-disp8-formal-v3-preflight-inputs-v1")
PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v3"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(p,w):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary exact input")
 a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link input")
 b=p.read_bytes();z=p.stat();keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys),"whole input unchanged")
 need(pin(b)=={k:w[k]for k in("bytes","sha256","git_blob_sha")},"entire input bytes")
 return b,{k:getattr(a,k)for k in keys}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time();OUT.mkdir(exist_ok=False)
 mraw=(NEW/"CHECKOUT_INPUTS.json").read_bytes();need(len(mraw)==65731 and hashlib.sha256(mraw).hexdigest()=="1609b9fd64161a9b7704a84fcb4c8b4727f89513ed75f60ced02b3fffdfdf0e7","whole new218 manifest")
 manifest=json.loads(mraw);mapping=json.loads((ROOT/"formal-ci-v2/EXACT_LOCAL_INPUT_MAPPING.json").read_bytes());mapped={x["target"]:x for x in mapping["mapped"]}
 need(manifest["file_count"]==len(manifest["files"])==218 and manifest["existing_file_count"]==197 and manifest["new_control_file_count"]==21,"all218 roles")
 rows=[]
 for row in manifest["files"]:
  name=row["path"]
  if name.startswith(PREFIX+"/"):source=NEW/name[len(PREFIX)+1:]
  else:source=Path(mapped[name]["source"])
  b,physical=read(source,row);dest=OUT/"repository"/name;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open("xb")as f:need(f.write(b)==len(b),"whole create-only materialization")
  after,identity=read(dest,row);need(after==b,"entire destination inverse")
  rows.append({"path":name,**pin(b),"source":str(source),"source_physical":physical,"new_path":str(dest),"new_physical":identity})
 dest=OUT/"repository"/PREFIX/"CHECKOUT_INPUTS.json"
 with dest.open("xb")as f:need(f.write(mraw)==len(mraw),"complete manifest")
 read(dest,pin(mraw))
 r={"schema":"heptatorch.disp8-formal-v3.exact-input-materialization.v1","status":"PASS_ALL218_COMPLETE_EXACT_INPUTS_NEW_PHYSICAL_TREE","manifest":pin(mraw),"file_count":len(rows),"files":rows,"scope":"local physical tree for complete original preflight only; not a Git checkout or actual GitHub commit observation","original_native_replayed":False,"actual_GitHub_run_started":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
 need(r["CPU_seconds"]<=60 and r["wall_seconds"]<=90,"whole original materialization budget")
 b=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();q=ROOT/"formal-v3-input-materialization-REPORT.json"
 with q.open("xb")as f:need(f.write(b)==len(b),"persistent complete materialization report")
 signal.alarm(0);print(json.dumps({"status":r["status"],"files":len(rows),"report":pin(b)},sort_keys=True))
if __name__=="__main__":main()

