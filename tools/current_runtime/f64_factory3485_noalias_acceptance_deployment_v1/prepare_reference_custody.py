#!/usr/bin/env python3
"""Run the two unchanged reference preparers for one actual E48 candidate."""
import argparse,gzip,hashlib,json,os,stat,sys,traceback,types
from pathlib import Path
PYTHON=Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
REFERENCE=Path("/tmp/heptatorch-reference31216-desktop-c10d-v2/prepared-v1")
SOURCE="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
PYTHON_PIN=(13363368,"ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
INSTALLATION_PIN=(208433,"ab60220f165b0e58edeb174b3659124972a5efb2148e0a072d3f8b6e37306304")
CUSTODY="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ANCHOR="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
WHEEL=(209530490,"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
ORIGINALS={
 "tests/pinned_reference_custody.py":(52536,CUSTODY),
 "tests/current_runtime_process.py":(9586,"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),
 "tools/current_runtime/successor_admission/prepare_reference.py":(4267,"4142a0e5394c0d4004d19e173dd46b4732c8e4d634f42d390b66bcc5808e2a32"),
 "tools/current_runtime/successor_admission/prepare_reference_independent.py":(13481,"06e8aa5b897b28288f6f9416b22bff5c0d9a05c3f67175e93ce776f836560bad"),
 "compatibility/pytorch-official-wheel-members.json":(2227036,ANCHOR)}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("actual candidate original reference preparation: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(path):return {k:getattr(path.lstat(),k)for k in FIELDS}
def observation(path,keep_bytes=False):
 path=Path(path).absolute();before=identity(path)
 need(path.resolve(strict=True)==path and stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,
  "canonical ordinary singly linked input: "+str(path))
 state=hashlib.sha256();size=0;pieces=[] if keep_bytes else None
 with path.open("rb")as stream:
  need({k:getattr(os.fstat(stream.fileno()),k)for k in FIELDS}==before,"same opened physical input")
  while block:=stream.read(1<<20):
   state.update(block);size+=len(block)
   if keep_bytes:pieces.append(block)
  need({k:getattr(os.fstat(stream.fileno()),k)for k in FIELDS}==before,"opened input remains stable")
 need(identity(path)==before and size==before["st_size"],"whole stable read: "+str(path))
 record=dict(bytes=size,sha256=state.hexdigest(),mode=stat.S_IMODE(before["st_mode"]),physical=before)
 return (b"".join(pieces),record)if keep_bytes else record
def put(path,raw,mode=0o644):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 need(path.parent.resolve(strict=True)==path.parent and not path.exists()and not path.is_symlink(),"fresh physical output")
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(mode);written,record=observation(path,True)
 need(written==raw and record["mode"]==mode,"whole independent copy and mode")
 return record
def dump(path,value):return put(path,encoded(value))
class Inputs:
 def __init__(self):self.rows={}
 def bind(self,path,pin=None):
  path=Path(path).absolute();raw,record=observation(path,True)
  need(pin is None or (len(raw),sha(raw))==pin,"complete fixed input: "+str(path))
  need(str(path)not in self.rows or self.rows[str(path)]==record,"input physically unchanged")
  self.rows[str(path)]=record;return raw
 def record(self,path,expected=None):
  path=Path(path).absolute();record=observation(path)
  need(expected is None or record==expected,"complete original observed identity: "+str(path))
  need(str(path)not in self.rows or self.rows[str(path)]==record,"input remains identical")
  self.rows[str(path)]=record;return record
 def recheck(self):
  for path,record in tuple(self.rows.items()):need(observation(path)==record,"every complete fixed input unchanged")
def clean(receipt):
 return (isinstance(receipt,dict)and receipt.get("started")is True and receipt.get("exit_code")==0
  and receipt.get("stdout_EOF")is True and receipt.get("stderr_EOF")is True
  and receipt.get("stderr_bytes")==0 and not receipt.get("timed_out")and not receipt.get("forced_cleanup")
  and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup")
  and not receipt.get("execution_error")and not receipt.get("error"))
def private_census(prefix,copied):
 need(prefix.resolve(strict=True)==prefix and prefix.is_dir(),"actual independent private prefix")
 rows={};entities=set();directories=[]
 for directory,subdirs,files in os.walk(prefix,followlinks=False):
  for name in subdirs:
   path=Path(directory)/name
   need(not path.is_symlink()and path.is_dir(),"ordinary complete private directories")
  directories.append(str(Path(directory).relative_to(prefix)))
  for name in sorted(files):
   path=Path(directory)/name;relative=path.relative_to(prefix).as_posix()
   need(not name.endswith((".pyc",".pyo")),"no bytecode replacing fixed Python or wheel sources")
   row=observation(path);physical=row["physical"];entity=(physical["st_dev"],physical["st_ino"])
   need(entity not in entities,"all private physical file identities unique");entities.add(entity)
   if relative in copied:
    pin=copied[relative]
    need((row["bytes"],row["sha256"],row["mode"])==(pin["bytes"],pin["sha256"],pin["mode"]),
     "all original private dependency bytes and modes")
    need(entity!=(pin["source_device"],pin["source_inode"]),"private copy remains independent of installed source")
   else:need(relative=="strict-oracle.lock"and row["bytes"]==0,"only the original empty oracle lock")
   rows[relative]=row
 need(set(rows)==set(copied)|{"strict-oracle.lock"}and len(rows)==17643,"entire actual private installation")
 return dict(files=rows,directories=sorted(directories))
def validate_materialization(report,source,candidate):
 need(report["schema"]=="heptatorch.successor.original35-observer-preparation.v1"
  and report["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY"and report["source_sha256"]==SOURCE
  and (report["functions"],report["units"],report["original_files"],report["whole_file_inverse_files"])==(3485,30,206,206)
  and (report["original_groups"],report["original_cases"],report["additional_f64_cases"],report["additional_f64_sessions"])==(35,16365,1124,1175),
  "actual complete E48 source materialization preserves every original denominator")
 need(all(report[k]is False for k in("native_execution_performed","reference_execution_performed","numerical_qualification_transferred",
  "original35_numerically_qualified","f64_view_numerically_qualified","full_pytorch_rewrite_complete")),"source preparation grants no numerical result")
 need(source!=candidate and not source.is_relative_to(candidate)and not candidate.is_relative_to(source),"separate actual source and candidate")

def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--source-repository",type=Path,required=True)
 parser.add_argument("--prepared",type=Path,required=True)
 parser.add_argument("--expected-preparation-sha256",required=True)
 parser.add_argument("--oracle-lock",type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args()
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16)and sys.executable==str(PYTHON),
  "the frozen exact3.12.16 isolated controller")
 source=args.source_repository.absolute();prepared=args.prepared.absolute();candidate=prepared/"candidate";output=args.output.absolute()
 need(all(path.resolve(strict=True)==path and path.is_dir()for path in(source,prepared,candidate)),"actual canonical source/prepared/candidate roots")
 need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
  and all(not output.is_relative_to(path)and not path.is_relative_to(output)for path in(source,prepared,REFERENCE)),
  "fresh disjoint evidence output")
 need(args.oracle_lock.absolute()==REFERENCE/"reference-a/strict-oracle.lock","the original actual private reference lock")
 old_umask=os.umask(0o022);os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});output.mkdir()
 inputs=Inputs();producer=inputs.bind(Path(__file__).resolve());put(output/"executed.py",producer)
 result=dict(schema="heptatorch.noalias-acceptance.actual-candidate-reference-inputs.v1",status="FAIL_ACTUAL_CANDIDATE_REFERENCE_INPUTS",
  source_repository=str(source),prepared=str(prepared),candidate=str(candidate),output=str(output),
  original_umask=old_umask,explicit_umask=0o022,original_reference_stage_timeout_seconds=900,
  unchanged_independent_preparer_outer_timeout_seconds=2100,original_script_sources_changed=False,
  actual_candidate_native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
  original33_executed=False,original35_executed=False,F64_executed=False)
 receipt=None
 try:
  inputs.bind(PYTHON,PYTHON_PIN)
  preparation_path=prepared/"preparation.json";preparation_raw=inputs.bind(preparation_path)
  need(sha(preparation_raw)==args.expected_preparation_sha256,"the caller supplies the whole actual materialization report SHA")
  materialization=json.loads(preparation_raw);validate_materialization(materialization,source,candidate)
  result["actual_preparation_sha256"]=sha(preparation_raw);result["actual_source_admission_sha256"]=materialization["source_admission_sha256"]
  config=json.loads(inputs.bind(candidate/"tools/current_runtime/successor_admission/run-config.json"))
  need(config["actual_complete_source_admission_sha256"]==materialization["source_admission_sha256"],"the same actual candidate source admission")
  for relative,pin in ORIGINALS.items():inputs.bind(source/relative,pin)
  for relative in("tests/pinned_reference_custody.py","tests/current_runtime_process.py","compatibility/pytorch-official-wheel-members.json"):
   need(inputs.bind(candidate/relative,ORIGINALS[relative])==inputs.bind(source/relative,ORIGINALS[relative]),
    "whole unchanged original source and candidate custodian inputs")
  old=json.loads(inputs.bind(REFERENCE/"report.json",INSTALLATION_PIN))
  need(old["status"]=="PASS_TWO_COMPLETE_INDEPENDENT_REFERENCE31216_INSTALLATIONS_AND_ORIGINAL_SNAPSHOTS_ONLY"
   and old["exact_python_version"]==[3,12,16]and old["numerical_qualification_transferred"]is False,
   "the complete actual installations provide inputs only")
  stages={row["name"]:row for row in old["stages"]}
  old_snapshots=stages["original-independent-snapshots"]["original_report"]
  need(old_snapshots["status"]=="PASS_PREPARED_INDEPENDENT_ORIGINAL_REFERENCE_SNAPSHOTS",
   "original preparation source identities come from the complete actual report")
  private_before={};copied={};private_entities=[]
  for role in("a","b"):
   prefix=REFERENCE/("reference-"+role);private_report=stages["original-private-copy-"+role]["original_report"]
   need(old["private_references"][role]==str(prefix)and private_report["prefix"]==str(prefix)
    and private_report["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"and private_report["installation_files"]==17643,
    "exact complete actual private installation role")
   manifest_path=REFERENCE/("private-copy-"+role)/"copied-manifest.json";manifest_raw=inputs.bind(manifest_path)
   need(sha(manifest_raw)==private_report["copied_manifest_sha256"],"whole original private copy manifest")
   copied[role]=json.loads(manifest_raw);private_before[role]=private_census(prefix,copied[role])
   private_entities.append({(row["physical"]["st_dev"],row["physical"]["st_ino"])for row in private_before[role]["files"].values()})
  need(not private_entities[0].intersection(private_entities[1]),"all files in the two complete installations remain physically independent")
  dump(output/"private-installations-before.json",private_before)
  torch_python=REFERENCE/"reference-a/bin/python3.12";inputs.record(torch_python,old_snapshots["inputs"][str(torch_python)])
  inputs.bind(torch_python,PYTHON_PIN)
  for root in(source,candidate):
   need(not(root/"build/pytorch-reference-installed").exists()and not(root/"build/pytorch-reference-installed").is_symlink(),
    "both original snapshot destinations remain fresh")
   need(not(root/"build/pytorch-reference-wheel.whl").exists()and not(root/"build/pytorch-reference-wheel.whl").is_symlink(),
    "both complete independent wheel destinations remain fresh")
  copies={}
  for role,target in(("a",source),("b",candidate)):
   original=REFERENCE/("repository-"+role)/"build/pytorch-reference-wheel.whl"
   inputs.record(original,old_snapshots["inputs"][str(original)]);raw=inputs.bind(original,WHEEL)
   destination=target/"build/pytorch-reference-wheel.whl";copies[str(destination)]=put(destination,raw,0o644)
   need((copies[str(destination)]["physical"]["st_dev"],copies[str(destination)]["physical"]["st_ino"])
    !=(inputs.rows[str(original)]["physical"]["st_dev"],inputs.rows[str(original)]["physical"]["st_ino"]),"new independent complete wheel")
  for name in("pytorch-install.json","pytorch-reference-support-install.json"):
   original=REFERENCE/"repository-a/build"/name;inputs.record(original,old_snapshots["inputs"][str(original)])
   copies[str(source/"build"/name)]=put(source/"build"/name,inputs.bind(original),0o644)
  dump(output/"complete-input-copies.json",copies)
  supervisor_path=source/"tests/current_runtime_process.py"
  supervisor=types.ModuleType("unchanged_candidate_reference_supervisor");supervisor.__file__=str(supervisor_path)
  exec(compile(inputs.bind(supervisor_path,ORIGINALS["tests/current_runtime_process.py"]),str(supervisor_path),"exec",dont_inherit=True,optimize=0),supervisor.__dict__)
  directory=output/"original-preparer-process";directory.mkdir()
  argv=[str(PYTHON),"-I","-S","-B",str(source/"tools/current_runtime/successor_admission/prepare_reference_independent.py"),
   "--source-repository",str(source),"--candidate",str(candidate),"--torch-python",str(torch_python),
   "--oracle-lock",str(args.oracle_lock.absolute()),"--output",str(output/"original")]
  dump(directory/"request.json",dict(argv=argv,cwd=str(source),timeout_seconds=2100))
  try:receipt=supervisor.execute(argv,directory,2100,cwd=source,mirror_stderr=False)
  finally:
   if receipt is None and(directory/"runner.json").exists():receipt=json.loads((directory/"runner.json").read_bytes())
   result["original_preparer_process"]=receipt
  need(clean(receipt),"the original independent preparer exits normally with complete clean streams")
  for channel in("stdout","stderr"):
   raw=inputs.bind(directory/("runner."+channel))
   need(len(raw)==receipt[channel+"_bytes"]and sha(raw)==receipt[channel+"_sha256"],"whole actual original preparer stream")
  need(json.loads(inputs.bind(directory/"runner.json"))==receipt,"complete unchanged original supervisor receipt")

  outer_path=output/"original/report.json";outer_raw=inputs.bind(outer_path);outer=json.loads(outer_raw)
  need(outer["status"]=="PASS_PREPARED_INDEPENDENT_ORIGINAL_REFERENCE_SNAPSHOTS"
   and outer["source_repository"]==str(source)and outer["candidate"]==str(candidate)
   and (outer["actual_preparation_processes"],outer["successful_preparation_processes"],outer["unresolved_preparation_attempts"])==(2,2,0)
   and (outer["installed_members_per_copy"],outer["installed_bytes_per_copy"])==(12567,751277549)
   and all(outer[k]is True for k in("all_inputs_unchanged","all_snapshot_inodes_distinct","all_snapshot_link_counts_one"))
   and all(outer[k]is False for k in("Torch_executed","native_executed","numerical_qualification_transferred","full_pytorch_rewrite_complete")),
   "all original independent preparation assertions and actual two processes")
  original_path=output/"original/original-preparation.json";original_raw=inputs.bind(original_path);original=json.loads(original_raw)
  proof=original["original_prepare_installed"]
  need(original["status"]=="PREPARED_ALL_FIXED_REFERENCE_INPUTS_ONLY"
   and original["source_repository"]==str(source)and original["candidate"]==str(candidate)
   and original["custody_sha256"]==CUSTODY and original["shared_snapshot_pool"]==str(source/"build/pytorch-reference-installed")
   and proof["official_wheel_sha256"]==WHEEL[1]and proof["official_member_anchor_sha256"]==ANCHOR
   and (proof["installed_members"],proof["installed_bytes"])==(12567,751277549)
   and all(original[k]is False for k in("Torch_executed","native_executed","numerical_qualification_transferred"))
   and proof["Torch_executed"]is False and proof["native_executed"]is False,
   "the unchanged inner original report belongs to this actual candidate")
  independence=inputs.bind(output/"original/snapshot-independence.json")
  need(sha(independence)==outer["snapshot_independence_sha256"],"entire original independent snapshot evidence")
  for name in("pytorch-install.json","pytorch-reference-support-install.json"):
   need(inputs.bind(candidate/"build"/name)==inputs.bind(source/"build"/name),"same complete original pip provenance")
  for path,record in copies.items():need(observation(path)==record,"every copied original reference input is unchanged")
  for role in("a","b"):
   need(private_census(REFERENCE/("reference-"+role),copied[role])==private_before[role],
    "all complete private Python and reference files retain their byte mode and physical identities")
  need(not any(name=="torch"or name.startswith("torch.")for name in sys.modules),"controller never imports Torch")
  inputs.recheck()
  private_raw=(output/"private-installations-before.json").read_bytes();packed=gzip.compress(private_raw,mtime=0)
  need(gzip.decompress(packed)==private_raw,"entire private census gzip");put(output/"private-installations-before.json.gz",packed)
  result.update(status="PASS_ACTUAL_CANDIDATE_FIXED_REFERENCE_INPUTS_ONLY",
   original_reference_custody_report=dict(path=str(original_path),bytes=len(original_raw),sha256=sha(original_raw),
    status=original["status"]),original_independent_preparer_report=dict(path=str(outer_path),bytes=len(outer_raw),sha256=sha(outer_raw)),
   original_snapshot_independence_sha256=sha(independence),private_before_sha256=sha(private_raw),
   private_before_gzip_bytes=len(packed),private_before_gzip_sha256=sha(packed),
   installed_members_per_copy=12567,installed_bytes_per_copy=751277549,private_installation_files_per_copy=17643,
   all_original_private_censuses_unchanged=True,all_original_input_bytes_modes_and_physical_identities_unchanged=True,
   private_fixed_three_loaded_reference_gate_run=False,original_preparation_processes=2,
   actual_private_torch_python=str(torch_python),oracle_lock=str(args.oracle_lock.absolute()))
 except BaseException:result["error"]=traceback.format_exc()
 result["inputs"]=inputs.rows;raw=encoded(result);put(output/"report.json",raw);packed=gzip.compress(raw,mtime=0)
 need(gzip.decompress(packed)==raw,"entire result report gzip");put(output/"report.json.gz",packed)
 summary=dict(status=result["status"],report_path=str(output/"report.json"),report_bytes=len(raw),report_sha256=sha(raw),
  gzip_bytes=len(packed),gzip_sha256=sha(packed),native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
  reference_custody_report=result.get("original_reference_custody_report"))
 dump(output/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_ACTUAL_CANDIDATE_FIXED_REFERENCE_INPUTS_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())


