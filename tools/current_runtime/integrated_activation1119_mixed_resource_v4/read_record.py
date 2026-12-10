#!/usr/bin/env python3
"""Pure complete replay of additional mixed backward pressure, numeric and Owner predicates."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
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

class RecordedLimits:
    def __init__(self, module, native, directory, lib):
        self.module = module
        self.native = native
        need({path.name for path in directory.iterdir()} == set(module.OS_FILES),
             "all and only the four complete original OS observations")
        self.files = {name: lib.read(directory / name) for name in module.OS_FILES}
        self.record = None
        self.phase = "original"
    def enter(self):
        need(self.phase == "original", "one recorded resource restriction")
        self.record = self.module.os_record(self.files, self.native.pid, self.native.owner())
        self.phase = "restricted"
    def restore(self):
        need(self.phase == "restricted", "one exact recorded native-limit restoration")
        self.phase = "restored"
    def result(self):
        need(self.phase == "restored", "all recorded OS events consumed in order")
        return self.record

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
        report = lib.jsonfile(directory / "report.json", args.expected_report_sha256)
        own = lib.jsonfile(HERE / "source-contract.json", report["resource_contract_sha256"])
        need(own["schema"] == "heptatorch.integrated-mixed-resource.source.v1"
             and own["cases"] == 2 and own["additional_to_original1092"] is True
             and own["native_qualification_transferred"] is False,
             "complete independent resource source contract")
        source, native_sha, functions = (own[key] for key in ("source_sha256", "native_sha256", "functions"))
        need(report["schema"] == "heptatorch.integrated-mixed-resource.strict.v1"
             and report["status"] == "PASS_ACTUAL_MIXED_BACKWARD_OOM_ROLLBACK_AND_RECOVERY"
             and report["source_sha256"] == source and report["native_sha256"] == native_sha
             and report["functions"] == functions and report["cases"] == 2
             and report["backward_successes"] == 4 and report["real_allocation_refusals"] == 6
             and report["native_processes"] == 2 and report["native_executed"] is True
             and report["Torch_executed"] is True and report["two_complete_cold_builds_checked"] is True
             and report["original_full_mixed_gate_unchanged"] is True
             and report["additional_to_original1092"] is True
             and report["all_first_gradient_alias_relationships_matched_reference"] is True
             and report["all_resource_refusals_leave_complete_owner_unchanged"] is True
             and report["original_process_limits_restored"] is True
             and report["exact_same_backward_recovery"] is True
             and report["complete_source_inputs_captured_before_Torch"] is True
             and report["original1092_qualification_transferred"] is False
             and report["full_pytorch_rewrite_complete"] is False,
             "complete bounded actual resource report")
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

        need(sources[str(HERE / "source-contract.json")]["sha256"] == report["resource_contract_sha256"]
             and own["inputs"]["read_record.py"] == sha(this), "resource producer and reader were frozen together")
        for name, digest in own["inputs"].items():
            need(sources[str(HERE / name)]["sha256"] == digest,
                 "every predeclared resource source was actually captured before execution")
            lib.read(HERE / name, digest)
        module = pinned(HERE / "resource_gate.py", "mixed_resource_replayed_pressure", own["inputs"]["resource_gate.py"])
        need(own["pressure_window"] == module.budget_specification(),
             "complete sealed resource budget matches the unchanged current physical Owner inputs")
        resource_producer = pinned(HERE / "qualify.py", "mixed_resource_producer_identity", own["inputs"]["qualify.py"])
        mixed = ROOT / own["mixed_directory"]
        mixed_own = lib.jsonfile(mixed / "source-contract.json", own["mixed_contract_sha256"])
        need(report["mixed_contract_sha256"] == own["mixed_contract_sha256"]
             and mixed_own["candidate_source_sha256"] == source and mixed_own["candidate_functions"] == functions
             and mixed_own["inputs"]["qualify.py"] == own["mixed_qualifier_sha256"]
             and mixed_own["inputs"]["cases.py"] == module.FROZEN_CASES
             and mixed_own["inputs"]["gate.py"] == module.FROZEN_GATE,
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
        cases_module = pinned(mixed / "cases.py", "mixed_resource_original_graphs", module.FROZEN_CASES)
        gate = pinned(mixed / "gate.py", "mixed_resource_original_complete_gate", module.FROZEN_GATE)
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
        expected_contract["cases_sha256"] = sha(lib.read(mixed / "cases.py", producer.CASES))
        expected_contract = json.loads(json.dumps(expected_contract, sort_keys=True, allow_nan=False))
        need(contract == expected_contract, "entire original sealed comparison and1092 contract including source pin")
        original_cases = lib.read(directory / "cases-input.json", contract["generated_cases_sha256"])
        need(json.loads(original_cases) == cases_module.cases(), "complete original1092 graph corpus captured unchanged")
        cases_raw = lib.read(directory / "resource-cases-input.json", own["generated_resource_cases_sha256"])
        need(sha(cases_raw) == report["resource_cases_sha256"]
             and cases_raw == module.data(module.cases(cases_module)), "exact new resource fixture bytes")
        cases = json.loads(cases_raw)
        need(len(cases) == 2 and report["original_graph_cases"] == list(module.SOURCE_CASES)
             and report["graph_names"] == list(module.GRAPH_NAMES), "all additional graphs and their explicit origins")
        lib.read(directory / "resource-reference.jsonl", report["reference_rows_sha256"])
        lib.read(directory / "resource-actual.jsonl", report["actual_rows_sha256"])
        references = lib.jsonlines(directory / "resource-reference.jsonl")
        actual_rows = lib.jsonlines(directory / "resource-actual.jsonl")
        processes = lib.jsonfile(directory / "native-processes.json", report["native_processes_sha256"])
        need(len(references) == len(actual_rows) == len(processes) == 2
             and len({row["pid"] for row in processes}) == 2
             and all(type(row["pid"]) is int and row["pid"] > 0 for row in processes),
             "both native children and all actual reference/numeric rows")
        native_directories = {"native-resource-%02d" % ordinal for ordinal in range(2)}
        os_directories = {"resource-os-%02d" % ordinal for ordinal in range(2)}
        need({p.name for p in directory.iterdir() if p.is_dir() and p.name.startswith("native-")}
             == native_directories, "all and only the declared native child directories")
        need({p.name for p in directory.iterdir() if p.is_dir() and p.name.startswith("resource-os-")}
             == os_directories, "all and only the complete recorded OS sequences")
        stream_names = {"requests.frames.bin", "responses.frames.bin", "owner-events.jsonl",
                        "transport.json", "native-terminal.json"}
        for name in native_directories:
            need({p.name for p in (directory / name).iterdir()} == stream_names,
                 "five complete physical stream records for each child")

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
                     compare=comparator.compare, check_result=comparator.check_result)
        counters = producer.new_counters()
        rows = []
        wire_refusals = 0
        for index, process in enumerate(processes):
            need(process["exit_code"] == 0 and process["stdout_EOF"] is True
                 and process["stderr_EOF"] is True and process["family"] == "mixed-real-backward-OOM"
                 and process["path"] == "native-resource-%02d" % index
                 and process["first_case"] == index and process["cases"] == 1,
                 "exact child order, termination and both EOFs")
            replay = Replay(lib.inside(directory, process["path"]), process, owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
            limits = RecordedLimits(module, replay, directory / ("resource-os-%02d" % index), lib)
            proxy = module.ResourceProxy(state, replay, limits)
            reference = references[index]
            need(set(reference) == {"spec", "expected"} and reference["spec"] == cases[index]
                 and reference["expected"]["index"] == index and reference["expected"]["family"] == "matrix",
                 "each actual reference row belongs to its complete predeclared new fixture")
            result = gate.execute(state, proxy, cases[index], reference["expected"], counters)
            need(proxy.backward_runs == 2 and len(result["rounds"]) == 2 and not result["backward_refused"]
                 and proxy.resource["real_allocation_refusals"] == 3
                 and proxy.resource["exact_standalone_backward_recovery"] is True,
                 "all unchanged original mixed predicates and every extra resource predicate")
            actual = dict(index=index, gate=result, resource=proxy.resource)
            normalized = json.loads(json.dumps(actual, sort_keys=True, allow_nan=False))
            need(normalized == actual_rows[index],
                 "entire original numeric, alias, metadata, resource and release result exactly reproduced")
            replay.phase = "terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"] == 1, "recorded public terminal Owner audit")
            replay.finish()
            need(replay.frames == process["frames"], "every original physical frame consumed exactly once")
            wire_refusals += replay.refusals
            rows.append(dict(path=process["path"], pid=replay.pid, frames=replay.frames,
                complete_owner_sequence=True, all_original_and_resource_predicates_replayed=True))
            owners.cache.clear()
            print(json.dumps(dict(stage="pure-resource-complete-predicate-replay", completed=index + 1, total=2)), flush=True)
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
        result = dict(schema="heptatorch.integrated-mixed-resource.readback.v1",
            status="PASS_ALL_ADDITIONAL_MIXED_RESOURCE_AND_ORIGINAL_NUMERIC_PREDICATES",
            source_sha256=source, native_sha256=native_sha, functions=functions, cases=2,
            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
            frozen_replay_source_sha256=FROZEN_REPLAY, only_replay_constant_adapted="NATIVE",
            native_processes=2, backward_successes=4, real_allocation_refusals=6,
            frames=sum(row["frames"] for row in rows), refusal_frames=wire_refusals,
            numerical_checks=counters, producer_numerical_counters_exactly_equal=True,
            physical_owner_files=len(owners.rows), physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
            complete_two_cold_and_actual_source_inverse_replayed=True,
            unchanged_original_numeric_alias_lifecycle_predicates_reused=True,
            complete_resource_pressure_rollback_and_same_backward_recovery_replayed=True,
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
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())

if __name__ == "__main__":
    main()
