#!/usr/bin/env python3
"""Whole completed-case custody packer. Executes no HIA, native code or oracle."""
import gzip,hashlib,io,json,os,resource,signal,stat,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15);os.nice(max(0,19-os.nice(0)));started=time.monotonic();cpu=time.process_time()
qraw=sys.stdin.buffer.read(1048577);assert len(qraw)<=1048576
q=json.loads(qraw);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def check(b,w,label):
 p=pin(b)
 for k in("bytes","sha256","git_blob_sha"):
  if k in w:need(p[k]==w[k],label+" "+k)
 return p
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"whole regular physical input")
 return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(p):
 before=physical(p);b=p.read_bytes();need(before==physical(p),"complete stable physical read");return b,before
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback");return pin(b)
def parse_h(r):
 text=[x["text"]for x in r["content"]if x["type"]=="text"];need(len(text)==1,"one entire H JSON response");return json.loads(text[0])
def h_terminal(c):
 start=parse_h(c["start"]);status=parse_h(c["status"]);streams=parse_h(c["streams"])
 need(start["job"]["id"]==status["job_id"]==streams["job_id"],"one actual durable job identity")
 need(start["job"]["host"]=="ai395"and start["job"]["executable"]==c["request"]["executable"]and start["job"]["args"]==c["request"]["args"],"exact actual executable and argv")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]and status["output_durable"]and not status["timed_out"]and not status["automatic_retry"],"complete actual success")
 for role in("stdout","stderr"):
  s=streams[role];need(s["offset"]==0 and s["next_offset"]==s["size"]and s["eof"]and bytes.fromhex(s["bytes_hex"])==s["text"].encode(),"complete original H "+role+" bytes and EOF")
  need(status["log_synced"][role]and not status["log_truncated"][role]and status["log_errors"][role]is None,"whole durable "+role)
 need(streams["stderr"]["size"]==0,"actual stderr empty")
 return json.loads(streams["stdout"]["text"])
save(out/"CONTROLLER.py",q["controller"].encode());save(out/"REQUEST.json",qraw)
report=dict(schema="heptatorch.complete-original-model-capsules.batch-custody.v1",status="FAIL",model_executed=False,native_executed=False,Torch_executed=False,original_process_rerun=False,all_domain_Owner_qualification=False,aggregate_runtime_qualification=False)
try:
 cases=q["cases"];need(1<=len(cases)<=6 and len({c["case"]for c in cases})==len(cases),"one through six exact distinct completed cases")
 summaries=[];members=[];inputs=[];whole=out/"complete.zip"
 with zipfile.ZipFile(whole,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  def add(name,b,phys=None,path=None):
   p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and".."not in p.parts and"\\"not in name,"safe complete member name")
   need(name not in{r["path"]for r in members},"distinct member")
   zi=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o600)<<16
   z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   row=dict(path=name,**pin(b))
   if phys is not None:row.update(physical_before=phys,physical_after=physical(path));need(row["physical_after"]==phys,"same original member through insertion")
   members.append(row)
  add("BATCH_REQUEST.json",qraw);add("BATCH_CONTROLLER.py",q["controller"].encode())
  for c in cases:
   n=c["case"];tag="case-"+format(n,"02d");p=Path(c["directory"])
   mt=h_terminal(c["model"]);cr=h_terminal(c["capture"])
   need(mt["exit_code"]==0 and mt["child_reaped"]and mt["process_group_gone"]and mt["stdout_eof"]and mt["stderr_eof"]and not mt["timed_out"]and mt["retry_count"]==0,"original complete launcher terminal")
   need(c["model"]["request"]["memory_max_bytes"]==2147483648 and c["model"]["request"]["timeout_seconds"]==150 and c["model"]["request"]["nice"]==19,"original H outer request preserved")
   need(cr["status"]=="PASS_COMPLETE_ACTUAL_EVIDENCE_CRC_SHA_GIT_EOF"and cr["member_count"]==177 and cr["mode"]=="case","original full case capture succeeded")
   names=sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file());need(names==["CAPTURE_CONTROLLER.py","CAPTURE_REQUEST.json","INDEX.json","REPORT.json","complete.zip"],"whole original capture five files")
   ib,ip=read(p/"INDEX.json");check(ib,cr["INDEX"],"whole original capsule census");I=json.loads(ib)
   rb,rp=read(p/"REPORT.json");need(json.loads(rb)==cr,"whole exact capture report")
   zb,zp=read(p/"complete.zip");check(zb,cr["ZIP"],"whole actual original case ZIP")
   need(I["ZIP"]==cr["ZIP"]and I["member_count"]==177 and I["whole_crc_sha_git_eof"]and I["all_declared_gzip_inverses_verified"],"complete original census authority")
   by={r["path"]:r for r in I["members"]};need(len(by)==177,"entire177 case population")
   with zipfile.ZipFile(io.BytesIO(zb))as inner:
    infos=inner.infolist();need(len(infos)==177 and set(inner.namelist())==set(by),"whole original case inventory and duplicate refusal")
    for f in infos:
     data=inner.read(f);check(data,by[f.filename],"every original complete member CRC/SHA/Git/EOF")
     need(len(data)==f.file_size and f.CRC==by[f.filename]["zip_crc32"],"original whole CRC and length")
     if"decoded"in by[f.filename]:check(gzip.decompress(data),by[f.filename]["decoded"],"entire original gzip inverse")
    modelraw=inner.read("result/REPORT.json");R=json.loads(modelraw)
    check(modelraw,c["model"]["report"],"independently fixed model report")
    need(json.loads(inner.read("launch/TERMINAL.json"))==mt,"complete actual launcher JSON equality")
    need(R["case"]==n and not R["smoke"]and R["status"]=="PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY"and len(R["observations"])==16,"exact entire sixteen-frame case")
    need(R["source"]["candidate"]==q["candidate_source"]and R["source"]["original"]==q["original_source"]and R["source"]["VM"]==q["VM"]and R["source"]["cases"]==q["case_spec"],"exact complete source and original input identities")
    need(R["limits"]==q["limits"]and all(R["observed_original_resource_admission"].values()),"all original resource gates")
    need(R["whole_version3_old_new_buffers_equal"]and R["original_external_callees_executed"]==[],"whole old public buffers and no host substitution")
    need(all(x["exception"]is None and x["steps"]<=20000000 for x in R["observations"]),"every original call and step bound")
    need(not R["aggregate_cgroup_qualification"]and not R["Owner_allocation_drop_rollback_host_executed"]and not R["full_SOURCE_admission"]and not R["new_declaration_qualification"],"original qualification boundaries preserved")
    summaries.append(dict(case=n,spec=R["spec"],report=pin(modelraw),frames=len(R["observations"]),cpu_seconds=R["cpu_seconds"],wall_seconds=R["elapsed_seconds"],observed_original_resource_admission=R["observed_original_resource_admission"],labels=[r["label"]for r in R["observations"]],steps=[r["steps"]for r in R["observations"]],complete177_census=pin(ib),complete177_zip=cr["ZIP"],actual_model_job_id=parse_h(c["model"]["status"])["job_id"],actual_capture_job_id=parse_h(c["capture"]["status"])["job_id"],whole_version3_old_new_buffers_equal=True))
   for name in names:
    b,before=read(p/name);add(tag+"/"+name,b,before,p/name);inputs.append((p/name,before))
 for p,before in inputs:need(physical(p)==before,"final unchanged physical source identities")
 with zipfile.ZipFile(whole)as z:
  need(len(z.infolist())==len(members)and len(set(z.namelist()))==len(members),"whole batch duplicate/member count")
  for f,r in zip(z.infolist(),members):need(f.filename==r["path"],"exact whole batch order");check(z.read(f),r,"whole batch CRC/SHA/Git/EOF");r["zip_crc32"]=f.CRC
 zb,zp=read(whole);pages=[dict(offset=i,**pin(zb[i:i+65536]))for i in range(0,len(zb),65536)]
 index=dict(schema="heptatorch.remote.whole_zip.fixed64k_pages.v1",ZIP=pin(zb),zip_physical=zp,member_count=len(members),members=members,pages=pages,cases=summaries,all_inner_original177_members_read=True,all_original_gzip_inverses_read=True,original_process_rerun=False,whole_crc_sha_git_eof=True)
 save(out/"INDEX.json",enc(index));need(time.process_time()-cpu<=10 and time.monotonic()-started<=15,"actual original10CPU15wall capture limits")
 report.update(status="PASS_COMPLETE_BATCH_CUSTODY_ONLY",ZIP=index["ZIP"],INDEX=pin(enc(index)),member_count=len(members),case_ids=[r["case"]for r in summaries],case_count=len(summaries),full_frames=sum(r["frames"]for r in summaries),inner_case_members=177*len(summaries),actual_case_statuses_all_pass=True)
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maximum_rss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),python=sys.version)
save(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
