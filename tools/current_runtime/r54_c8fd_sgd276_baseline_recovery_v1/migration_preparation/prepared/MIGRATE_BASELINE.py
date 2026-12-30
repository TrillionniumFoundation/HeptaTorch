"""Migrate all245 exact recovered baseline files; execute no native program."""
import ast,ctypes,errno,hashlib,json,os,resource,signal,stat,sys,tarfile,time,traceback
from collections import Counter
from pathlib import Path,PurePosixPath
FIXED=json.loads(r'''{"schema":"r54.c8fd.sgd276.exact-baseline-migration.v1","controller_path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-migration-controls-v1/MIGRATE_BASELINE.py","archive":{"source_host":"desktop","source_path":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-exact-baseline-recovery-v1/COMPLETE_BASELINE.tar.xz","path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-sgd276-b7c2-baseline-v1.tar.xz","bytes":7316948,"sha256":"0e529b17dadfc100c60bd91c21ded7212f4670366e2b5e2336feeaa23d0fcc99","upload_id":"r54-sgd276-b7c2-archive-0e529b17-v1","expected_version":"absent"},"target":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-sgd276-b7c2-baseline-v1","staging":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-sgd276-b7c2-baseline-v1.staging","output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-sgd276-b7c2-migration-v1","repository":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-static-v1/inputs/repository","resource":{"cpu_seconds":15,"alarm_seconds":30,"outer_timeout_seconds":35,"memory_max_bytes":268435456},"baseline":{"index":{"bytes":23205,"sha256":"6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5"},"build":{"bytes":107522,"sha256":"055a1dc855907db7df69e0b854269759616ab135717c0ca10e364b3cf84e1614"},"native":{"bytes":16764928,"sha256":"b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6"}},"rows":{"bytes":260999,"sha256":"35493c574048ee7fb70cac43b11e76d7971f7ea5f47d239064ee171b5adc5362"},"required_controls":{"bytes":6702,"sha256":"9a00629268f98b08f1ffc062d2b2e527b6cf8d6b982ba22b6c3a726ec66e710a"},"provenance":{"RECOVERY_REPORT":{"path":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-exact-baseline-recovery-v1/REPORT.json","bytes":2842,"sha256":"bd5348edf6dfb042b14d27df489e54d18b88d776652aa2701dfeb4ffbb525e44"},"RECOVERY_HANDOFF":{"path":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-exact-baseline-recovery-v1/HANDOFF.json","bytes":1230,"sha256":"b73dc12f54e414a2e9ea7049041d47e34c210baaf833ba43af93351a025576f3"},"COMPLETE_RECOVERY_PROOF":{"path":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-exact-baseline-recovery-v1/COMPLETE_RECOVERY_PROOF.json","bytes":462105,"sha256":"40ed9570fa48ebf1b9b31657b74b644044d9c28fc967b2d87a2d811c8f530277"}},"static_report":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-static-v1/static-control-v1/REPORT.json","bytes":18274,"sha256":"a82f1ffb5e8df9121cf40593185dea6b86d6d99e10dcfe88fe26cef34e2b95c8"}}''')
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
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")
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
def fsync_dir(path):
 fd=os.open(str(ordinary_absolute(path)),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,raw,mode=0o400):
 p=ordinary_absolute(root/relative(name));p.parent.mkdir(parents=True,exist_ok=True)
 ordinary_absolute(p)
 with p.open("xb")as f:
  f.write(raw);f.flush();os.fchmod(f.fileno(),mode);os.fsync(f.fileno())
 fsync_dir(p.parent)
 row=dict(path=str(p),**pin(raw));again,_=read_exact(row)
 need(again==raw,"whole newly written file equality")
 return row
def put_json(root,name,value):return put(root,name,enc(value))

def no_replace_rename(source,target):
 libc=ctypes.CDLL(None,use_errno=True)
 try:rename=libc.renameat2
 except AttributeError:raise RuntimeError("atomic no-replace directory publication is unavailable")
 rename.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
 rename.restype=ctypes.c_int
 result=rename(-100,os.fsencode(source),-100,os.fsencode(target),1)
 if result:raise OSError(ctypes.get_errno(),os.strerror(ctypes.get_errno()))
 fsync_dir(target.parent)
def complete_tree(root,expected):
 actual={}
 for p in sorted(root.rglob("*")):
  ordinary_absolute(p)
  if p.is_dir():continue
  name=p.relative_to(root).as_posix()
  need(name in expected,"unplanned migrated file")
  _,snap=read_exact(dict(path=str(p),**expected[name]))
  actual[name]=snap
 need(set(actual)==set(expected),"all245 members and exactly one composition alias")
 return actual
def main():
 started=time.monotonic();out=None;stage=None;created=False;published=False;phase="request"
 report=dict(schema=FIXED["schema"],status="FAIL_BASELINE_MIGRATION",native_executed=False,compiler_executed=False,
  linker_executed=False,new_cold_build=False,original276_executed=False,full_SGD_qualification=None)
 try:
  need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized Python -I -S -B")
  request_raw=sys.stdin.buffer.read(1048577);need(len(request_raw)<=1048576,"bounded full migration request")
  q=parse(request_raw)
  need(set(q)=={"schema","controller","archive","target","staging","output","repository","resource","rows","required_controls","provenance","static_report"},"closed complete migration request")
  for name in("schema","archive","target","staging","output","repository","resource","static_report"):
   need(q[name]==FIXED[name],"fixed migration "+name)
  need(q["controller"]["path"]==FIXED["controller_path"],"fixed controller path")
  controller,_=read_exact(q["controller"]);need(controller==Path(__file__).read_bytes(),"whole actual migration controller")
  ast.parse(controller,filename=str(Path(__file__)))
  need(pin(enc(q["rows"]))==FIXED["rows"]and pin(enc(q["required_controls"]))==FIXED["required_controls"],"whole frozen245 rows and all23 controls")
  need(len(q["required_controls"])==23 and len({r["path"]for r in q["required_controls"]})==23,"complete unique existing control population")
  need(len(q["rows"])==245 and len({r["relative"]for r in q["rows"]})==245,"complete245 unique members")
  need(Counter(r["role"]for r in q["rows"])==Counter(original_source=110,original_composition_index=1,original_build_report=1,original_object=64,original_compiler_stderr=64,original_tool=2,original_link_request=1,original_link_stderr=1,original_native_image=1),"all original populations")
  resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
  def expired(signum,frame):raise TimeoutError("original30-second materialization deadline")
  signal.signal(signal.SIGALRM,expired);signal.alarm(30)
  out=ordinary_absolute(FIXED["output"]);stage=ordinary_absolute(FIXED["staging"]);target=ordinary_absolute(FIXED["target"])
  need(len({out,stage,target})==3 and out.parent==stage.parent==target.parent,"fresh sibling output and stage")
  for p in(out,stage,target):need(not os.path.lexists(p),"create-only migration path "+str(p))
  out.mkdir(mode=0o700);created=True
  put(out,"REQUEST.original.json",request_raw);put(out,"CONTROLLER.py",controller)
  phase="all original controls and recovery provenance"
  controls_before={}
  for r in q["required_controls"]:
   raw,snap=read_exact(r);controls_before[r["path"]]=snap
   if r["path"].endswith(".py"):ast.parse(raw,filename=r["path"])
  static_raw,static_before=read_exact(q["static_report"])
  need(parse(static_raw)["status"]=="PASS_COMPLETE_DUAL_CUSTODY_ADAPTATION_ONLY","actual complete static controls")
  put(out,"STATIC_CONTROL_REPORT.original.json",static_raw)
  need(set(q["provenance"])==set(FIXED["provenance"]),"three whole actual recovery records")
  provenance={}
  for name,item in q["provenance"].items():
   need(set(item)=={"path","bytes","sha256","whole_utf8"},"whole original provenance")
   need({k:item[k]for k in("path","bytes","sha256")}==FIXED["provenance"][name],"exact provenance endpoint")
   raw=item["whole_utf8"].encode("utf-8");need(pin(raw)==ident(item),"whole original provenance bytes")
   provenance[name]=parse(raw);put(out,"provenance/"+name+".original.json",raw)
  pr=provenance["COMPLETE_RECOVERY_PROOF"];rr=provenance["RECOVERY_REPORT"];rh=provenance["RECOVERY_HANDOFF"]
  need(pr["schema"]=="r54.c8fd.sgd276.complete-recovered-baseline-custody.v1","complete recovery schema")
  need(rr["status"]==rh["status"]=="PASS_EXACT_RECORDED_R53_ELF_AND_COMPLETE_ORIGINAL_BUILD_CUSTODY_ONLY","actual exact recorded image recovery")
  archive_original=dict(path=FIXED["archive"]["source_path"],**ident(FIXED["archive"]))
  need(pr["archive"]==rr["archive"]==rh["archive"]==archive_original and rh["report"]==FIXED["provenance"]["RECOVERY_REPORT"],"whole original recovery chain")
  need(rr["complete_proof"]==rh["complete_proof"]==FIXED["provenance"]["COMPLETE_RECOVERY_PROOF"],"full actual proof chain")
  need(len(pr["original244_initial_and_final"])==244 and len(pr["restored245_initial_and_final"])==245,"full source and recovered observations")
  members={x["name"]:ident(x)for x in pr["archive_members"]}
  need(len(members)==245 and len(pr["archive_members"])==245,"all actual archive members")
  original_rows={r["relative"]:r for r in pr["restored245_initial_and_final"]}
  expected={}
  for r in q["rows"]:
   relative(r["relative"]);x=original_rows[r["relative"]]
   need({k:r[k]for k in("relative","role","original","actual")}=={k:x[k]for k in("relative","role","original","actual")},"complete original path relation")
   need(r["stage_path"]==str(stage/relative(r["relative"]))and r["target_path"]==str(target/relative(r["relative"])),"exact new relocation")
   need(ident(r["original"])==ident(r["actual"])==members[r["relative"]],"unchanged original file bytes")
   need(r["mode"]==(0o500 if r["role"]in("original_native_image","original_tool")else 0o400),"exact restored modes")
   expected[r["relative"]]=ident(r["original"])
  need(sum(r["bytes"]for r in expected.values())==92468349,"all original uncompressed bytes")
  archive_row=dict(path=FIXED["archive"]["path"],**ident(FIXED["archive"]))
  archive_raw,archive_before=read_exact(archive_row);del archive_raw
  stage.mkdir(mode=0o700);phase="complete pinned245 archive extraction"
  row_by_name={r["relative"]:r for r in q["rows"]}
  extracted=[]
  with tarfile.open(archive_row["path"],mode="r:xz")as tar:
   tar_members=tar.getmembers()
   need([m.name for m in tar_members]==sorted(expected),"whole archive closure and original ordering")
   for m in tar_members:
    r=row_by_name[m.name];relative(m.name)
    need(m.isfile()and not m.issparse()and m.size==expected[m.name]["bytes"]and m.mode==r["mode"],"exact regular archive member")
    need(m.uid==m.gid==0 and m.uname==m.gname==""and m.mtime==0,"original portable member metadata")
    need(set(m.pax_headers).issubset({"path"}),"no unreviewed archive metadata")
    p=ordinary_absolute(stage/relative(m.name));p.parent.mkdir(parents=True,exist_ok=True);ordinary_absolute(p)
    src=tar.extractfile(m);need(src is not None,"complete archive member stream")
    digest=hashlib.sha256();size=0
    with src,p.open("xb")as dst:
     while True:
      block=src.read(1048576)
      if not block:break
      size+=len(block);need(size<=m.size,"bounded whole archive member")
      digest.update(block);dst.write(block)
     dst.flush();os.fchmod(dst.fileno(),r["mode"]);os.fsync(dst.fileno())
    need(dict(bytes=size,sha256=digest.hexdigest())==expected[m.name],"whole exact member")
    actual=dict(path=str(p),**expected[m.name]);_,snap=read_exact(actual)
    extracted.append(dict(relative=m.name,actual=actual,identity=snap))
  need(len(extracted)==245,"all245 extracted and independently read")
  composition,_=read_exact(dict(path=str(stage/"COMPOSITION_INDEX.json"),**FIXED["baseline"]["index"]))
  put(stage,"SOURCE_INDEX.json",composition);expected["SOURCE_INDEX.json"]=FIXED["baseline"]["index"]
  phase="unchanged complete original V.build on private staging"
  sys.path.insert(0,str(Path(FIXED["repository"])/"tests/integrated_compat_r53_v1"))
  import common as C
  import verify as V
  frozen,_=C.frozen_inputs()
  build_raw,_=read_exact(dict(path=str(stage/"native/build.json"),**FIXED["baseline"]["build"]));build=parse(build_raw)
  need(build["inputs"]==pr["original70_recorded_inputs"]and build["units"]==pr["original64_recorded_units"]and build["processes"]==pr["original65_recorded_processes"]and build["limits"]==pr["original14_limits"]==frozen["limits"],"whole original70/64/65 and all14 limits unchanged")
  need(len(build["inputs"])==70 and len(build["units"])==64 and len(build["processes"])==65 and len(build["limits"])==14,"complete original build populations")
  custody=V.build(stage/"candidate",stage/"SOURCE_INDEX.json",FIXED["baseline"]["index"]["sha256"],stage/"native/heptatorch",FIXED["baseline"]["native"]["sha256"],stage/"native/build.json",frozen)
  need(custody["compiler_and_linker_processes"]==build["processes"]and len(custody["files"])==110 and len(custody["build_artifacts"])==128 and len(custody["build_source_inputs"])==68 and len(custody["toolchain_input_pins"])==2,"entire original V.build result")
  put_json(out,"COMPLETE_STAGED_CUSTODY.json",custody)
  staging_identities=complete_tree(stage,expected)
  for d in sorted((p for p in stage.rglob("*")if p.is_dir()),key=lambda p:len(p.parts),reverse=True):fsync_dir(d)
  fsync_dir(stage)
  for r in q["required_controls"]:read_exact(r,controls_before[r["path"]])
  read_exact(q["static_report"],static_before);read_exact(archive_row,archive_before);read_exact(q["controller"])
  phase="atomic no-replace publish and complete final verification"
  need(not os.path.lexists(target),"target still absent")
  no_replace_rename(stage,target);published=True
  final_identities=complete_tree(target,expected)
  final=V.build(target/"candidate",target/"SOURCE_INDEX.json",FIXED["baseline"]["index"]["sha256"],target/"native/heptatorch",FIXED["baseline"]["native"]["sha256"],target/"native/build.json",frozen)
  need(final["compiler_and_linker_processes"]==build["processes"]and len(final["files"])==110 and len(final["build_artifacts"])==128,"fresh final exact V.build")
  for r in q["required_controls"]:read_exact(r,controls_before[r["path"]])
  read_exact(q["static_report"],static_before);read_exact(archive_row,archive_before);read_exact(q["controller"])
  final_custody=put_json(out,"COMPLETE_FINAL_CUSTODY.json",final)
  inverse=put_json(out,"COMPLETE245_MIGRATION_AND_INVERSE.json",dict(rows=q["rows"],source_archive=archive_row,original_recovery=FIXED["provenance"],stage_identities=staging_identities,final_identities=final_identities,
   alias=dict(source=str(target/"COMPOSITION_INDEX.json"),target=str(target/"SOURCE_INDEX.json"),**FIXED["baseline"]["index"]),
   original_inputs_unchanged=True,no_original_paths_rewritten=True))
  report.update(status="PASS_ALL245_EXACT_BASELINE_MIGRATION_AND_ORIGINAL_V_BUILD_ONLY",ready_for_original276=True,target=str(target),source_root=str(target),native_build=str(target/"native"),
   native=dict(path=str(target/"native/heptatorch"),**FIXED["baseline"]["native"]),composition=dict(path=str(target/"SOURCE_INDEX.json"),**FIXED["baseline"]["index"]),
   original_build=dict(path=str(target/"native/build.json"),**FIXED["baseline"]["build"]),custody=final_custody,complete_inverse=inverse,archive=archive_row,
   restored_archive_members=245,added_byte_identical_aliases=1,source110=110,original_inputs70=70,original_objects64=64,original_recorded_processes65=65,original_limits14=14)
 except BaseException as error:
  report.update(phase=phase,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),ready_for_original276=False)
 finally:
  signal.alarm(0);report.update(elapsed_seconds=time.monotonic()-started,resource=FIXED["resource"],atomic_target_published=published,partial_stage_retained=bool(stage is not None and os.path.lexists(stage)))
  if created:
   result=put_json(out,"REPORT.json",report)
   handoff=put_json(out,"HANDOFF.json",dict(schema="r54.c8fd.sgd276.exact-migration-handoff.v1",status=report["status"],ready_for_original276=report.get("ready_for_original276",False),report=result,
    target=report.get("target"),native=report.get("native"),composition=report.get("composition"),original_build=report.get("original_build"),custody=report.get("custody"),complete_inverse=report.get("complete_inverse"),
    native276_executed=False,new_cold_build=False,full_SGD_qualification=None))
   print(json.dumps(dict(status=report["status"],report=result,handoff=handoff),sort_keys=True),flush=True)
  else:print(json.dumps(report,sort_keys=True),file=sys.stderr,flush=True)
 return 0 if report["status"]=="PASS_ALL245_EXACT_BASELINE_MIGRATION_AND_ORIGINAL_V_BUILD_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
