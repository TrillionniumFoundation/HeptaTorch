#!/usr/bin/env python3
"""Pure complete replay of the original native008 batch64..71 only."""
import argparse
from collections import OrderedDict
import hashlib,importlib.util,json,stat,sys,traceback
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
    need(sha(raw) == expected, "complete source pin: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module
def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
def census(directory):
    rows = set()
    for path in directory.rglob("*"):
        need(not path.is_symlink(), "no symbolic link in original evidence")
        if path.is_file():
            rows.add(str(path.relative_to(directory)))
        else:
            need(path.is_dir(), "no special file in original evidence")
    return rows

def audit(event,args):
    if event=="import" and args and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        raise AssertionError("pure reader refuses Torch")
    if event.startswith(("subprocess.","os.exec","os.spawn","os.posix_spawn")) or event in ("os.system","resource.prlimit"):
        raise AssertionError("pure reader refuses process or OS-limit execution")
    if event=="open" and args and isinstance(args[0],(str,bytes)):
        path=args[0].decode() if isinstance(args[0],bytes) else args[0]
        if path=="/proc" or path.startswith("/proc/"):raise AssertionError("pure reader refuses live process state")
def run(args):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12) and "torch" not in sys.modules,
         "isolated unoptimized CPython3.12 -I -S -B")
    sys.addaudithook(audit)
    directory=args.directory.resolve(strict=True);output=args.output.absolute()
    need(output.resolve()==output and output!=directory and directory not in output.parents,"fresh separate pure directory")
    output.mkdir(parents=True,exist_ok=False);sys.pycache_prefix=str(output/"NO_BYTECODE_CACHE")
    library=ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    lib=load(library,"owned1177_frozen_complete_physical_replay",FROZEN_REPLAY)
    try:
        lib.read(library,FROZEN_REPLAY)
        this=lib.read(Path(__file__).resolve(),args.expected_reader_sha256)
        own=lib.jsonfile(HERE/"source-contract.json",args.expected_source_contract_sha256)
        need(own["inputs"]["read_case71.py"]==sha(this),"whole reader belongs to fixed source contract")
        binding=load(HERE/"binding.py","owned1177_readback_complete_binding",own["inputs"]["binding.py"])
        fixed=binding.verify(args.expected_source_contract_sha256)
        need(fixed["own"]==own,"entire frozen source binding")
        report=lib.jsonfile(directory/"report.json",args.expected_report_sha256)
        need(report["schema"]=="heptatorch.owned1177.cross-native008.actual.v1"
             and report["status"]=="PASS_TARGETED_ORIGINAL_BATCH64_TO71_ONLY"
             and report["source_sha256"]==binding.SOURCE and report["functions"]==1177
             and report["native_sha256"]==args.expected_native_sha256
             and report["cases"]==8 and report["indices"]==list(range(64,72))
             and report["primary_failure_index"]==71 and report["batch_first"]==64
             and report["native_processes"]==1
             and report["backward_successes"]==fixed["target"]["backward_successes"]
             and report["saved_version_refusals"]==fixed["target"]["saved_version_refusals"]
             and report["source_contract_sha256"]==args.expected_source_contract_sha256
             and report["entire_original_gate_sha256"]==binding.CROSS_GATE
             and report["entire_original_cases_sha256"]==binding.CROSS_CASES
             and report["exact_previous_frozen_reference_rows_unchanged"] is True
             and report["all_original_native_predicates_unchanged"] is True
             and report["two_complete_cold_builds_checked"] is True
             and report["whole_original800_inverse_checked"] is True
             and report["native_executed"] is report["Torch_executed"] is True
             and report["full4014_executed"] is report["old_failure_reclassified"]
                 is report["other_family_qualification_transferred"] is report["full_pytorch_rewrite_complete"] is False,
             "only the complete original eight-case targeted result")
        summary=report["reference_custody"]
        need(summary["installed_before_members"]==summary["installed_after_members"]==12567
             and len(summary["original_eleven_checks"])==11
             and all(v is True for v in summary["original_eleven_checks"].values()),"all11 strict reference checks and12567members")
        actual_files=census(directory);evidence_manifest={}
        for relative in sorted(actual_files):
            raw=lib.read(lib.inside(directory,relative));evidence_manifest[relative]=dict(bytes=len(raw),sha256=sha(raw))
        sources=lib.jsonfile(directory/"source-input-manifest.json",report["source_input_manifest_sha256"])
        snapshots=set()
        for spelling,row in sources.items():
            need(set(row)=={"bytes","sha256","mode","snapshot"} and row["snapshot"]=="source-inputs/"+row["sha256"]+".bin",
                 "whole exact source record")
            frozen=lib.read(lib.inside(directory,row["snapshot"]),row["sha256"])
            current=lib.read(Path(spelling),row["sha256"])
            need(frozen==current and len(current)==row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],
                 "all executed sources and physical inputs unchanged")
            snapshots.add(row["snapshot"])
        need({s for s in actual_files if s.startswith("source-inputs/")}==snapshots,"all and only captured sources")
        for spelling,row in binding.READS.items():
            need(spelling in sources and sources[spelling]["sha256"]==row["sha256"],"complete source inverse inputs were captured")
            lib.read(Path(spelling),row["sha256"])
        def pinned_module(path,role,expected=None):
            path=Path(path).resolve(strict=True);need(str(path) in sources,"executed source closure")
            pin=sources[str(path)]["sha256"];need(expected is None or pin==expected,"exact source role")
            lib.read(path,pin);return load(path,role,pin)
        producer=pinned_module(HERE/"qualify.py","owned1177_replayed_derived_admit",own["inputs"]["qualify.py"])
        need(report["runner_sha256"]==own["inputs"]["run_case71.py"],"actual entire targeted runner identity")
        for name,pin in own["inputs"].items():
            path=HERE/name;need(sources[str(path)]["sha256"]==pin,"every declared input captured");lib.read(path,pin)
        q=pinned_module(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","owned1177_replay_helpers",producer.HELPERS)
        ctx=q.helpers()
        strict=pinned_module(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","owned1177_replay_strict",producer.STRICT)
        project=pinned_module(binding.CANDIDATE/"project.py","owned1177_replay_actual_candidate",binding.PROJECT)
        lib.read(binding.CANDIDATE/"source-contract.json",binding.CONTRACT)
        cases_module=pinned_module(binding.CROSS/"cases.py","owned1177_original4014_cases",binding.CROSS_CASES)
        gate=pinned_module(binding.CROSS/"gate.py","owned1177_original4014_gate",binding.CROSS_GATE)
        comparator_root=HERE.parent/"tanhshrink_f32"
        lib.read(comparator_root/"source-contract.json",producer.COMPARATOR_CONTRACT)
        comparator=pinned_module(comparator_root/"qualify_main.py","owned1177_exact_comparator",producer.COMPARATOR)
        profile_module=pinned_module(ROOT/"tools/current_runtime/successor_admission/profile.py","owned1177_pure_physical_admission",producer.PROFILE)
        profile=lib.jsonfile(directory/"profile.json");physical=lib.jsonfile(directory/"two-cold-admission.json")
        need(profile["source_sha256"]==binding.SOURCE and profile["native_sha256"]==args.expected_native_sha256
             and profile["functions"]==1177 and physical["profile"]==profile
             and physical["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
             and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True,
             "entire original actual physical admission")
        replay_profile,replay_physical=profile_module.admit_pair(Path(profile["build_directory"]),Path(profile["second_build_directory"]),
            project.verify_source,expected_build_sha256=(profile["build_sha256"],profile["second_build_sha256"]),bind=lib.read)
        need(replay_profile==profile and replay_physical==physical,"full two-cold/800 inverse pure recomputation")
        cold=binding.cold(args.expected_native_sha256,lib.read)
        need(cold==lib.jsonfile(directory/"cold-binding.json"),"whole actual authoritative cold binding")
        need(lib.read(directory/"target-cases.json",fixed["target"]["selected_cases_sha256"])==binding.data(fixed["cases"]),
             "entire exact original batch case bytes")
        lib.read(directory/"reference.jsonl",report["reference_rows_sha256"])
        lib.read(directory/"actual.jsonl",report["actual_rows_sha256"])
        references=lib.jsonlines(directory/"reference.jsonl");actual_rows=lib.jsonlines(directory/"actual.jsonl")
        processes=lib.jsonfile(directory/"native-processes.json",report["native_processes_sha256"])
        need(references==fixed["refs"] and len(actual_rows)==8 and len(processes)==1,"all eight complete reference/actual rows")
        need({p.name for p in directory.iterdir() if p.is_dir() and p.name.startswith("native-")}=={"native-008"},
             "the sole original native008 child")
        streams={"requests.frames.bin","responses.frames.bin","owner-events.jsonl","transport.json","native-terminal.json"}
        need({p.name for p in (directory/"native-008").iterdir()}==streams,"all exact five physical records")
        class Owners(lib.OwnerReader):
            def __init__(self,root,rows):
                self.directory=root;self.rows=rows;self.cache=OrderedDict();self.observed=set()
                need(bool(rows),"nonempty complete physical Owner population")
                need({str(p.relative_to(root)) for p in (root/"owners").iterdir()}=={r["path"] for r in rows.values()},
                     "all and only recorded Owner archives")
        owners=Owners(directory,report["owner_files"])
        need(lib.NATIVE==ORIGINAL_REPLAY_NATIVE,"original whole physical library unmodified")
        lib.NATIVE=args.expected_native_sha256;Replay=lib.replay_class(ctx["wire"])
        state=dict(ctx=ctx,project=project,strict=strict,cases_module=cases_module,
                   compare=comparator.compare,check_result=comparator.check_result)
        counters=producer.new_counters();process=processes[0]
        need(process["exit_code"]==0 and process["stdout_EOF"] is process["stderr_EOF"] is True
             and process["family"]=="targeted-original-cross-native008" and process["path"]=="native-008"
             and process["first_case"]==64 and process["cases"]==8
             and type(process["pid"]) is int and process["pid"]>0,"one complete actual targeted native child")
        replay=Replay(lib.inside(directory,process["path"]),process,owners)
        ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
        successes=refusals=0
        for ordinal,(case,reference,actual) in enumerate(zip(fixed["cases"],references,actual_rows)):
            need(reference["spec"]==case and case["index"]==64+ordinal,"original batch order")
            result=gate.execute(state,replay,case,reference["expected"],counters)
            need(json.loads(json.dumps(result,sort_keys=True,allow_nan=False))==actual,
                 "entire unchanged gradient words, layouts, versions, aliases, release and Owner predicates")
            successes+=len(result["rounds"])+len(result.get("recovery",{}).get("rounds",[]))
            refusals+=int(result["backward_refused"])
        replay.phase="terminal-owner-audit"
        need(replay.run([(53,)])[0]["value"]==1,"same actual terminal Owner audit")
        replay.finish()
        need(replay.frames==process["frames"] and owners.observed==set(owners.rows),
             "every original request/response/Owner consumed")
        need(successes==report["backward_successes"] and refusals==report["saved_version_refusals"]
             and counters==report["numerical_checks"],"all original complete producer counts and comparisons exactly reproduced")
        custody_path = ROOT / "tests/pinned_reference_custody.py"
        custody = pinned_module(custody_path, "mixed1052_replayed_official_custody", producer.CUSTODY)
        capsule = directory / "reference-capsule"

        def custody_bind(path, expected=None):
            path = Path(path).absolute()
            shared = (path == ROOT / custody.WHEEL_ARCHIVE_PATH
                      or path.is_relative_to(ROOT / custody.INSTALLED_PATH))
            if not shared:
                return lib.read(path, expected)
            raw, record = custody.stable_bytes(path)
            need(expected is None or sha(raw) == expected, "strict shared original custody bytes")
            row = {key:record[key] for key in ("bytes", "sha256", "mode")}
            need(str(path) not in lib.FILES or lib.FILES[str(path)] == row,
                 "shared original wheel entity remains unchanged")
            lib.FILES[str(path)] = row
            return raw

        def reference_bind(relative, expected=None):
            if relative.startswith("pytorch76/"):
                path = capsule / relative.removeprefix("pytorch76/")
            elif relative == "inputs/runtime/python.bin":
                path = capsule / "reference-inputs/python.bin"
            elif relative.startswith("inputs/repository/"):
                path = ROOT / relative.removeprefix("inputs/repository/")
            else:
                raise AssertionError("unknown original reference input role: " + relative)
            return custody_bind(path, expected)

        receipt = json.loads(custody_bind(capsule / "reference-inputs.json"))
        provenance = lib.jsonfile(directory / "oracle-provenance.json")
        reference_result = custody.read_reference(reference_bind,
            dict(oracle_provenance=provenance, allow_unverified_local=False),
            dict(local_observed_oracle=False, paths=dict(repository=str(ROOT))),
            receipt["actual_process"])
        wheel_result = custody.read_wheel_entities(ROOT, capsule, custody_bind, receipt["actual_process"])
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "pure reader never imported Torch")
        need(not Path(sys.pycache_prefix).exists(), "reader imported and wrote no cached bytecode")
        for spelling, row in list(lib.FILES.items()):
            raw = custody_bind(Path(spelling), row["sha256"])
            need(len(raw) == row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode) == row["mode"],
                 "every complete source, evidence and shared wheel entity survives readback unchanged")
        need(census(directory) == actual_files, "complete execution-directory census unchanged")
        need(lib.read(Path(__file__).resolve()) == this, "reader itself unchanged")
        dump(output / "evidence-files.json", evidence_manifest)
        dump(output / "read-files.json", lib.FILES)
        result=dict(schema="heptatorch.owned1177.cross-native008.pure.v1",
            status="PASS_TARGETED_BATCH64_TO71_AND_COMPLETE_PHYSICAL_REPLAY_ONLY",
            source_sha256=binding.SOURCE,native_sha256=args.expected_native_sha256,functions=1177,
            cases=8,indices=list(range(64,72)),primary_failure_index=71,native_processes=1,
            backward_successes=successes,saved_version_refusals=refusals,
            native_report_sha256=args.expected_report_sha256,reader_sha256=sha(this),
            source_contract_sha256=args.expected_source_contract_sha256,
            frames=replay.frames,wire_refusal_frames=replay.refusals,
            physical_owner_files=len(owners.rows),physical_owner_bytes=sum(r["bytes"] for r in owners.rows.values()),
            all_original_native_predicates_replayed=True,all_original_physical_frames_and_Owners_consumed=True,
            every_entire_actual_result_equal=True,complete_numerical_counters_equal=True,numerical_checks=counters,
            complete_two_cold_and_original800_inverse_recomputed=True,
            reference_custody=reference_result,installed_wheel_custody=wheel_result,
            read_files_manifest_sha256=sha((output/"read-files.json").read_bytes()),
            evidence_files_manifest_sha256=sha((output/"evidence-files.json").read_bytes()),
            native_executed_by_reader=False,Torch_executed_by_reader=False,
            process_execution_and_live_proc_refused=True,full4014_executed=False,
            old_failure_reclassified=False,full_pytorch_rewrite_complete=False)
        dump(output/"report.json",result)
        print(json.dumps({k:result[k] for k in ("status","cases","frames","physical_owner_files")},sort_keys=True),flush=True)
        return result
    except BaseException:
        dump(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
             completed_read_files=len(lib.FILES),old_failure_reclassified=False))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("directory","output"):p.add_argument("--"+n,type=Path,required=True)
    for n in ("expected-report-sha256","expected-native-sha256","expected-reader-sha256","expected-source-contract-sha256"):
        p.add_argument("--"+n,required=True)
    run(p.parse_args())
