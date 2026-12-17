#!/usr/bin/env python3
"""Capture transport only: missing-only immutable blobs with complete GET; no refs."""
import argparse,base64,hashlib,importlib.util,inspect,json,os,pathlib,stat,sys,traceback
HERE=pathlib.Path(__file__).resolve().parent
CAPTURE=pathlib.Path("/data/heptatorch-f64-sgd32-fixed-reference-r60-complete-v1")
REPO="TrillionniumFoundation/HeptaTorch"
DEST="reports/f64_sgd32_complete_reference_r60_bounded_v3/packet"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest())
def read(p):
 p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"complete regular source")
 b=p.read_bytes();z=p.lstat();keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in keys),"whole stable input");return b
def save(p,v):
 with p.open("xb") as f:f.write((json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=pathlib.Path,required=True);p.add_argument("--source-index-sha256",required=True)
 a=p.parse_args();a.output.mkdir();out=a.output;report=dict(status="RUNNING",main_ref_changed=False,Torch_executed=False,native_executed=False,completed=[],network=[])
 try:
  need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"real isolated controller")
  index_raw=read(HERE/"source-index.json");need(pin(index_raw)["sha256"]==a.source_index_sha256,"complete external source index")
  index=json.loads(index_raw);need({q.name for q in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"whole source census")
  for name,w in index["files"].items():need(pin(read(HERE/name))==w,"whole source "+name)
  ghraw=read(HERE/"gh-process.py");need(len(ghraw)==9872 and pin(ghraw)["sha256"]=="526436c84839698210ea0742a3614a533f89cd4e38b9d3fa7d39eb1faf6d9789","original full environment-inheriting gh supervisor")
  spec=importlib.util.spec_from_file_location("immutable_original_gh_process",HERE/"gh-process.py");process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
  original=json.loads(read(CAPTURE/"complete-report.json"));restore=original["restore"]
  need(original["status"]=="PASS_COMPLETE_FIXED32_REFERENCE_CAPTURE_AND_INDEPENDENT_RESTORE" and restore["files"]==119 and restore["bytes"]==36704994 and restore["audit"]==dict(original_path_reads=0,process_attempts=0),"actual complete physical scope")
  need(restore["archive"]==dict(bytes=7661610,sha256="69071dc64b7f26a9d1862934abc7369667159b95e00d725b186682558127de9a"),"fixed whole originalZIP")
  need(restore["manifest"]==dict(bytes=69613,sha256="8e4b17529abd39e81c2283fccb51b9165fc1d41508b19ee05f28a277114ee7e9"),"fixed whole manifest")
  prepared_path=pathlib.Path("/data/heptatorch-f64-sgd32-fixed-reference-r60-git-bounded-v3/actual/prepared-map.json")
  prepared_raw=read(prepared_path)
  need(len(prepared_raw)==41585 and pin(prepared_raw)["sha256"]=="658a087e93c937543e269edfcb2e912a6f935cd2c584ea3bfb9696a95318a328","entire preserved bounded91 map")
  prepared=json.loads(prepared_raw);need(prepared["schema"]=="heptatorch.immutable-prepared-map.v1" and prepared["main_ref_changed"] is False and prepared["complete_GET_pending"] is True,"original bounded preparation scope")
  objects=prepared["files"];need(len(objects)==91 and len(set(r["path"] for r in objects))==91,"all91 unique bounded original paths")
  fixed_objects=prepared_path.parent/"objects"
  for r in objects:
   need(r["path"].startswith(DEST+"/") and pathlib.Path(r["local_path"]).is_relative_to(fixed_objects) and r["mode"]=="100644","original bounded immutable destinations")
   need(pin(read(r["local_path"]))=={k:r[k] for k in ("bytes","sha256","blob")},"all prepared bytes before new network")
  save(out/"prepared-map.json",prepared)
  gh="/usr/bin/gh";report["gh_executable"]=pin(read(gh))
  def api_once(label,argv):
   d=out/"api"/label;d.mkdir(parents=True)
   inspect.signature(process.execute).bind(argv,d,300,cwd=out,mirror_stdout=False,mirror_stderr=False,inherit_environment=True)
   save(d/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=300,environment_inherited=True,environment_values_not_read=True))
   r=process.execute(argv,d,300,cwd=out,mirror_stdout=False,mirror_stderr=False,inherit_environment=True)
   report["network"].append(dict(label=label,receipt=r))
   need(r["argv"]==argv and r["started"] and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r.get("execution_error") and not r.get("terminated_process_groups") and not r.get("cleanup_errors") and not r.get("running_descendants_after_cleanup") and r["actual_environment_inherited"] is True,"whole actual API process")
   for channel in ("stdout","stderr"):
    b=read(d/("runner."+channel));need(len(b)==r[channel+"_bytes"] and pin(b)["sha256"]==r[channel+"_sha256"],"whole API stream")
   return r,read(d/"runner.stdout")
  def api(label,argv):
   for attempt in range(4):
    actual_label=label if attempt==0 else label+"-tls-read-retry"+str(attempt)
    r,raw=api_once(actual_label,argv)
    try:return r,json.loads(raw)
    except json.JSONDecodeError:
     stderr=read(out/"api"/actual_label/"runner.stderr")
     expected=("Get \"https://api.github.com/"+argv[-1]+"\": net/http: TLS handshake timeout\n").encode()
     need(argv[0:4]==[gh,"api","--method","GET"] and len(argv)==5
          and argv[-1].startswith("repos/"+REPO+"/git/blobs/")
          and r["exit_code"]==1 and raw==b"" and stderr==expected,
          "only observed complete empty-output GET TLS handshake timeout permits bounded read retry")
     report.setdefault("preserved_TLS_GET_failures",[]).append(dict(
       label=actual_label,attempt=attempt,argv=argv,stdout=pin(raw),stderr=pin(stderr),
       original_process=r,request_or_credentials_changed=False))
   raise ValueError("four original-identity TLS GET attempts exhausted")
  for i,row in enumerate(objects):
   b=read(row["local_path"]);need(pin(b)=={k:row[k] for k in ("bytes","sha256","blob")},"entire prepared immutable input")
   r,got=api("%04d-get-first"%i,[gh,"api","--method","GET","repos/"+REPO+"/git/blobs/"+row["blob"]])
   if r["exit_code"]!=0:
    need(got.get("status")=="404" or got.get("status")==404,"stop non404 original response without retry or alternate credential")
    req=out/("request-%04d.json"%i);save(req,dict(encoding="utf-8",content=b.decode("utf-8")))
    request_bytes=read(req);settled=False
    for attempt in range(4):
     need(read(req)==request_bytes,"entire immutable request unchanged before every bounded attempt")
     suffix="" if attempt==0 else "-retry"+str(attempt)
     r,made=api("%04d-post"%i+suffix,[gh,"api","--method","POST","repos/"+REPO+"/git/blobs","--input",str(req)])
     if r["exit_code"]==0:
      need(made.get("sha")==row["blob"],"actual immutable POST identity");settled=True;break
     expected_malformed={"message":"We received a malformed request from your client. Sorry about that. Please try resubmitting your request and contact us if the problem persists."}
     need(made==expected_malformed,"stop any other POST failure, including rate/auth responses")
     report.setdefault("preserved_malformed_responses",[]).append(dict(index=i,attempt=attempt,blob=row["blob"],response=made,actual_exit_code=r["exit_code"]))
     r,probe=api("%04d-get-after-malformed-%d"%(i,attempt),[gh,"api","--method","GET","repos/"+REPO+"/git/blobs/"+row["blob"]])
     if r["exit_code"]==0:
      need(probe["sha"]==row["blob"] and probe["encoding"]=="base64" and probe["size"]==len(b),"existing object response after failed POST")
      observed=base64.b64decode("".join(probe["content"].splitlines()),validate=True)
      need(observed==b and pin(observed)=={k:row[k] for k in ("bytes","sha256","blob")},"complete existing object after failed POST")
      settled=True;break
     need(probe.get("status") in ("404",404),"only actual404 permits next immutable POST")
    need(settled,"bounded four malformed-response attempts exhausted")
    r,got=api("%04d-get-after"%i,[gh,"api","--method","GET","repos/"+REPO+"/git/blobs/"+row["blob"]])
   need(r["exit_code"]==0 and got["sha"]==row["blob"] and got["encoding"]=="base64" and got["size"]==len(b),"complete expected immutable GET")
   decoded=base64.b64decode("".join(got["content"].splitlines()),validate=True)
   need(decoded==b and pin(decoded)=={k:row[k] for k in ("bytes","sha256","blob")},"every byte, SHA256 and GitSHA1 identical")
   report["completed"].append(dict(**row,full_GET_verified=True))
   save(out/("verified-%04d.json"%i),report["completed"][-1])
   print(json.dumps(dict(index=i,objects=len(objects),blob=row["blob"],bytes=row["bytes"],complete_GET=True)),flush=True)
  for name,w in index["files"].items():need(pin(read(HERE/name))==w,"all full source unchanged")
  save(out/"verified-map.json",dict(schema="heptatorch.immutable-verified-map.v1",files=report["completed"],all_complete_GET=True,main_ref_changed=False))
  report.update(status="PASS_ALL_FIXED32_COMPLETE_REFERENCE_IMMUTABLE_OBJECTS",objects=len(objects),verified_map=pin(read(out/"verified-map.json")))
  save(out/"report.json",report);print(json.dumps(dict(status=report["status"],objects=len(objects),verified_map=report["verified_map"])),flush=True);return 0
 except BaseException:
  report.update(status="FAIL_PRESERVED_IMMUTABLE_UPLOAD",error=traceback.format_exc());save(out/"failure.json",report)
  print(json.dumps(dict(status=report["status"],completed=len(report["completed"]),error=report["error"])),flush=True);return 1
if __name__=="__main__":raise SystemExit(main())
