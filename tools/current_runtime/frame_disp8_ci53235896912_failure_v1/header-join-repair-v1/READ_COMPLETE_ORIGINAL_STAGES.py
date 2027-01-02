"""Read-only historical admission of one complete original CI artifact.
Original service records retain their old paths, user IDs and nanoseconds.
Current artifact files have separately observed new local identities.
No process, service, compiler, linker, HIA VM or application is launched here.
"""
import ast,base64,hashlib,json,os,re,resource,signal,stat,struct,sys,time,types
from pathlib import Path,PurePosixPath
BASE=Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53235896912-original-v1")
CORPUS=Path("/dev/shm/heptatorch-disp8-ci53235896912-original-v1/complete")
OLD_ROOT=Path("/home/runner/work/_temp/heptatorch-disp8-e157-formal-v2-53235896912-1")
OLD_REPO=Path("/home/runner/work/HeptaTorch/HeptaTorch")
PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v2"
HEAD="77df86e873204fe73f5d34f0abe52e79dae63c5f"
RUN="53235896912"
OUT=BASE/"header-join-repair-v1/complete-readonly-admission-v1"
PINS={
 "basis/COMMON.py":(11419,"53d536dcb0587f12de36d97033697b7c553fcccf56cb0d664c2f472c4104f566"),
 "basis/CHECK_FINAL.py":(17318,"6dd8a6ad369baa4bc0455ab3244c1edc648713c7ace33a5276f2021889fdf6b3"),
 "basis/LAUNCH_STAGE.py":(9360,"c2774d4cfb3ffb17f3cc0a08732636641af54dd363e3fb5ed8a7ebf253f52edd"),
 "basis/CHECKOUT_INPUTS.json":(65463,"3ac0330a90d7d20ee94247b392b98b2d31c131f79882b72ecc8d0e6aff6c5f49"),
 "header-join-repair-v1/corrected-final-base-v1/CHECK_FINAL.py":(18909,"a1177b5ccfcac08ce6df8e4fe6f165edc2707e2fbe27ba84ee296b72d1235fdf"),
 "header-join-repair-v1/corrected-final-base-v1/HEADER_JOIN.py":(11855,"1f19888a48e8a1373f0f004edf5eb8984c0a9c844247969825f278d06a691a2a"),
 "COMPLETE_ARTIFACT_READBACK.json":(367377,"c4da60fb016fcbbbd3eb4eebd195663ed70260ab48422754891bb4ca51d164ea"),
 "RUN_FINAL.json":(13753,"015c01660c9775f3b79cf88ddfbc6fa349546b559d87c6119e8f84fc0bbc6248"),
 "JOBS_FINAL.json":(5033,"e7345ecd9c3ed05df3219cdd1bd4e7ff5a4f60d3702133323be22efb7b0379d9"),
 "ARTIFACTS_FINAL.json":(796,"41917e2173852efb8a39d90db54a59d607aeae8d586cb6679b118a9fa077509d"),
 "JOB_LOG.txt":(91401,"9eb0eb7e1b4ffa40e9dc277828e7a74e160589ea3f317fb041f4918724e098a9")}
WATCH={};MAPPINGS={};CENSUS={};MANIFEST={};UID=None;GID=None
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 def bad(x):raise ValueError("nonfinite JSON")
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def same(a,b,m):need(enc(a)==enc(b),m)
def version(s):return [getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]
def physical(p,w=None):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"current ordinary local artifact path")
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
 with os.fdopen(fd,"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size<=67108864,"bounded current artifact member")
  b=f.read(s.st_size+1);need(len(b)==s.st_size and f.read(1)==b"","entire current file EOF")
  need(version(s)==version(os.fstat(f.fileno()))==version(p.lstat()),"same current identity through EOF")
 h=pin(b)
 if w:
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(h[k]==w[k],"full current member "+k+" "+str(p))
 row={"path":str(p),**h,"physical":version(s)}
 if str(p)in WATCH:same(WATCH[str(p)],row,"same current artifact identity")
 WATCH[str(p)]=row;return b,row
def local(name):
 n,sha=PINS[name];return physical(BASE/name,{"bytes":n,"sha256":sha})[0]
def mapped_read(p,expected=None,watch=True,cap=67108864):
 p=Path(p);s=str(p);need(p.is_absolute()and p.as_posix()==s and ".."not in p.parts,"exact recorded logical path")
 if p.is_relative_to(OLD_ROOT):
  name=p.relative_to(OLD_ROOT).as_posix();need(name in CENSUS,"recorded current-run member in full archive");dest=CORPUS/name;wanted=CENSUS[name]
 elif p.is_relative_to(OLD_REPO):
  name=p.relative_to(OLD_REPO).as_posix();need(name.startswith(PREFIX+"/"),"fixed original checkout control");leaf=name[len(PREFIX)+1:];need(leaf in("COMMON.py","CHECK_FINAL.py","LAUNCH_STAGE.py","CHECKOUT_INPUTS.json"),"known pure historical control")
  dest=BASE/"basis"/leaf
  wanted={"bytes":PINS["basis/"+leaf][0],"sha256":PINS["basis/"+leaf][1]}
  if leaf!="CHECKOUT_INPUTS.json":same({k:wanted[k]for k in wanted},{k:MANIFEST[name][k]for k in wanted},"fixed complete actual checkout role")
 elif s=="/workspace/library-files/heptatorch-execution-cp175/source/adam-lowp-rankn-e157e693-native65-machine64-v1/nativee157e693-lowp-adam-rankn-local-v1/cold/heptatorch":
  name="restore/e157/restored/actual/nativee157e693-lowp-adam-rankn-local-v1/cold/heptatorch";dest=CORPUS/name;wanted=CENSUS[name]
 else:
  allowed="/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/toolchain/build/sources/"
  need(s in {allowed+n for n in("parent-linker.hepta","candidate-linker.hepta","page_stack_source.py")} and expected is not None,"only frozen canonical linker-source content aliases")
  matches=sorted(n for n,r in CENSUS.items()if r["bytes"]==expected["bytes"]and r["sha256"]==expected["sha256"])
  need(matches,"complete original canonical authority body in archive");name=matches[0];dest=CORPUS/name;wanted=CENSUS[name]
 b,row=physical(dest,wanted)
 if expected:
  for k in("bytes","sha256","git_blob_sha"):
   if k in expected:need(pin(b)[k]==expected[k],"whole historical content binding "+s+" "+k)
 MAPPINGS[s]={"recorded_original_path":s,"new_artifact_file":str(dest),"content":pin(b),"old_physical_identity_claimed_for_new_file":False}
 return b,row
def module_final(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);m.__name__=name;sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 m.read=mapped_read;return m
def launcher_module(raw,path,name):
 need(name=="_disp8_final_launcher","only original pure launch data predicates")
 same(pin(raw),pin(local("basis/LAUNCH_STAGE.py")),"entire original launcher source")
 a=ast.parse(raw);keep=[]
 required={"duration_us","unit_name","description","command","validate_live","validate_dead"}
 for n in a.body:
  if isinstance(n,ast.FunctionDef)and n.name in required:keep.append(n)
  if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="PROPERTIES"for t in n.targets):keep.append(n)
 need({n.name for n in keep if isinstance(n,ast.FunctionDef)}==required,"all original pure launcher predicates")
 m=types.ModuleType(name);m.__dict__.update(need=need,re=re,PurePosixPath=PurePosixPath,PREFIX=PREFIX,os=types.SimpleNamespace(getuid=lambda:UID,getgid=lambda:GID))
 exec(compile(ast.Module(body=keep,type_ignores=[]),str(path),"exec"),m.__dict__);return m
def put(p,x):
 b=x if type(x)is bytes else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole new admission output")
 need(p.read_bytes()==b,"whole output inverse");return pin(b)
def ast_functions(raw):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def main():
 global CENSUS,MANIFEST,UID,GID
 need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==19,"original final90CPU120wall2GiB readonly limits")
 signal.alarm(120);start=time.monotonic();cpu=time.process_time();OUT.mkdir(exist_ok=False)
 census=parse(local("COMPLETE_ARTIFACT_READBACK.json"));need(census["file_count"]==987 and census["decoded_bytes"]==421591922,"whole fixed archive population")
 CENSUS={r["path"]:r for r in census["files"]};need(len(CENSUS)==987,"unique complete archived members")
 # Every original archive member is read. Only data-predicate functions below execute.
 for name,w in CENSUS.items():physical(CORPUS/name,w)
 run=parse(local("RUN_FINAL.json"));jobs=parse(local("JOBS_FINAL.json"));art=parse(local("ARTIFACTS_FINAL.json"))
 need(run["id"]==53235896912 and run["run_attempt"]==1 and run["head_sha"]==HEAD and run["status"]=="completed"and run["conclusion"]=="failure","original failed run retained")
 need(jobs["total_count"]==1 and len(jobs["jobs"])==1,"whole original job population")
 job=jobs["jobs"][0];need(job["id"]==164859706239 and job["conclusion"]=="failure","same failed job")
 steps={x["number"]:x for x in job["steps"]};need(all(steps[i]["conclusion"]=="success"for i in range(1,16))and steps[16]["conclusion"]=="failure"and steps[17]["conclusion"]==steps[18]["conclusion"]=="success","exact original success prefix, failed final join, successful log/artifact")
 need(art["total_count"]==1 and len(art["artifacts"])==1,"whole original artifact metadata");aa=art["artifacts"][0]
 need(aa["id"]==18441150107 and aa["size_in_bytes"]==127738468 and aa["digest"]=="sha256:c7e42776790ce8b244fb133eb073ab37c25b18bd13dee50e18bbfc17456ce7a6"and aa["workflow_run"]["id"]==53235896912 and aa["workflow_run"]["head_sha"]==HEAD,"official exact archive identity")
 records=[]
 for line in local("JOB_LOG.txt").decode().splitlines():
  marker="HEPTATORCH_DISP8_OBSERVED "
  if marker not in line:continue
  rec=parse(line.split(marker,1)[1]);need(rec["head"]==HEAD and rec["run_id"]==RUN and rec["attempt"]==1,"exact whole original log role")
  b=base64.b64decode(rec["complete_original_base64"],validate=True);need(base64.b64encode(b).decode()==rec["complete_original_base64"],"canonical complete original log transport")
  same(pin(b),rec["content"],"whole original log bytes");need(mapped_read(OLD_ROOT/rec["name"],rec["content"])[0]==b,"entire log original equals complete artifact member");records.append({"name":rec["name"],"content":pin(b),"status":rec["status"]})
 need(len(records)==len({r["name"]for r in records})==16,"all16 complete log original records")
 man=local("basis/CHECKOUT_INPUTS.json");MANIFEST={r["path"]:r for r in parse(man)["files"]};need(len(MANIFEST)==217,"all original217 fixed checkout roles")
 oldraw=local("basis/CHECK_FINAL.py");newraw=local("header-join-repair-v1/corrected-final-base-v1/CHECK_FINAL.py");local("basis/COMMON.py");local("header-join-repair-v1/corrected-final-base-v1/HEADER_JOIN.py")
 oldast,newast=ast_functions(oldraw),ast_functions(newraw);need(set(oldast)==set(newast),"same entire original final function population")
 need({k for k in oldast if oldast[k]!=newast[k]}=={"machine","paired","main"},"only the three explicit header-join wiring functions changed")
 old=module_final(BASE/"basis/CHECK_FINAL.py",oldraw,"_original_final_data_functions")
 new=module_final(BASE/"header-join-repair-v1/corrected-final-base-v1/CHECK_FINAL.py",newraw,"_corrected_final_data_functions")
 for m in(old,new):m.module=launcher_module
 a=types.SimpleNamespace(repo=OLD_REPO,root=OLD_ROOT,manifest_bytes=len(man),manifest_sha256=hashlib.sha256(man).hexdigest(),head=HEAD,run_id=RUN,attempt="1")
 ordinary=[]
 for file,name,budget,status in(("RESTORE_INPUTS.py","restore-process",(60,90,536870912),"PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113"),("CHECK_SOURCE.py","source-process",(10,15,268435456),"PASS_EXACT_CURRENT113_SOURCE")):
  ordinary.append(new.preceding_process(a,name,new.common_argv(a,file),*budget,status))
 sg=parse(mapped_read(OLD_ROOT/"source/SOURCE_CHECK_REPORT.json")[0]);need(sg["head"]==HEAD and sg["all113_bytes_and_versions_rechecked"]is True,"same original whole113 source gate")
 reports={};stages={};uids=set()
 for stage in("bootstrap","native","machine","paired"):
  q=parse(mapped_read(OLD_ROOT/("launch-"+stage)/"REQUEST.json")[0]);UID=q["uid"];GID=q["gid"];need(type(UID)is int and type(GID)is int and UID>=0 and GID>=0,"recorded original user")
  uids.add((UID,GID));proxy=types.SimpleNamespace(path=os.path,getuid=lambda:UID,getgid=lambda:GID)
  for m in(old,new):m.os=proxy
  sr,_=new.prior_stage(a,stage,RUN,"1");srraw=mapped_read(OLD_ROOT/stage/"CI_STAGE_REPORT.json")[0]
  expected=OLD_ROOT/("machine-controls"if stage=="machine"else stage)/"result/REPORT.json";need(sr["original_report_path"]==str(expected),"whole original report role")
  rawreport=mapped_read(expected,sr["original_report"])[0];reports[stage]=parse(rawreport)
  launch=new.launch(a,stage,sr,srraw)
  for side in("actual_cgroup_before","actual_cgroup_after"):
   cg=sr[side];need(cg["raw_values"]["memory.max"].strip()=="4294967296"and cg["raw_values"]["cpu.max"].split()[0]=="max","recorded exact aggregate caps")
   need(cg["proc_self_cgroup"]=="0::"+cg["root"].removeprefix("/sys/fs/cgroup")+"\n"and [int(v)for v in cg["raw_values"]["cgroup.procs"].split()]==[cg["pid"]],"recorded original PID and cgroup role")
  stages[stage]={"actual_stage_report":pin(srraw),"original_report":pin(rawreport),"whole_original_launcher_predicates":launch,"recorded_original_UID":UID,"recorded_original_GID":GID}
 need(len(uids)==1,"same recorded actual service user across four stages")
 boots=new.bootstrap(a,reports["bootstrap"]);native=new.native(a,reports["native"]);machine=new.machine(a,reports["machine"],native)
 try:old.paired(a,reports["paired"])
 except ValueError as e:need(str(e)=="entire original startup relation","same precise original final refusal");old_rejection=str(e)
 else:raise AssertionError("original final header predicate must remain rejected")
 paired=new.paired(a,reports["paired"],machine)
 qb=mapped_read(OLD_ROOT/"final-process/REQUEST.json")[0];tb=mapped_read(OLD_ROOT/"final-process/TERMINAL.json")[0];q=parse(qb);t=parse(tb)
 same(q["argv"],new.common_argv(a,"CHECK_FINAL.py")+["--run-id",RUN,"--attempt","1"],"actual original failed final argv")
 need(q["cpu_seconds"]==90 and q["wall_seconds"]==120 and q["RLIMIT_AS_bytes"]==2147483648 and q["nice"]==19,"original failed final budget")
 same(t["request"],{"bytes":len(qb),"sha256":hashlib.sha256(qb).hexdigest()},"original failed final request pin")
 need(t["status"]=="FAIL"and t["exit_code"]==1 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["timed_out"]is False and t["actual_resources_pass"]is True,"unaltered original final actual failure terminal")
 sout=mapped_read(OLD_ROOT/"final-process/stdout",t["stdout"])[0];serr=mapped_read(OLD_ROOT/"final-process/stderr",t["stderr"])[0];need(sout==b""and len(serr)==1420 and hashlib.sha256(serr).hexdigest()=="ee2b14aebe15cdd7f0fc849e1a69ad2cdf4edd5293e57e5a1b645fdcd56d05cc","whole actual failure streams")
 for p,row in list(WATCH.items()):
  physical(Path(p),row);same(WATCH[p],row,"every current immutable archive file rechecked")
 proof={"all17_original_processes":boots,"all65_original_processes_and_products":native,"complete_machine_proof":machine,"complete_paired_proof":paired,"all_original_service_launches":stages,"all_original_log_records":records,"original_final_refusal":old_rejection,"original_final_terminal":pin(tb),"original_final_stderr":pin(serr),"actual_current_file_bindings":list(WATCH.values()),"explicit_historical_to_current_content_mapping":list(MAPPINGS.values())}
 pp=put(OUT/"COMPLETE_READONLY_STAGE_JOIN_PROOF.json",proof)
 r={"schema":"heptatorch.disp8-ci53235896912.complete-readonly-historical-stage-admission.v1","status":"PASS_COMPLETE_ORIGINAL_ARTIFACT_STAGES_AND_CORRECTED_HEADER_EVIDENCE_JOIN","original_run":53235896912,"original_attempt":1,"original_head":HEAD,"original_official_conclusion":"failure","original_final_checker_result":"failure","original_final_refusal_reproduced_by_readonly_data_predicate":old_rejection,"complete_original987_files_read_and_rechecked":True,"all17_original_processes":len(boots),"all65_original_processes":len(native["all64"])+1,"all64_machine_units":True,"paired_proof_lines":paired["decoded"]["lines"],"all_original_four_service_snapshots_bound":True,"recorded_service_user_used_only_for_historical_data_predicates":True,"current_local_kernel_or_cgroup_qualification_claimed":False,"new_files_inherit_old_physical_identity":False,"complete_proof":pp,"original_final_source":pin(oldraw),"corrected_final_source":pin(newraw),"native_compiler_linker_VM_or_service_reexecuted":False,"HIA_model_reexecuted":False,"whole_PyTorch_qualification":False,"SOURCE_Core_qualification":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":90,"wall_seconds":120,"AS_bytes":2147483648,"nice":19}}
 need(r["CPU_seconds"]<=90 and r["wall_seconds"]<=120,"complete original final resource limits");rp=put(OUT/"REPORT.json",r);signal.alarm(0);print(json.dumps({"status":r["status"],"report":rp,"proof":pp,"CPU_seconds":r["CPU_seconds"],"wall_seconds":r["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
