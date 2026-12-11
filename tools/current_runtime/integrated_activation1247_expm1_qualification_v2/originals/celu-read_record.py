#!/usr/bin/env python3
"""Purely replay all1612 CELU cases, every physical frame and every full Owner."""
import argparse
from collections import OrderedDict
import hashlib,importlib.util,json,math,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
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
        raise RuntimeError('pure GELU reader refuses live execution or limit changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure GELU reader refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure GELU reader refuses live process observations')

def run(args):
 need(sys.version_info[:2]==(3,12) and __debug__ and not sys.flags.optimize and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch" not in sys.modules,"pure isolated unoptimized CPython3.12")
 need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"whole pure reader externally pinned")
 sys.addaudithook(pure_audit)
 directory=args.directory.resolve(strict=True);output=args.output.absolute()
 need(output.resolve()==output and output!=directory and directory not in output.parents,"fresh pure output outside original evidence")
 output.mkdir(parents=True,exist_ok=False);sys.pycache_prefix=str(output/"NO_BYTECODE_CACHE")
 library_path=ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
 lib=load(library_path,"celu_original_complete_physical_replay",FROZEN_REPLAY)
 try:
  lib.read(library_path,FROZEN_REPLAY);this=lib.read(Path(__file__).resolve(),args.expected_reader_sha256)
  report=lib.jsonfile(directory/"report.json",args.expected_report_sha256)
  need(report["schema"]=="heptatorch.celu-f32.strict-qualification.v1"
   and report["status"]=="PASS_ALL1600_STAGED_CELU_ROWS_AND12_ERROR_PRIORITIES","complete actual CELU qualification")
  exact=dict(cases=1600,full_success_cases=1224,forward_parameter_refusals=336,
   backward_parameter_refusals_after_successful_forward=40,first_backwards=1224,repeat_backwards=1224,
   actual_matrix_backward_transactions=2488,priority_cases=12,saved_version_priority_refusals=4,
   priority_backward_parameter_refusals=8,actual_all_backward_transactions=2500,original_frozen_reference_cases=1612,native_processes=101)
  need(all(report[k]==v for k,v in exact.items()),"all exact native denominators and staged refusals")
  need(report["raw_F32_words_exact"] is report["NaN_payload_bitwise_identity_claimed"] is True
   and report["NaN_sign_and_quiet_bit_exact"] is report["zero_classification_and_sign_exact"] is True
   and report["finite_relative_tolerance"]==report["finite_absolute_tolerance"]==0
   and report["original_full_reference_observations_unchanged"] is True
   and report["two_cold_builds_checked"] is report["native_executed"] is report["Torch_executed"] is True
   and report["all_inputs_unchanged"] is report["frozen_input_matrix_unchanged"] is True
   and report["whole_Owner_audits_at_all_matrix_phases"] is report["all_failed_packets_preserve_entire_Owner"] is True
   and report["saved_alpha_raw64_exact"] is True and report["native_contribution_metadata_directly_observed"] is False
   and report["actual_first_leaf_and_repeated_gradient_metadata_observed"] is True
   and report["qualification_of_other_candidates_transferred"] is False,"all original exact word/metadata/Owner and scope predicates")
  need(report["reference_custody"]["installed_before_members"]==report["reference_custody"]["installed_after_members"]==12567
   and len(report["reference_custody"]["original_eleven_checks"])==11
   and all(v is True for v in report["reference_custody"]["original_eleven_checks"].values()),"original eleven provenance and full installed census")
  actual_files=census(directory);evidence_manifest={}
  for relative in sorted(actual_files):
   raw=lib.read(lib.inside(directory,relative));evidence_manifest[relative]=dict(bytes=len(raw),sha256=sha(raw))
  sources=lib.jsonfile(directory/"source-input-manifest.json",report["source_input_manifest_sha256"])
  for spelling,row in sources.items():
   frozen=lib.read(lib.inside(directory,row["snapshot"]),row["sha256"]);current=lib.read(Path(spelling),row["sha256"])
   need(current==frozen and len(current)==row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],"every complete source/build input equals actual executed snapshot")
  contract=lib.jsonfile(HERE/"source-contract.json",report["source_contract_sha256"])
  frozen=lib.jsonfile(HERE/"input-contract.json",report["input_contract_sha256"])
  producer_path=HERE/"qualify.py";producer=load(producer_path,"celu_original_executed_producer",sources[str(producer_path)]["sha256"])
  common=producer.common
  gate=load(HERE/"gate.py","celu_all_original_numeric_and_error_predicates",contract["local_inputs"]["gate.py"])
  helper=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","celu_replayed_capture_helpers",common.HELPERS)
  ctx=helper.helpers()
  project=load(HERE/"project.py","celu_replayed_source_bridge",contract["local_inputs"]["project.py"])
  strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","celu_replayed_strict_observer",common.STRICT)
  cases_module=load(HERE/"cases.py","celu_complete_original_cases",contract["local_inputs"]["cases.py"])
  reference_module=load(HERE/"frozen_reference.py","celu_complete_original_fixed_reference",contract["local_inputs"]["frozen_reference.py"])
  fixed=reference_module.read(lib.read,report["frozen_reference_directory"],cases_module,frozen)
  profile=lib.jsonfile(directory/"profile.json");physical=lib.jsonfile(directory/"two-cold-admission.json")
  need(report["source_sha256"]==contract["candidate_source_sha256"]==profile["source_sha256"]
   and report["native_sha256"]==profile["native_sha256"] and report["functions"]==profile["functions"]==contract["candidate_functions"],"one exact image and complete source identity")
  profile_module=load(ROOT/"tools/current_runtime/successor_admission/profile.py","celu_replayed_two_cold_inverse",common.PROFILE)
  replay_profile,replay_physical=profile_module.admit_pair(Path(profile["build_directory"]),Path(profile["second_build_directory"]),
   project.verify_source,expected_build_sha256=(profile["build_sha256"],profile["second_build_sha256"]),bind=lib.read)
  need(replay_profile==profile and replay_physical==physical,"pure complete two-cold and full native-to800 inverse equals original actual admission")
  cases=lib.jsonfile(directory/"cases-input.json");priority=lib.jsonfile(directory/"priority-input.json")
  need(cases==cases_module.cases() and len(cases)==1600 and cases_module.summary(cases)==frozen["matrix"]==report["matrix"]
   and cases_module.digest(cases)==frozen["cases_sha256"] and priority==cases_module.priority_cases()
   and len(priority)==12 and cases_module.digest(priority)==frozen["priority_sha256"],"every original case, raw64 alpha, order and priority specification")
  actual_rows=lib.jsonlines(directory/"actual-cases.jsonl");priority_rows=lib.jsonlines(directory/"actual-priority.jsonl")
  need(len(actual_rows)==1600 and len(priority_rows)==12,"all and only actual case outcomes")
  processes=lib.jsonfile(directory/"native-processes.json",report["native_processes_sha256"])
  main_processes=math.ceil(len(cases)/producer.BATCH)
  need(main_processes==100 and report["native_processes"]==len(processes)==101 and len({r["pid"] for r in processes})==101,"all distinct actual native children")
  class Owners(lib.OwnerReader):
   def __init__(self,root,rows):
    self.directory=root;self.rows=rows;self.cache=OrderedDict();self.observed=set()
    actual={str(p.relative_to(root)) for p in (root/"owners").iterdir()}
    need(actual=={r["path"] for r in rows.values()},"all and only declared complete physical Owner archives")
  owners=Owners(directory,report["owner_files"])
  need(lib.NATIVE==ORIGINAL_REPLAY_NATIVE,"unchanged original physical replay library")
  lib.NATIVE=report["native_sha256"];Replay=lib.replay_class(ctx["wire"])
  state=dict(ctx=ctx,project=project,strict=strict,gate=gate,compare=gate.compare,check_result=gate.check_result)
  counters=gate.counter();seen=priority_seen=refusals=0;replay_rows=[];actual_counts={};priority_counts={}
  for ordinal,process in enumerate(processes):
   need(process["exit_code"]==0 and process["stdout_EOF"] is process["stderr_EOF"] is True,"complete original normal child termination and both EOF")
   replay=Replay(lib.inside(directory,process["path"]),process,owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
   family,first,count=process["family"],process["first_case"],process["cases"]
   if family=="celu-main":
    need(ordinal<100 and first==seen and 0<count<=producer.BATCH and process["path"]=="native-%03d"%ordinal,"complete bounded matrix order")
    for index in range(first,first+count):
     case=cases[index];expected=lib.jsonfile(directory/"expected"/("case-%04d.json"%index))
     need(case["index"]==expected["index"]==index,"original case and actual reference position")
     original=fixed["studies"][case["study"]]["observations"][case["original_index"]]
     gate.verify_frozen_reference(expected,case,original)
     actual=gate.execute(state,replay,case,expected,counters)
     need(actual==actual_rows[index],"every original numerical, metadata, Owner, staged error and release predicate")
     key=actual["phase"]+":"+str(actual["status"]);actual_counts[key]=actual_counts.get(key,0)+1;seen+=1
   else:
    need(family=="celu-priority" and (ordinal,process["path"],first,count)==(100,"priority-native",0,12),"only the complete original priority child")
    for index,case in enumerate(priority):
     expected=lib.jsonfile(directory/"expected"/("priority-%02d.json"%index))
     original=fixed["studies"]["priority"]["observations"][case["original_index"]]
     gate.verify_frozen_reference(expected,case,original);actual=gate.execute(state,replay,case,expected,counters)
     need(actual==priority_rows[index],"all actual SavedVersion priority, poststates and every atomic Owner byte")
     key=actual["observed_priority"];priority_counts[key]=priority_counts.get(key,0)+1;priority_seen+=1
   replay.phase="terminal-owner-audit";need(replay.run([(53,)])[0]["value"]==1,"independent original complete terminal Owner audit")
   replay.finish();need(replay.frames==process["frames"],"every original request/response frame consumed once")
   refusals+=replay.refusals;replay_rows.append(dict(path=process["path"],pid=replay.pid,frames=replay.frames,family=family,
    complete_physical_owner_sequence=True,numerical_predicates_replayed=True));owners.cache.clear()
   if (ordinal+1)%16==0:print(json.dumps(dict(stage="pure-celu-physical-replay",sessions=ordinal+1,total=101)),flush=True)
  need(seen==1600 and priority_seen==12 and owners.observed==set(owners.rows),"all1612 gates and all original physical Owner files consumed")
  need(counters==report["numerical_checks"],"entire original numeric counters exactly replay")
  need(actual_counts==report["actual_counts"]=={"complete:0":1224,"forward:1":336,"backward:1":40}
   and priority_counts==report["priority_counts"]=={"saved-input-version":4,"checked-backward-coefficient-conversion":8},"all original staged error and success denominators")
  custody = load(ROOT / 'tests/pinned_reference_custody.py', 'celu_replayed_official_custody', common.CUSTODY)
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
  result=dict(schema="heptatorch.celu-f32.complete-pure-readback.v1",status="PASS_ALL1612_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY",
   source_sha256=report["source_sha256"],native_sha256=report["native_sha256"],functions=report["functions"],
   native_report_sha256=args.expected_report_sha256,reader_sha256=sha(this),frozen_replay_source_sha256=FROZEN_REPLAY,
   only_replay_constant_adapted="NATIVE",**exact,raw_F32_words_exact=True,original_full_reference_observations_unchanged=True,
   actual_counts=actual_counts,priority_counts=priority_counts,frames=sum(r["frames"] for r in replay_rows),refusal_frames=refusals,
   complete_numerical_checks=counters,physical_owner_files=len(owners.rows),physical_owner_bytes=sum(r["bytes"] for r in owners.rows.values()),
   original_numeric_predicates_reused=True,independently_reimplemented_all_predicates=False,complete_execution_directory_verified=True,
   all_original_requests_responses_and_owner_bytes_consumed=True,reference_custody=reference_result,installed_wheel_custody=wheel_result,
   native_executed_by_reader=False,Torch_executed_by_reader=False,process_execution_and_proc_access_refused_by_audit_hook=True,
   all_original_priority_and_parameter_refusals_replayed=True,full_pytorch_rewrite_complete=False,rows=replay_rows,
   read_files_manifest_sha256=sha((output/"read-files.json").read_bytes()),evidence_files_manifest_sha256=sha((output/"evidence-files.json").read_bytes()))
  dump(output/"report.json",result)
  print(json.dumps({k:result[k] for k in ("status","cases","priority_cases","frames","native_processes","physical_owner_files")},sort_keys=True),flush=True)
  return result
 except BaseException:
  dump(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),completed_read_files=len(lib.FILES),no_numeric_results_reclassified=True))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("directory","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("expected-report-sha256","expected-reader-sha256"):p.add_argument("--"+n,required=True)
 run(p.parse_args())
