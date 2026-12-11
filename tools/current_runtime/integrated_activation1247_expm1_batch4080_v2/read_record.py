#!/usr/bin/env python3
"""Purely replay original native255 cases4080..4095 and every complete physical byte."""
import argparse
from collections import OrderedDict
import hashlib,importlib.util,json,math,stat,sys,traceback
from pathlib import Path
TARGET_HERE=Path(__file__).resolve().parent
HERE=TARGET_HERE.parent/"integrated_activation1247_expm1_qualification_v2"
ROOT=HERE.parents[2]
FIRST,STOP=4080,4096
ORIGINAL_READER="27e56af2b6f7a8cc754f52c574b89b45fdb8a236250f720f27b3045ff376498b"
FULL_CONTRACT="830798cabf52c4e374409e7c905e41d218814630eecc0b4b48d4df182c7f60a7"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
FROZEN_REPLAY="fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
ORIGINAL_REPLAY_NATIVE="cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"
def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, 'complete source pin: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def census(directory):
    rows = set()
    for path in directory.rglob('*'):
        need(not path.is_symlink(), 'no symbolic link in original evidence')
        if path.is_file():
            rows.add(str(path.relative_to(directory)))
        else:
            need(path.is_dir(), 'no special file in original evidence')
    return rows

def pure_audit(event, arguments):
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.posix_spawnp',
                 'os.fork', 'os.forkpty', 'resource.prlimit', 'resource.setrlimit'):
        raise RuntimeError('pure Expm1 reader refuses live execution or limit changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure Expm1 reader refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure Expm1 reader refuses live process observations')

def run(args):
 need(sys.version_info[:2]==(3,12) and __debug__ and not sys.flags.optimize and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch" not in sys.modules,"pure isolated unoptimized CPython3.12")
 need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"whole externally pinned pure reader")
 sys.addaudithook(pure_audit)
 directory=args.directory.resolve(strict=True);output=args.output.absolute()
 need(output.resolve()==output and output!=directory and directory not in output.parents,"fresh pure output outside actual evidence")
 output.mkdir(parents=True,exist_ok=False);sys.pycache_prefix=str(output/"NO_BYTECODE_CACHE")
 library_path=ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
 lib=load(library_path,"expm1_original_physical_replay",FROZEN_REPLAY)
 try:
  lib.read(library_path,FROZEN_REPLAY);this=lib.read(Path(__file__).resolve(),args.expected_reader_sha256)
  report=lib.jsonfile(directory/"report.json",args.expected_report_sha256)
  target=lib.jsonfile(TARGET_HERE/"source-contract.json",args.expected_target_contract_sha256)
  need(target["schema"]=="heptatorch.expm1-preserve.original-native255-target.v1"
   and target["candidate_source_sha256"]==SOURCE
   and target["original_full_qualification_contract_sha256"]==FULL_CONTRACT
   and target["indices"]==list(range(FIRST,STOP))
   and target["first_case"]==FIRST and target["cases"]==STOP-FIRST==16
   and target["native_processes"]==1 and target["lifecycle_cases"]==0
   and target["local_inputs"]["read_record.py"]==args.expected_reader_sha256,"externally pinned exact original batch scope")
  for name,pin in target["local_inputs"].items():lib.read(TARGET_HERE/name,pin)
  derivation=lib.jsonfile(TARGET_HERE/"reader-derivation.json",target["local_inputs"]["reader-derivation.json"])
  original=lib.read(HERE/"read_record.py",ORIGINAL_READER)
  need(derivation["original_sha256"]==ORIGINAL_READER and derivation["derived_sha256"]==sha(this),"whole original/derived reader identities")
  back=this.decode()
  for edit in reversed(derivation["edits"]):
   need(back.count(edit["after"])==edit["count"]==1,"one entire reader inverse anchor")
   back=back.replace(edit["after"],edit["before"],edit["count"])
  need(back.encode()==original,"entire original6394+42 pure reader recovered byte for byte")
  need(report["source_contract_sha256"]==FULL_CONTRACT
   and report["target_source_contract_sha256"]==args.expected_target_contract_sha256
   and report["target_reader_sha256"]==args.expected_reader_sha256
   and report["target_driver_sha256"]==target["local_inputs"]["qualify.py"]
   and report["indices"]==target["indices"]
   and report["selected_cases_sha256"]==target["selected_cases_sha256"]
   and report["first_case"]==FIRST
   and report["full6394_and42_native_qualification_claimed"] is False,
   "one actual independent batch producer and reader contract")
  need(report["schema"]=="heptatorch.expm1-preserve.original-native255-target-report.v1" and report["status"]=="PASS_ORIGINAL_NATIVE255_CASES4080_TO4095","whole original16 batch qualification")
  gradients=target["gradient_cases"]
  exact=dict(cases=16,gradient_cases=gradients,no_gradient_cases=16-gradients,first_backwards=gradients,repeat_backwards=gradients,lifecycle_cases=0,
   lifecycle_successful_backwards=0,lifecycle_backward_refusals=0,extra_freed_saved_engine_diagnostics=0,stale_handle_refusals=0,
   matrix_and_lifecycle_backward_commands=2*gradients,native_processes=1)
  need(all(report[k]==v for k,v in exact.items()),"all exact original native denominators")
  for key in ("raw_F32_words_exact","NaN_payload_bitwise_identity_claimed","NaN_sign_and_quiet_bit_exact","zero_classification_and_sign_exact",
   "original_full_reference_observations_unchanged","first_leaf_words_compared_to_independent_direct_reference","input_seed_output_leaf_aliases_observed",
   "actual_first_and_repeated_leaf_metadata_observed","two_cold_builds_checked","frozen_input_matrix_unchanged","all_inputs_unchanged",
   "native_executed","Torch_executed","whole_Owner_audits_at_all_matrix_phases","all_failed_outer_packets_preserve_entire_Owner"):
   need(report[key] is True,"original exact execution predicate "+key)
  need(report["finite_relative_tolerance"]==report["finite_absolute_tolerance"]==0
   and report["native_direct_gradient_metadata_or_object_alias_observed"] is False
   and report["qualification_of_other_candidates_transferred"] is False,"precise numerical and observable scope")
  need(report["reference_custody"]["installed_before_members"]==report["reference_custody"]["installed_after_members"]==12567
   and len(report["reference_custody"]["original_eleven_checks"])==11 and all(v is True for v in report["reference_custody"]["original_eleven_checks"].values()),"all original provenance and full installed census")
  actual_files=census(directory);evidence_manifest={}
  for relative in sorted(actual_files):
   raw=lib.read(lib.inside(directory,relative));evidence_manifest[relative]=dict(bytes=len(raw),sha256=sha(raw))
  sources=lib.jsonfile(directory/"source-input-manifest.json",report["source_input_manifest_sha256"])
  for spelling,row in sources.items():
   frozen_bytes=lib.read(lib.inside(directory,row["snapshot"]),row["sha256"]);current=lib.read(Path(spelling),row["sha256"])
   need(current==frozen_bytes and len(current)==row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],"every whole source/build input equals actual snapshot")
  contract=lib.jsonfile(HERE/"source-contract.json",report["source_contract_sha256"])
  inputs=lib.jsonfile(HERE/"input-contract.json",report["input_contract_sha256"])
  producer_path=HERE/"qualify.py";producer=load(producer_path,"expm1_actual_producer",sources[str(producer_path)]["sha256"]);common=producer.common
  gate=load(HERE/"gate.py","expm1_actual_numeric_and_lifecycle_predicates",contract["local_inputs"]["gate.py"])
  helper=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","expm1_replayed_capture_helpers",common.HELPERS);ctx=helper.helpers()
  project=load(HERE/"project.py","expm1_replayed_source_bridge",contract["local_inputs"]["project.py"])
  strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","expm1_replayed_strict_observer",common.STRICT)
  cases_module=load(HERE/"cases.py","expm1_all_original_cases",contract["local_inputs"]["cases.py"])
  frozen_reader=load(HERE/"frozen_reference.py","expm1_original_fixed_reference",contract["local_inputs"]["frozen_reference.py"])
  fixed=frozen_reader.read(lib.read,report["frozen_reference_directory"],cases_module,inputs)
  profile=lib.jsonfile(directory/"profile.json");physical=lib.jsonfile(directory/"two-cold-admission.json")
  need(report["source_sha256"]==contract["candidate_source_sha256"]==profile["source_sha256"]
   and report["native_sha256"]==profile["native_sha256"] and report["functions"]==profile["functions"]==contract["candidate_functions"],"one exact source and actual machine image")
  profile_module=load(ROOT/"tools/current_runtime/successor_admission/profile.py","expm1_replayed_two_cold_inverse",common.PROFILE)
  replay_profile,replay_physical=profile_module.admit_pair(Path(profile["build_directory"]),Path(profile["second_build_directory"]),project.verify_source,
   expected_build_sha256=(profile["build_sha256"],profile["second_build_sha256"]),bind=lib.read)
  need(replay_profile==profile and replay_physical==physical,"complete two-cold and actual native-to800 source inverse")
  cases=lib.jsonfile(directory/"cases-input.json");lifecycle=lib.jsonfile(directory/"lifecycle-input.json")
  need(cases==cases_module.cases() and len(cases)==6394 and cases_module.summary(cases)==inputs["matrix"]==report["matrix"]
   and cases_module.digest(cases)==inputs["cases_sha256"] and lifecycle==cases_module.lifecycle_cases() and len(lifecycle)==42
   and cases_module.digest(lifecycle)==inputs["lifecycle_sha256"],"every original case and full premeasurement order")
  selected=cases[FIRST:STOP]
  need([row["index"] for row in selected]==target["indices"]
   and cases_module.digest(selected)==target["selected_cases_sha256"]
   and sum(row["requires_grad"] for row in selected)==gradients,
   "selected original batch bytes and exact gradient denominator")
  actual_rows=lib.jsonlines(directory/"actual-cases.jsonl")
  need(len(actual_rows)==16 and report["lifecycle_refusals_preserve_all_public_physical_storage_and_version"] is False
   and report["extra_engine_diagnostics_preserve_all_public_physical_state"] is False,
   "all and only16 actual outcomes without lifecycle credit")
  processes=lib.jsonfile(directory/"native-processes.json",report["native_processes_sha256"])
  need(math.ceil(len(cases)/producer.BATCH)==400 and producer.BATCH==16 and FIRST%producer.BATCH==0 and len(processes)==1 and len({p["pid"] for p in processes})==1,"one original bounded native255 child")
  class Owners(lib.OwnerReader):
   def __init__(self,root,rows):
    self.directory=root;self.rows=rows;self.cache=OrderedDict();self.observed=set()
    actual={str(p.relative_to(root)) for p in (root/"owners").iterdir()}
    need(actual=={r["path"] for r in rows.values()},"all declared physical Owner archives")
  owners=Owners(directory,report["owner_files"]);need(lib.NATIVE==ORIGINAL_REPLAY_NATIVE,"whole original replay library")
  lib.NATIVE=report["native_sha256"];Replay=lib.replay_class(ctx["wire"])
  state=dict(ctx=ctx,project=project,strict=strict,gate=gate,compare=gate.compare,check_result=gate.check_result)
  counters=gate.counter();seen=0;lifecycle_seen=0;refusals=0;replay_rows=[]
  for ordinal,process in enumerate(processes):
   need(process["exit_code"]==0 and process["stdout_EOF"] is process["stderr_EOF"] is True,"normal original child termination and both EOF")
   replay=Replay(lib.inside(directory,process["path"]),process,owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
   family,first,count=process["family"],process["first_case"],process["cases"]
   if family=="expm1-main":
    need(ordinal==0 and first==FIRST and count==STOP-FIRST==producer.BATCH and process["path"]=="native-%03d"%(FIRST//producer.BATCH),"entire original native255 batch order")
    for index in range(first,first+count):
     case=cases[index];expected=lib.jsonfile(directory/"expected"/("case-%04d.json"%index))
     need(case["index"]==expected["index"]==index,"original exact case position")
     gate.verify_frozen_reference(expected,case,fixed["matrix"][index]);actual=gate.execute(state,replay,case,expected,counters)
     need(actual==actual_rows[index-FIRST],"every original numerical, metadata, public alias and complete release predicate");seen+=1
   else:
    raise AssertionError("unexpected process outside original native255 batch")
   replay.phase="terminal-owner-audit";need(replay.run([(53,)])[0]["value"]==1,"original complete terminal Owner audit")
   replay.finish();need(replay.frames==process["frames"],"every original request/response frame consumed once")
   refusals+=replay.refusals;replay_rows.append(dict(path=process["path"],pid=replay.pid,frames=replay.frames,family=family,
    complete_physical_owner_sequence=True,numerical_predicates_replayed=True));owners.cache.clear()
   print(json.dumps(dict(stage="pure-expm1-original-native255-physical-replay",sessions=ordinal+1,total=1)),flush=True)
  need(seen==16 and lifecycle_seen==0 and owners.observed==set(owners.rows),"all16 original gates and all physical Owner archives consumed")
  need(counters==report["numerical_checks"],"all original numerical counters exactly replay")
  custody = load(ROOT / 'tests/pinned_reference_custody.py', 'expm1_replayed_official_custody', common.CUSTODY)
  capsule = directory / 'reference-capsule'

  def custody_bind(path, expected=None):
      path = Path(path).absolute()
      shared = path == ROOT / custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT / custody.INSTALLED_PATH)
      if not shared:
          return lib.read(path, expected)
      raw, record = custody.stable_bytes(path)
      need(expected is None or sha(raw) == expected, 'complete shared custody entity identity')
      row = {key: record[key] for key in ('bytes', 'sha256', 'mode')}
      need(str(path) not in lib.FILES or lib.FILES[str(path)] == row, 'shared original wheel entity unchanged')
      lib.FILES[str(path)] = row
      return raw

  def reference_bind(relative, expected=None):
      if relative.startswith('pytorch76/'):
          path = capsule / relative.removeprefix('pytorch76/')
      elif relative == 'inputs/runtime/python.bin':
          path = capsule / 'reference-inputs/python.bin'
      elif relative.startswith('inputs/repository/'):
          path = ROOT / relative.removeprefix('inputs/repository/')
      else:
          raise AssertionError('unknown original reference input role: ' + relative)
      return custody_bind(path, expected)

  receipt = json.loads(custody_bind(capsule / 'reference-inputs.json'))
  provenance = lib.jsonfile(directory / 'oracle-provenance.json')
  reference_result = custody.read_reference(reference_bind,
      dict(oracle_provenance=provenance, allow_unverified_local=False),
      dict(local_observed_oracle=False, paths=dict(repository=str(ROOT))), receipt['actual_process'])
  wheel_result = custody.read_wheel_entities(ROOT, capsule, custody_bind, receipt['actual_process'])
  need(not any(name == 'torch' or name.startswith('torch.') for name in sys.modules), 'reader never imported Torch')
  need(not Path(sys.pycache_prefix).exists(), 'reader used no bytecode cache')
  for spelling, row in list(lib.FILES.items()):
      raw = custody_bind(Path(spelling), row['sha256'])
      need(len(raw) == row['bytes'] and stat.S_IMODE(Path(spelling).stat().st_mode) == row['mode'],
           'every complete source, evidence and wheel entity unchanged after replay')
  need(census(directory) == actual_files and lib.read(Path(__file__).resolve()) == this,
       'complete original evidence census and reader source unchanged')
  dump(output / 'evidence-files.json', evidence_manifest)
  dump(output / 'read-files.json', lib.FILES)
  result=dict(schema="heptatorch.expm1-preserve.original-native255-pure-readback.v1",status="PASS_ORIGINAL_NATIVE255_ALL16_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY",
   source_sha256=report["source_sha256"],native_sha256=report["native_sha256"],functions=report["functions"],
   native_report_sha256=args.expected_report_sha256,reader_sha256=sha(this),frozen_replay_source_sha256=FROZEN_REPLAY,
   only_replay_constant_adapted="NATIVE",**exact,raw_F32_words_exact=True,original_full_reference_observations_unchanged=True,
   frames=sum(r["frames"] for r in replay_rows),refusal_frames=refusals,complete_numerical_checks=counters,
   physical_owner_files=len(owners.rows),physical_owner_bytes=sum(r["bytes"] for r in owners.rows.values()),
   original_numeric_predicates_reused=True,independently_reimplemented_all_predicates=False,complete_execution_directory_verified=True,
   all_original_requests_responses_and_owner_bytes_consumed=True,reference_custody=reference_result,installed_wheel_custody=wheel_result,
   native_executed_by_reader=False,Torch_executed_by_reader=False,process_execution_and_proc_access_refused_by_audit_hook=True,
   input_seed_output_leaf_aliases_observed=True,native_direct_gradient_metadata_or_object_alias_observed=False,
   all_original_lifecycle_refusals_and_public_physical_rollback_replayed=False,full_pytorch_rewrite_complete=False,rows=replay_rows,
   first_case=FIRST,indices=target["indices"],selected_cases_sha256=target["selected_cases_sha256"],
   target_source_contract_sha256=args.expected_target_contract_sha256,full6394_and42_native_qualification_claimed=False,
   read_files_manifest_sha256=sha((output/"read-files.json").read_bytes()),evidence_files_manifest_sha256=sha((output/"evidence-files.json").read_bytes()))
  dump(output/"report.json",result)
  print(json.dumps({k:result[k] for k in ("status","cases","lifecycle_cases","frames","native_processes","physical_owner_files")},sort_keys=True),flush=True);return result
 except BaseException:
  dump(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),completed_read_files=len(lib.FILES),no_numeric_results_reclassified=True));raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("directory","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("expected-report-sha256","expected-reader-sha256","expected-target-contract-sha256"):p.add_argument("--"+n,required=True)
 run(p.parse_args())
