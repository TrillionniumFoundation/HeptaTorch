"""Stage a complete frozen original33 overlay and run the unchanged 33-source population."""
import base64,gzip,hashlib,json,os,shutil,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def load(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def ordinary(path):
 path=Path(path);s=path.lstat()
 assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and path.resolve(strict=True)==path
 return path.read_bytes()
def verify(path,row):
 raw=ordinary(path);assert pin(raw)==row,str(path);return raw
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
 request=json.loads(ordinary(HERE/"request.json"))
 for name,row in request["code"].items():verify(HERE/name,row)
 verify(Path(request["python"]),request["python_pin"])
 compressed=verify(Path(request["overlay"]),request["overlay_pin"])
 package_raw=gzip.decompress(compressed);assert pin(package_raw)==request["package_pin"]
 package=json.loads(package_raw)
 old=Path(package["predecessor"]);candidate=Path(package["candidate"])
 assert candidate==Path(request["candidate"]) and not candidate.exists()
 suffix="tools/current_runtime/successor_admission"
 config_raw=ordinary(old/suffix/"run-config.json")
 assert sha(config_raw)=="db1e20488938bba79b255f5ae33e7bd4375aba60ce1d197ba707718ef27ab03c"
 old_config=json.loads(config_raw)
 old_ledger_raw=ordinary(old/suffix/"derivations.json");old_ledger=json.loads(old_ledger_raw)
 assert sha(old_ledger_raw)==old_config["derivations_sha256"]
 inventory=json.loads(ordinary(old/suffix/"original-inputs.json"))
 registered={**inventory["original_files"],**old_config["additional_original_inputs"]}
 assert len(registered)==206 and len(old_ledger["files"])==52
 before={}
 for relative,original in registered.items():
  raw=ordinary(old/relative)
  expected=old_ledger["files"][relative]["derived_sha256"] if relative in old_ledger["files"] else original
  assert sha(raw)==expected,relative
  before[relative]=pin(raw)
 for relative,digest in old_config["helper_inputs"].items():
  raw=ordinary(old/relative);assert sha(raw)==digest,relative;before[relative]=pin(raw)
 for directory,dirs,names in os.walk(old,followlinks=False):
  for name in dirs:
   assert not (Path(directory)/name).is_symlink()
  for name in names:
   path=Path(directory)/name
   assert stat.S_ISREG(path.lstat().st_mode) and not path.is_symlink(),str(path)
 shutil.copytree(old,candidate,copy_function=shutil.copy2,ignore=shutil.ignore_patterns("__pycache__"))
 for relative,text in package["files"].items():
  rel=Path(relative);assert not rel.is_absolute() and ".." not in rel.parts
  raw=base64.b64decode(text,validate=True);assert pin(raw)==package["pins"][relative]
  path=candidate/rel;path.parent.mkdir(parents=True,exist_ok=True)
  if path.exists():assert path.is_file() and not path.is_symlink()
  path.write_bytes(raw)
 profile=json.loads(ordinary(candidate/suffix/"actual-profile.json"))
 source=ordinary(Path(profile["build_directory"])/"runtime.hepta")
 assert sha(source)==profile["source_sha256"]==request["source_sha256"]
 original_root=Path(old_config["original_repository"])
 canonical=ordinary(original_root/"tools/current_runtime/source/runtime.hepta")
 transition=load(candidate/suffix/"transition.py","source33_frozen_complete_transition")
 contract=json.loads(ordinary(candidate/suffix/"source-transition.json"))
 bodies=transition.bodies(source,3397)
 selected=set(contract["changed"])|set(contract["added"])
 delta=transition.HEADER+b"".join(body for name,body in bodies.items() if name in selected)
 delta_path=candidate/suffix/"delta.hepta"
 assert pin(delta)==package["pins"][suffix+"/delta.hepta"]
 delta_path.write_bytes(delta)
 restored,source_inverse=transition.restore(source,canonical,delta,contract)
 assert restored==canonical and source_inverse["whole_round_trip_exact"] is True
 for relative,row in package["pins"].items():verify(candidate/relative,row)
 for relative,row in before.items():verify(old/relative,row)
 new_config=json.loads(ordinary(candidate/suffix/"run-config.json"))
 for relative,digest in new_config["helper_inputs"].items():
  assert sha(ordinary(candidate/relative))==digest,relative
 for spelling,digest in new_config["component_admission_inputs"].items():
  assert sha(ordinary(Path(spelling)))==digest,spelling
 (HERE/"stage-report.json").write_bytes(encoded(dict(
  status="PASS_COMPLETE_FROZEN_OVERLAY_STAGED",candidate=str(candidate),old_candidate=str(old),
  unchanged_predecessor_inputs=before,files=package["pins"],source_inverse=source_inverse,
  original_source33_executed=False,native_executed=False,Torch_executed=False)))
 supervisor=load(HERE/"process.py","original_source33_full_process_supervisor")
 terminal_dir=HERE/"terminal";terminal_dir.mkdir(exist_ok=False)
 output=HERE/"source33"
 command=[request["python"],"-I","-S","-B",str(candidate/suffix/"preflight_original.py"),"--output",str(output)]
 terminal=supervisor.execute(command,terminal_dir,request["timeout_seconds"],cwd=candidate)
 report_path=output/"report.json"
 observed=json.loads(report_path.read_bytes()) if report_path.exists() else None
 files={}
 for path in sorted(output.rglob("*")) if output.exists() else []:
  if path.is_file():
   raw=ordinary(path);files[str(path.relative_to(output))]=pin(raw)
   if path.suffix==".json":
    destination=path.with_suffix(path.suffix+".gz")
    with destination.open("xb") as stream:stream.write(gzip.compress(raw,compresslevel=9,mtime=0))
    files[str(destination.relative_to(output))]=pin(ordinary(destination))
 terminal_files={name:pin(ordinary(terminal_dir/name)) for name in ("runner.json","runner.stdout","runner.stderr")}
 full=(terminal.get("exit_code")==0 and terminal.get("stdout_EOF") is True
  and terminal.get("stderr_EOF") is True and not terminal.get("forced_cleanup")
  and not terminal.get("cleanup_errors") and not terminal.get("running_descendants_after_cleanup")
  and observed is not None and observed["status"]=="PASS_SOURCE_ADMISSION_ONLY"
  and len(observed["stages"])==33 and not observed["failures"])
 result=dict(schema="heptatorch.original35.actual-a38-source33-execution.r151.v1",
  status="PASS_COMPLETE_ACTUAL_SOURCE33" if full else "FAIL_OR_INCOMPLETE_ACTUAL_SOURCE33",
  candidate=str(candidate),source_sha256=request["source_sha256"],native_sha256=profile["native_sha256"],
  source33_report_path=str(report_path),source33_report=pin(ordinary(report_path)) if report_path.exists() else None,
  stage_count=len(observed["stages"]) if observed else 0,failures=observed["failures"] if observed else None,
  terminal=terminal,terminal_files=terminal_files,outputs=files,native_executed=False,Torch_executed=False,
  original35_qualified=False,numerical_qualification_transferred=False)
 (HERE/"execution-report.json").write_bytes(encoded(result))
 print(json.dumps(dict(status=result["status"],stages=result["stage_count"],failures=result["failures"],
  report=result["source33_report"],terminal=terminal_files)),flush=True)
 return 0 if full else 1
if __name__=="__main__":raise SystemExit(main())
