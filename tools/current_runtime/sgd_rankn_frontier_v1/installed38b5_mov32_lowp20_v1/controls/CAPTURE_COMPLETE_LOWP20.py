#!/usr/bin/env python3
"""Whole-byte custody and original wire replay of completed installed lowp20/140; no application execution."""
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
 report=dict(schema="heptatorch.installed38b5-mov32.lowp20-custody.v1",status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,new_application_qualification=False)
 try:
  native=a.base/"preparation-v1/actual-v1";tb=(native/"executor/TERMINAL.json").read_bytes();rb=(native/"result/REPORT.json").read_bytes()
  need((len(tb),pin(tb)["sha256"])==(12310,"00a210741a0283cfa2b15eb8b8516a1a29b3741f6087c281665a62260f9cba15"),"exact original completed terminal")
  need((len(rb),pin(rb)["sha256"])==(2818048,"90bbc6729f492d8aa2fca8034b26239671f26b5c07df6e1c011ab96aa4cc155a"),"exact original complete20/140 report")
  terminal=json.loads(tb);actual=json.loads(rb)
  need(terminal["status"]=="PASS_NATIVE_LOWP_SGD20_COMPLETE140_AND_TERMINAL"and terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["child_reaped"]is True and terminal["process_group_gone"]is True and terminal["timed_out"]is False and terminal["retry_count"]==0,"original real completed process and dual EOF")
  need(terminal["cleanup_complete"]is True and terminal["all_owned_process_identities_gone"]is True and terminal["remaining_owned_descendants"]=={}and terminal["protocol_pass"]is True and terminal["complete140_worker_pass"]is True,"complete original process and worker gates")
  need(terminal["actual_child_CPU_within_original_bound"]is True and terminal["actual_child_CPU_seconds"]<=90 and terminal["elapsed_seconds"]<=150 and terminal["final_readback_within_original_outer_bound"]is True,"original actual resource bounds retained")
  need(actual["status"]=="PASS_ACTUAL_NATIVE_LOWP_SGD20_ALL140_FIXED_TORCH_STATES"and actual["completed_cases"]==actual["passed_cases"]==20 and actual["completed_states"]==140 and actual["frames"]==14816 and actual["actual_version5_commands"]==120 and actual["public53_successes"]==300,"exact observed original20/140 population")
  need(actual["native_executed"]is True and actual["Torch_executed"]is False and actual["source_VM_executed"]is False and actual["full_PyTorch"]is False and actual["aggregate_cgroup_qualification"]is False and actual["hard_resource_qualification"]is False and actual["source_job11116"]=="UNKNOWN","original scope retained")
  need(actual["observed_original_resource_bounds"]is True and actual["final_direct_children"]==[]and actual["observed_aggregate_CPU_seconds"]<=90 and actual["wall_seconds"]<=120,"original worker resources and child cleanup")
  need([x["case"]for x in actual["cases"]]==list(range(20))and all(x["status"]=="PASS_NATIVE_LOWP_ALL_SEVEN_FIXED_TORCH_STATES"and x["finish_ok"]is True for x in actual["cases"]),"all20 exact case identities and outcomes")
  wp=a.base/"controls/CHECK_NATIVE_SGD20.py";wb=wp.read_bytes();need((len(wb),pin(wb)["sha256"])==(43508,"4358c0b3b8afbdf7c72d10c7b7b0da2187ff4d7c49348802935c85e2c3672d9a"),"whole original actual wire auditor")
  spec=importlib.util.spec_from_file_location("original_completed_LOWP20_auditor",wp);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  replay=[];image=dict(bytes=16441344,sha256="0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d")
  for row in actual["cases"]:
   need(tuple(x["label"]for x in row["observations"])==P.LABELS and len(row["groups"])==4,"all original seven states and four groups")
   need((native/"result"/("case-%02d.RESULT.json"%row["case"])).read_bytes()==enc(row),"entire actual case file equals entire report role")
   reread=P.audit_sgd_trace(native/"result"/("case-%02d"%row["case"]),image,row["observations"])
   need(enc(reread)==enc(row["wire"]),"original complete raw stream audit equals original recorded case")
   replay.append(dict(case=row["case"],frames=reread["frames"],version5_commands=len(reread["sgd_version5"]),public53_successes=len(reread["public53_frames"])))
  need(sum(x["frames"]for x in replay)==14816 and sum(x["version5_commands"]for x in replay)==120 and sum(x["public53_successes"]for x in replay)==300,"all original wire populations replayed")
  need(len(actual["whole_inputs_before"])==19 and enc(actual["whole_inputs_after"])==enc(actual["whole_inputs_before"]),"original complete input closure")
  observed_inputs=[]
  for original in actual["whole_inputs_before"]:
   current=P.binding(Path(original["path"]));need(enc(current)==enc(original),"whole original input same physical version and bytes")
   observed_inputs.append(current)
  report.update(original_wire_replay=replay,all20_complete_streams_replayed=True,original_terminal_exit=terminal["exit_code"],original_actual_CPU_seconds=terminal["actual_child_CPU_seconds"],original_actual_wall_seconds=terminal["elapsed_seconds"],original_limits=actual["limits"])
  selected={}
  def add(p,n):
   normalized(n);need(n not in selected,"unique source member");phy(p);selected[n]=p
  def tree(root,prefix):
   need(root.is_dir()and not root.is_symlink(),"ordinary source directory")
   for p in sorted(root.rglob("*")):
    need(not p.is_symlink(),"no source symlinks")
    if p.is_file():add(p,prefix+"/"+p.relative_to(root).as_posix())
  for name in("controls","static-executor-v1","static-result-v1","static-executor-v2","static-result-v2","prepare-executor-v1","preparation-v1"):tree(a.base/name,"original/"+name)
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
  index=dict(schema="heptatorch.installed38b5-mov32.lowp20-capsule-index.v1",zip=zr,decoded_bytes=sum(x["content"]["bytes"]for x in census),members=census,parts=parts,original_actual_status=actual["status"],original_terminal_status=terminal.get("status"),original_terminal_exit=terminal["exit_code"],new_qualification=False)
  ir=enc(index);put(a.output/"INDEX.json",ir);report.update(status="PASS_COMPLETE_CUSTODY_OF_INSTALLED_NATIVE_LOWP20_RAW_IO",whole_zip=zr["content"],index=pin(ir),member_count=len(census),decoded_bytes=index["decoded_bytes"],parts=len(parts),original_terminal=pin((native/"executor/TERMINAL.json").read_bytes()),original_report=pin((native/"result/REPORT.json").read_bytes()),observed_cases=20,passed_cases=20,states=140,actual_frames=14816,actual_version5_updates=120,actual_public53_successes=300,prior_failed_execution_reexecuted=False,original_failures_preserved=True)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19),aggregate_cgroup_qualification=False)
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>30 or report["wall_seconds"]>45):report["status"]="FAIL_OBSERVED_CAPTURE_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps(report),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
