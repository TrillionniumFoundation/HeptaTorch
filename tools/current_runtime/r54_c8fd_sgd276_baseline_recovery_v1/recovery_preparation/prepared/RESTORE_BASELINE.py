"""Recover one exact recorded R53 ELF without compiling units or executing it."""
import hashlib,io,json,os,resource,signal,stat,struct,subprocess,sys,tarfile,time,traceback,types
from collections import Counter
from pathlib import Path,PurePosixPath

FIXED=json.loads(r'''{"asset_pins":{"FROZEN_INPUTS.json":{"bytes":4465,"sha256":"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e"},"common.py":{"bytes":7829,"sha256":"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392"},"verify.py":{"bytes":15075,"sha256":"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f"}},"candidate_original":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/cold-first-r53-v1/candidate","controller_path":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-link-recovery-controls-v1/RESTORE_BASELINE.py","original_build":{"bytes":107522,"sha256":"055a1dc855907db7df69e0b854269759616ab135717c0ca10e364b3cf84e1614"},"original_composition":{"bytes":23205,"sha256":"6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5"},"original_linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"},"original_native":{"bytes":16764928,"sha256":"b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6"},"original_native_locations":["/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/cold-first-r53-v1/native/heptatorch","/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/cold-second-r53-v1/native/heptatorch"],"original_request":{"bytes":20719452,"sha256":"733f9db69fab500da2756d5835bb970262df85e8f7520c394e56c236837b75b2"},"resource":{"cpu_seconds":150,"link_timeout_seconds":120,"memory_max_bytes":1073741824,"outer_timeout_seconds":185,"wall_alarm_seconds":180},"root":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-exact-baseline-recovery-v1","rows_encoding":{"bytes":83373,"sha256":"084ec64a02dd1eedb17eaeb2b3d81634b044979836dbcaddf75cf29aa55afb48"},"schema":"r54.c8fd.sgd276.exact-r53-link-recovery.v1"}
''')

def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key")
  result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")
def snapshot(s):
 return {k:getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_nlink","st_uid","st_gid")}
def ordinary_absolute(path):
 p=Path(path)
 need(p.is_absolute()and str(p)==str(path)and ".."not in p.parts,"absolute ordinary path")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic path components")
 return p
def read_exact(row,expected_snapshot=None):
 need(set(row)=={"path","bytes","sha256"}and type(row["bytes"])is int and row["bytes"]>=0,"exact complete input row")
 p=ordinary_absolute(row["path"])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
  raw=f.read(row["bytes"]+1);b=os.fstat(f.fileno())
 c=p.lstat();need(snapshot(a)==snapshot(b)==snapshot(c),"stable entire input")
 need(pin(raw)==ident(row),"complete file identity "+str(p))
 if expected_snapshot is not None:need(snapshot(c)==expected_snapshot,"original file identity unchanged")
 return raw,snapshot(c)
def relative(name):
 p=PurePosixPath(name)
 need(type(name)is str and name and str(p)==name and not p.is_absolute()and ".."not in p.parts,"safe complete relative member")
 return Path(*p.parts)
OUT=None
CREATED=False
def put_bytes(name,raw,mode=0o400):
 p=OUT/relative(name);p.parent.mkdir(parents=True,exist_ok=True)
 ordinary_absolute(p)
 with p.open("xb")as f:
  f.write(raw);f.flush();os.fchmod(f.fileno(),mode);os.fsync(f.fileno())
 d=os.open(str(p.parent),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(d)
 finally:os.close(d)
 row=dict(path=str(p),**pin(raw));again,version=read_exact(row)
 need(again==raw,"whole created byte identity")
 return row
def put_json(name,value):return put_bytes(name,enc(value))
def load_original_assets(q):
 need(set(q["assets"])==set(FIXED["asset_pins"]),"three complete original verifier assets")
 need("common"not in sys.modules,"isolated original common module")
 modules={}
 for name in("common.py","verify.py","FROZEN_INPUTS.json"):
  a=q["assets"][name]
  need(set(a)=={"bytes","sha256","whole_utf8"},"complete raw verifier asset")
  raw=a["whole_utf8"].encode("utf-8")
  need(pin(raw)==ident(a)==FIXED["asset_pins"][name],"original verifier asset identity")
  put_bytes("controls/"+name,raw)
  if name.endswith(".py"):
   m=types.ModuleType("common"if name=="common.py"else"original_baseline_verifier")
   m.__file__=str(OUT/"controls"/name)
   exec(compile(raw,m.__file__,"exec"),m.__dict__)
   modules[name]=m
   if name=="common.py":sys.modules["common"]=m
 return modules["verify.py"],parse(q["assets"]["FROZEN_INPUTS.json"]["whole_utf8"])
def check_request(q):
 need(set(q)=={"schema","controller","root","candidate_original","original_native_locations","resource","rows","assets"},"closed recovery request")
 for name in("schema","root","candidate_original","original_native_locations","resource"):
  need(q[name]==FIXED[name],"fixed recovery "+name)
 need(q["controller"]["path"]==FIXED["controller_path"],"fixed recovery controller path")
 raw,_=read_exact(q["controller"])
 need(raw==Path(__file__).read_bytes(),"actual complete recovery controller")
 need(pin(enc(q["rows"]))==FIXED["rows_encoding"],"all245 complete original member rows")
 need(Counter(x["role"]for x in q["rows"])==Counter(original_source=110,original_composition_index=1,original_build_report=1,original_object=64,original_compiler_stderr=64,original_tool=2,original_link_request=1,original_link_stderr=1,original_native_image=1),"all original populations")
 need(len({x["original"]["path"]for x in q["rows"]})==245 and len({x["relative"]for x in q["rows"]})==245,"unique complete original and target members")
 for row in q["rows"]:
  need(set(row)=={"role","original","relative"},"complete member record")
  relative(row["relative"]);ordinary_absolute(row["original"]["path"])
 return raw
def run_original_linker(tool,payload):
 row=dict(name="exact_original_link_recovery",argv=[str(tool)],cwd=str(OUT/"native"),environment={"PATH":""},input=pin(payload),
  timeout_seconds=120,started=False,stdout_EOF=False,stderr_EOF=False,timed_out=False,exit_code=None)
 started=time.monotonic();process=None;stdout=b"";stderr=b"";problem=None
 try:
  process=subprocess.Popen([str(tool)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=OUT/"native",env={"PATH":""},start_new_session=True)
  row.update(started=True,pid=process.pid)
  try:stdout,stderr=process.communicate(payload,timeout=FIXED["resource"]["link_timeout_seconds"])
  except subprocess.TimeoutExpired:
   row["timed_out"]=True;os.killpg(process.pid,signal.SIGKILL)
   stdout,stderr=process.communicate(timeout=10)
  row.update(exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True)
 except BaseException as error:
  problem=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc())
  if process is not None and process.poll()is None:
   os.killpg(process.pid,signal.SIGKILL)
   try:
    stdout,stderr=process.communicate(timeout=10)
    row.update(exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True)
   except BaseException as cleanup:row["cleanup_error"]=dict(type=type(cleanup).__name__,text=str(cleanup))
 finally:
  row.update(elapsed_seconds=time.monotonic()-started,error=problem,stdout=pin(stdout),stderr=pin(stderr))
  row["stdout_file"]=put_bytes("recovery/link.stdout",stdout)
  row["stderr_file"]=put_bytes("recovery/link.stderr",stderr)
  put_json("LINK_RECOVERY_PROCESS.json",row)
 need(problem is None and row["started"]and row["exit_code"]==0 and not row["timed_out"]and row["stdout_EOF"]and row["stderr_EOF"]and not stderr,"single original linker completed exactly")
 need(pin(stdout)==FIXED["original_native"]and len(stdout)<=16777216,"exact original b7 image bytes")
 need(len(stdout)>=64 and stdout[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",stdout,16)==(2,62),"original complete x86-64 ELF")
 return stdout,row

def make_archive(rows):
 path=OUT/"COMPLETE_BASELINE.tar.xz"
 expected={r["relative"]:ident(r["original"])for r in rows}
 with path.open("xb")as f:
  with tarfile.open(fileobj=f,mode="w:xz",format=tarfile.PAX_FORMAT)as archive:
   for name in sorted(expected):
    member=OUT/relative(name);info=archive.gettarinfo(str(member),arcname=name)
    need(info.isfile()and info.size==expected[name]["bytes"],"regular archive member")
    info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
    with member.open("rb")as src:archive.addfile(info,src)
  f.flush();os.fsync(f.fileno())
 raw=path.read_bytes();row=dict(path=str(path),**pin(raw));read_exact(row)
 with tarfile.open(path,mode="r:xz")as archive:
  members=archive.getmembers()
  need(len(members)==245 and len({m.name for m in members})==245 and {m.name for m in members}==set(expected),"complete245 archive closure")
  verified=[]
  for member in members:
   need(member.isfile()and member.size==expected[member.name]["bytes"],"regular exact archive member")
   stream=archive.extractfile(member);need(stream is not None,"complete member stream")
   with stream:data=stream.read(member.size+1)
   need(pin(data)==expected[member.name],"whole original bytes in archive")
   verified.append(dict(name=member.name,**pin(data)))
 return row,verified
def main():
 global OUT,CREATED
 started=time.monotonic();phase="request";R={"schema":"r54.c8fd.sgd276.exact-r53-link-recovery-result.v1","status":"STARTING",
  "compiler_executed":False,"native_executable_executed":False,"model_executed":False,"SOURCE_executed":False,
  "new_cold_build":False,"original_native276_executed":False,"full_SGD_qualification":None}
 try:
  need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated exact controller flags")
  request_raw=sys.stdin.buffer.read(1048577);need(len(request_raw)<=1048576,"bounded complete request")
  q=parse(request_raw);controller_raw=check_request(q)
  resource.setrlimit(resource.RLIMIT_CPU,(FIXED["resource"]["cpu_seconds"],FIXED["resource"]["cpu_seconds"]))
  resource.setrlimit(resource.RLIMIT_AS,(FIXED["resource"]["memory_max_bytes"],FIXED["resource"]["memory_max_bytes"]))
  def expired(signum,frame):raise TimeoutError("fixed exact-link recovery wall deadline")
  signal.signal(signal.SIGALRM,expired);signal.alarm(FIXED["resource"]["wall_alarm_seconds"])
  OUT=ordinary_absolute(FIXED["root"]);need(not os.path.lexists(OUT),"new isolated recovery root")
  OUT.mkdir(mode=0o700,parents=False);CREATED=True
  put_bytes("REQUEST.original.json",request_raw)
  put_bytes("controls/RESTORE_BASELINE.py",controller_raw)
  V,frozen=load_original_assets(q)
  missing=[]
  for name in FIXED["original_native_locations"]:
   p=ordinary_absolute(name);need(not os.path.lexists(p),"recorded native appeared: stop and reuse its verified custody separately")
   missing.append(dict(path=name,exists=False))
  R["original_missing_native_locations"]=missing
  phase="all244 original complete reads and create-only copies"
  originals={};copied={};by_role={}
  for item in q["rows"]:
   by_role.setdefault(item["role"],[]).append(item)
   if item["role"]=="original_native_image":continue
   raw,snap=read_exact(item["original"]);originals[item["original"]["path"]]=dict(row=item["original"],identity=snap)
   copied[item["relative"]]=put_bytes(item["relative"],raw,0o500 if item["role"]=="original_tool"else 0o400)
  need(len(originals)==len(copied)==244,"all original nonnative files copied")
  build_item=by_role["original_build_report"][0];index_item=by_role["original_composition_index"][0]
  build_raw,_=read_exact(copied[build_item["relative"]]);index_raw,_=read_exact(copied[index_item["relative"]])
  need(pin(build_raw)==FIXED["original_build"]and pin(index_raw)==FIXED["original_composition"],"whole original build and composition")
  build=parse(build_raw);index=parse(index_raw)
  need(index["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and len(index["files"])==110,"full original source110 composition")
  need(build["limits"]==index["limits"]==frozen["limits"]and len(build["limits"])==14,"original all14 limits")
  need(build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
   and build["objects_reused"]is False and build["all_inputs_unchanged"]is True,"whole genuine recorded cold build")
  need(len(build["inputs"])==70 and len(build["units"])==64 and len(build["processes"])==65,"all original70/64/65 populations")
  for row in build["processes"]:
   need(row["started"]is True and row["exit_code"]==0 and row["stdout_EOF"]is True and row["stderr_EOF"]is True
    and row["stderr_bytes"]==0 and row["stderr_sha256"]==pin(b"")["sha256"],"all65 original complete zero-exit terminals")
  source_files=V.C.source_tree(Path(FIXED["candidate_original"]),index["files"])
  need(source_files==index["files"],"all110 original candidate files and closed directory")
  phase="complete original64 objects and original link wire"
  parts=[b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"]
  for unit,record in zip(build["units"],build["processes"][:-1]):
   need(unit["name"]==record["name"]and unit["compiler_exit"]==0,"original object order and successful compiler")
   name="native/"+unit["name"]+".o";raw,_=read_exact(copied[name])
   expected=dict(bytes=unit["object_bytes"],sha256=unit["object_sha256"])
   need(pin(raw)==expected==dict(bytes=record["stdout_bytes"],sha256=record["stdout_sha256"]),"all64 complete original object bytes")
   parts.extend((struct.pack("<Q",len(raw)),raw))
  reconstructed=b"".join(parts);del parts
  request_item=by_role["original_link_request"][0];payload,_=read_exact(copied[request_item["relative"]])
  need(payload==reconstructed and pin(payload)==FIXED["original_request"],"entire original link request from all64 objects")
  del reconstructed
  link_record=build["processes"][-1]
  need(link_record["name"]=="link"and pin(payload)==dict(bytes=link_record["input_bytes"],sha256=link_record["input_sha256"])
   and FIXED["original_native"]==dict(bytes=link_record["stdout_bytes"],sha256=link_record["stdout_sha256"])
   and len(payload)<=frozen["limits"]["link_bytes"],"unchanged original linker record and limits")
  linker_items=[x for x in by_role["original_tool"]if Path(x["original"]["path"]).name=="stack-linker-session"]
  need(len(linker_items)==1,"single exact original linker")
  linker_row=copied[linker_items[0]["relative"]];need(ident(linker_row)==FIXED["original_linker"],"fixed original linker bytes")
  read_exact(linker_row)
  phase="one exact original link invocation"
  image,process=run_original_linker(Path(linker_row["path"]),payload)
  native_item=by_role["original_native_image"][0]
  need(ident(native_item["original"])==FIXED["original_native"],"exact selected baseline native")
  copied[native_item["relative"]]=put_bytes(native_item["relative"],image,0o500);del image,payload
  phase="unchanged complete original V.build"
  bound=V.build(OUT/"candidate",OUT/relative(index_item["relative"]),FIXED["original_composition"]["sha256"],
   OUT/relative(native_item["relative"]),FIXED["original_native"]["sha256"],OUT/relative(build_item["relative"]),frozen)
  need(bound["compiler_and_linker_processes"]==build["processes"]and len(bound["files"])==110
   and len(bound["build_artifacts"])==128 and len(bound["build_source_inputs"])==68 and len(bound["toolchain_input_pins"])==2,
   "all original V.build populations and complete recorded65 preserved")
  binding=put_json("COMPLETE_ORIGINAL_BUILD_CUSTODY.json",bound)

  phase="complete originals and restored245 final readback"
  final_originals=[];final_restored=[]
  for item in q["rows"]:
   if item["role"]!="original_native_image":
    prior=originals[item["original"]["path"]]
    _,after=read_exact(item["original"],prior["identity"])
    final_originals.append(dict(role=item["role"],row=item["original"],before=prior["identity"],after=after,whole_bytes_equal=True))
   actual=copied[item["relative"]];need(ident(actual)==ident(item["original"]),"complete restored identity")
   _,after=read_exact(actual);final_restored.append(dict(role=item["role"],relative=item["relative"],original=item["original"],actual=actual,identity=after))
  need(len(final_originals)==244 and len(final_restored)==245,"complete original and restored populations")
  phase="complete245 portable archive and per-member verification"
  archive,archive_members=make_archive(q["rows"])
  for item in q["rows"]:
   if item["role"]!="original_native_image":
    read_exact(item["original"],originals[item["original"]["path"]]["identity"])
   read_exact(copied[item["relative"]])
  for name in FIXED["original_native_locations"]:
   need(not os.path.lexists(name),"original missing paths were not recreated or changed")
  read_exact(q["controller"])
  need(V.C.source_tree(Path(FIXED["candidate_original"]),index["files"])==source_files,"original source110 closure unchanged")
  need(V.C.source_tree(OUT/"candidate",index["files"])==source_files,"restored source110 closure unchanged")
  complete=dict(schema="r54.c8fd.sgd276.complete-recovered-baseline-custody.v1",
   original_controller=pin(controller_raw),original_request=pin(request_raw),
   complete_original_build_report=build_item["original"],complete_original_composition=index_item["original"],
   complete_original_build_V_result=binding,original244_initial_and_final=final_originals,
   restored245_initial_and_final=final_restored,archive=archive,archive_members=archive_members,
   original70_recorded_inputs=build["inputs"],original64_recorded_units=build["units"],original65_recorded_processes=build["processes"],
   original14_limits=build["limits"],new_recovery_link_process=process,
   original64_objects_preserved=True,original65_terminals_preserved=True,
   original_build_raw_unchanged=True,original_composition_raw_unchanged=True,
   same_original_native_bytes=True,new_cold_build=False,compiler_executed=False,native_executable_executed=False,
   SOURCE_executed=False,native276_executed=False,full_SGD_qualification=None)
  proof=put_json("COMPLETE_RECOVERY_PROOF.json",complete)
  R.update(status="PASS_EXACT_RECORDED_R53_ELF_AND_COMPLETE_ORIGINAL_BUILD_CUSTODY_ONLY",
   native=copied[native_item["relative"]],candidate=str(OUT/"candidate"),build_report=copied[build_item["relative"]],
   composition=copied[index_item["relative"]],original70_inputs=70,original64_objects=64,original65_recorded_terminals=65,
   complete_source_files=110,restored_members=245,all14_limits=build["limits"],complete_proof=proof,archive=archive,
   original_link_request_reconstructed_from_all64_objects=True,new_linker_invocations=1,new_compiler_invocations=0)
 except BaseException as error:
  R.update(status="FAIL_EXACT_R53_BASELINE_RECOVERY",phase=phase,error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
 finally:
  signal.alarm(0)
  R["elapsed_seconds"]=time.monotonic()-started
  R["resource"]=FIXED["resource"]
  R["self_usage"]=dict(zip(("utime","stime","maxrss"),(resource.getrusage(resource.RUSAGE_SELF).ru_utime,resource.getrusage(resource.RUSAGE_SELF).ru_stime,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
  R["children_usage"]=dict(zip(("utime","stime","maxrss"),(resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)))
  if CREATED:
   report=put_json("REPORT.json",R)
   handoff=put_json("HANDOFF.json",dict(schema="r54.c8fd.sgd276.exact-recovery-handoff.v1",status=R["status"],report=report,
    native=R.get("native"),archive=R.get("archive"),complete_proof=R.get("complete_proof"),new_cold_build=False,
    compiler_executed=False,native_executable_executed=False,native276_executed=False,full_SGD_qualification=None))
   print(json.dumps(dict(status=R["status"],report=report,handoff=handoff),sort_keys=True),flush=True)
  else:print(json.dumps(R,sort_keys=True),file=sys.stderr,flush=True)
 return 0 if R["status"]=="PASS_EXACT_RECORDED_R53_ELF_AND_COMPLETE_ORIGINAL_BUILD_CUSTODY_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
