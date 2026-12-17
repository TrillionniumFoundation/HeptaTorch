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
  selected=[CAPTURE/"package/complete.zip",CAPTURE/"package/manifest.json",CAPTURE/"package/capture-report.json",CAPTURE/"restore-report.json",CAPTURE/"complete-report.json"]
  for tag in ("capture-process","restore-process"):
   selected.extend(sorted((CAPTURE/tag).iterdir()))
  selected.extend(sorted((CAPTURE/"source").iterdir()))
  selected.extend(sorted((HERE.parent/"authority").iterdir()))
  objects=[];selection=[]
  target=out/"objects";target.mkdir()
  def obj(name,b,physical_mode):
   f=target/name;f.parent.mkdir(parents=True,exist_ok=True)
   with f.open("xb") as w:w.write(b)
   os.chmod(f,0o644);need(read(f)==b,"new complete transport object")
   row=dict(path=DEST+"/"+name,local_path=str(f),**pin(b),mode="100644",physical_mode=physical_mode)
   objects.append(row);return {k:row[k] for k in ("path","bytes","sha256","blob")}
  for i,path in enumerate(selected):
   b=read(path);mode=stat.S_IMODE(path.stat().st_mode);pieces=[]
   try:plain=len(b)<=131072 and b.decode("utf-8") is not None
   except UnicodeDecodeError:plain=False
   if plain:pieces.append(dict(**obj("files/%03d-%s"%(i,path.name),b,mode),encoding="utf-8",raw_offset=0,raw_pin=pin(b)))
   else:
    for j,pos in enumerate(range(0,len(b),131072)):
     part=b[pos:pos+131072]
     pieces.append(dict(**obj("segments/%03d-%05d.b64"%(i,j),base64.b64encode(part)+b"\n",0o644),encoding="base64",raw_offset=pos,raw_pin=pin(part)))
   selection.append(dict(original_path=str(path),physical_mode=mode,**pin(b),representations=pieces))
   need(read(path)==b,"complete input unchanged")
  for path in sorted(HERE.iterdir()):obj("publisher-source/"+path.name,read(path),stat.S_IMODE(path.stat().st_mode))
  obj("physical-selection.json",(json.dumps(dict(schema="heptatorch.fixed32-complete119-git-transport.v1",files=selection,raw_segment_bytes=131072,original_reference_files=119,original_reference_bytes=36704994,numerical_execution_repeated=False),sort_keys=True,indent=2)+"\n").encode(),0o644)
  save(out/"prepared-map.json",dict(schema="heptatorch.immutable-prepared-map.v1",files=objects,main_ref_changed=False,complete_GET_pending=True))
  gh="/usr/bin/gh";report["gh_executable"]=pin(read(gh))
  def api(label,argv):
   d=out/"api"/label;d.mkdir(parents=True)
   inspect.signature(process.execute).bind(argv,d,300,cwd=out,mirror_stdout=False,mirror_stderr=False,inherit_environment=True)
   save(d/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=300,environment_inherited=True,environment_values_not_read=True))
   r=process.execute(argv,d,300,cwd=out,mirror_stdout=False,mirror_stderr=False,inherit_environment=True)
   report["network"].append(dict(label=label,receipt=r))
   need(r["argv"]==argv and r["started"] and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r.get("execution_error") and not r.get("terminated_process_groups") and not r.get("cleanup_errors") and not r.get("running_descendants_after_cleanup") and r["actual_environment_inherited"] is True,"whole actual API process")
   for channel in ("stdout","stderr"):
    b=read(d/("runner."+channel));need(len(b)==r[channel+"_bytes"] and pin(b)["sha256"]==r[channel+"_sha256"],"whole API stream")
   return r,json.loads(read(d/"runner.stdout"))
  for i,row in enumerate(objects):
   b=read(row["local_path"]);need(pin(b)=={k:row[k] for k in ("bytes","sha256","blob")},"entire prepared immutable input")
   r,got=api("%04d-get-first"%i,[gh,"api","--method","GET","repos/"+REPO+"/git/blobs/"+row["blob"]])
   if r["exit_code"]!=0:
    need(got.get("status")=="404" or got.get("status")==404,"stop non404 original response without retry or alternate credential")
    req=out/("request-%04d.json"%i);save(req,dict(encoding="utf-8",content=b.decode("utf-8")))
    r,made=api("%04d-post"%i,[gh,"api","--method","POST","repos/"+REPO+"/git/blobs","--input",str(req)])
    need(r["exit_code"]==0 and made.get("sha")==row["blob"],"actual immutable POST")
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
