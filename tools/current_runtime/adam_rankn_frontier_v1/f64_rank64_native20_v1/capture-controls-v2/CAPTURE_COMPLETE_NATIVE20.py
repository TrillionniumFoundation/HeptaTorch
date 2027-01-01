#!/usr/bin/env python3
"""Whole-byte read-only custody of the completed unique F64 rank5..64 Adam20 execution; no native or model."""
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
 report=dict(schema="heptatorch.adam-f64-rank64.complete-native20-custody.v1",status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,new_application_qualification=False)
 try:
  native=a.base/"actual-native20-v1";tb=(native/"TERMINAL.json").read_bytes();rb=(native/"result/REPORT.json").read_bytes()
  need((len(tb),pin(tb)["sha256"])==(12705,"7927e0364ac584dc427642bd173c6c205be512eb84530ceae811016821621408"),"exact actual terminal")
  need((len(rb),pin(rb)["sha256"])==(4031362,"8c2d942dcfde1ed87bb076cc53c0dbe0304dd926cc399ec424149f308e5fda22"),"exact actual native20 report")
  terminal=json.loads(tb);actual=json.loads(rb)
  need(terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["cleanup_complete"]is True and terminal["child_reaped"]is True and terminal["all_owned_process_identities_gone"]is True,"preserve completed new native execution and real terminal")
  need(terminal["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and actual["status"]=="PASS_ACTUAL_NATIVE_ADAM_F64_RANK64_20_ALL180_FIXED_TORCH_STAGES"and actual["completed_cases"]==actual["passed_cases"]==20 and actual["completed_stages"]==actual["public53_successes"]==180 and actual["actual_Adam_steps"]==60 and actual["frames"]==15027,"exact complete actual180 finite population, no inherited application")
  need(terminal["actual_child_CPU_within_original_bound"]is True and terminal["actual_child_CPU_seconds"]<=90 and terminal["complete_final_readback_elapsed_seconds"]<=150 and terminal["final_readback_within_original_outer_bound"]is True and terminal["timed_out"]is False and terminal["retry_count"]==0,"original actual aggregate child CPU and complete outer bounds")
  need(actual["native_executed"]is True and actual["Torch_executed"]is False and actual["source_VM_executed"]is False and actual["new_global_qualification"]is False and actual["full_Owner_qualification"]is False and actual["aggregate_cgroup_qualification"]is False,"exact finite ordinary-API scope")
  def module(p,name,want):
   raw=p.read_bytes();need((len(raw),pin(raw)["sha256"])==want,"whole original readonly auditor")
   spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
  A=module(a.base/"native-controls-v1/CHECK_NATIVE_ADAM_F64_RANK64_20.v1.py","actual_completed_native20_auditor",(24371,"dd61a8e73ba72c293aba14bab430c17672a6178bc23ee354c7249b4d6c8f7db7"))
  P=module(a.base/"native-controls-v1/PROC_EXIT_NATIVE_HELPERS.v2.py","actual_completed_native20_helpers",(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13"))
  A.single_success_record=P.single_success_record
  need([x["case"]for x in actual["cases"]]==list(range(20)),"all20 actual case identities")
  replay=[]
  for row in actual["cases"]:
   need(row["status"]=="PASS_ACTUAL_NATIVE_ADAM_ALL_NINE_FIXED_TORCH_STAGES"and row["finish_ok"]is True,"whole actual case outcome")
   got=A.audit_adam_trace(P,native/"result"/("case-%02d"%row["case"]),row["actions"],row["public53"],A.IMAGE_PIN,row["spec"]["config"]["amsgrad"])
   need(enc(got)==enc(row["wire"]),"original whole raw wire replay equals recorded case")
   replay.append(dict(case=row["case"],frames=got["frames"],public53=len(got["public53_frames"]),actual_Adam_steps=sum(x["opcode"]==72 for x in got["adam67"])))
  need(sum(x["frames"]for x in replay)==15027 and sum(x["public53"]for x in replay)==180 and sum(x["actual_Adam_steps"]for x in replay)==60,"complete finite actual wire populations")
  need(len(actual["whole_inputs_before"])==337 and enc(actual["whole_inputs_before"])==enc(actual["whole_inputs_after"]),"entire recorded337 input closure")
  for row in actual["whole_inputs_before"]:need(enc(P.binding(Path(row["path"])))==enc(row),"whole original input physical identity and bytes remain equal")
  report.update(original_wire_replay=replay,all20_complete_streams_replayed=True,original337_inputs_full_readback=True,original_actual_CPU_seconds=terminal["actual_child_CPU_seconds"],original_actual_wall_seconds=terminal["elapsed_seconds"],original_limits=actual["limits"])
  selected={}
  def add(p,n):
   normalized(n);need(n not in selected,"unique source member");phy(p);selected[n]=p
  def tree(root,prefix):
   need(root.is_dir()and not root.is_symlink(),"ordinary source directory")
   for p in sorted(root.rglob("*")):
    need(not p.is_symlink(),"no source symlinks")
    if p.is_file():add(p,prefix+"/"+p.relative_to(root).as_posix())
  for folder in("native-controls-v1","client-source-v1","fixed-inputs-v1","image-binding-v1","actual-client-preparation-v1","actual-input-materialization-v1","actual-image-binding-v1","actual-request-preflight-v1","actual-native20-v1"):tree(a.base/folder,folder)
  for n in("PREPARE_F64_RANK64_CLIENT14.v1.py","COMPLETE_CLIENT_PREPARATION_CONTROL_INVERSE.json","MATERIALIZE_FIXED_CONTROLS_AND_REFERENCE20.py","PREPARE_NATIVE20_REQUEST.v1.py","NATIVE20_REQUEST.v1.json","NATIVE20_REQUEST_REPORT.json"):add(a.base/n,"controls/"+n)
  add(Path(__file__).resolve(),"capture-control/CAPTURE_COMPLETE_NATIVE20.py")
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
  index=dict(schema="heptatorch.adam-f64-rank64.complete-native20-capsule-index.v1",zip=zr,decoded_bytes=sum(x["content"]["bytes"]for x in census),members=census,parts=parts,original_actual_status=actual["status"],original_terminal_status=terminal["status"],new_qualification=False)
  ir=enc(index);put(a.output/"INDEX.json",ir);report.update(status="PASS_COMPLETE_CUSTODY_OF_ACTUAL_NATIVE20_COMPLETE180",whole_zip=zr["content"],index=pin(ir),member_count=len(census),decoded_bytes=index["decoded_bytes"],parts=len(parts),original_terminal=pin((native/"TERMINAL.json").read_bytes()),original_report=pin((native/"result/REPORT.json").read_bytes()),observed_cases=20,passed_cases=20,completed_stages=180,actual_frames=15027,actual_public53=180,actual_Adam_steps=60,prior_failed_execution_reexecuted=False,original_failures_preserved=True)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19),aggregate_cgroup_qualification=False)
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>30 or report["wall_seconds"]>45):report["status"]="FAIL_OBSERVED_CAPTURE_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps(report),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
