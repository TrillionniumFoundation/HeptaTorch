#!/usr/bin/env python3
"""Whole-byte custody and original wire replay of completed installed SGD48; no application execution."""
import argparse,base64,hashlib,importlib.util,json,os,resource,signal,stat,time,traceback,zipfile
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
 report=dict(schema="heptatorch.installed38b5-mov32.sgd48-custody.v1",status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,new_application_qualification=False)
 try:
  native=a.base/"actual-v1";tb=(native/"TERMINAL.json").read_bytes();rb=(native/"result/REPORT.json").read_bytes()
  need((len(tb),pin(tb)["sha256"])==(1437,"947619b84810d792f9dc0f507e02e449225a4881a291cd1695a300fe3bd36187"),"exact original completed terminal")
  need((len(rb),pin(rb)["sha256"])==(158385,"39cbb8c1fbffa34d05564daa6151cf68a538b5af19950e749734bd4159c280a2"),"exact original complete API48 report")
  terminal=json.loads(tb);actual=json.loads(rb)
  need(terminal["exit_code"]==0 and terminal["stdout_eof"]is True and terminal["stderr_eof"]is True and terminal["child_reaped"]is True and terminal["process_group_gone"]is True and terminal["timed_out"]is False and terminal["retry_count"]==0,"original real completed process and dual EOF")
  need(terminal["actual_child_CPU_within_original_bound"]is True and terminal["actual_child_CPU_seconds"]<=90 and terminal["elapsed_seconds"]<=150,"original actual resource bounds retained")
  need(actual["status"]=="PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES"and actual["completed_cases"]==48 and actual["frames"]==5640 and actual["version4_frames"]==88,"exact observed finite48 population")
  need(actual["native_executed"]is True and actual["Torch_executed"]is False and actual["source_VM_executed"]is False and actual["full_PyTorch"]is False and actual["aggregate_cgroup_qualification"]is False,"original scope retained")
  need([x["case"]for x in actual["cases"]]==list(range(48))and all(x["status"]=="PASS"for x in actual["cases"]),"all48 exact case identities and outcomes")
  wp=a.base/"CHECK_NATIVE_API48.py";wb=wp.read_bytes();need((len(wb),pin(wb)["sha256"])==(9793,"286e771c9c5cc6036153299a9e9f69b3112882d6a9e2db685f8f5adfb113c7ed"),"whole original wire auditor")
  spec=importlib.util.spec_from_file_location("original_completed_SGD48_auditor",wp);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  replay=[]
  for row in actual["cases"]:
   reread=P.audit_trace(native/"result"/("case-%02d"%row["case"]))
   need(enc(reread)==enc(row["wire"]),"original complete raw stream audit equals original recorded case")
   replay.append(dict(case=row["case"],frames=reread["frames"],version4_frames=reread["version4_frames"]))
  need(sum(x["frames"]for x in replay)==5640 and sum(x["version4_frames"]for x in replay)==88,"all original wire populations replayed")
  need(len(actual["whole_inputs_before"])==17 and enc(actual["whole_inputs_after"])==enc(actual["whole_inputs_before"]),"original complete input closure")
  observed_inputs=[]
  for original in actual["whole_inputs_before"]:
   current=P.binding(Path(original["path"]));need(enc(current)==enc(original),"whole original input same physical version and bytes")
   observed_inputs.append(current)
  report.update(original_wire_replay=replay,all48_complete_streams_replayed=True,original_terminal_exit=terminal["exit_code"],original_actual_CPU_seconds=terminal["actual_child_CPU_seconds"],original_actual_wall_seconds=terminal["elapsed_seconds"],original_limits=actual["limits"])
  selected={}
  def add(p,n):
   normalized(n);need(n not in selected,"unique source member");phy(p);selected[n]=p
  def tree(root,prefix):
   need(root.is_dir()and not root.is_symlink(),"ordinary source directory")
   for p in sorted(root.rglob("*")):
    need(not p.is_symlink(),"no source symlinks")
    if p.is_file():add(p,prefix+"/"+p.relative_to(root).as_posix())
  tree(native,"original/actual-v1")
  for n in("CHECK_NATIVE_API48.py","RUN_NATIVE_API_ONCE.py","PREPARE_NATIVE48.py","COMPLETE_WORKER_RELATION.json","REQUEST.json"):add(a.base/n,"original/"+n)
  for i,row in enumerate(observed_inputs):add(Path(row["path"]),"observed-inputs/%02d-%s"%(i,Path(row["path"]).name))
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
  index=dict(schema="heptatorch.installed38b5-mov32.sgd48-capsule-index.v1",zip=zr,decoded_bytes=sum(x["content"]["bytes"]for x in census),members=census,parts=parts,original_actual_status=actual["status"],original_terminal_status=terminal.get("status"),original_terminal_exit=terminal["exit_code"],new_qualification=False)
  ir=enc(index);put(a.output/"INDEX.json",ir);report.update(status="PASS_COMPLETE_CUSTODY_OF_INSTALLED_NATIVE_SGD48_RAW_IO",whole_zip=zr["content"],index=pin(ir),member_count=len(census),decoded_bytes=index["decoded_bytes"],parts=len(parts),original_terminal=pin((native/"TERMINAL.json").read_bytes()),original_report=pin((native/"result/REPORT.json").read_bytes()),observed_cases=48,passed_cases=48,actual_frames=5640,actual_version4_updates=88,prior_failed_execution_reexecuted=False,original_failures_preserved=True)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19),aggregate_cgroup_qualification=False)
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>30 or report["wall_seconds"]>45):report["status"]="FAIL_OBSERVED_CAPTURE_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps(report),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
