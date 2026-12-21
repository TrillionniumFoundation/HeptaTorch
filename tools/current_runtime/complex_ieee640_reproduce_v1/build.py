#!/usr/bin/env python3
"""Restore published inputs, cold-build the fixed HIA image, and execute IEEE640."""
import argparse,gzip,hashlib,io,json,os,platform,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
PACKAGES={
 "tools/current_runtime/complex_scalar_binary_evidence_v1":"82f4c085afc2b14667ef708fd5c980110fc5a58f",
 "tools/current_runtime/whole_function_capacity_v1":"10d7dd0f4abf7c30902017ae37b0517b0626602a",
 "tools/current_runtime/complex_ieee640_operation_order_v1":"c246be12ae961c20a1edd99e49de77af1579c5fd"}
SOURCE="dfa963f4196171850ac710d23aa2652106493438875275e83ebffb610db966c6"
MANIFEST="dc830547d1c778549b0f9748d364d96b8338a9cf84a1fff10c17d1f50470e08b"
IMAGE="4f7f605fa9299400c97b58803b7b21d1e29ac0c8ebcd289ed630f434bec2b1e0"
FIXTURE="312271e8c2c7b3e612bee493c13d1566947c8be6d68f5c3479ff50bc5782b353"
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"

def require(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def blob_oid(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def safe(root,name):
 relative=PurePosixPath(name)
 require(not relative.is_absolute()and relative.parts and str(relative)==name and ".."not in relative.parts and "\\"not in name,"normalized relative path required")
 path=root
 for part in relative.parts:
  path/=part;require(not path.is_symlink(),"symlinked input/output: "+str(path))
 return path
def physical(info):
 return dict(device=str(info.st_dev),inode=str(info.st_ino),mode=info.st_mode,nlink=info.st_nlink,bytes=info.st_size,mtime_ns=str(info.st_mtime_ns),ctime_ns=str(info.st_ctime_ns))
def read(path):
 with path.open("rb")as stream:
  before=physical(os.fstat(stream.fileno()))
  require(stat.S_ISREG(before["mode"])and before["nlink"]==1 and not path.is_symlink(),"regular single file: "+str(path))
  raw=stream.read();after=physical(os.fstat(stream.fileno()))
 require(before==after==physical(path.lstat()),"input changed: "+str(path))
 return raw,dict(bytes=len(raw),sha256=sha(raw),physical=before)
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 path.chmod(mode)
def tree_oid(rows):
 root={}
 for row in rows:
  parts=PurePosixPath(row["path"]).parts;node=root
  for part in parts[:-1]:node=node.setdefault(part,{})
  require(parts[-1]not in node,"duplicate Git entry");node[parts[-1]]=(row["mode"],row["git_blob"])
 def walk(node):
  entries=[]
  for name,item in node.items():
   directory=isinstance(item,dict);mode="40000"if directory else item[0];oid=walk(item)if directory else item[1]
   entries.append((name+("/"if directory else""),mode.encode()+b" "+name.encode()+b"\0"+bytes.fromhex(oid)))
  body=b"".join(raw for _,raw in sorted(entries))
  return hashlib.sha1(b"tree "+str(len(body)).encode()+b"\0"+body).hexdigest()
 return walk(root)
def load_index(package,filename):return json.loads(read(package/filename)[0])
def compressed_json(package,row):
 raw,_=read(safe(package,row["path"]))
 require(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"compressed index identity")
 decoded=gzip.decompress(raw)
 require(len(decoded)==row["decoded_bytes"]and sha(decoded)==row["decoded_sha256"],"whole decoded index identity")
 return json.loads(decoded)
def public_inputs(package,checkout):
 index=load_index(package,"inputs-index.json")
 require(index["schema"]=="heptatorch.ieee640.public-input-index.v1","input index schema")
 closure=compressed_json(package,index)
 require(closure["schema"]=="heptatorch.ieee640.public-input-closure.v1","input closure schema")
 require({r["namespace"]:r["namespace_tree"]for r in closure["packages"]}==PACKAGES,"exact package identities")
 rows=closure["files"]
 require(len(rows)==index["files"]==840 and len({r["path"]for r in rows})==840,"complete840 public closure")
 observed={}
 for row in rows:
  path=safe(checkout,row["path"]);raw,record=read(path)
  require(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and blob_oid(raw)==row["git_blob"],"whole published input: "+row["path"])
  wanted_mode=0o755 if row["mode"]=="100755"else 0o644
  require(row["mode"]in("100644","100755")and stat.S_IMODE(path.stat().st_mode)==wanted_mode,"published mode")
  observed[str(path)]=record
 for namespace,expected in PACKAGES.items():
  prefix=namespace+"/";selected=[{**r,"path":r["path"][len(prefix):]}for r in rows if r["path"].startswith(prefix)]
  require(tree_oid(selected)==expected,"whole namespace: "+namespace)
  require({p.relative_to(checkout/namespace).as_posix()for p in(checkout/namespace).rglob("*")if p.is_file()}=={r["path"]for r in selected},"complete namespace population")
 for path in sorted(p for p in package.rglob("*")if p.is_file()):_,observed[str(path)]=read(path)
 return observed

def restore_reference(package,output):
 index=load_index(package,"reference/archive.json")
 require(index["schema"]=="heptatorch.ieee640.reference-capture-archive.v1","reference schema")
 manifest=compressed_json(package,index["manifest"])
 require(manifest["schema"]=="heptatorch.ieee640.reference-capture-files.v1"and manifest["capture_tree_complete"]and not manifest["torch_recaptured"],"frozen reference scope")
 rows=manifest["files"]
 require(len(rows)==manifest["files_count"]==index["files"]and len({r["path"]for r in rows})==len(rows),"reference population")
 parts=[];offset=0
 for row in index["parts"]:
  raw,_=read(safe(package,row["path"]))
  require(row["offset"]==offset and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and blob_oid(raw)==row["git_blob"],"whole reference part")
  parts.append(raw);offset+=len(raw)
 archive=b"".join(parts)
 require(len(archive)==index["bytes"]and sha(archive)==index["sha256"],"complete reference archive")
 tar_raw=gzip.decompress(archive)
 require(len(tar_raw)==index["tar_bytes"]and sha(tar_raw)==index["tar_sha256"],"whole reference tar")
 output.mkdir(parents=True,exist_ok=False);expected={r["path"]:r for r in rows};seen=set();fresh=[]
 with tarfile.open(fileobj=io.BytesIO(tar_raw),mode="r:")as reader:
  for member in reader:
   require(member.isfile()and member.name in expected and member.name not in seen,"regular unique member")
   row=expected[member.name]
   require(member.size==row["bytes"]and member.mode==row["mode"]and not member.mode&0o7000,"reference size/mode")
   with reader.extractfile(member)as stream:raw=stream.read()
   require(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete reference member")
   target=safe(output,member.name);write(target,raw,row["mode"]);restored,record=read(target)
   require(restored==raw,"fresh reference copy")
   fresh.append(dict(path=member.name,historical_physical=row["historical_physical"],fresh_physical=record["physical"],bytes=len(raw),sha256=sha(raw)));seen.add(member.name)
 require(seen==set(expected)and sum(r["bytes"]for r in rows)==index["logical_bytes"],"complete reference originals")
 write(output/"restored-identities.json",encode(fresh))
 write(output/"report.json",encode(dict(status="PASS_COMPLETE_FROZEN_REFERENCE_RESTORED",files=len(rows),logical_bytes=index["logical_bytes"],fresh_physical_identities=True,original_physical_identities_reused=False,torch_executed=False,installed_distribution_qualified=False)))
 return output/"torch-v2"

def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--checkout",type=Path,default=Path(__file__).resolve().parents[3])
 parser.add_argument("--output",type=Path,required=True)
 parser.add_argument("--build-only",action="store_true",help="Stop after the cold build and complete product reader.")
 args=parser.parse_args()
 require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"run with python3 -I -S -B")
 require(sys.version_info>=(3,11),"Python3.11 or newer required")
 require(platform.system()=="Linux"and platform.machine()in("x86_64","AMD64"),"fixed tools require Linux x86-64")
 package=Path(__file__).resolve().parent;checkout=args.checkout.resolve(strict=True);output=args.output.resolve()
 require(not output.exists()and not output.is_symlink(),"output must be new")
 require(not output.is_relative_to(package)and all(not output.is_relative_to(checkout/name)for name in PACKAGES),"output must be outside published packages")
 output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 report=dict(schema="heptatorch.ieee640.public-cold-and-functional-reproduction.v1",status="RUNNING",source_sha256=SOURCE,manifest_sha256=MANIFEST,expected_native_sha256=IMAGE,stages=[],build_only=args.build_only,compiler_executed=False,native_executed=False,torch_executed=False,reference_recaptured=False,source33_qualified=False,original35_qualified=False,strict_pair_qualified=False,global_owner_qualified=False,default_promoted=False,full_rewrite_complete=False)
 def save_report():
  temporary=output/"report.json.tmp"
  with temporary.open("xb")as stream:stream.write(encode(report));stream.flush();os.fsync(stream.fileno())
  temporary.replace(output/"report.json")
 def stage(name,argv,timeout):
  control=output/"stages"/name;control.mkdir(parents=True,exist_ok=False);argv=[str(x)for x in argv]
  write(control/"request.json",encode(dict(argv=argv,cwd=str(output),timeout_seconds=timeout)))
  row=dict(name=name,started=False,exit_code=None,timed_out=False,stdout_EOF=False,stderr_EOF=False)
  report["stages"].append(row);save_report();process=None;stdout=stderr=b"";t=time.monotonic()
  try:
   process=subprocess.Popen(argv,cwd=output,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
   row.update(started=True,pid=process.pid)
   if name=="native640":report["native_executed"]=None
   save_report()
   try:stdout,stderr=process.communicate(timeout=timeout)
   except subprocess.TimeoutExpired:
    row["timed_out"]=True;os.killpg(process.pid,signal.SIGTERM)
    try:stdout,stderr=process.communicate(timeout=5)
    except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate()
   row.update(exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True)
  except BaseException as error:
   row.update(error_type=type(error).__name__,error=str(error))
   if process is not None and process.poll()is None:
    os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate()
    row.update(exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True)
   raise
  finally:
   row.update(elapsed_seconds=time.monotonic()-t,stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr))
   write(control/"stdout.bin",stdout);write(control/"stderr.bin",stderr);write(control/"terminal.json",encode(row));save_report()
  require(row["exit_code"]==0 and not row["timed_out"]and not stderr,"phase failed: "+name)
  print(json.dumps(dict(phase=name,exit_code=0,elapsed_seconds=row["elapsed_seconds"])),flush=True)
 py=[sys.executable,"-I","-S","-B"]
 try:
  before=public_inputs(package,checkout);write(output/"public-inputs-before.json",encode(before))
  evidence,capacity,semantic=[checkout/name for name in PACKAGES];basis_output=output/"basis-restored"
  stage("restore-complex-basis",py+[evidence/"restore.py","--output",basis_output,"--report",output/"basis-restoration.json"],180)
  stage("verify-basis-products",py+[evidence/"verify_source_products.py","--restored",basis_output,"--output",output/"basis-products"],180)
  historical=basis_output/"originals/numeric_complex";toolchain=historical/"cold-candidate-v9-v1/native/toolchain"
  for name,pin in(("stack-module-compiler",COMPILER),("stack-linker-session",LINKER)):
   require(sha(read(toolchain/name)[0])==pin,"restored original toolchain")
  capacity_output=output/"capacity"
  stage("repartition-capacity",py+[capacity/"verify.py","--basis-candidate",historical/"candidate-v9","--output",capacity_output],180)
  semantic_output=output/"source"
  stage("reproduce-ieee-source",py+[semantic/"verify.py","--output",semantic_output,"--restore","--replay-model","--basis",capacity_output/"materialized/candidate","--toolchain",toolchain],180)
  materialized=semantic_output/"materialized-replay";candidate=materialized/"candidate";source_root=candidate/"tools/current_runtime/source"
  source_report=json.loads(read(materialized/"source-report.json")[0])
  require(source_report["source_sha256"]==SOURCE and source_report["manifest_sha256"]==MANIFEST and source_report["functions"]==3770 and source_report["external_calls"]==31410,"complete fixed semantic source")
  require(sha(read(candidate/"tools/current_runtime/build.py")[0])==BUILDER,"original builder")
  manifest=json.loads(read(source_root/"manifest.json")[0])
  cold_paths=[candidate/"tools/current_runtime/build.py",candidate/"tools/stack_budget/inspect_stack.py",source_root/"runtime.hepta",source_root/"manifest.json"]
  cold_paths+=[safe(source_root,row["path"])for row in manifest["units"]]
  cold_paths+=[toolchain/"stack-module-compiler",toolchain/"stack-linker-session"]
  require(len(cold_paths)==37,"complete cold input population")
  cold_before={str(p):read(p)[1]for p in cold_paths};write(output/"cold-inputs-before.json",encode(cold_before))
  native=output/"native"
  stage("cold-build",py+[candidate/"tools/current_runtime/build.py","--manifest",source_root/"manifest.json","--source-root",source_root,"--compiler",toolchain/"stack-module-compiler","--linker",toolchain/"stack-linker-session","--output",native],150)
  build_raw=read(native/"build.json")[0];build=json.loads(build_raw)
  require(build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["processes"])==32 and all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in build["processes"]),"32 actual cold tool completions")
  require(build["source_sha256"]==SOURCE and build["manifest_sha256"]==MANIFEST and build["native_sha256"]==IMAGE and build["native_bytes"]==13950976 and not build["objects_reused"],"actual rebuilt image")
  image_raw,image_identity=read(native/"heptatorch")
  require(len(image_raw)==13950976 and sha(image_raw)==IMAGE,"whole fresh ELF")
  frozen_build=json.loads(read(semantic/"evidence/cold-build.json")[0])
  require(build["limits"]==frozen_build["limits"]and build["stack"]==frozen_build["stack"],"unchanged limits and stack")
  for new,old in zip(build["units"],frozen_build["units"],strict=True):
   for key in("name","source_sha256","object_sha256","object_bytes","functions","blocks","instructions"):
    require(new[key]==old[key],"complete reproduced unit: "+key)
  cold_after={str(p):read(p)[1]for p in cold_paths};write(output/"cold-inputs-after.json",encode(cold_after))
  require(cold_after==cold_before,"all37 cold inputs physically unchanged")
  report.update(compiler_executed=True,real_cold_tool_processes=32,native_image=dict(bytes=len(image_raw),sha256=sha(image_raw)),all31_object_bytes_match_recorded_cold=True,all_cold_inputs_physically_unchanged=True);save_report()
  stage("verify-new-native-products",py+[semantic/"source/verify_cold.py","--materialization",materialized,"--native",native,"--census",capacity_output/"restored/records/inputs/census.json","--output",output/"native-products"],180)
  products=json.loads(read(output/"native-products/report.json")[0])
  require(products["status"]=="PASS_COMPLETE_SEMANTIC_COLD_READBACK"and products["products"]==66 and products["native_sha256"]==IMAGE and products["real_tool_processes"]==32,"complete fresh product reader")
  report["native_products"]=66
  if not args.build_only:
   reference=restore_reference(package,output/"reference-restored")
   original_test=semantic_output/"originals/semantic/tests/ieee640-v1";test=output/"test-inputs/ieee640"
   for name in("run_ieee.py","run_native_subject.py","verify_new_subject.py","cases-v1.json","frozen-plan.json","whole-file-inverses.json"):
    raw,_=read(original_test/name);write(test/name,raw)
   require(sha(read(test/"cases-v1.json")[0])==FIXTURE,"unchanged IEEE fixture")
   original_binding_raw=read(original_test/"subject-binding.json")[0];binding=json.loads(original_binding_raw)
   previous_build_pin=binding["build"];binding["build"]=dict(bytes=len(build_raw),sha256=sha(build_raw))
   write(test/"subject-binding.json",encode(binding));write(output/"subject-binding.original.json",original_binding_raw)
   write(output/"subject-binding-derivation.json",encode(dict(changed_fields=["build"],original_build=previous_build_pin,actual_new_build=binding["build"],numerical_workers_and_comparers_unchanged=True,fixture_whole_bytes_unchanged=True,native_image=binding["native_image"],source_sha256=binding["source_sha256"])))
   for name,pin in binding["bindings"].items():
    raw,_=read(safe(original_test/"bindings/python/heptatorch",name))
    require(dict(bytes=len(raw),sha256=sha(raw))==pin,"frozen binding file");write(safe(test/"bindings/python/heptatorch",name),raw)
   require(binding["source_sha256"]==SOURCE and binding["native_image"]==dict(bytes=len(image_raw),sha256=sha(image_raw)),"fresh execution subject")
   stage("native640",py+[test/"run_native_subject.py","--backend","native","--fixture-sha256",FIXTURE,"--bindings",test/"bindings/python","--image",native/"heptatorch","--subject-binding",test/"subject-binding.json","--output",output/"native640"],300)
   capture=json.loads(read(output/"native640/report.json")[0])
   require(capture["status"]=="PASS_COMPLETE_CAPTURE"and capture["captured"]==640 and capture["native_executed"]and not capture["torch_executed"],"actual fresh capture")
   report["native_executed"]=True;save_report()
   stage("compare640",py+[test/"verify_new_subject.py","--torch",reference,"--native",output/"native640","--output",output/"comparison640"],300)
   comparison=json.loads(read(output/"comparison640/report.json")[0])
   require(comparison["status"]=="PASS_DIFFERENTIAL"and comparison["passed"]==640 and comparison["failed"]==0 and comparison["raw_frames"]==20480 and comparison["metadata_comparisons"]==13440 and comparison["components"]==1280 and comparison["finite_max_ulps"]==4,"unchanged complete IEEE640 policy")
   report.update(cases=640,passed=640,failed=0,native_sessions=640,native_frames=20480,compared_components=1280,metadata_comparisons=13440,exact_component_words=comparison["exact_component_words"],comparison_policy=dict(finite_max_ulps=4,component_classes_exact=True,non_nan_signs_exact=True,nan_payload_compared=False))
  after={path:read(Path(path))[1]for path in before};write(output/"public-inputs-after.json",encode(after))
  require(before==after,"all published inputs physically unchanged")
  report.update(status="PASS_PUBLIC_BUILD_ONLY"if args.build_only else"PASS_PUBLIC_BUILD_AND_IEEE640",public_package_files=840,all_public_inputs_physically_unchanged=True,elapsed_seconds=time.monotonic()-started,executable=str(native/"heptatorch"));save_report()
  print(json.dumps(report,sort_keys=True),flush=True);return 0
 except Exception as error:
  report.update(status="FAIL_PUBLIC_REPRODUCTION",error_type=type(error).__name__,error=str(error),elapsed_seconds=time.monotonic()-started)
  partial_build=output/"native/build.json"
  if partial_build.is_file():
   try:
    partial=json.loads(partial_build.read_bytes());report["compiler_executed"]=any(p.get("started")for p in partial.get("processes",[]))
    report["observed_started_tool_processes"]=sum(bool(p.get("started"))for p in partial.get("processes",[]))
   except(OSError,ValueError,TypeError):report["partial_build_record_read_error"]=True
  write(output/"failure-traceback.txt",traceback.format_exc().encode());save_report()
  print(json.dumps(dict(status=report["status"],error=report["error"])),file=sys.stderr,flush=True);return 1
if __name__=="__main__":raise SystemExit(main())
