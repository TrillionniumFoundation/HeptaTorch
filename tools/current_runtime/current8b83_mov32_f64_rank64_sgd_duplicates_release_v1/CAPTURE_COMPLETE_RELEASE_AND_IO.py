#!/usr/bin/env python3
"""Whole release130 and completed smoke2/unique48 custody; never execute applications."""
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
 report=dict(schema="heptatorch.current8b83-mov32-f64-rank64-sgd-duplicates.release-and-I/O-custody.v1",status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,new_application_qualification=False)
 try:
  native=a.base/"actual-unique48-v2";tb=(native/"TERMINAL.json").read_bytes();rb=(native/"result/REPORT.json").read_bytes()
  need((len(tb),pin(tb)["sha256"])==(1662,"ff546ab698bb27e0f234d4530f16bbcdc0385ec7a485b8b2730da1f953af894d"),"exact original completed terminal")
  need((len(rb),pin(rb)["sha256"])==(159827,"e3270383cc572e5efff3495790ada7641ff9a48dbcf1ef2d0656659b53019eb9"),"exact original complete API48 report")
  terminal=json.loads(tb);actual=json.loads(rb)
  need(terminal["exit_code"]==0 and terminal["stdout_eof"]is True and terminal["stderr_eof"]is True and terminal["child_reaped"]is True and terminal["process_group_gone"]is True and terminal["timed_out"]is False and terminal["retry_count"]==0,"original real completed process and dual EOF")
  need(terminal["actual_child_CPU_within_original_bound"]is True and terminal["actual_child_CPU_seconds"]<=90 and terminal["elapsed_seconds"]<=150,"original actual resource bounds retained")
  need(actual["status"]=="PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES"and actual["completed_cases"]==48 and actual["frames"]==5640 and actual["version4_frames"]==88,"exact observed finite48 population")
  need(actual["native_executed"]is True and actual["Torch_executed"]is False and actual["source_VM_executed"]is False and actual["full_PyTorch"]is False and actual["aggregate_cgroup_qualification"]is False,"original scope retained")
  need([x["case"]for x in actual["cases"]]==list(range(48))and all(x["status"]=="PASS"for x in actual["cases"]),"all48 exact case identities and outcomes")
  wp=a.base/"unique48-controls-v2/CHECK_NATIVE_API48.py";wb=wp.read_bytes();need((len(wb),pin(wb)["sha256"])==(9793,"e3f79b74074b3376f918945113fe6dd8160c25ae0b6a46b12241c0830478b43a"),"whole original wire auditor")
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
  smoke_root=a.base/"actual-installed-smoke-v1"
  stb=(smoke_root/"TERMINAL.json").read_bytes();srb=(smoke_root/"result/REPORT.json").read_bytes()
  need((len(stb),pin(stb)["sha256"])==(1472,"083ce47bf69d236a4633a01da29260a0e6030dc3229c7bfe7f0c7cf29d446cd2"),"exact smoke terminal")
  need((len(srb),pin(srb)["sha256"])==(98615,"ecb6626274c816ec18a33ec1db31fb1f6b20d8817ed8ab156bda27b199a3b783"),"exact smoke report")
  st=json.loads(stb);sr=json.loads(srb)
  need(st["exit_code"]==0 and st["stdout_eof"]is True and st["stderr_eof"]is True and st["child_reaped"]is True and st["process_group_gone"]is True and st["timed_out"]is False and st["retry_count"]==0 and st["actual_child_CPU_within_original_bound"]is True and st["actual_child_CPU_seconds"]<=90 and st["elapsed_seconds"]<=150,"smoke actual complete terminal and original budgets")
  need(sr["status"]=="PASS_COMPLETE_INSTALL_AND_TWO_PUBLIC_NATIVE_CASES" and sr["all_complete_inputs_unchanged"]is True and sr["native_executed"]is True and sr["Torch_executed"]is False and sr["source_VM_executed"]is False and sr["compiler_executed"]is False and sr["full_PyTorch"]is False,"actual smoke scope")
  swp=a.base/"CHECK_INSTALL.py";swb=swp.read_bytes()
  need((len(swb),pin(swb)["sha256"])==(8446,"10ddf7a01c9e1dff6bb2abc9e94577007551e47b392a4f460f329623654d828b"),"entire actual smoke source")
  sspec=importlib.util.spec_from_file_location("completed_smoke_frames_reader",swp);S=importlib.util.module_from_spec(sspec);sspec.loader.exec_module(S)
  need([r["name"]for r in sr["cases"]]==["float32","bfloat16"],"both exact original smoke roles")
  smoke_replay=[]
  for row in sr["cases"]:
   path=smoke_root/"result"/row["name"];wire=P.audit_trace(path)
   requests=S.frames((path/"requests.frames.bin").read_bytes(),b"HTOWNR01");responses=S.frames((path/"responses.frames.bin").read_bytes(),b"HTOWNS01")
   updates=0
   for q,r in zip(requests,responses):
    count=P.struct.unpack_from("<Q",q,8)[0]
    for n in range(count):
     if P.struct.unpack_from("<Q",q,32+64*n)[0]==61130:
      need(count==1 and len(q)==144 and len(r)==80 and P.struct.unpack_from("<Q",q,40)[0]==row["expected_version"] and P.struct.unpack_from("<3Q",r,8)==(3,1,0) and P.struct.unpack_from("<2Q",r,64)==(row["expected_version"],0),"original exact version4/5 success")
      updates+=1
   need(row["status"]=="PASS" and row["actual"]==row["expected"] and row["frames"]==wire["frames"]==32 and row["native_updates"]==updates==1 and json.loads((path/"transport.json").read_bytes())==row["transport"],"same complete smoke results and raw transport")
   smoke_replay.append(dict(name=row["name"],frames=wire["frames"],updates=updates,expected_version=row["expected_version"],whole_wire_replay=wire))
  for p,w in sr["inputs"].items():
   path=Path(p);need(S.physical(path)==tuple(w["physical"]) and S.pin(path.read_bytes())==w["content"] and S.physical(path)==tuple(w["physical"]),"all130 smoke input physical versions and bytes unchanged")
  mr=(a.base/"release-v1/MANIFEST.json").read_bytes();need((len(mr),pin(mr)["sha256"])==(60512,"26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac"),"entire release manifest")
  m=json.loads(mr);need(m["name"]=="current8b83_mov32_f64_rank64_sgd_duplicates_release_v1" and m["file_count"]==130 and m["source_file_count"]==113 and m["client_file_count"]==14 and len(m["files"])==130,"complete release130")
  old=json.loads((a.base/"provenance/ORIGINAL_DUPLICATE_RELEASE_MANIFEST.json").read_bytes())
  need(m["original14_limits"]==old["original14_limits"],"all original14 caps retained")
  need(m["source_runtime"]==dict(bytes=15869210,sha256="8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd") and m["source_profile"]==dict(bytes=129472,sha256="6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b"),"exact complete new root v2 source")
  need(m["image"]==dict(bytes=16445440,sha256="663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057"),"exact actual new image")
  fr=(a.base/"actual-unique48-v1/result/REPORT.json").read_bytes();ft=(a.base/"actual-unique48-v1/TERMINAL.json").read_bytes()
  need(pin(fr)==dict(bytes=11412,sha256="09a7db47ec5b5fdcd07316f29ed9aeb709b459b4c2fdf5381a1231f9f23329c7",git_blob_sha="9184e5252fb4ba58b635d6fc2655fa7b6b509839") and json.loads(fr)["native_executed"]is False and not json.loads(fr)["cases"],"entire initial pre-native size refusal retained")
  need(pin(ft)==dict(bytes=1640,sha256="b16d082b4625b5c339eddc32479a49c2a666b884b04fefa1da32fbe713dd4309",git_blob_sha="bd9df663a5477e1c287640981f6829d9845535a0") and json.loads(ft)["exit_code"]==1,"exact initial failure terminal")
  report.update(original_pre_native_failure_preserved=True,original_AST_preparation_failure_preserved=True,original_failed_native_case_count=0)
  oldfiles={r["path"]:r for r in old["files"]};newfiles={r["path"]:r for r in m["files"]}
  need(len(newfiles)==130 and set(newfiles)==set(oldfiles) and [n for n in sorted(newfiles)if newfiles[n]!=oldfiles[n]]==["bin/heptatorch","client/heptatorch/optim.py","package/PROFILE.json","package/source82/tools/current_runtime/source/manifest.json","package/source82/tools/current_runtime/source/runtime.hepta","package/source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta","package/source82/tools/current_runtime/source/units/scan3920v1_26.hepta"],"exact seven changed payload members")
  rzp=a.base/"release-v1/HeptaTorch_current8b83_mov32_f64_rank64_sgd_duplicates_release_v1.zip";release_zip=whole(rzp)
  need({k:release_zip["content"][k]for k in("bytes","sha256")}==m["archive"],"entire130 archive")
  allparts=[];at=0;joined=hashlib.sha256()
  with rzp.open("rb")as stream:
   for part in m["parts"]:
    pp=a.base/"release-v1"/part["path"];pr=whole(pp);raw=pp.read_bytes()
    need(all(pr["content"][k]==part[k]for k in("bytes","sha256","git_blob_sha")),"entire original release part")
    pj=json.loads(raw);data=base64.b64decode(pj["base64"],validate=True)
    need(part["offset"]==pj["offset"]==at and pj["archive_sha256"]==m["archive"]["sha256"] and {k:pin(data)[k]for k in("bytes","sha256")}==part["decoded"]==pj["decoded"] and stream.read(len(data))==data,"contiguous complete release transport inverse")
    at+=len(data);joined.update(data);allparts.append(pr)
   need(not stream.read(1) and at==m["archive"]["bytes"] and joined.hexdigest()==m["archive"]["sha256"],"complete release transport EOF")
  with zipfile.ZipFile(rzp)as z:
   infos=z.infolist();need(len(infos)==130 and len({i.filename for i in infos})==130 and set(i.filename for i in infos)==set(newfiles),"all130 unique release paths")
   for i in infos:
    normalized(i.filename);row=newfiles[i.filename];need(not i.is_dir() and i.CRC==row["crc32"] and i.file_size==row["bytes"] and stat.S_IFMT(i.external_attr>>16)==stat.S_IFREG and stat.S_IMODE(i.external_attr>>16)==row["mode"],"complete member type extent CRC metadata")
    s=hashlib.sha256();g=hashlib.sha1(b"blob "+str(i.file_size).encode()+b"\0");total=0
    with z.open(i)as f:
     while True:
      b=f.read(262144)
      if not b:break
      total+=len(b);s.update(b);g.update(b)
    need(dict(bytes=total,sha256=s.hexdigest(),git_blob_sha=g.hexdigest())=={k:row[k]for k in("bytes","sha256","git_blob_sha")},"all complete release member CRC SHA Git SHA EOF")
    installed=whole(a.base/"installed-v1"/i.filename);need(installed["content"]=={k:row[k]for k in("bytes","sha256","git_blob_sha")},"all installed130 actual bodies")
  need(whole(rzp)==release_zip and all(whole(Path(q["path"]))==q for q in allparts),"all release transport unchanged")
  release_review=dict(manifest=pin(mr),archive=release_zip,parts=allparts,members=130,source_files=113,client_files=14,source_runtime=m["source_runtime"],source_profile=m["source_profile"],image=m["image"],changed_members=["bin/heptatorch","client/heptatorch/optim.py","package/PROFILE.json","package/source82/tools/current_runtime/source/manifest.json","package/source82/tools/current_runtime/source/runtime.hepta","package/source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta","package/source82/tools/current_runtime/source/units/scan3920v1_26.hepta"],all47parts_and130_complete_member_bodies_read=True)
  report.update(complete_release=release_review,smoke_replay=smoke_replay,original_smoke_terminal=pin(stb),original_smoke_report=pin(srb),smoke_cases=2,smoke_frames=64,smoke_actual_CPU_seconds=st["actual_child_CPU_seconds"],smoke_actual_wall_seconds=st["elapsed_seconds"])
  report.update(original_wire_replay=replay,all48_complete_streams_replayed=True,original_terminal_exit=terminal["exit_code"],original_actual_CPU_seconds=terminal["actual_child_CPU_seconds"],original_actual_wall_seconds=terminal["elapsed_seconds"],original_limits=actual["limits"])
  selected={}
  def add(p,n):
   normalized(n);need(n not in selected,"unique source member");phy(p);selected[n]=p
  def tree(root,prefix):
   need(root.is_dir()and not root.is_symlink(),"ordinary source directory")
   for p in sorted(root.rglob("*")):
    need(not p.is_symlink(),"no source symlinks")
    if p.is_file():add(p,prefix+"/"+p.relative_to(root).as_posix())
  tree(native,"original/actual-unique48-v2")
  tree(a.base/"actual-unique48-v1","original/actual-unique48-v1")
  tree(a.base/"unique48-controls-v2","original/unique48-controls-v2")
  tree(smoke_root,"original/actual-installed-smoke-v1")
  for n in("actual-preparation-v1","actual-build-v1","actual-install-v1","actual-regression-preflight-v1","actual-unique48-v2-preparation","actual-unique48-v3-preparation"):tree(a.base/n,"original/"+n)
  tree(a.base/"basis","original/basis")
  tree(a.base/"provenance","original/provenance")
  for n in("CHECK_NATIVE_API48.py","CHECK_INSTALL.py","RUN_NATIVE_API_ONCE.py","BUILD_RELEASE.py","INSTALL_TEMPLATE.py","PREPARE_RELEASE_INPUTS.py","BIND_INSTALLED_REGRESSIONS.py","BIND_INSTALLED_REGRESSIONS.corrected.v2.py","COMPLETE_REGRESSION_PREPARER_INVERSE.json","COMPLETE_RELEASE_BUILDER_RELATION.json","COMPLETE_INSTALL_AND_REGRESSION_INVERSES.json","PREPARATION_REPORT.json","REGRESSION_PREFLIGHT_REPORT.json","REQUEST_INSTALLED_SMOKE.json","REQUEST_UNIQUE48.json","REQUEST_UNIQUE48.v2.json"):add(a.base/n,"original/"+n)
  add(Path(__file__).resolve(),"capture-controls/CAPTURE_COMPLETE_RELEASE_AND_IO.py")
  for n in("MANIFEST.json","INSTALL.py","ENTRY.py","CONTROL_BINDINGS.json","BUILD_REPORT.json"):add(a.base/"release-v1"/n,"release-controls/"+n)
  for n in("INSTALLATION.json","RELEASE.json"):add(a.base/"installed-v1"/n,"installed-receipts/"+n)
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
  index=dict(schema="heptatorch.current8b83-mov32-f64-rank64-sgd-duplicates.complete-custody-index.v1",zip=zr,decoded_bytes=sum(x["content"]["bytes"]for x in census),members=census,parts=parts,original_actual_status=actual["status"],original_terminal_status=terminal.get("status"),original_terminal_exit=terminal["exit_code"],complete_release=release_review,smoke_replay=smoke_replay,new_qualification=False)
  ir=enc(index);put(a.output/"INDEX.json",ir);report.update(status="PASS_COMPLETE130_RELEASE_AND_INSTALLED_SMOKE2_UNIQUE48_RAW_IO_CUSTODY",whole_zip=zr["content"],index=pin(ir),member_count=len(census),decoded_bytes=index["decoded_bytes"],parts=len(parts),original_terminal=pin((native/"TERMINAL.json").read_bytes()),original_report=pin((native/"result/REPORT.json").read_bytes()),observed_cases=48,passed_cases=48,actual_frames=5640,actual_version4_updates=88,prior_failed_execution_reexecuted=False,original_failures_preserved=True)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19),aggregate_cgroup_qualification=False)
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>30 or report["wall_seconds"]>45):report["status"]="FAIL_OBSERVED_CAPTURE_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps(report),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
