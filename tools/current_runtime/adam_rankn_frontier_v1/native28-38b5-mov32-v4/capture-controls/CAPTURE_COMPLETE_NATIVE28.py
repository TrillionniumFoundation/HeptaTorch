#!/usr/bin/env python3
"""Whole-byte read-only custody of the completed unique Adam28 execution; no native or model."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,traceback,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def phy(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular complete file, no symlink");return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns")}
def whole(p):
 v=phy(p);s=hashlib.sha256();g=hashlib.sha1(b"blob "+str(v["size"]).encode()+b"\0");n=0
 with p.open("rb")as f:
  while True:
   b=f.read(262144)
   if not b:break
   s.update(b);g.update(b);n+=len(b)
 need(n==v["size"]and phy(p)==v,"complete immutable physical source and EOF")
 return dict(path=str(p),physical=v,content=dict(bytes=n,sha256=s.hexdigest(),git_blob_sha=g.hexdigest()))
def normalized(n):
 p=PurePosixPath(n);need(n and not p.is_absolute()and str(p)==n and ".."not in p.parts and "\\"not in n,"normalized member")
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush()
 need(p.read_bytes()==b,"complete output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--base",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.adam-rankn.complete-native28-custody.v1",status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,new_application_qualification=False)
 try:
  native=a.base/"actual-native28-38b5-mov32-v1";terminal=json.loads((native/"TERMINAL.json").read_bytes());actual=json.loads((native/"result/REPORT.json").read_bytes())
  need(terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["cleanup_complete"]is True and terminal["child_reaped"]is True and terminal["all_owned_process_identities_gone"]is True,"preserve completed new native execution and real terminal")
  need(terminal["status"]=="PASS_ACTUAL_NATIVE_ADAM28_COMPLETE252_AND_TERMINAL"and actual["status"]=="PASS_ACTUAL_NATIVE_ADAM28_ALL252_FIXED_TORCH_STAGES"and actual["completed_cases"]==actual["passed_cases"]==28 and actual["completed_stages"]==actual["public53_successes"]==252 and actual["actual_Adam_steps"]==84,"exact complete actual252 finite population, no inherited application")
  selected={}
  def add(p,n):
   normalized(n);need(n not in selected,"unique source member");phy(p);selected[n]=p
  def tree(root,prefix):
   need(root.is_dir()and not root.is_symlink(),"ordinary source directory")
   for p in sorted(root.rglob("*")):
    need(not p.is_symlink(),"no source symlinks")
    if p.is_file():add(p,prefix+"/"+p.relative_to(root).as_posix())
  for folder in("native-controls-v4","native-static-v4","native-preparation-38b5-mov32-v1","actual-native28-38b5-mov32-v1"):tree(a.base/folder,folder)
  tree(a.base/"client-source-v1/result/client","client14")
  for n,target in(("client-source-v1/result/CLIENT14_MANIFEST.json","fixed/CLIENT14_MANIFEST.json"),("controls/PREDECLARED_TORCH28.json","fixed/PREDECLARED_TORCH28.json"),("actual-reference28-v1/result/REPORT.json","fixed/ACTUAL_FIXED_TORCH_REFERENCE28_REPORT.json")):add(a.base/n,target)
  rows=[];zp=a.output/"complete.zip"
  with zipfile.ZipFile(zp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
   for n,p in sorted(selected.items()):
    initial=whole(p);zi=zipfile.ZipInfo(n,(2000,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;zi.file_size=initial["content"]["bytes"]
    s=hashlib.sha256();g=hashlib.sha1(b"blob "+str(zi.file_size).encode()+b"\0");total=0
    with p.open("rb")as f,z.open(zi,"w",force_zip64=True)as target:
     while True:
      b=f.read(262144)
      if not b:break
      need(target.write(b)==len(b),"complete ZIP member write");s.update(b);g.update(b);total+=len(b)
    need(dict(bytes=total,sha256=s.hexdigest(),git_blob_sha=g.hexdigest())==initial["content"]and whole(p)==initial,"full source before/during/after archive equal")
    rows.append(dict(member=n,source=initial))
  zr=whole(zp);seen=set();census=[]
  with zipfile.ZipFile(zp)as z:
   need(len(z.infolist())==len(rows),"all complete actual members")
   for i,row in zip(z.infolist(),rows):
    normalized(i.filename);need(not i.is_dir()and i.filename not in seen and i.filename==row["member"],"unique ordered actual archive member");seen.add(i.filename)
    s=hashlib.sha256();g=hashlib.sha1(b"blob "+str(i.file_size).encode()+b"\0");total=0
    with z.open(i)as f:
     while True:
      b=f.read(262144)
      if not b:break
      total+=len(b);s.update(b);g.update(b)
    h=dict(bytes=total,sha256=s.hexdigest(),git_blob_sha=g.hexdigest());need(total==i.file_size and h==row["source"]["content"],"whole member CRC SHA Git SHA and EOF");census.append(dict(member=i.filename,CRC32=i.CRC,content=h,physical_source=row["source"]))
  need(whole(zp)==zr,"whole complete ZIP stable")
  partdir=a.output/"parts";partdir.mkdir();parts=[];offset=0;combined=hashlib.sha256();combinedgit=hashlib.sha1(b"blob "+str(zr["content"]["bytes"]).encode()+b"\0")
  with zp.open("rb")as f:
   while True:
    b=f.read(524288)
    if not b:break
    n="part-%04d.b64"%(len(parts)+1);raw=base64.b64encode(b)+b"\n";put(partdir/n,raw);need(base64.b64decode(raw,validate=False)==b,"whole transport inverse");parts.append(dict(file="parts/"+n,offset=offset,decoded=pin(b),transport=pin(raw)));combined.update(b);combinedgit.update(b);offset+=len(b)
  need(dict(bytes=offset,sha256=combined.hexdigest(),git_blob_sha=combinedgit.hexdigest())==zr["content"],"all complete ZIP parts reconstruction")
  need(all(whole(p)==row["source"]for row,(_,p)in zip(rows,sorted(selected.items()))),"entire final physical source re-read")
  index=dict(schema="heptatorch.adam-rankn.complete-native28-capsule-index.v1",zip=zr,decoded_bytes=sum(x["content"]["bytes"]for x in census),members=census,parts=parts,original_actual_status=actual["status"],original_terminal_status=terminal["status"],new_qualification=False)
  ir=enc(index);put(a.output/"INDEX.json",ir);report.update(status="PASS_COMPLETE_CUSTODY_OF_ACTUAL_NATIVE28_COMPLETE252",whole_zip=zr["content"],index=pin(ir),member_count=len(census),decoded_bytes=index["decoded_bytes"],parts=len(parts),original_terminal=pin((native/"TERMINAL.json").read_bytes()),original_report=pin((native/"result/REPORT.json").read_bytes()),observed_cases=28,passed_cases=28,completed_stages=252,actual_public53=252,actual_Adam_steps=84,prior_failed_execution_reexecuted=False,original_failures_preserved=True)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19),aggregate_cgroup_qualification=False)
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>30 or report["wall_seconds"]>45):report["status"]="FAIL_OBSERVED_CAPTURE_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps(report),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
