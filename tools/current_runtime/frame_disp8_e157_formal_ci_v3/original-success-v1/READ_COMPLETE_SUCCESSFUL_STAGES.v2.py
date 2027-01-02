"""Read-only historical admission of one complete original CI artifact.
Original service records retain their old paths, user IDs and nanoseconds.
Current artifact files have separately observed new local identities.
No process, service, compiler, linker, HIA VM or application is launched here.
"""
import ast,base64,hashlib,json,os,re,resource,signal,stat,struct,sys,time,types
from pathlib import Path,PurePosixPath
BASE=Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53240657605-original-v1")
CORPUS=Path("/dev/shm/heptatorch-ci53240657605-original-recovery-v1/complete-stream-v2")
OLD_ROOT=Path("/home/runner/work/_temp/heptatorch-disp8-e157-formal-v3-53240657605-1")
OLD_REPO=Path("/home/runner/work/HeptaTorch/HeptaTorch")
PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v3"
HEAD="7f73f94e8989ed081ece885e02e396116608bbe8"
RUN="53240657605"
OUT=BASE/"complete-readonly-admission-v2"
PINS={'basis/COMMON.py': (11419, '3f467f1926ae802b4dd9ee14a884a1c5a27eeb017a39b3f72638652082cee76f'), 'basis/CHECK_FINAL.py': (18909, '38985e555dc17f4d5ff36b40cb7b20f9aeb2746d9fd5dac00a960377270bb94c'), 'basis/HEADER_JOIN.py': (11855, '1f19888a48e8a1373f0f004edf5eb8984c0a9c844247969825f278d06a691a2a'), 'basis/LAUNCH_STAGE.py': (9360, 'fc578355752b8563a6b624d482d95541b34e722ea6d4bfcd1360a4dc8b445e6c'), 'basis/CHECKOUT_INPUTS.json': (65731, '1609b9fd64161a9b7704a84fcb4c8b4727f89513ed75f60ced02b3fffdfdf0e7'), 'basis/EXISTING_INPUTS.json': (102772, 'dec439c5a8462bd20cdac4878de8fe41e6d245e64500b0154802fcdf02e7a693'), 'basis/EMIT_RESULT_LOG.py': (1901, 'a5d9154eb094745cd8017002860be939bcc2d96aff2281f437d8daae52fa9201'), 'RUN_FINAL.json': (13762, '7eced11fa6d9adc624053754cc95ac4a87990fc82009872ea1b106a326ebf570'), 'JOBS_FINAL.json': (5033, '44eb735ea90b5a9e33a7c68dc6ec56b39670e356e5d1154fba53836513390271'), 'ARTIFACTS_FINAL.json': (796, 'f16521a6043e8589e05527c3725b5b6c0227dfc0695fa9cdfac0acdc06da490d'), 'JOB_LOG.txt': (90663, '70ebb206b5d96319c8556a8f422cd98e15aef8012f544ed1192d84613ec4810b'), 'COMPLETE_ARTIFACT_READBACK_STREAM.v2.json': (367805, '272ef27795661b41ab8ebcf52a90cc3daa21ffb95a1fe5fcbdd385f351a7a1da')}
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
 census=parse(local("COMPLETE_ARTIFACT_READBACK_STREAM.v2.json"))
 need(census["status"]=="PASS_WHOLE_ZIP_AND_ALL988_ORIGINAL_MEMBERS"and census["file_count"]==988 and census["decoded_bytes"]==421874663,"whole fixed successful archive population")
 need(census["actual_head"]==HEAD and census["run_id"]==int(RUN)and census["artifact_id"]==18442765899 and census["attempt"]==1 and census["actual_workflow_status"]=="SUCCESS","exact original successful archive identity")
 need(census["every_member_CRC_SHA_GitSHA_single_DEFLATE_EOF_and_archive_mode_checked"]is True and census["compiler_or_native_or_VM_reexecuted"]is False,"complete original stream readback scope")
 CENSUS={r["path"]:r for r in census["files"]};need(len(CENSUS)==988,"unique complete archived members")
 actual={p.relative_to(CORPUS).as_posix()for p in CORPUS.rglob("*")if p.is_file()or p.is_symlink()}
 need(actual==set(CENSUS),"entire actual988 population without extra files")
 for name,w in CENSUS.items():
  q=PurePosixPath(name);need(q.as_posix()==name and not q.is_absolute()and ".."not in q.parts and "\\"not in name and "\0"not in name,"canonical complete original member path")
  _,v=physical(CORPUS/name,w);need(stat.S_IMODE(v["physical"][2])==stat.S_IMODE(w["external_attributes"]>>16),"exact original archived mode")
 run=parse(local("RUN_FINAL.json"));jobs=parse(local("JOBS_FINAL.json"));art=parse(local("ARTIFACTS_FINAL.json"))
 need(run["id"]==int(RUN)and run["run_attempt"]==1 and run["head_sha"]==HEAD and run["status"]=="completed"and run["conclusion"]=="success","original successful first-attempt run")
 need(jobs["total_count"]==1 and len(jobs["jobs"])==1,"whole original job population")
 job=jobs["jobs"][0];need(job["id"]==164874916250 and job["conclusion"]=="success"and job["status"]=="completed","same successful original job")
 steps={x["number"]:x for x in job["steps"]};need(set(steps)==set(range(1,19))|{36,37}and all(x["conclusion"]=="success"for x in steps.values()),"every original workflow and post step succeeded")
 need(art["total_count"]==1 and len(art["artifacts"])==1,"whole original artifact metadata");aa=art["artifacts"][0]
 need(aa["id"]==18442765899 and aa["size_in_bytes"]==127775549 and aa["digest"]=="sha256:783914a00919c71404840b74f7923218b52a50a8c2d4b1811d33f0fd961379f1"and aa["workflow_run"]["id"]==int(RUN)and aa["workflow_run"]["head_sha"]==HEAD,"official complete archive identity")
 records=[];raw_records=[];encoded=0
 for line in local("JOB_LOG.txt").decode().splitlines():
  marker="HEPTATORCH_DISP8_OBSERVED "
  if marker not in line:continue
  payload=line.split(marker,1)[1];rec=parse(payload)
  need(rec["head"]==HEAD and rec["run_id"]==RUN and rec["attempt"]==1,"exact whole original log role")
  b=mapped_read(OLD_ROOT/rec["name"],rec["content"])[0];need(parse(b)["status"]==rec["status"],"whole logged original status")
  if len(b)<=16384:
   need("complete_original_base64"in rec and "complete_original_body_location"not in rec,"exact small-original log policy")
   transported=base64.b64decode(rec["complete_original_base64"],validate=True);need(base64.b64encode(transported).decode()==rec["complete_original_base64"]and transported==b,"canonical entire small-original log transport")
  else:
   need("complete_original_base64"not in rec and rec["complete_original_body_location"]=="same-name member in complete Actions artifact","entire large original located in exact artifact")
  same(pin(b),rec["content"],"whole log original identity");encoded+=len(payload.encode())+1;raw_records.append(rec)
  records.append({"name":rec["name"],"content":pin(b),"status":rec["status"],"complete_original_log_body":len(b)<=16384})
 names=["preflight-process/TERMINAL.json","restore-process/TERMINAL.json","source-process/TERMINAL.json","final-process/TERMINAL.json","final/REPORT.json"]
 for stage in("bootstrap","native","machine","paired"):names.extend(["prepare-"+stage+"-process/TERMINAL.json","launch-"+stage+"/TERMINAL.json",stage+"/CI_STAGE_REPORT.json"])
 need([r["name"]for r in records]==names and len(names)==len(set(names))==17,"exact all17 original observed log roles")
 lr=parse(mapped_read(OLD_ROOT/"small-log/REPORT.json")[0]);same(lr["records"],raw_records,"complete original log report equals every actual log record")
 need(lr["status"]=="PASS_BOUNDED_OBSERVED_METADATA_LOG"and lr["logged_encoded_bytes"]==encoded and lr["complete_outputs_retained_in_artifact"]is True and lr["native_or_model_executed"]is False,"actual bounded original log terminal")
 man=local("basis/CHECKOUT_INPUTS.json");mj=parse(man);MANIFEST={r["path"]:r for r in mj["files"]}
 need(mj["file_count"]==len(mj["files"])==len(MANIFEST)==218,"all218 original fixed checkout roles")
 original=local("basis/EXISTING_INPUTS.json");oi=parse(original)
 need(len(oi["files"])==197 and len(oi["roles"])==197 and set(oi["roles"].values())=={r["path"]for r in oi["files"]},"all197 fixed original dependency roles")
 for row in oi["files"]:same(MANIFEST[row["path"]],row,"complete original dependency remains in exact checkout")
 for name in("COMMON.py","CHECK_FINAL.py","HEADER_JOIN.py","LAUNCH_STAGE.py","EXISTING_INPUTS.json","EMIT_RESULT_LOG.py"):
  b=local("basis/"+name);same(MANIFEST[PREFIX+"/"+name],{"path":PREFIX+"/"+name,**pin(b)},"complete exact published original control")
 finalraw=local("basis/CHECK_FINAL.py");new=module_final(BASE/"basis/CHECK_FINAL.py",finalraw,"_historical_v3_final_data_functions");new.module=launcher_module
 a=types.SimpleNamespace(repo=OLD_REPO,root=OLD_ROOT,manifest_bytes=len(man),manifest_sha256=hashlib.sha256(man).hexdigest(),head=HEAD,run_id=RUN,attempt="1")
 ordinary=[]
 for file,name,budget,status in(("RESTORE_INPUTS.py","restore-process",(60,90,536870912),"PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113"),("CHECK_SOURCE.py","source-process",(10,15,268435456),"PASS_EXACT_CURRENT113_SOURCE")):
  ordinary.append(new.preceding_process(a,name,new.common_argv(a,file),*budget,status))
 sg=parse(mapped_read(OLD_ROOT/"source/SOURCE_CHECK_REPORT.json")[0]);need(sg["status"]=="PASS_EXACT_CURRENT113_SOURCE"and sg["head"]==HEAD and sg["all113_bytes_and_versions_rechecked"]is True and sg["native_or_model_executed"]is False,"whole original source gate scope")
 same(sg["manifest"],pin(man),"whole source gate original checkout");same(sg["profile"],new.PROFILE,"source gate exact profile");same(sg["source"],new.SOURCE,"source gate exact runtime");same(sg["original14_limits"],new.LIMITS,"source gate original14")
 need(0<=sg["CPU_seconds"]<=10 and 0<=sg["wall_seconds"]<=15,"actual source-body resource values")
 package=OLD_ROOT/"source/package";profile=parse(mapped_read(package/"PROFILE.json",new.PROFILE)[0])
 rows=dict(profile["files"]);need(len(rows)==110,"all110 original source envelope roles")
 for role in("builder","stack_inspector"):
  r=profile[role];need(r["path"]not in rows,"two independent original controller roles");rows[r["path"]]={"bytes":r["bytes"],"sha256":r["sha256"]}
 actual_package={n.removeprefix("source/package/")for n in CENSUS if n.startswith("source/package/")}
 need(actual_package==set(rows)|{"PROFILE.json"}and len(actual_package)==113,"complete exact113 package")
 for name,w in rows.items():mapped_read(package/name,w)
 mapped_read(package/"source82/tools/current_runtime/source/runtime.hepta",new.SOURCE)
 same(profile["source_counts"],new.COUNTS,"all source counts");same(profile["original14_limits"],new.LIMITS,"all original caps")
 same(profile["original_supervised_gate"],{"timeout_seconds":600,"memory_max_bytes":4294967296},"unchanged source service bounds")
 same(profile["original_tool_calls"],{"compiler":64,"linker":1,"per_call_timeout_seconds":120},"original exact tool population")
 need(profile["source_origin_index"]is None and profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False and profile["expected_native_sha256"]is None,"original source qualification remains unchanged")
 entry=readentry=mapped_read(OLD_ROOT/"source/ENTRY.py",MANIFEST[oi["roles"]["new_entry"]])[0]
 original_check=sg["original_check"];same(original_check["original14_limits"],new.LIMITS,"original checker caps");same(original_check["profile"],new.PROFILE,"original checker profile")
 for k in("functions","blocks","instructions","units_planned"):need(original_check["source"][k]==new.COUNTS[k],"original source checker complete population "+k)
 need(original_check["source"]["complete_core_bodies_matched"]==4634 and original_check["source_bytes"]==sum(v["bytes"]for v in profile["files"].values())and original_check["source_files"]==len(profile["files"])==110 and original_check["all_inputs_unchanged"]is True,"whole original source bodies")
 need(original_check["runtime_qualified"]is False and original_check["full_pytorch_rewrite_complete"]is False and original_check["source_origin_index"]is None and original_check["native_tools_executed"]is False,"unchanged original source-checker scope")
 reports={};stages={};service_extra={};uids=set()
 for stage in("bootstrap","native","machine","paired"):
  q=parse(mapped_read(OLD_ROOT/("launch-"+stage)/"REQUEST.json")[0]);UID=q["uid"];GID=q["gid"];need(type(UID)is int and type(GID)is int and UID>=0 and GID>=0,"recorded original service user")
  uids.add((UID,GID));new.os=types.SimpleNamespace(path=os.path,getuid=lambda:UID,getgid=lambda:GID)
  sr,_=new.prior_stage(a,stage,RUN,"1");srraw=mapped_read(OLD_ROOT/stage/"CI_STAGE_REPORT.json")[0]
  expected=OLD_ROOT/("machine-controls"if stage=="machine"else stage)/"result/REPORT.json";need(sr["original_report_path"]==str(expected),"whole original report role")
  rawreport=mapped_read(expected,sr["original_report"])[0];reports[stage]=parse(rawreport);launch=new.launch(a,stage,sr,srraw)
  for side in("actual_cgroup_before","actual_cgroup_after"):
   cg=sr[side];need(cg["raw_values"]["memory.max"].strip()=="4294967296"and cg["raw_values"]["cpu.max"].split()[0]=="max","original actual aggregate caps")
   need(cg["proc_self_cgroup"]=="0::"+cg["root"].removeprefix("/sys/fs/cgroup")+"\n"and [int(v)for v in cg["raw_values"]["cgroup.procs"].split()]==[cg["pid"]],"original PID and cgroup role")
  stages[stage]={"actual_service":pin(srraw),"original_report":pin(rawreport),"launch":launch}
  service_extra[stage]={"recorded_original_UID":UID,"recorded_original_GID":GID,"original_before":sr["actual_cgroup_before"],"original_after":sr["actual_cgroup_after"]}
 need(len(uids)==1,"same recorded actual service user across four stages")
 boots=new.bootstrap(a,reports["bootstrap"]);native=new.native(a,reports["native"]);machine=new.machine(a,reports["machine"],native);paired=new.paired(a,reports["paired"],machine)
 qb=mapped_read(OLD_ROOT/"final-process/REQUEST.json")[0];tb=mapped_read(OLD_ROOT/"final-process/TERMINAL.json")[0];q=parse(qb);t=parse(tb)
 argv=new.common_argv(a,"CHECK_FINAL.py")+["--run-id",RUN,"--attempt","1"]
 final_terminal=new.preceding_process(a,"final-process",argv,90,120,2147483648,"PASS_COMPLETE_NEW_BOOTSTRAP17_NATIVE65_MACHINE64_PAIRED_AND_ACTUAL_CGROUPS")
 fr=mapped_read(OLD_ROOT/"final/REPORT.json")[0];f=parse(fr);sout=mapped_read(OLD_ROOT/"final-process/stdout",t["stdout"])[0];serr=mapped_read(OLD_ROOT/"final-process/stderr",t["stderr"])[0]
 same(parse(sout),{"report":{"bytes":len(fr),"sha256":hashlib.sha256(fr).hexdigest()},"status":f["status"]},"actual whole final stdout report pin")
 expected={"schema":"heptatorch.disp8-e157.formal-ci.complete-original17-65-64-paired.v1","status":"PASS_COMPLETE_NEW_BOOTSTRAP17_NATIVE65_MACHINE64_PAIRED_AND_ACTUAL_CGROUPS","head":HEAD,"run_id":RUN,"attempt":1,"manifest":pin(man),"source":new.SOURCE,"profile":new.PROFILE,"source_counts":new.COUNTS,"new_compiler":new.COMPILER,"new_image":new.IMAGE,"all14_original_caps":new.LIMITS,"stage_reports":stages,"all17_original_processes":boots,"all65_original_processes_and_products":native,"complete_machine_proof":machine,"complete_paired_proof":paired,"whole_source_gate":sg,"all_physical_inputs_rechecked":True,"old_original_reports_rewritten":False,"old_actual_invocations_reused":False,"applications_executed":False,"SOURCE_Core_admission":False,"whole_PyTorch_qualification":False,"runtime_default_promoted":False}
 need(set(f)==set(expected)|{"CPU_seconds","elapsed_seconds"},"complete original final field population")
 for k,v in expected.items():same(f[k],v,"whole original final value "+k)
 need(0<=f["CPU_seconds"]<=t["total_child_CPU_seconds"]<=90 and 0<=f["elapsed_seconds"]<=t["elapsed_seconds"]<=120,"actual body and waited final resources")
 for p,row in list(WATCH.items()):
  physical(Path(p),row);same(WATCH[p],row,"all current original artifact files rechecked")
 proof={"all17_original_processes":boots,"all65_original_processes_and_products":native,"complete_machine_proof":machine,"complete_paired_proof":paired,"all_original_service_launches":stages,"historical_service_identity_observations":service_extra,"all_original_log_records":records,"complete_original_final_report":pin(fr),"original_final_terminal":pin(tb),"original_final_stdout":pin(sout),"original_final_stderr":pin(serr),"actual_current_file_bindings":list(WATCH.values()),"explicit_historical_to_current_content_mapping":list(MAPPINGS.values()),"complete_source113_content_count":len(actual_package),"original_exact_ENTRY":pin(entry),"original218_checkout_manifest":pin(man),"preceding_processes":ordinary,"final_preceding_process":final_terminal}
 pp=put(OUT/"COMPLETE_READONLY_STAGE_JOIN_PROOF.json",proof)
 r={"schema":"heptatorch.disp8-ci53240657605.complete-readonly-historical-stage-admission.v1","status":"PASS_COMPLETE_ORIGINAL_SUCCESSFUL_ARTIFACT_AND_EXACT_FINAL_REPORT","original_run":int(RUN),"original_attempt":1,"original_head":HEAD,"original_official_conclusion":"success","original_final_checker_result":"success","complete_original988_files_read_and_rechecked":True,"all17_original_processes":len(boots),"all65_original_processes":len(native["all64"])+1,"all64_machine_units":True,"paired_proof_lines":paired["decoded"]["lines"],"paired_original_model_not_rerun_claim_preserved":True,"actual_MACHINE_header_model_separately_bound":True,"all_original_four_service_snapshots_bound":True,"all_original_final_fields_recomputed_or_exactly_bound":True,"recorded_service_user_used_only_for_historical_data_predicates":True,"current_local_kernel_or_cgroup_qualification_claimed":False,"new_files_inherit_old_physical_identity":False,"complete_proof":pp,"original_final_source":pin(finalraw),"original_final_report":pin(fr),"native_compiler_linker_VM_or_service_reexecuted":False,"HIA_model_reexecuted":False,"whole_PyTorch_qualification":False,"SOURCE_Core_qualification":False,"prior_local_reader50811_exit_minus9_cause":"UNKNOWN","prior_reader6257_terminal":"UNKNOWN","new_archive_stream_reader_identity":"21315","CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":90,"wall_seconds":120,"AS_bytes":2147483648,"nice":19}}
 need(r["CPU_seconds"]<=90 and r["wall_seconds"]<=120,"complete original final resource limits");rp=put(OUT/"REPORT.json",r);signal.alarm(0)
 print(json.dumps({"status":r["status"],"report":rp,"proof":pp,"CPU_seconds":r["CPU_seconds"],"wall_seconds":r["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
