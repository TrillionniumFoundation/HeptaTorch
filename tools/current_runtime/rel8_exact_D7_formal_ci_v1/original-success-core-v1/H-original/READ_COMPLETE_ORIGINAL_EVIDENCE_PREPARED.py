#!/usr/bin/env python3
"""Read one original successful CI artifact through an explicit new physical mapping.
Only fixed pure evidence-reader functions are reused. No archived program is run.
"""
import ast,codecs,hashlib,json,os,re,resource,signal,stat,struct,time,types,zipfile,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/home/qq/HeptaTorch-work/rel8-d7-formal-ci53261004416-r68-v1")
COMPLETE=ROOT/"complete"
CI_ROOT=Path("/home/runner/work/_temp/heptatorch-rel8-exact-D7-formal-v1-53261004416-1")
CI_REPO=Path("/home/runner/work/HeptaTorch/HeptaTorch")
HEAD="4603e51cd6aaf64b1676eccddef7760197c88fdb"
PREFIX="tools/current_runtime/rel8_exact_D7_formal_ci_v1"
SOURCE={"bytes":16237479,"sha256":"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"}
IMAGE={"bytes":16252928,"sha256":"a5c2d4018ceb57d1e6060016ac988d9660d273db755042afb3d48cea95890418"}
COMPILER={"bytes":729088,"sha256":"77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"}
COUNTS={"blocks":45335,"functions":4671,"instructions":215204,"units_planned":64}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
PROFILE={"bytes":86249,"sha256":"eb327ca30ddd0aa0b1949566884c7b95de7c2ba9588ace9cc7249893f6ea6468"}
OLD_NATIVE=Path("/workspace/library-files/heptatorch-execution-cp175/root-240d-recovery-v3/native-restored/originals")
ORIGINAL_ARTIFACT=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829")
AUTHORITY={"final":{"bytes":28472,"sha256":"7f5ed279daa88cb55f7320a0b531071262fb305d100ab9293416725311a25703","git_blob_sha":"347dbc31be5ff9ebda9331f1a2b506ed140616de"},"header":{"bytes":11855,"sha256":"1f19888a48e8a1373f0f004edf5eb8984c0a9c844247969825f278d06a691a2a","git_blob_sha":"69d901a5acd11e43e84e2be423018687c55bbd8e"}}
HELPERS=("decode_complete","bound_path","bootstrap","native","machine","machine_terminal","paired_census","audit_paired_records","paired")
OBS=[];POOL={};OPEN_ZIPS=[];CENSUS={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(x):return {k:x[k]for k in("bytes","sha256")}
def same(a,b,m):need(json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False),m)
def parse(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,"duplicate original JSON field");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite original JSON")))
def clean(p):
 need(p.is_absolute()and ".."not in p.parts and "\\"not in str(p),"canonical original absolute role")
 return p
def statid(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"ordinary current custody file")
 return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def raw_file(p):
 before=statid(p)
 with p.open("rb")as f:
  need(tuple(getattr(os.fstat(f.fileno()),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))==before,"same opened current file")
  b=f.read()
 need(statid(p)==before and len(b)==before[4],"stable entire current file EOF")
 return b
def add_pool(p,loc):
 POOL.setdefault((p["bytes"],p["sha256"]),[]).append((p,loc))
def read(p,want=None,watch=True):
 p=Path(p);logical=str(p)
 if p.is_relative_to(CI_ROOT):
  rel=p.relative_to(CI_ROOT).as_posix();need(rel in CENSUS,"original role in complete official archive: "+rel)
  path=COMPLETE/rel;b=raw_file(path);expected=CENSUS[rel];actual=pin(b)
  same(actual,{k:expected[k]for k in("bytes","sha256","git_blob_sha")},"entire original member "+rel)
 elif want is not None and (want["bytes"],want["sha256"])in POOL:
  options=POOL[(want["bytes"],want["sha256"])];selected=options[0];loc=selected[1]
  if loc[0]=="file":b=raw_file(Path(loc[1]))
  else:
   with OPEN_ZIPS[loc[1]].open(loc[2])as f:b=f.read()
  actual=pin(b);same(actual,selected[0],"whole independently indexed authority body")
 else:raise ValueError("unresolved complete original body: "+logical)
 if want is not None:
  for k in("bytes","sha256","git_blob_sha"):
   if k in want:need(actual[k]==want[k],"complete original role pin "+logical+" "+k)
 OBS.append({"original_logical_path":logical,"body":actual,"historical_physical_identity_inherited":False})
 return b,actual
def role(a,name):
 need(name=="machine_supervisor","only fixed passive role")
 b=read(CI_ROOT/"machine-controls/RUN_MACHINE_ONCE.py")[0]
 need(len(b)==4173 and hashlib.sha256(b).hexdigest()=="c4ee7e7f8b9ed0a333cde27a609f0b614307cc06f8777aec1da3b294d2ab1dd5","original full machine supervisor")
 return CI_ROOT/"machine-controls/RUN_MACHINE_ONCE.py",b
def fixed_helpers():
 raw=raw_file(ROOT/"FROZEN_CHECK_FINAL.py");same(pin(raw),AUTHORITY["final"],"fixed complete original final-reader authority")
 tree=ast.parse(raw);by={n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 need(all(k in by and isinstance(by[k],ast.FunctionDef)and not by[k].decorator_list for k in HELPERS),"all complete original passive helpers")
 selected=ast.Module(body=[by[k]for k in HELPERS],type_ignores=[])
 exec(compile(selected,"<fixed complete original passive evidence helpers>","exec",dont_inherit=True,optimize=0),globals())
 hdr=raw_file(ROOT/"FROZEN_HEADER_JOIN.py");same(pin(hdr),AUTHORITY["header"],"whole original header evidence reader")
 ht=ast.parse(hdr);need(all(isinstance(n,(ast.Expr,ast.Import,ast.Assign,ast.FunctionDef))for n in ht.body),"pure fixed header module structure")
 exec(compile(ht,"<fixed original pure header reader>","exec",dont_inherit=True,optimize=0),globals())
 return {"whole_final_authority":pin(raw),"whole_header_authority":pin(hdr),"entire_original_function_bodies":{k:pin(ast.get_source_segment(raw.decode(),by[k]).encode())for k in HELPERS},"original_main_executed":False,"HIA_model_executed":False}
def nested_authorities():
 expected={"bootstrap":(8312649,"25758d0b4eee1b7dee1e6bae730b7826170390ca25985a82aaa56f2617dddfda",181,39513732),"native":(16502752,"c2024434921075389ae55bf46bcdd2d929412b7df595bd497f36214194303c55",205,92159016),"release":(9429737,"dd227050de2b2e472d916b83110b8891bb470669fcffd693897ad7bcba15f62b",132,51100399),"tools":(391022,"ff166044d8da3e5afb2939bf17b848b7df720327f02b62d7dd7ca21ea0888ee4",5,1779904)}
 rows=[]
 for name,(size,sha,count,decoded)in expected.items():
  path=COMPLETE/"restore"/(name+".zip");b=raw_file(path);need(len(b)==size and hashlib.sha256(b).hexdigest()==sha,"full nested fixed archive");del b
  z=zipfile.ZipFile(path);zi=len(OPEN_ZIPS);OPEN_ZIPS.append(z);info=z.infolist()
  need(len(info)==count and len({i.filename for i in info})==count and sum(i.file_size for i in info)==decoded,"entire nested population")
  members=[]
  for i in info:
   q=PurePosixPath(i.filename);need(not q.is_absolute()and ".."not in q.parts and not i.is_dir()and q.as_posix()==i.filename and "\\"not in i.filename and "\0"not in i.filename,"ordinary whole nested member")
   need(i.compress_type in(0,8)and not(i.flag_bits&1)and not stat.S_ISLNK(i.external_attr>>16),"ordinary nested compression and file kind")
   h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(i.file_size).encode()+b"\0");n=0
   with z.open(i)as f:
    while b:=f.read(65536):n+=len(b);need(n<=i.file_size,"bounded nested stream");h.update(b);g.update(b)
   need(n==i.file_size,"full nested CRC and EOF")
   p={"bytes":n,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest()};add_pool(p,("zip",zi,i.filename));members.append({"path":i.filename,"CRC32":i.CRC,**p})
  rows.append({"archive":name,"count":count,"decoded_bytes":decoded,"members":members})
 return rows
def duration(v):
 if v.isdigit():return int(v)
 total=0;pos=0
 for m in re.finditer(r"([0-9]+)(us|ms|s|min|h|d)",v):
  need(not v[pos:m.start()].strip(),"duration separator");total+=int(m.group(1))*{"us":1,"ms":1000,"s":1000000,"min":60000000,"h":3600000000,"d":86400000000}[m.group(2)];pos=m.end()
 need(pos and not v[pos:].strip(),"whole duration");return total
def properties(record):
 d={}
 for line in record["stdout"].splitlines():
  if not line:continue
  k,sep,v=line.partition("=");need(sep and k not in d,"whole unique systemctl field");d[k]=v
 same(d,record["properties"],"entire raw systemctl response matches parsed record")
 return d
def service(stage,expected):
 base=CI_ROOT/("launch-"+stage);qb=read(base/"REQUEST.json")[0];tb=read(base/"TERMINAL.json")[0];q,t=parse(qb),parse(tb)
 sb=read(CI_ROOT/stage/"CI_STAGE_REPORT.json")[0];s=parse(sb);same(pin(sb),expected["actual_service"],"original stage body")
 unit="heptatorch-rel8v2-D7-"+stage+"-53261004416-1";description="HeptaTorch rel8-v2 exact D7 "+stage+" 53261004416/1 "+HEAD
 need(q["stage"]==t["stage"]==s["stage"]==stage and q["unit"]==t["unit"]==s["unit"]==unit and q["head"]==t["head"]==s["head"]==HEAD and q["run_id"]==t["run_id"]==s["run_id"]=="53261004416"and q["attempt"]==t["attempt"]==s["attempt"]==1,"entire original run roles")
 need(type(q["uid"])is int and type(q["gid"])is int and q["uid"]>=0 and q["gid"]>=0,"recorded original uid/gid")
 argv=["sudo","-n","systemd-run","--unit="+unit,"--description="+description,"--service-type=exec","--wait","--pipe","--collect","--quiet","--property=MemoryMax=4294967296","--property=MemoryAccounting=yes","--property=RuntimeMaxSec=600s","--property=TimeoutStopSec=5s","--property=KillMode=control-group","--property=LimitCPU=infinity","--property=Nice="+str(0 if stage=="native"else 19),"--property=User="+str(q["uid"]),"--property=Group="+str(q["gid"]),"--property=WorkingDirectory="+str(CI_REPO),"/usr/bin/python3","-I","-S","-B",str(CI_REPO/PREFIX/"RUN_STAGE.py"),"--repo",str(CI_REPO),"--root",str(CI_ROOT),"--manifest-bytes","69557","--manifest-sha256","57e8a3fae89fef9fe13fc76794d689be1eb86fa90ec3fa1bc2991c5aa3d78bc8","--head",HEAD,"--stage",stage,"--unit",unit,"--run-id","53261004416","--attempt","1"]
 same(q["argv"],argv,"whole exact recorded systemd argv")
 need(q["stage_RuntimeMax_seconds"]==600 and q["launcher_wait_seconds"]==660 and q["stage_MemoryMax_bytes"]==4294967296 and q["stage_CPU_limit"]=="infinity"and q["stage_nice"]==(0 if stage=="native"else 19)and q["native_per_tool_seconds"]==(60 if stage=="bootstrap"else 120),"original full resource request")
 same(t["request"],short(pin(qb)),"whole launch request pin")
 need(t["status"]=="PASS_EXACT_SERVICE_WAIT_AND_BOTH_STREAMS"and t["systemd_run_exit_code"]==0 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["timed_out"]is False and t["actual_live_properties_verified"]is True and t["elapsed_seconds"]<=660,"actual original terminal")
 before=parse(read(base/"MANAGER_BEFORE.json")[0]);live=parse(read(base/"MANAGER_LIVE.json")[0]);after=parse(read(base/"MANAGER_AFTER.json")[0]);bp=properties(before);p=properties(live);ap=properties(after)
 need(bp["Id"]==unit+".service"and bp["LoadState"]=="not-found"and bp.get("MainPID","0")=="0"and bp.get("ActiveState","inactive")=="inactive","actual prelaunch absent")
 need(set(p)=={"Id","LoadState","ActiveState","SubState","Description","InvocationID","MainPID","ControlGroup","Type","User","Group","WorkingDirectory","MemoryAccounting","MemoryMax","RuntimeMaxUSec","TimeoutStopUSec","KillMode","LimitCPU","LimitCPUSoft","Nice","Result"}and live["returncode"]==0 and not live["stderr"],"entire live service properties")
 need(p["Id"]==unit+".service"and p["Description"]==description and p["LoadState"]=="loaded"and p["ActiveState"]in("active","activating")and p["Type"]=="exec"and p["User"]==str(q["uid"])and p["Group"]==str(q["gid"])and p["WorkingDirectory"]==str(CI_REPO),"original service identity and recorded credentials")
 need(re.fullmatch("[0-9a-f]{32}",p["InvocationID"])and int(p["MainPID"])>0 and p["InvocationID"]==t["live_invocation"]and int(p["MainPID"])==t["live_PID"],"same original live invocation")
 need(p["MemoryMax"]=="4294967296"and p["MemoryAccounting"]=="yes"and duration(p["RuntimeMaxUSec"])==600000000 and duration(p["TimeoutStopUSec"])==5000000 and p["KillMode"]=="control-group"and p["LimitCPU"]==p["LimitCPUSoft"]=="infinity"and p["Nice"]==str(0 if stage=="native"else 19),"all original real service budgets")
 need(ap["Id"]==unit+".service"and ap.get("MainPID","0")=="0","same ended original service")
 if ap["LoadState"]=="not-found":need(ap.get("ActiveState","inactive")=="inactive"and t["final_unit_state"]=="observed-not-found-after-wait","collected original service")
 else:need(after["returncode"]==0 and ap["InvocationID"]==p["InvocationID"]and ap["Description"]==description and ap["ActiveState"]in("inactive","failed")and ap["Result"]=="success"and t["final_unit_state"]=="same-invocation-inactive","same original completed invocation")
 for side in("before","after"):
  cg=parse(read(CI_ROOT/stage/("CGROUP_"+side.upper()+".json"))[0]);same(cg,s["actual_cgroup_"+side],"whole original cgroup observation")
  need(cg["pid"]==int(p["MainPID"])and cg["root"]=="/sys/fs/cgroup"+p["ControlGroup"]and cg["proc_self_cgroup"]=="0::"+p["ControlGroup"]+"\n","manager and actual process/cgroup join")
  raw=cg["raw_values"];need(raw["memory.max"]=="4294967296\n"and int(raw["memory.peak"])<=4294967296 and int(raw["memory.current"])<=int(raw["memory.peak"]),"actual aggregate cap")
  events={k:int(v)for k,v in(line.split()for line in raw["memory.events"].splitlines())};same(events,cg["events"],"entire original memory events")
  need(events.get("oom")==events.get("oom_kill")==events.get("oom_group_kill")==0 and int(p["MainPID"])in[int(x)for x in raw["cgroup.procs"].split()],"no original OOM and original process member")
 need(s["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"and s["aggregate_MemoryMax_verified"]is True and s["all_final_inputs_unchanged"]is True and s["exit_code"]==0 and s["elapsed_seconds"]<=600,"whole stage success and actual budget")
 same(s["original14_limits"],LIMITS,"all original14 unchanged")
 need(s["full_PyTorch"]is False and s["runtime_qualified"]is False and s["native_application_executed"]is False,"no unrelated qualification")
 out=read(base/"stdout",t["stdout"])[0];err=read(base/"stderr",t["stderr"])[0];need(not err and out,"both complete original pipes")
 last=parse(out.splitlines()[-1]);need(last["stage"]==stage and last["status"]==s["status"],"actual pipe stage result");same(last["report"],pin(sb),"entire stage report bound to actual pipe")
 result={"request":pin(qb),"terminal":pin(tb),"stdout":pin(out),"stderr":pin(err),"actual_invocation":p["InvocationID"],"actual_main_PID":int(p["MainPID"])};same(result,expected["launch"],"entire original final service join")
 return {"stage":stage,"actual_CPU_seconds":s["actual_CPU_seconds"],"elapsed_seconds":s["elapsed_seconds"],"recorded_memory_peak":int(s["actual_cgroup_after"]["raw_values"]["memory.peak"]),"original_service":result}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(120)
 start,cpu=time.monotonic(),time.process_time();census=parse(raw_file(ROOT/"COMPLETE_ARTIFACT_READBACK.json"))
 need(census["status"]=="PASS_WHOLE_ZIP_AND_ALL636_ORIGINAL_MEMBERS"and census["file_count"]==636 and census["decoded_bytes"]==295824187 and census["archive"]["bytes"]==106689933 and census["archive"]["sha256"]=="cad100c89f97b789254d1074ea854b99122c1096197500aae6898e7e2d11496b","whole original official ZIP")
 need(census["every_member_CRC_SHA_GitSHA_single_DEFLATE_EOF_and_archive_mode_checked"]is True,"whole independent ZIP admission")
 for row in census["files"]:
  need(row["path"]not in CENSUS,"unique official original member");CENSUS[row["path"]]=row;add_pool({k:row[k]for k in("bytes","sha256","git_blob_sha")},("file",str(COMPLETE/row["path"])))
 nested=nested_authorities();authority=fixed_helpers()
 fr=read(CI_ROOT/"final/REPORT.json")[0];f=parse(fr)
 need(f["status"]=="PASS_COMPLETE_NEW_BOOTSTRAP17_NATIVE65_MACHINE64_PAIRED_AND_ACTUAL_CGROUPS"and f["head"]==HEAD and f["run_id"]=="53261004416"and f["attempt"]==1,"same original successful formal run")
 for name,want in(("source",SOURCE),("profile",PROFILE),("new_compiler",COMPILER),("new_image",IMAGE),("source_counts",COUNTS),("all14_original_caps",LIMITS)):same(f[name],want,"fixed final role "+name)
 need(all(f[k]is False for k in("old_original_reports_rewritten","old_actual_invocations_reused","applications_executed","SOURCE_Core_admission","whole_PyTorch_qualification","runtime_default_promoted"))and f["all_physical_inputs_rechecked"]is True,"original scope unchanged")
 reports={};services=[]
 for stage in("bootstrap","native","machine","paired"):
  services.append(service(stage,f["stage_reports"][stage]));path=CI_ROOT/("machine-controls/result/REPORT.json"if stage=="machine"else stage+"/result/REPORT.json")
  reports[stage]=parse(read(path,f["stage_reports"][stage]["original_report"])[0])
 a=types.SimpleNamespace(root=CI_ROOT);boots=bootstrap(a,reports["bootstrap"]);n=native(a,reports["native"]);m=machine(a,reports["machine"],n);p=paired(a,reports["paired"],m)
 for actual,key in((boots,"all17_original_processes"),(n,"all65_original_processes_and_products"),(m,"complete_machine_proof"),(p,"complete_paired_proof")):same(actual,f[key],"entire reconstructed original final subtree "+key)
 same(parse(read(CI_ROOT/"source/SOURCE_CHECK_REPORT.json")[0]),f["whole_source_gate"],"whole original SOURCE report")
 need(f["whole_source_gate"]["all113_bytes_and_versions_rechecked"]is True and f["actual348_binding"]["all348_checked"]is True,"all original fixed source and recovery roles")
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=90 and elapsed<=120,"bounded full artifact readback")
 report={"schema":"heptatorch.rel8-formal53261004416.complete-original-evidence-readback.v1","status":"PASS_ALL_ORIGINAL17_65_64_128_SERVICE_AND_PROOF_RECORDS","head":HEAD,"run_id":53261004416,"attempt":1,"original_final_report":pin(fr),"archive":census["archive"],"all636_original_members":636,"nested_complete_archives":nested,"fixed_pure_evidence_reader_authority":authority,"services":services,"original_processes17":17,"original_processes65":65,"complete_paired_records":p["complete_record_audit"],"complete_paired_counts":p["counts"],"whole_machine_proof":m["decoded"],"whole_paired_proof":p["decoded"],"complete_header_join":p["complete_header_evidence_join"],"all_read_original_logical_to_new_body_bindings":OBS,"new_physical_custody_root":str(ROOT),"old_local7439_pass_reassigned":False,"old_physical_identity_inherited":False,"native_or_model_or_compiler_or_CI_reexecuted":False,"SOURCE_Core_admission":False,"default_runtime_promoted":False,"whole_PyTorch_qualification":False,"CPU_seconds":used,"elapsed_seconds":elapsed,"limits":{"CPU_seconds":90,"wall_seconds":120,"AS_bytes":2147483648}}
 out=ROOT/"INDEPENDENT_COMPLETE_ADMISSION.json";need(not out.exists(),"new complete readback report");out.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n");signal.alarm(0)
 print(json.dumps({"status":report["status"],"report":pin(raw_file(out)),"CPU_seconds":used,"wall_seconds":elapsed,"read_bindings":len(OBS)},sort_keys=True))
if __name__=="__main__":main()
