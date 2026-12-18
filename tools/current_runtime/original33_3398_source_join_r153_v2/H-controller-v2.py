"""Materialize one immutable original33 source candidate and execute only its source gate."""
import argparse,base64,hashlib,json,os,shutil,stat,subprocess,sys,time,traceback,zlib
from pathlib import Path

def need(x,m):
 if not x:raise ValueError("original33 source controller: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 path=Path(path).absolute();first=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(first.st_mode) and not path.is_symlink(),"canonical regular file")
 raw=path.read_bytes();last=path.lstat()
 identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(identity(first)==identity(last) and len(raw)==first.st_size,"whole unchanged file read")
 need(expected is None or pin(raw)==expected,"whole fixed file bytes")
 return raw
def inventory(root):
 result={}
 for base,dirs,files in os.walk(root,followlinks=False):
  base=Path(base)
  for name in dirs:
   p=base/name;need(not p.is_symlink() and p.resolve(strict=True)==p and p.is_dir(),"regular inherited directory")
  for name in files:
   p=base/name;raw=read(p);result[str(p.relative_to(root))]=dict(pin(raw),mode=stat.S_IMODE(p.stat().st_mode))
 return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--spec",type=Path,required=True);args=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated original Python policy")
 spec_raw=read(args.spec);spec=json.loads(spec_raw)
 need(spec["schema"]=="heptatorch.original33-8773-fixed-execution-spec.r153.v1","exact original33 source execution spec")
 read(Path(__file__).resolve(),spec["controller"])
 root=Path(spec["root"]);candidate=Path(spec["candidate"]);predecessor=Path(spec["predecessor"])
 need(root==Path("/data/heptatorch-original35-8773-source33-r153-v2") and candidate==root/"candidate","fixed fresh candidate subtree")
 need(not root.exists() and root.resolve()==root and predecessor.resolve(strict=True)==predecessor and predecessor.is_dir(),"fresh candidate and exact retained predecessor")
 packed=read(spec["package_path"],spec["package_gzip"])
 z=zlib.decompressobj(16+zlib.MAX_WBITS);package_raw=z.decompress(packed,spec["base_package_raw"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail,"whole single package gzip stream")
 package_raw+=z.flush();need(pin(package_raw)==spec["base_package_raw"],"entire retained uncompressed188-file base package")
 package=json.loads(package_raw)
 need(package["schema"]=="heptatorch.original33-3398-complete-overlay.r153.v1" and package["candidate"]=="/data/heptatorch-original35-8773-source33-r153-v1/candidate","exact retained base candidate")
 supplement_packed=read(spec["supplement_path"],spec["supplement_gzip"])
 sz=zlib.decompressobj(16+zlib.MAX_WBITS);supplement_raw=sz.decompress(supplement_packed,spec["supplement_raw"]["bytes"]+1)
 need(sz.eof and not sz.unused_data and not sz.unconsumed_tail,"whole single supplemental gzip stream")
 supplement_raw+=sz.flush();need(pin(supplement_raw)==spec["supplement_raw"],"complete supplemental package")
 supplement=json.loads(supplement_raw)
 need(supplement["schema"]=="heptatorch.original33-3398-exact-final-overlay.r153.v2" and supplement["candidate"]==str(candidate),"exact supplemental candidate identity")
 need(supplement["base_package_raw"]==spec["base_package_raw"],"supplement binds every retained base byte")
 changed={"tests/current_runtime_generator_binding.py","tools/current_runtime/successor_admission/derivations.json","tools/current_runtime/successor_admission/run-config.json"}
 need(set(supplement["files"])==set(supplement["pins"])==set(supplement["previous_pins"])==changed,"exact three dependency-identity overlay files")
 for name in sorted(changed):
  need(package["pins"][name]==supplement["previous_pins"][name],"original whole file pin retained")
  need(pin(base64.b64decode(package["files"][name],validate=True))==supplement["previous_pins"][name],"complete old supplemental member")
  need(pin(base64.b64decode(supplement["files"][name],validate=True))==supplement["pins"][name],"complete new supplemental member")
  package["files"][name]=supplement["files"][name];package["pins"][name]=supplement["pins"][name]
 package["candidate"]=supplement["candidate"];package["complete_preparation_report"]=supplement["complete_preparation_report"]
 package_raw=enc(package)
 need(pin(package_raw)==supplement["final_package_raw"]==spec["package_raw"],"complete exact final188-file package")
 need(package["schema"]=="heptatorch.original33-3398-complete-overlay.r153.v1" and package["candidate"]==str(candidate) and package["predecessor"]==str(predecessor),"whole prepared candidate identity")
 need(len(package["files"])==len(package["pins"])==188,"all188 declared overlay members")
 prior={}
 for name,expected in spec["prior_pins"].items():
  p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"prior repository-relative source")
  prior[name]=pin(read(predecessor/p,expected))
 inherited=inventory(predecessor)
 root.mkdir(mode=0o700)
 (root/"spec.json").write_bytes(spec_raw)
 (root/"controller.py").write_bytes(read(Path(__file__).resolve(),spec["controller"]))
 shutil.copytree(predecessor,candidate,copy_function=shutil.copy2,symlinks=False)
 need(inventory(candidate)==inherited,"every inherited candidate file copied exactly")
 need(inventory(predecessor)==inherited,"complete original candidate remains unchanged")
 for name,value in package["files"].items():
  p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"declared repository-relative overlay")
  raw=base64.b64decode(value,validate=True);need(pin(raw)==package["pins"][name],"entire overlay member")
  target=candidate/p;target.parent.mkdir(parents=True,exist_ok=True)
  need(target.parent.resolve()==target.parent and not target.is_symlink(),"regular private candidate output")
  target.write_bytes(raw);read(target,package["pins"][name])
 prepared={name:pin(read(candidate/name,expected)) for name,expected in package["pins"].items()}
 preflight=candidate/"tools/current_runtime/successor_admission/preflight_original.py"
 configuration=candidate/"tools/current_runtime/successor_admission/run-config.json"
 read(preflight,spec["preflight"]);read(configuration,spec["configuration"])
 materialization=dict(status="COMPLETE_FRESH_SOURCE_CANDIDATE_MATERIALIZED",source_sha256=spec["source_sha256"],native_sha256=spec["native_sha256"],
  whole_spec=pin(spec_raw),whole_package=pin(package_raw),all_prior_pins=prior,all_inherited_files=inherited,all_overlay_files=prepared,
  predecessor=str(predecessor),candidate=str(candidate),original33_executed=False,native_executed=False,Torch_executed=False)
 (root/"materialization.json").write_bytes(enc(materialization))
 argv=[sys.executable,"-I","-S","-B",str(preflight),"--output",str(root/"source33")]
 started=time.monotonic()
 with (root/"source33.stdout").open("xb") as stdout,(root/"source33.stderr").open("xb") as stderr:
  process=subprocess.run(argv,cwd=candidate,env={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1","PYTHONNOUSERSITE":"1"},stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=1700,check=False)
 streams={name:pin(read(root/name)) for name in ("source33.stdout","source33.stderr")}
 after={name:pin(read(candidate/name,expected)) for name,expected in package["pins"].items()}
 need(after==prepared and read(args.spec)==spec_raw,"complete frozen inputs unchanged after original source gate")
 report_raw=read(root/"source33/report.json");report=json.loads(report_raw)
 need(report["source_sha256"]==spec["source_sha256"] and report["native_sha256"]==spec["native_sha256"],"actual report source and image")
 need([row["name"] for row in report["stages"]]==spec["ordered_stages"] and len(report["stages"])==33,"all original33 stages in original order")
 need((report["original_group_count"],report["original_case_count"],report["mandatory_f64_cases"],report["mandatory_f64_sessions"])==(35,16365,1124,1175),"every original complete denominator")
 failures=[row["name"] for row in report["stages"] if row["status"]=="FAIL"]
 need(report["failures"]==failures and all(row["status"] in ("PASS_SOURCE_ADMISSION_ONLY","FAIL") for row in report["stages"]),"unmodified complete original stage outcomes")
 need(report["status"]==("FAIL_SOURCE_PREFLIGHT" if failures else "PASS_SOURCE_ADMISSION_ONLY") and process.returncode==(1 if failures else 0),"real original exit matches original report")
 need(report["numerical_execution_performed"] is False and report["native_executable_executed"] is False and report["original35_qualified"] is False and report["full_pytorch_rewrite_complete"] is False,"original source-only scope")
 stage_files={}
 for row in report["stages"]:
  if row.get("return_value_serialized") is True:
   stage_files[row["name"]+".json"]=pin(read(root/"source33"/(row["name"]+".json"),dict(bytes=row["result_bytes"],sha256=row["result_sha256"])))
 execution=dict(schema="heptatorch.original33-8773-complete-actual-source-execution.r153.v1",
  status="FAIL_COMPLETE_ACTUAL_SOURCE33" if failures else "PASS_COMPLETE_ACTUAL_SOURCE33",
  source_sha256=spec["source_sha256"],native_sha256=spec["native_sha256"],functions=3398,units=29,
  command=argv,cwd=str(candidate),actual_exit_code=process.returncode,elapsed_seconds=time.monotonic()-started,
  stdout=streams["source33.stdout"],stderr=streams["source33.stderr"],stdout_EOF=True,stderr_EOF=True,
  complete_original_report=pin(report_raw),complete_original_stage_outputs=stage_files,stages=report["stages"],failures=failures,
  original_stages=33,original_group_count=35,original_case_count=16365,mandatory_f64_cases=1124,mandatory_f64_sessions=1175,
  all188_overlay_inputs_unchanged=True,original_source_assertions_preserved=True,
  universal_family_noninterference_proved=False,native_executed=False,Torch_executed=False,
  original35_qualified=False,default_promoted=False,full_pytorch_rewrite_complete=False)
 (root/"execution-report.json").write_bytes(enc(execution))
 print(json.dumps({k:execution[k] for k in ("status","actual_exit_code","original_stages","failures","complete_original_report")},sort_keys=True),flush=True)
 return process.returncode
if __name__=="__main__":
 try:raise SystemExit(main())
 except SystemExit:raise
 except BaseException:
  root=Path("/data/heptatorch-original35-8773-source33-r153-v2")
  if root.is_dir():
   (root/"controller-failure.json").write_bytes(enc(dict(status="INCOMPLETE_OR_REFUSED_ORIGINAL33_SOURCE_EXECUTION",traceback=traceback.format_exc(),native_executed=False,Torch_executed=False,original35_qualified=False)))
  raise
