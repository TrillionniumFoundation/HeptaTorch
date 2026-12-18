"""Run the complete entry-profile derivation and original helper controls."""
import argparse,hashlib,json,sys,traceback,types
from pathlib import Path
PACKAGE=Path("tools/current_runtime/f64_factory3485_noalias_profile_v1")
BASIS="e406b668bddfba15509739c5e22f8c658f3a3d18bdf01f97f707022d733fd33a"
RUNNER="4dda72e64ea008a16e8c8929bbcf1bda71ae50c071bf29ad5c8ddb13b4eace8e"
GENERATOR="db16cbe0f888a233b773dc2a32785e6df53ee62d94cb600d5dfe5268adf9349c"
PYTHON="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,raw):
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644)
 assert path.read_bytes()==raw
def run(args,out):
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
 assert sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16)
 repo=args.repository.resolve(strict=True); package=repo/PACKAGE
 basis_path=package/"basis-entry-profile.py"
 basis_raw=basis_path.read_bytes();assert sha(basis_raw)==BASIS
 B=types.ModuleType("entry_profile_original_bound_reader");B.__file__=str(basis_path);sys.modules[B.__name__]=B
 exec(compile(basis_raw,str(basis_path),"exec",dont_inherit=True,optimize=0),B.__dict__)
 inputs=B.Inputs();assert inputs.bind(basis_path,BASIS)==basis_raw
 inputs.bind(Path(__file__).resolve())
 runner=B.load(package/"basis/source_runner.py","entry_profile_original_process_runner",inputs,RUNNER)
 generator=args.generator.resolve(strict=True);inputs.bind(generator,GENERATOR)
 python=Path(sys.executable).resolve(strict=True)
 assert len(inputs.bind(python,PYTHON))==13363368
 cold=args.cold_consumer.resolve(strict=True)
 lock_raw=inputs.bind(cold/"inputs.json",args.expected_cold_lock_sha256);lock=B.parse(lock_raw)
 assert lock["profile"]=="SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS"
 for name,record in lock["files"].items():inputs.record(cold/name,record)
 prior=args.prior_helper.resolve(strict=True)
 for relative in ("previous-ordered/inputs.json","previous-unordered/inputs.json","previous-entry/inputs.json","metadata/recipes_core.py","metadata/profile_interface.py"):
  inputs.bind(prior/relative)
 before=dict(inputs.records)
 derivation=runner.process([str(python),"-I","-S","-B",str(generator),"--repository",str(repo),
  "--output",str(out/"derivation"),"--cold-consumer",str(cold),
  "--expected-cold-lock-sha256",args.expected_cold_lock_sha256],repo,out/"derivation-process")
 derivation_raw=inputs.bind(out/"derivation/report.json");derived=B.parse(derivation_raw)
 assert derived["status"]=="PASS_COMPLETE_PROFILE_SOURCE_DERIVATION_ONLY" and derived["helper_controls_executed"] is False
 for name,record in derived["produced"].items():inputs.record(package/name,record)
 controls=runner.process([str(python),"-I","-S","-B",str(package/"helper_controls.py"),
  "--package",str(package),"--output",str(out/"controls"),"--cold-consumer",str(cold),
  "--reject-cold-consumer",str(prior/"previous-unordered"),
  "--reject-previous-source-consumer",str(prior/"previous-ordered"),
  "--reject-entry-source-consumer",str(prior/"previous-entry"),
  "--metadata-basis",str(prior/"metadata/recipes_core.py"),
  "--profile-interface",str(prior/"metadata/profile_interface.py")],repo,out/"controls-process")
 controls_raw=inputs.bind(out/"controls/report.json");checked=B.parse(controls_raw)
 assert checked["status"]=="PASS_PHYSICAL_INPUT_REFUSALS_AND_SOURCE_PROCESS_ISOLATION_ONLY"
 assert checked["refusal_count"]==len(checked["refusals"])==12 and all(r["rejected"] is True for r in checked["refusals"])
 assert checked["complete_actual_backend_files"]==len(lock["files"])+1
 assert checked["rejected_complete_consumer_lock"]["rejected"] is True
 assert checked["rejected_previous_source_consumer_lock"]["rejected"] is True
 assert checked["rejected_entry_source_consumer_lock"]["rejected"] is True
 assert checked["permanent_source_audit_hook_enforced_in_child"] is True
 assert checked["subsequent_parent_source_child_started"] is True
 assert checked["metadata_recipe_syntax_control"]["complete_inverse_verified"] is True
 assert checked["metadata_recipe_syntax_control"]["complete_module_compiled"] is True
 assert checked["actual_final_cold_pair_reader_executed"] is False and checked["native_artifacts_admitted"] is False
 assert len(checked["original_source_processes"])==2
 for terminal in checked["original_source_processes"]:
  assert terminal["exit_code"]==0 and not terminal["timed_out"] and terminal["stdout_EOF"] and terminal["stderr_EOF"]
  assert terminal["request"]["timeout_seconds"]==1200 and terminal["request"]["cleanup_seconds"]==15
  assert terminal["request"]["address_space_bytes"]==4*(1<<30) and len(terminal["request"]["cpus"])==1
  assert terminal["stderr"]["bytes"]==0
  for stream in ("stdout","stderr"):inputs.record(Path(terminal[stream]["path"]),terminal[stream])
 for stage in ("derivation-process","controls-process"):
  for name in ("request.json","terminal.json","stdout","stderr"):inputs.bind(out/stage/name)
 inputs.recheck()
 assert all(inputs.records[name]==record for name,record in before.items())
 return dict(schema="heptatorch.noalias3485.complete-profile-helper-execution.v1",
  status="PASS_NOALIAS_PROFILE_SOURCE_AND_ALL_HELPER_CONTROLS_ONLY",
  source=dict(bytes=11598882,sha256="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"),
  source_derivation=derived,complete_helper_controls=checked,
  source_processes=[derivation,controls],original_refusals=10,additional_previous_source_refusal=1,additional_BF_source_refusal=1,
  original_process_budget_preserved=True,original_inputs_unchanged=True,complete_inputs=inputs.records,
  original_source_interpreter=dict(path=str(python),**inputs.records[str(python)]),
  actual_two_cold_admitted=False,native_executed=False,Torch_executed=False,
  original33_source_gates_executed_here=False,original35_numerically_qualified=False,
  full_pytorch_rewrite_complete=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("repository","output","generator","cold-consumer","prior-helper"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--expected-cold-lock-sha256",required=True)
 args=p.parse_args();out=args.output.absolute()
 assert out.parent.resolve(strict=True)==out.parent and not out.exists() and not out.is_symlink()
 out.mkdir(mode=0o755)
 write(out/"executed.py",Path(__file__).resolve(strict=True).read_bytes())
 failed=False
 try:report=run(args,out)
 except BaseException:
  failed=True;report=dict(status="FAIL_NOALIAS_PROFILE_DERIVATION_OR_HELPER_CONTROLS",complete_traceback=traceback.format_exc(),
   actual_two_cold_admitted=False,native_executed=False,Torch_executed=False,original35_numerically_qualified=False)
 raw=encoded(report);write(out/"report.json",raw)
 print(json.dumps(dict(status=report["status"],report_bytes=len(raw),report_sha256=sha(raw)),sort_keys=True))
 return int(failed)
if __name__=="__main__":raise SystemExit(main())
