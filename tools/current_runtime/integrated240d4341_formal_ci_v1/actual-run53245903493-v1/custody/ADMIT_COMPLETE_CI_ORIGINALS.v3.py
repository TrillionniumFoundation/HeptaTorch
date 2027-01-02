#!/usr/bin/env python3
"""Read only complete original CI evidence; execute no archive member."""
import argparse,hashlib,json,math,os,re,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
RUN="53245903493";HEAD="a4e1554f4725edb98b9979d4bf8cb30694b83446"
ROOT="/home/runner/work/_temp/heptatorch-integrated240d4341-full65-v1-"+RUN+"-1/"
REPO="/home/runner/work/HeptaTorch/HeptaTorch/";PREFIX="tools/current_runtime/integrated240d4341_formal_ci_v1/"
ZIP={"bytes":24552329,"sha256":"493ede0404373b3cc0e298a5502b1a3176bf52bff12ac93b4e1d02c4f8896961","git_blob_sha":"552fa32084853ad3617e521d666724f31c041f36"}
RUNTIME={"bytes":16237479,"sha256":"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"}
PROFILE={"bytes":86249,"sha256":"c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314"}
IMAGE={"bytes":16384000,"sha256":"dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4"}
COUNTS={"functions":4671,"blocks":45335,"instructions":215204,"units_planned":64}
MCOUNTS={"functions":4671,"blocks":45335,"instructions":215204,"external_calls":27476,"unit_count":64}
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
EMPTY=hashlib.sha256(b"").hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in()).throw(ValueError("nonfinite")))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def same(a,b):return enc(a)==enc(b)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ident(x):return{k:x[k]for k in("bytes","sha256")}
def match(b,w,m="complete pin"):
 p=pin(b);need(type(w["bytes"])is int and ident(p)==ident(w)and("git_blob_sha"not in w or p["git_blob_sha"]==w["git_blob_sha"]),m);return p
def duration(x,n,m):need(type(x)in(int,float)and math.isfinite(x)and 0<=x<=n,m)
def physical(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def file(p,cap=33554432):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_size<=cap,"ordinary bounded input")
 with p.open("rb")as f:
  need(physical(os.fstat(f.fileno()))==physical(s),"opened identity");b=f.read(cap+1);need(f.read(1)==b""and physical(os.fstat(f.fileno()))==physical(s),"complete stable EOF")
 need(len(b)==s.st_size and physical(p.lstat())==physical(s),"complete named input");return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create");f.flush();os.fsync(f.fileno())
 need(file(p,max(len(b),1))==b,"create readback")
def stream_pin(f,n):
 h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(n).encode()+b"\0");crc=0;total=0
 while True:
  b=f.read(65536)
  if not b:break
  total+=len(b);need(total<=n,"stream cap");h.update(b);g.update(b);crc=zlib.crc32(b,crc)
 need(total==n and f.read(1)==b"","exact stream EOF");return{"bytes":total,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest()},crc&0xffffffff
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--zip",type=Path,required=True);ap.add_argument("--evidence",type=Path,required=True);ap.add_argument("--prepared-ledger",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 t=time.monotonic();c=time.process_time();need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==19,"90CPU120wall2GiB nice19")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("120wall")));signal.alarm(120);need(not a.output.exists(),"new output");a.output.mkdir(parents=True)
 snapshots={}
 def local(n,w=None):
  p=a.evidence/n;b=file(p);snapshots[str(p)]=b
  if w:match(b,w,n)
  return b
 census=parse(local("COMPLETE_ARTIFACT_READBACK.json",{"bytes":141366,"sha256":"58ad928862138cb10d36c0ed7b6b494cca3ab8f2935a87ca3e6658f35db272cc"}))
 need(census["status"]=="PASS_WHOLE_ZIP_AND_ALL397_ORIGINAL_MEMBERS"and census["file_count"]==397 and census["decoded_bytes"]==130480266 and census["every_member_CRC_SHA_GitSHA_single_DEFLATE_EOF_and_archive_mode_checked"]is True,"complete strict stream original")
 st=parse(local("complete-zip-readback-process-v1/TERMINAL.json"))
 for k,n in(("request","REQUEST.json"),("stdout","stdout"),("stderr","stderr")):match(local("complete-zip-readback-process-v1/"+n),st[k])
 need(st["status"]=="PASS"and st["exit_code"]==0 and st["wait_returned"]is True and st["stdout_EOF"]is True and st["stderr_EOF"]is True and st["actual_resources_pass"]is True,"original strict terminal")
 run=parse(local("RUN_FINAL.json",{"bytes":13762,"sha256":"a59f6094eea96d50b638b5e01c563b45524434ef5331ee1451857c6ae3f5c291"}));jobs=parse(local("JOBS_FINAL.json",{"bytes":4153,"sha256":"72f90183eda9382e6724e9012ef10539ab00ce7202e459ec42b26d10da893383"}));arts=parse(local("ARTIFACTS_FINAL.json",{"bytes":789,"sha256":"433a579a6f323e0d942e90a0513342280b80810406113c37b8028494ababf248"}))
 need(run["id"]==int(RUN)and run["head_sha"]==HEAD and run["run_attempt"]==1 and run["event"]=="push"and run["status"]=="completed"and run["conclusion"]=="success","official unique run")
 need(jobs["total_count"]==1 and len(jobs["jobs"])==1,"single job");job=jobs["jobs"][0]
 need(job["id"]==164891741100 and job["run_id"]==int(RUN)and job["head_sha"]==HEAD and job["status"]=="completed"and job["conclusion"]=="success"and len(job["steps"])==16 and all(s["status"]=="completed"and s["conclusion"]=="success"for s in job["steps"]),"all16 actual steps")
 need(arts["total_count"]==1 and len(arts["artifacts"])==1,"single artifact");ar=arts["artifacts"][0];need(ar["id"]==18444481654 and ar["size_in_bytes"]==ZIP["bytes"]and ar["digest"]=="sha256:"+ZIP["sha256"],"official artifact")
 local("JOB_LOG.txt",{"bytes":1000134,"sha256":"da11822e4ff7487f227894706a29164ff3e453feaa104fb80d5bdbb33898d86d"})
 roles=parse(local("CLOUD_LOG_ORIGINAL_PINS.json"));need(roles["original_file_count"]==61 and len(roles["files"])==62 and roles["missing"]==[],"complete61roles")
 prepraw=file(a.prepared_ledger);match(prepraw,{"bytes":72494,"sha256":"c859b9240084c34a6bb572caec3cdb2ffac790b83687e1943fee17443b1a3ef0"});snapshots[str(a.prepared_ledger)]=prepraw;repo={r["install_target"]:r for r in parse(prepraw)["files"]}
 before=a.zip.lstat()
 with a.zip.open("rb")as f:zp,_=stream_pin(f,ZIP["bytes"])
 need(same(zp,ZIP),"whole originalZIP");rows={r["path"]:r for r in census["files"]};need(len(rows)==397,"unique census")
 pins={};members=[];cache={}
 with zipfile.ZipFile(a.zip)as z:
  infos=z.infolist();need(len(infos)==397 and len({x.filename for x in infos})==397 and [x.filename for x in infos]==list(rows),"whole member/order population")
  for info in infos:
   p=PurePosixPath(info.filename);need(str(p)==info.filename and not p.is_absolute()and ".."not in p.parts and not info.is_dir()and not info.flag_bits&1 and stat.S_IFMT(info.external_attr>>16)in(0,stat.S_IFREG),"ordinary exact member path")
   r=rows[info.filename];need((info.file_size,info.compress_size,info.CRC,info.external_attr)==(r["bytes"],r["compressed_bytes"],r["zip_CRC32"],r["external_attributes"]),"whole ZIP metadata")
   with z.open(info)as f:h,crc=stream_pin(f,info.file_size)
   need(crc==info.CRC and all(h[k]==r[k]for k in h),"all original bytes");pins[info.filename]=h;members.append({"path":info.filename,**h,"CRC32":crc,"archive_mode":info.external_attr>>16})
  def raw(n):
   need(n in pins,"existing role "+n)
   if n not in cache:
    need(pins[n]["bytes"]<=8388608,"metadata bound");b=z.read(n);match(b,pins[n]);cache[n]=b
   return cache[n]
  def J(n):return parse(raw(n))
  def bp(r,n):
   need(n in pins and ident(r)==ident(pins[n])and("git_blob_sha"not in r or r["git_blob_sha"]==pins[n]["git_blob_sha"]),"exact full role "+n)
   if"path"in r:need(r["path"]==ROOT+n,"historical role path "+n)
  def ref(r):
   p=r["path"]
   if p.startswith(ROOT):bp(r,p[len(ROOT):])
   elif p.startswith(REPO):
    n=p[len(REPO):];need(n in repo and ident(r)==ident(repo[n])and("git_blob_sha"not in r or r["git_blob_sha"]==repo[n]["git_blob_sha"]),"fixed published dependency "+n)
   else:raise ValueError("unmapped original role "+p)
  for r in roles["files"]:bp(r["original"],r["path"])
  final=J("final/REPORT.json");native=J("native/result/REPORT.json");build=J("native/result/cold/build.json");machine=J("machine-controls/result/REPORT.json")
  for k,v in {"run_id":RUN,"head":HEAD,"attempt":1,"status":"PASS_NEW_COMPLETE64_PLUS_LINK_AND_ORIGINAL_MACHINE64_WITH_ACTUAL_CGROUPS","compiled_objects":64,"linked_images":1,"decoded_objects":64,"actual_all65_terminal_EOF_verified":True,"all_final_whole_inputs_unchanged":True,"complete_original_header_and_stack_proof":True,"runtime_qualified":False,"full_PyTorch_rewrite_complete":False,"historical_execution_inherited":False,"native_application_executed":False}.items():need(same(final[k],v),"exact final "+k)
  need(same(final["source"],RUNTIME)and same(final["profile"],PROFILE)and same(final["source_counts"],COUNTS)and same(final["original14_limits"],LIMITS),"final source/profile/population/caps")
  for k,n in (("build","native/result/cold/build.json"),("original_native_report","native/result/REPORT.json"),("original_machine_report","machine-controls/result/REPORT.json"),("native_stage","native/CI_STAGE_REPORT.json"),("machine_stage","machine/CI_STAGE_REPORT.json"),("import_census","machine-controls/COMPLETE_IMPORTED_CALL_CENSUS.json"),("image","native/result/cold/heptatorch")):bp(final[k],n)
  need(ident(final["image"])==IMAGE,"expected fresh image");mf=final["manifest"];need(mf["git_blob_sha"]=="db8d19577164e281cc7602b12a3d6789f262ffcd"and ident(mf)==ident(repo[PREFIX+"CHECKOUT_INPUTS.json"]),"published exact manifest")
  pr=J("control-preflight/REPORT.json");need(pr["head"]==HEAD and pr["status"]=="PASS_COMPLETE_INPUTS_PYTHON_BASH_AND_CONTROL_INVERSES"and pr["all_fixed_inputs_rechecked"]is True and len(pr["inputs"])==56,"actual all56 preflight")
  for r in pr["inputs"]:ref(r)
  need(len(pr["python_sources"])==16 and len(pr["shells"])==11 and all(v["exit_code"]==0 and v["stdout_EOF"]is True and v["stderr_EOF"]is True for v in pr["shells"]),"actual syntax/Bash population")
  budgets={"preflight":(60,90,536870912),"source-restore":(60,90,536870912),"tool-restore":(60,90,536870912),"source":(10,15,268435456),"prepare-native":(10,15,268435456),"prepare-machine":(10,15,268435456),"final":(90,120,2147483648)};process_rows=[]
  for label,(cpu,wall,mem)in budgets.items():
   root=label+"-process/";q=J(root+"REQUEST.json");s=J(root+"TERMINAL.json");need((q["cpu_seconds"],q["wall_seconds"],q["RLIMIT_AS_bytes"],q["nice"])==(cpu,wall,mem,19),"original process budget "+label)
   for k in("request","stdout","stderr"):bp(s[k],root+("REQUEST.json"if k=="request"else k))
   need(s["status"]=="PASS"and s["exit_code"]==0 and s["spawned"]is True and s["wait_returned"]is True and s["stdout_EOF"]is True and s["stderr_EOF"]is True and s["timed_out"]is False and s["actual_resources_pass"]is True and pins[root+"stderr"]["bytes"]==0,"original complete terminal "+label)
   duration(s["total_child_CPU_seconds"],cpu,"actual CPU");duration(s["elapsed_seconds"],wall,"actual wall");need(s["child_maxrss_KiB"]*1024<=mem,"actual RSS")
   process_rows.append({"stage":label,"request":pins[root+"REQUEST.json"],"terminal":pins[root+"TERMINAL.json"],"CPU_seconds":s["total_child_CPU_seconds"],"wall_seconds":s["elapsed_seconds"]})
  source=J("source-process/stdout");need(source["status"]=="PASS_COMPLETE110_SOURCE_ONLY"and source["all_inputs_unchanged"]is True and source["source_files"]==110 and source["source_bytes"]==34095947 and source["native_tools_executed"]is False,"whole source report")
  need(same(source["profile"],PROFILE)and same(source["original14_limits"],LIMITS),"source contract")
  for k,v in COUNTS.items():need(source["source"][k]==v and build[k]==v,"actual source/build "+k)
  need(source["source"]["source_sha256"]==RUNTIME["sha256"]and source["source"]["complete_core_bodies_matched"]==4671,"whole runtime")
  sr=J("source/RESTORE_REPORT.json");tr=J("tool-restore/RESTORE_REPORT.json")
  need(sr["package_files"]==113 and sr["entry_files"]==1 and len(sr["restored"])==114 and tr["tool_files"]==5 and len(tr["restored"])==5,"restored full113/5")
  for rr in(sr,tr):
   need(rr["all_final_inputs_unchanged"]is True and rr["native_or_VM_or_model_executed"]is False and rr["runtime_qualified"]is False,"restoration scope")
   for r in rr["inputs"]+rr["restored"]:ref(r)
  need({r["path"][len(ROOT):]for r in sr["restored"]}=={n for n in pins if n.startswith("source/package/")or n=="source/ENTRY.py"},"whole actual113 role set")
  need(ident(pins["source/package/PROFILE.json"])==PROFILE and ident(pins["source/package/source82/tools/current_runtime/source/runtime.hepta"])==RUNTIME,"exact whole source/profile bytes")
  stage_rows=[]
  for stage,nice,called,report_name,control in(("native",0,True,"native/result/REPORT.json","native-controls/RUN_ORIGINAL65.py"),("machine",19,False,"machine-controls/result/REPORT.json","machine-controls/RUN_MACHINE64.py")):
   q=J(stage+"/REQUEST.json");start=J(stage+"/EXECUTION_STARTED.json");s=J(stage+"/CI_STAGE_REPORT.json");bef=J(stage+"/CGROUP_BEFORE.json");aft=J(stage+"/CGROUP_AFTER.json");unit="heptatorch-integrated240d4341-"+stage+"-"+RUN+"-1"
   for x in(q,s):need(x["head"]==HEAD and x["run_id"]==RUN and x["stage"]==stage and x["unit"]==unit and same(x["manifest"],mf),"exact stage identity")
   need(same(q["limits"],{"MemoryMax":4294967296,"RLIMIT_AS":4294967296,"RLIMIT_CPU":None,"nice":nice,"per_native_tool_wall":120,"wall":600})and q["execution"]=="runpy.run_path same actual process"and q["original_controller_argv"]==[ROOT+control],"original stage execution contract")
   bp(q["controller"],control);need(same(q["controller"],s["controller"])and same(start["controller"],q["controller"]),"actual same process controller")
   for x,k,n in((q,"controller_relation",stage+"-controls/COMPLETE_CONTROLLER_RELATION.json"),(q,"prepare_report",stage+"-controls/PREPARE_REPORT.json"),(s,"original_report",report_name),(s,"whole_controller_inverse",stage+"-controls/COMPLETE_CONTROLLER_RELATION.json"),(s,"preparation",stage+"-controls/PREPARE_REPORT.json")):bp(x[k],n)
   need(s["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"and s["exit_code"]==0 and s["attempt"]==1 and s["aggregate_MemoryMax_verified"]is True and s["all_final_inputs_unchanged"]is True and s["original_observer_conservative_flags_not_rewritten"]is True and s["compiler_or_linker_called"]is called and s["native_application_executed"]is False and s["runtime_qualified"]is False and s["full_PyTorch"]is False and same(s["original14_limits"],LIMITS),"stage success and scope")
   need(same(s["actual_cgroup_before"],bef)and same(s["actual_cgroup_after"],aft),"entire original cgroup record")
   for cg in(bef,aft):
    need(cg["pid"]==start["pid"]and cg["root"]=="/sys/fs/cgroup/system.slice/"+unit+".service"and cg["proc_self_cgroup"]=="0::/system.slice/"+unit+".service\n","actual cgroup/process")
    v=cg["raw_values"];need(v["memory.max"]=="4294967296\n"and v["cpu.max"]=="max 100000\n"and v["cgroup.procs"]==str(start["pid"])+"\n","actual aggregate/no leftover child")
    need(same({k:int(v)for k,v in(line.split()for line in v["memory.events"].splitlines())},cg["events"]),"raw event mapping")
    need(int(v["memory.current"])<=4294967296 and int(v["memory.peak"])<=4294967296,"observed peak cap")
   need(same(bef["events"],aft["events"])and all(aft["events"][k]==0 for k in("max","oom","oom_kill","oom_group_kill")),"no memory limit event")
   need(raw("launch-log/"+stage+".stderr")==b""and raw("launch-log/"+stage+".exit-code")==b"0\n","raw systemd result");duration(s["elapsed_seconds"],600,"actual whole stage wall")
   relation=J(stage+"-controls/COMPLETE_CONTROLLER_RELATION.json");b=relation["before"]["text"].encode();e=relation["after"]["text"].encode();match(b,relation["before"]);match(e,relation["after"]);need(e==raw(control),"whole actual controller")
   frozen="frozen/ORIGINAL_NATIVE65.py"if stage=="native"else"frozen/ORIGINAL_LOCAL_MACHINE64.py";need(ident(pin(b))==ident(repo[PREFIX+frozen]),"whole frozen original controller")
   cur=b
   for edit in relation["edits"]:
    x,y=edit["before"].encode(),edit["after"].encode();need(type(edit["count"])is int and cur.count(x)==edit["count"],"whole unique edit");cur=cur.replace(x,y,edit["count"])
   need(cur==e,"full forward")
   for edit in reversed(relation["edits"]):
    x,y=edit["before"].encode(),edit["after"].encode();need(cur.count(y)==edit["count"],"whole inverse occurrence");cur=cur.replace(y,x,edit["count"])
   need(cur==b and relation["entire_inverse_equal"]is True and relation["original_stage_wall600_per_tool120_4GiB_unchanged"]is True and same(relation["original14_limits"],LIMITS),"full inverse and limits")
   stage_rows.append({"stage":stage,"report":pins[stage+"/CI_STAGE_REPORT.json"],"CPU_seconds":s["actual_CPU_seconds"],"wall_seconds":s["elapsed_seconds"],"cgroup_peak_bytes":int(aft["raw_values"]["memory.peak"]),"unit":unit})
  need(native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and native["cleanup_actions"]==[]and native["whole_inputs_after_equal"]is True,"whole native observer terminal")
  for k in("aggregate_cgroup_enforced","hard_resource_qualification","runtime_qualified","native_application_executed"):need(native[k]is False,"original native conservative field "+k)
  for k,n in(("build","native/result/cold/build.json"),("preserved_build","native/result/cold/build.json"),("builder_stdout","native/result/builder.stdout"),("builder_stderr","native/result/builder.stderr")):bp(native[k],n)
  for r in native["whole_inputs_before"].values():ref(r)
  need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["all_inputs_unchanged"]is True and build["objects_reused"]is False and build["result_executable_executed"]is False and build["torch_executed"]is False and build["runtime_qualified"]is False and build["link_exit"]==0,"original new build contract")
  need(build["source_sha256"]==RUNTIME["sha256"]and {"bytes":build["native_bytes"],"sha256":build["native_sha256"]}==IMAGE and same(build["limits"],LIMITS),"actual build identity")
  need(build["compiler_sha256"]=="4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"and build["linker_sha256"]=="9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322","exact tools")
  need(len(build["inputs"])==70 and len(build["processes"])==65 and len(build["units"])==64 and same(native["products"]["actual_tool_processes"],build["processes"]),"all70inputs65processes64units")
  for p,r in build["inputs"].items():ref({"path":p,**r})
  unit_rows=[]
  for u,p in zip(build["units"],build["processes"][:64]):
   name=u["name"];need(name==p["name"]and re.fullmatch("[A-Za-z_][A-Za-z_0-9]*",name),"ordered unit")
   sn="native/result/cold/"+name+".hepta";on="native/result/cold/"+name+".o";en="native/result/cold/"+name+".stderr"
   need(pins[sn]["sha256"]==u["source_sha256"]==p["input_sha256"]and pins[sn]["bytes"]==p["input_bytes"],"whole source/tool input")
   need(pins[on]["sha256"]==u["object_sha256"]==p["stdout_sha256"]and pins[on]["bytes"]==u["object_bytes"]==p["stdout_bytes"],"whole object/tool output")
   need(pins[en]["bytes"]==p["stderr_bytes"]==u["compiler_stderr_bytes"]==0 and p["stderr_sha256"]==EMPTY,"whole actual stderr")
   need(u["compiler_exit"]==0 and pins[sn]["bytes"]<=LIMITS["source_bytes"]and pins[on]["bytes"]<=LIMITS["object_bytes"],"unit original caps")
   with z.open(on)as f:head=f.read(64)
   need(head[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",head,16)[0]==1 and struct.unpack_from("<H",head,18)[0]==62,"actual x86_64 object")
   unit_rows.append({"name":name,"source":pins[sn],"object":pins[on],"stderr":pins[en]})
  need(len({u["name"]for u in unit_rows})==64,"unique all64")
  for p in build["processes"]:
   need(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["stderr_bytes"]==0 and p["stderr_sha256"]==EMPTY,"all65 actual terminal")
   duration(p["elapsed_seconds"],120,"actual per-tool120wall")
  with z.open("native/result/cold/link.request.bin")as lp:
   need(lp.read(36)==b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step","actual linker framing")
   for u in unit_rows:
    need(lp.read(8)==struct.pack("<Q",u["object"]["bytes"]),"actual object extent")
    with z.open("native/result/cold/"+u["name"]+".o")as ob:
     while True:
      b=ob.read(65536)
      if not b:break
      need(lp.read(len(b))==b,"every linker payload byte")
   need(lp.read(1)==b"","link payloadEOF")
  link=build["processes"][-1];need(link["name"]=="link"and ident(pins["native/result/cold/link.request.bin"])=={"bytes":link["input_bytes"],"sha256":link["input_sha256"]}and ident(pins["native/result/cold/heptatorch"])=={"bytes":link["stdout_bytes"],"sha256":link["stdout_sha256"]}==IMAGE,"original linker input/output")
  with z.open("native/result/cold/heptatorch")as f:ih=f.read(4096)
  need(ih[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ih,16)[0]==2 and struct.unpack_from("<H",ih,18)[0]==62,"actual executable")
  d=zlib.decompressobj();pr=d.decompress(raw("machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib"),4176820)
  need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete proof one zlib EOF")
  match(pr,{"bytes":4176819,"sha256":"bde1a4e5b09a94ff9dcef6ac033f1b6636438d39a0350f007c13e93c5c270e04","git_blob_sha":"efcf7580f89331df6b96ce64becb962c347bdc82"},"whole proof")
  proof=parse(pr);bp(final["complete_machine_proof"]["compressed"],"machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib");match(pr,final["complete_machine_proof"]["decoded"])
  need(machine["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and machine["error"]is None and machine["units_decoded"]==64 and machine["imported_call_occurrences"]==27476 and same(machine["expected_source_counts"],MCOUNTS),"original machine counts")
  for k in("Core","full_PyTorch","hard_resource_qualification","whole_Owner_qualification","compiler_execution","linker_execution"):need(machine[k]is False,"original machine scope "+k)
  need(machine["full_SOURCE_admission"]is None,"SOURCE not inherited")
  for k in("all110_files_fully_read","all113_package_versions_rechecked","all14_limits_unchanged","all64_call_matrices_recomputed","all64_machine_frames_decoded","all65_products_fully_read","all_inputs_unchanged","complete_actual_header_HIA_model_replayed","original65_process_records_fully_verified","whole_stack_longest_path_recomputed"):need(machine[k]is True,"original complete flag "+k)
  for r in machine["watched_inputs"].values():ref(r)
  idx=J("machine-controls/result/CANONICAL_SOURCE_INDEX.json")
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(idx[group])==count,"complete source-index group")
   for r in idx[group].values():ref(r)
  need(same(proof["original_processes"],build["processes"])and same(proof["original_limits"],LIMITS)and len(proof["units"])==64,"full proof process/limit join")
  sums={"functions":0,"blocks":0,"instructions":0};imports=0
  for pu,u,b in zip(proof["units"],unit_rows,build["units"]):
   need(pu["name"]==u["name"],"ordered actual machine64")
   for k,suf in(("cold_source",".hepta"),("object",".o"),("stderr",".stderr")):bp(pu[k],"native/result/cold/"+u["name"]+suf)
   ref(pu["original_source"]);need(ident(pu["original_source"])==ident(u["source"]),"whole original/cold source")
   need(pu["decoded"]["source_sha256"]==u["source"]["sha256"]and pu["decoded"]["object_sha256"]==u["object"]["sha256"],"decoded machine inputs")
   for k in sums:need(pu["counts"][k]==b[k],"complete machine count");sums[k]+=pu["counts"][k]
   imports+=pu["imported_call_occurrences"];records=pu["decoded"]["records"]
   need(all(type(r["imported"])is bool for r in records),"typed record import flags")
   need(len(records)==pu["decoded"]["function_count"]<=LIMITS["functions"],"all declarations within original function cap")
   need(sum(r["imported"]is False for r in records)==b["functions"],"every defined machine function record")
   need(sum(r["imported"]is True for r in records)==len(pu["decoded"]["imports"]),"every imported machine declaration")
  need(same(sums,machine["whole_machine_counts"])and imports==27476,"complete64 census")
  stack=proof["complete_stack"];ss={k:v for k,v in stack.items()if k!="per_function_path_bytes"}
  need(same(ss,build["stack"])and same(ss,machine["stack"])and max(stack["per_function_path_bytes"].values())==stack["maximum_path_bytes"]==467648 and stack["required_stack_bytes"]==471744 and stack["reserved_helper_and_startup_bytes"]==4096 and stack["required_stack_bytes"]<=LIMITS["stack_bytes"],"whole original per-function stack/cap")
  header=J("machine-controls/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json");need(same(proof["complete_current_startup"],header)and bytes.fromhex(header["complete_header_hex"])==ih,"whole original header/proof/image")
  need(header["whole_actual_HIA_header_executed"]is True and header["all_original_error_guard_cleanup_bytes_checked"]is True and len(header["all44_typed_SSA_CFG"])==44 and header["actual_callee_identity_claimed"]is False and header["maximum_path_bytes"]==467648 and header["required_stack_bytes"]==471744,"actual44 HIAheader proof scope")
  ref(proof["executed_builder"]);ref(proof["original_inspector"])
  rel=J("machine-controls/result/COMPLETE_EXECUTED_BUILDER_RELATION.json");old=rel["before_complete_utf8"].encode();new=rel["after_complete_utf8"].encode()
  need(old==raw("source/package/source82/tools/current_runtime/build.py")and new==raw("source/package/tools/current_runtime/build.py"),"entire actual executed/source82 builder")
  match(old,rel["original"]);match(new,rel["derived"]);need(len(rel["edits"])==2 and{e["role"]for e in rel["edits"]}=={"compiler","linker"},"two fixed constants")
  cur=old
  for e in rel["edits"]:
   x,y=e["before_utf8"].encode(),e["after_utf8"].encode();need(old[e["offset"]:e["offset"]+len(x)]==x and cur.count(x)==1,"exact constant offset");cur=cur.replace(x,y,1)
  need(cur==new,"whole builder forward")
  for e in reversed(rel["edits"]):
   x,y=e["before_utf8"].encode(),e["after_utf8"].encode();need(cur.count(y)==1,"unique constant inverse");cur=cur.replace(y,x,1)
  need(cur==old and rel["forward_complete_bytes_equal"]is True and rel["reverse_complete_bytes_equal"]is True,"whole builder inverse")
  blocks=J("machine-controls/result/ORIGINAL_COMPUTATION_BLOCKS.json");need(same(blocks,proof["original_computation_blocks"])and len(blocks)==5,"all5 original algorithms")
  original=raw("machine-controls/ORIGINAL_MACHINE64_CONTROLLER.py")
  for b in blocks:match(original[b["offset"]:b["offset"]+b["bytes"]],b,"whole original block "+b["name"])
  summary={"decoded_proof":pin(pr),"units":unit_rows,"all65_processes":build["processes"],"machine_counts":sums,"imported_calls":imports,"stack":ss,"header":pins["machine-controls/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json"],"builder_relation":pins["machine-controls/result/COMPLETE_EXECUTED_BUILDER_RELATION.json"],"original_computation_blocks":blocks}
 need(physical(before)==physical(a.zip.lstat()),"whole ZIP stable through all reads")
 for p,b in snapshots.items():need(file(Path(p))==b,"final metadata entire reread")
 cpu=time.process_time()-c;wall=time.monotonic()-t;duration(cpu,90,"whole readonly CPU");duration(wall,120,"whole readonly wall")
 proofout={"schema":"heptatorch.integrated240d4341.complete-original-ci-independent-admission.v1","run_id":RUN,"head":HEAD,"attempt":1,"official_conclusion":"success","archive":zp,"all397_original_members":members,"all61_original_log_roles":roles["files"],"actual_source_native_machine_join":summary,"actual_original_source_processes":process_rows,"actual_original_cgroup_stages":stage_rows,"published_preparation_ledger":pin(prepraw),"source":RUNTIME,"profile":PROFILE,"image":IMAGE,"original14_limits":LIMITS,"archive_program_executed":False,"CI_retried":False,"original_64bit_ns_rewritten":False,"historical_physical_identity_inherited":False,"full_SOURCE_admission":None,"runtime_qualified":False,"full_PyTorch_rewrite_complete":False}
 proofraw=enc(proofout);write(a.output/"COMPLETE_ADMISSION.json",proofraw)
 report={"schema":proofout["schema"],"status":"PASS_ALL397_ORIGINAL_MEMBERS_61_LOG_ROLES_65_TERMINALS64_PROOF_AND_ACTUAL_CGROUP_JOIN","run_id":RUN,"head":HEAD,"archive":zp,"members":397,"decoded_bytes":130480266,"log_roles":61,"tool_processes":65,"compiled_objects":64,"machine_functions":sums["functions"],"imported_calls":imports,"source":RUNTIME,"image":IMAGE,"stack":ss,"actual_original_stage_resources":stage_rows,"complete_proof":pin(proofraw),"CPU_seconds":cpu,"wall_seconds":wall,"CI_or_native_or_VM_rerun":False,"full_SOURCE_admission":None,"runtime_qualified":False,"full_PyTorch_rewrite_complete":False}
 write(a.output/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
