#!/usr/bin/env python3
"""Pure complete replay of original case804 and all metadata/history/Owner controls."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parents[1]
BASELINE_READER = "ec369f2a46b6e51fe855e7cd9a5587f28e53ecdb52df082e76d26d7782fa4b09"
ROOT = HERE.parents[2]
FROZEN_REPLAY = "fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
ORIGINAL_REPLAY_NATIVE = "cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "complete pinned replay module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def census(directory):
    result = set()
    for path in directory.rglob("*"):
        need(not path.is_symlink(), "no execution-evidence symbolic link")
        if path.is_file():
            result.add(str(path.relative_to(directory)))
        else:
            need(path.is_dir(), "no special execution-evidence file")
    return result

def pure_audit(event, arguments):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp",
                 "os.fork", "os.forkpty", "resource.prlimit", "resource.setrlimit"):
        raise RuntimeError("pure resource reader refuses live execution or limit changes")
    if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
        raise RuntimeError("pure resource reader refuses Torch import")
    if event == "open" and arguments and isinstance(arguments[0], (str, bytes)):
        name = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if name == "/proc" or name.startswith("/proc/"):
            raise RuntimeError("pure resource reader refuses live process observations")

def run(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__ and "torch" not in sys.modules,
         "pure isolated unoptimized CPython3.12 -I -S -B")
    sys.addaudithook(pure_audit)
    directory = args.directory.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and output != directory and directory not in output.parents,
         "fresh reader output outside immutable original execution")
    output.mkdir(parents=True, exist_ok=False)
    sys.pycache_prefix = str(output / "NO_BYTECODE_CACHE")
    library_path = ROOT / "tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    lib = load(library_path, "mixed_resource_original_physical_replay", FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve())
        need(sha(this) == args.expected_reader_sha256, "external complete new pure reader pin")
        proof = lib.jsonfile(Path(__file__).with_suffix(".derivation.json"), args.expected_derivation_sha256)
        need(proof["schema"] == "heptatorch.metadata804.contract-readback-derivation.v3"
             and proof["original_sha256"] == BASELINE_READER and proof["derived_sha256"] == sha(this),
             "explicit new pure-reader derivation bound independently of the earlier producer")
        original_reader = lib.read(HERE / "read_record.py", BASELINE_READER)
        restored = this.decode()
        for edit in reversed(proof["changes"]):
            index = edit["offset"]
            need(restored[index:index + len(edit["after"])] == edit["after"], "exact reader inverse slice")
            restored = restored[:index] + edit["before"] + restored[index + len(edit["after"]):]
        need(restored.encode() == original_reader == proof["original_utf8"].encode(),
             "every original frozen reader byte recovered")
        report = lib.jsonfile(directory / "report.json", args.expected_report_sha256)
        own = lib.jsonfile(HERE / "source-contract.json", report["metadata_contract_sha256"])
        need(own["schema"] == "heptatorch.metadata804.source.v2"
             and own["cases"] == 1 and own["original_case"] == 804
             and own["native_qualification_transferred"] is False,
             "complete premeasurement metadata source contract")
        source, native_sha, functions = (own[key] for key in ("source_sha256", "native_sha256", "functions"))
        need(report["schema"] == "heptatorch.metadata804.strict.v2"
             and report["status"] == "PASS_ACTUAL_CASE804_AND_METADATA_HISTORY_ATOMICITY"
             and report["source_sha256"] == source and report["native_sha256"] == native_sha
             and report["functions"] == functions == 1083 and report["cases"] == 1
             and report["original_case"] == 804 and report["metadata_control_groups"] == 2
             and report["invalid_metadata_packets"] == 6 and report["native_processes"] == 1
             and report["native_executed"] is True and report["Torch_executed"] is True
             and report["two_complete_cold_builds_checked"] is True
             and report["original_case_and_full_mixed_gate_unchanged"] is True
             and report["additional_to_original1092"] is True
             and report["every_metadata_read_preserves_complete_Owner"] is True
             and report["successful_owner_transport_pointer_identity_required"] is False
             and report["successful_owner_length_and_live_checked"] is True
             and report["all_invalid_packets_preserve_complete_Owner"] is True
             and report["actual_requires_grad_toggle_reference_checked"] is True
             and report["complete_source_inputs_captured_before_Torch"] is True
             and report["original1092_qualification_transferred"] is False
             and report["full_pytorch_rewrite_complete"] is False,
             "complete bounded actual metadata report")
        custody_summary = report["reference_custody"]
        need(custody_summary["installed_before_members"] == custody_summary["installed_after_members"] == 12567
             and len(custody_summary["original_eleven_checks"]) == 11
             and all(value is True for value in custody_summary["original_eleven_checks"].values()),
             "all eleven real reference provenance checks and complete installed wheel")
        actual_files = census(directory)
        evidence_manifest = {}
        for relative in sorted(actual_files):
            raw = lib.read(lib.inside(directory, relative))
            evidence_manifest[relative] = dict(bytes=len(raw), sha256=sha(raw))
        sources = lib.jsonfile(directory / "source-input-manifest.json", report["source_input_manifest_sha256"])
        snapshots = set()
        for spelling, row in sources.items():
            need(set(row) == {"bytes", "sha256", "mode", "snapshot"}
                 and row["snapshot"] == "source-inputs/" + row["sha256"] + ".bin",
                 "exact complete original source snapshot record")
            frozen = lib.read(lib.inside(directory, row["snapshot"]), row["sha256"])
            current = lib.read(Path(spelling), row["sha256"])
            need(frozen == current and len(current) == row["bytes"]
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row["mode"],
                 "every executed source and physical build input matches its original snapshot")
            snapshots.add(row["snapshot"])
        need({name for name in actual_files if name.startswith("source-inputs/")} == snapshots,
             "all and only the predeclared original source snapshots")

        def pinned(path, role, expected=None):
            path = Path(path).resolve(strict=True)
            need(str(path) in sources, "module belongs to actual producer source closure")
            digest = sources[str(path)]["sha256"]
            need(expected is None or digest == expected, "predeclared complete module identity")
            lib.read(path, digest)
            return load(path, role, digest)

        need(sources[str(HERE / "source-contract.json")]["sha256"] == report["metadata_contract_sha256"]
             and own["inputs"]["read_record.py"] == BASELINE_READER,
             "original producer and original predeclared reader remain unchanged")
        for name, digest in own["inputs"].items():
            need(sources[str(HERE / name)]["sha256"] == digest,
                 "every predeclared resource source was actually captured before execution")
            lib.read(HERE / name, digest)
        module = pinned(HERE / "metadata_gate.py", "metadata804_replayed_fixed_predicates", own["inputs"]["metadata_gate.py"])
        metadata_producer = pinned(HERE / "qualify.py", "metadata804_producer_identity", own["inputs"]["qualify.py"])
        mixed = ROOT / own["mixed_directory"]
        mixed_own = lib.jsonfile(mixed / "source-contract.json", own["mixed_contract_sha256"])
        need(report["mixed_contract_sha256"] == own["mixed_contract_sha256"]
             and mixed_own["candidate_source_sha256"] == source and mixed_own["candidate_functions"] == functions
             and mixed_own["inputs"]["qualify.py"] == own["mixed_qualifier_sha256"]
             and mixed_own["inputs"]["cases.py"] == metadata_producer.FROZEN_CASES
             and mixed_own["inputs"]["gate.py"] == metadata_producer.FROZEN_GATE,
             "same candidate and byte-identical original full mixed graph predicates")
        for name, digest in mixed_own["inputs"].items():
            need(sources[str(mixed / name)]["sha256"] == digest, "each complete mixed input actually captured")
            lib.read(mixed / name, digest)
        producer = pinned(mixed / "qualify.py", "mixed_resource_original_admission", own["mixed_qualifier_sha256"])
        q = pinned(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                   "mixed_resource_replayed_capture_helpers", producer.HELPERS)
        ctx = q.helpers()
        strict = pinned(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                        "mixed_resource_replayed_strict", producer.STRICT)
        candidate = ROOT / own["candidate_directory"]
        lib.read(candidate / "source-contract.json", producer.CANDIDATE_CONTRACT)
        project = pinned(candidate / "project.py", "mixed_resource_replayed_project", producer.CANDIDATE_PROJECT)
        cases_module = pinned(mixed / "cases.py", "mixed_resource_original_graphs", metadata_producer.FROZEN_CASES)
        gate = pinned(mixed / "gate.py", "mixed_resource_original_complete_gate", metadata_producer.FROZEN_GATE)
        comparator_root = HERE.parent / "tanhshrink_f32"
        lib.read(comparator_root / "source-contract.json", producer.COMPARATOR_CONTRACT)
        comparator = pinned(comparator_root / "qualify_main.py",
                            "mixed_resource_original_comparator", producer.COMPARATOR)
        profile_module = pinned(ROOT / "tools/current_runtime/successor_admission/profile.py",
                                "mixed_resource_original_two_cold", producer.PROFILE)
        profile = lib.jsonfile(directory / "profile.json")
        physical = lib.jsonfile(directory / "two-cold-admission.json")
        need(profile["source_sha256"] == source and profile["native_sha256"] == native_sha
             and profile["functions"] == functions and physical["profile"] == profile
             and physical["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
             and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True
             and physical["compiler_executed"] is physical["native_execution_performed"]
                 is physical["Torch_executed"] is False, "complete actual two-cold physical admission")
        print(json.dumps(dict(stage="pure-resource-two-cold-and-source-inverse")), flush=True)
        replay_profile, replay_physical = profile_module.admit_pair(
            Path(profile["build_directory"]), Path(profile["second_build_directory"]), project.verify_source,
            expected_build_sha256=(profile["build_sha256"], profile["second_build_sha256"]), bind=lib.read)
        need(replay_profile == profile and replay_physical == physical,
             "every physical cold-build and whole-source inverse predicate replayed independently")
        contract = lib.jsonfile(mixed / "oracle-contract.json", producer.ORACLE_CONTRACT)
        expected_contract = cases_module.contract()
        need("cases_sha256" not in expected_contract, "original generator leaves the sealing source pin separate")
        expected_contract["cases_sha256"] = sha(lib.read(mixed / "cases.py", metadata_producer.FROZEN_CASES))
        expected_contract = json.loads(json.dumps(expected_contract, sort_keys=True, allow_nan=False))
        need(contract == expected_contract, "entire original sealed comparison and1092 contract including source pin")
        original_cases = lib.read(directory / "cases-input.json", contract["generated_cases_sha256"])
        need(json.loads(original_cases) == cases_module.cases(), "complete original1092 graph corpus captured unchanged")
        cases_raw = lib.read(directory / "metadata-case-input.json", own["fixed_case_sha256"])
        need(sha(cases_raw) == report["fixed_case_sha256"]
             and json.loads(cases_raw) == cases_module.cases()[804], "unchanged full original case804 bytes")
        case = json.loads(cases_raw)
        reference = lib.jsonfile(directory / "metadata-reference.json", report["reference_sha256"])
        actual_row = lib.jsonfile(directory / "metadata-actual.json", report["actual_sha256"])
        processes = lib.jsonfile(directory / "native-processes.json", report["native_processes_sha256"])
        need(len(processes) == 1 and type(processes[0]["pid"]) is int and processes[0]["pid"] > 0,
             "one exact native child and actual reference row")
        need({p.name for p in directory.iterdir() if p.is_dir() and p.name.startswith("native-")}
             == {"native-metadata-804"}, "all and only declared native child directories")
        stream_names = {"requests.frames.bin", "responses.frames.bin", "owner-events.jsonl",
                        "transport.json", "native-terminal.json"}
        need({p.name for p in (directory / "native-metadata-804").iterdir()} == stream_names,
             "five complete physical stream records for the child")

        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory = root
                self.rows = rows
                self.cache = OrderedDict()
                self.observed = set()
                need(bool(rows), "nonempty complete actual Owner population")
                actual = {str(path.relative_to(root)) for path in (root / "owners").iterdir()}
                need(actual == {row["path"] for row in rows.values()}, "all and only declared Owner archives")

        owners = Owners(directory, report["owner_files"])
        need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE, "unchanged complete original replay library")
        lib.NATIVE = native_sha
        Replay = lib.replay_class(ctx["wire"])
        state = dict(ctx=ctx, project=project, strict=strict, cases_module=cases_module,
                     cases=cases_module.cases(), gate=gate,
                     compare=comparator.compare, check_result=comparator.check_result)
        counters = producer.new_counters()
        rows = []
        wire_refusals = 0
        for process in processes:
            need(process["exit_code"] == 0 and process["stdout_EOF"] is True
                 and process["stderr_EOF"] is True and process["family"] == "metadata-case804"
                 and process["path"] == "native-metadata-804"
                 and process["first_case"] == 804 and process["cases"] == 1,
                 "exact child identity, termination and both EOFs")
            replay = Replay(lib.inside(directory, process["path"]), process, owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
            need(set(reference) == {"spec", "expected"} and reference["spec"] == case
                 and set(reference["expected"]) == {"original", "metadata_controls"}
                 and reference["expected"]["original"]["index"] == 804
                 and len(reference["expected"]["metadata_controls"]) == 2,
                 "actual reference belongs to the unchanged fixed fixture and all metadata controls")
            result = module.execute(state, replay, case, reference["expected"], counters)
            need(result["original_case804"]["index"] == 804
                 and result["all_successful_metadata_reads_preserve_complete_Owner"] is True
                 and result["requires_grad_toggles_match_actual_reference"] is True
                 and result["invalid_metadata_packets"] == 6
                 and result["all_invalid_metadata_packets_preserve_complete_Owner"] is True,
                 "every unchanged case804 and new metadata predicate independently replayed")
            actual = dict(index=804, result=result)
            normalized = json.loads(json.dumps(actual, sort_keys=True, allow_nan=False))
            need(normalized == actual_row, "entire numeric, alias, metadata, release and rollback result reproduced")
            replay.phase = "terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"] == 1, "recorded public terminal Owner audit")
            replay.finish()
            need(replay.frames == process["frames"], "every original physical frame consumed exactly once")
            wire_refusals += replay.refusals
            rows.append(dict(path=process["path"], pid=replay.pid, frames=replay.frames,
                complete_owner_sequence=True, all_original_and_metadata_predicates_replayed=True))
            owners.cache.clear()
            print(json.dumps(dict(stage="pure-metadata804-complete-predicate-replay", completed=1, total=1)), flush=True)
        need(owners.observed == set(owners.rows), "every original complete physical Owner archive consumed")
        need(counters == report["numerical_checks"], "every numeric comparison reexecuted with whole counters exactly equal")
        custody = pinned(ROOT / "tests/pinned_reference_custody.py",
                         "mixed_resource_replayed_official_custody", producer.CUSTODY)
        capsule = directory / "reference-capsule"
        def custody_bind(path, expected=None):
            path = Path(path).absolute()
            shared = (path == ROOT / custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT / custody.INSTALLED_PATH))
            if not shared:
                return lib.read(path, expected)
            raw, record = custody.stable_bytes(path)
            need(expected is None or sha(raw) == expected, "complete shared official wheel bytes")
            row = {key: record[key] for key in ("bytes", "sha256", "mode")}
            need(str(path) not in lib.FILES or lib.FILES[str(path)] == row, "shared wheel source remains stable")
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
                raise AssertionError("unknown original custody role: " + relative)
            return custody_bind(path, expected)
        receipt = json.loads(custody_bind(capsule / "reference-inputs.json"))
        provenance = lib.jsonfile(directory / "oracle-provenance.json")
        reference_result = custody.read_reference(reference_bind,
            dict(oracle_provenance=provenance, allow_unverified_local=False),
            dict(local_observed_oracle=False, paths=dict(repository=str(ROOT))), receipt["actual_process"])
        wheel_result = custody.read_wheel_entities(ROOT, capsule, custody_bind, receipt["actual_process"])
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "pure reader never imported Torch")
        need(not Path(sys.pycache_prefix).exists(), "reader never loaded or created cached bytecode")
        for spelling, row in list(lib.FILES.items()):
            raw = custody_bind(Path(spelling), row["sha256"])
            need(len(raw) == row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode) == row["mode"],
                 "every source, native stream, Owner and wheel entity remains unchanged after readback")
        need(census(directory) == actual_files and lib.read(Path(__file__).resolve()) == this,
             "complete execution-directory census and reader source remain unchanged")
        dump(output / "evidence-files.json", evidence_manifest)
        dump(output / "read-files.json", lib.FILES)
        result = dict(schema="heptatorch.metadata804.readback.v3",
            status="PASS_ALL_ORIGINAL_CASE804_AND_METADATA_HISTORY_PREDICATES",
            source_sha256=source, native_sha256=native_sha, functions=functions, cases=1,
            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
            reader_added_after_original_execution=True, original_reader_sha256=BASELINE_READER,
            reader_derivation_sha256=args.expected_derivation_sha256,
            complete_original_reader_inverse_checked=True, whole_sealed_oracle_contract_reconstructed=True,
            frozen_replay_source_sha256=FROZEN_REPLAY, only_replay_constant_adapted="NATIVE",
            native_processes=1, original_case=804, metadata_control_groups=2, invalid_metadata_packets=6,
            frames=sum(row["frames"] for row in rows), refusal_frames=wire_refusals,
            numerical_checks=counters, producer_numerical_counters_exactly_equal=True,
            physical_owner_files=len(owners.rows), physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
            complete_two_cold_and_actual_source_inverse_replayed=True,
            unchanged_original_numeric_alias_lifecycle_predicates_reused=True,
            every_metadata_read_complete_Owner_equality_replayed=True,
            successful_owner_transport_pointer_identity_required=False,
            complete_owner_bytes_length_live_and_both_transport_pointers_replayed=True,
            all_invalid_metadata_packets_complete_Owner_rollback_replayed=True,
            every_original_gradient_data_metadata_and_identity_check_replayed=True,
            complete_execution_directory_verified=True, all_original_frames_and_owner_bytes_consumed=True,
            reference_custody=reference_result, installed_wheel_custody=wheel_result,
            read_files_manifest_sha256=sha((output / "read-files.json").read_bytes()),
            evidence_files_manifest_sha256=sha((output / "evidence-files.json").read_bytes()),
            native_executed_by_reader=False, Torch_executed_by_reader=False, compiler_executed_by_reader=False,
            live_process_limits_read_or_written_by_reader=False, original1092_qualification_transferred=False,
            full_pytorch_rewrite_complete=False, rows=rows)
        dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("status", "cases", "frames", "native_processes", "physical_owner_files")},
                         sort_keys=True), flush=True)
        return result
    except BaseException:
        dump(output / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
            completed_read_files=len(lib.FILES), no_numeric_result_reclassified=True))
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--expected-reader-sha256", required=True)
    parser.add_argument("--expected-derivation-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())

if __name__ == "__main__":
    main()
