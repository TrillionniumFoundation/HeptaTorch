#!/usr/bin/env python3
"""Pure replay of all4014 final1119 cross-operator graphs, actual Saved decisions and full physical evidence."""
import argparse
from collections import Counter, OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parents[1]
BASELINE_READER = "e4b3300cc3d759ed871e33fa57ac5e0711c5a3acd644f0a7208ae0db57c8cb7f"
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
        need(proof["schema"] == "heptatorch.cross4014.complete-readback-derivation.v1"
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
        own = lib.jsonfile(HERE / "source-contract.json", report["additional_contract_sha256"])
        need(own["schema"] == "heptatorch.cross1119-mixed.source.v1"
             and own["cases"] == 4014 and own["families"] == dict(matrix=624, mutation=1392, release=810, rollback=1188)
             and own["backward_successes"] == 5826 and own["native_qualification_transferred"] is False,
             "complete premeasurement additional mixed source contract")
        source, native_sha, functions = (own[key] for key in ("source_sha256", "native_sha256", "functions"))
        need(report["schema"] == "heptatorch.cross1119-mixed.strict.v1"
             and report["status"] == "PASS_CROSS4014_GLU_PRELU_NAN_MIXED_GRAPHS"
             and report["source_sha256"] == source and report["native_sha256"] == native_sha
             and report["functions"] == functions == 1119 and report["cases"] == 4014
             and report["families"] == own["families"] and report["matrix_graphs"] == 78
             and report["matrix_geometries"] == 8 and report["release_graphs"] == 78
             and report["backward_attempts"] == 6908 and report["backward_successes"] == 5826
             and report["saved_version_refusals"] == 1082 and report["batch"] == 8
             and report["native_processes"] == 502
             and report["native_executed"] is True and report["Torch_executed"] is True
             and report["two_complete_cold_builds_checked"] is True
             and report["original_comparison_and_unmodified_original_functions_unchanged"] is True
             and report["complete_original_mixed_gate_inverse_checked"] is True
             and report["additional_to_original1092"] is True
             and report["every_first_gradient_alias_value_metadata_and_identity_checked"] is True
             and report["all_forward_bits_storage_and_versions_unchanged_across_backward"] is True
             and report["all_wire_refusals_preserve_complete_Owner"] is True
             and report["all_input_weight_seed_and_forward_bits_unchanged_across_backward"] is True
             and report["both_PReLU_input_and_weight_gradients_checked"] is True
             and report["shared_input_weight_and_shared_weight_branches_checked"] is True
             and report["complete_source_inputs_captured_before_Torch"] is True
             and report["mutation_cases"] == 1392 and report["glu_mixed_cases"] == own["glu_mixed_cases"]
             and report["prelu_mixed_cases"] == own["prelu_mixed_cases"]
             and report["nan_to_num_mixed_cases"] == own["nan_to_num_mixed_cases"]
             and report["pre_native_reference_report_sha256"] == own["inputs"]["reference-report.json"]
             and report["frozen_mutation_policy_sha256"] == own["inputs"]["reference-policy.json"]
             and report["NaN_payload_identity_claimed"] is False
             and report["higher_order_AD_claimed"] is False
             and report["original1092_qualification_transferred"] is False
             and report["full_pytorch_rewrite_complete"] is False,
             "complete bounded actual additional4014 report")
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

        need(sources[str(HERE / "source-contract.json")]["sha256"] == report["additional_contract_sha256"]
             and own["inputs"]["read_record.py"] == BASELINE_READER,
             "original producer and original predeclared reader remain unchanged")
        for name, digest in own["inputs"].items():
            need(sources[str(HERE / name)]["sha256"] == digest,
                 "every predeclared resource source was actually captured before execution")
            lib.read(HERE / name, digest)
        additional_producer = pinned(HERE / "qualify.py", "additional1119_producer_identity", own["inputs"]["qualify.py"])
        cases_module = pinned(HERE / "cases.py", "additional1119_complete_new_corpus", own["inputs"]["cases.py"])
        for path, raw in cases_module.verify_inputs().items():
            need(str(path) in sources and sources[str(path)]["sha256"] == sha(raw),
                 "complete inherited geometry and new operation identities actually captured")
            need(lib.read(path, sha(raw)) == raw, "every complete fixture input unchanged")

        mixed = ROOT / own["mixed_directory"]
        mixed_own = lib.jsonfile(mixed / "source-contract.json", own["mixed_contract_sha256"])
        need(report["mixed_contract_sha256"] == own["mixed_contract_sha256"]
             and mixed_own["candidate_source_sha256"] == source and mixed_own["candidate_functions"] == functions
             and mixed_own["inputs"]["qualify.py"] == own["mixed_qualifier_sha256"]
             and mixed_own["inputs"]["cases.py"] == additional_producer.FROZEN_CASES
             and mixed_own["inputs"]["gate.py"] == additional_producer.FROZEN_GATE,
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
        original_cases_module = pinned(mixed / "cases.py", "mixed_resource_original_graphs", additional_producer.FROZEN_CASES)
        original_gate = pinned(mixed / "gate.py", "mixed_resource_original_complete_gate", additional_producer.FROZEN_GATE)
        gate = pinned(HERE / "gate.py", "cross1119_complete_frozen_cross_operator_gate", additional_producer.CROSS_GATE)
        verifier = pinned(HERE / "verify.py", "cross1119_complete_original_gate_inverse", own["inputs"]["verify.py"])
        for path, raw in verifier.verify_inputs().items():
            need(str(path) in sources and sources[str(path)]["sha256"] == sha(raw)
                 and lib.read(path, sha(raw)) == raw, "whole prior reference-observer and release source captured")
        verification = verifier.verify()
        source_verifier = pinned(HERE / "qualification_verify.py", "cross1119_whole_producer_reader_inverse",
                                 own["inputs"]["qualification_verify.py"])
        source_verifier.verify()
        need(verification == report["complete_original_gate_inverse"]
             and verification["derived_gate_sha256"] == additional_producer.CROSS_GATE
             and verification["original_gate_sha256"] == additional_producer.FROZEN_GATE,
             "entire cross gate, original gate inverse and all retained comparison functions independently rechecked")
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
        expected_contract = original_cases_module.contract()
        need("cases_sha256" not in expected_contract, "original generator leaves the sealing source pin separate")
        expected_contract["cases_sha256"] = sha(lib.read(mixed / "cases.py", additional_producer.FROZEN_CASES))
        expected_contract = json.loads(json.dumps(expected_contract, sort_keys=True, allow_nan=False))
        need(contract == expected_contract, "entire original sealed comparison and1092 contract including source pin")
        original_cases = lib.read(directory / "cases-input.json", contract["generated_cases_sha256"])
        need(json.loads(original_cases) == original_cases_module.cases(),
             "complete original1092 graph corpus captured unchanged")
        oracle = lib.jsonfile(HERE / "oracle-contract.json", additional_producer.ORACLE_CONTRACT)
        need(oracle == cases_module.contract() and oracle["comparison"] == contract["comparison"],
             "entire new oracle corpus with unchanged original numeric and metadata predicates")
        cases_raw = lib.read(directory / "additional-cases-input.json", own["generated_cases_sha256"])
        cases = json.loads(cases_raw)
        need(sha(cases_raw) == report["generated_cases_sha256"] == oracle["generated_cases_sha256"]
             and cases == cases_module.cases() and len(cases) == 4014
             and dict(Counter(row["family"] for row in cases)) == own["families"]
             and sum(row["backward_rounds"] for row in cases) == 5826
             and sum(row.get("expected_backward_refusal", False) for row in cases) == 1082,
             "all ordered new graph fixture bytes and family counts")
        reference_raw = lib.read(directory / "reference.jsonl", report["reference_rows_sha256"])
        actual_raw = lib.read(directory / "actual.jsonl", report["actual_rows_sha256"])
        references = [json.loads(line) for line in reference_raw.splitlines()]
        actual_results = [json.loads(line) for line in actual_raw.splitlines()]
        processes = lib.jsonfile(directory / "native-processes.json", report["native_processes_sha256"])
        need(len(references) == len(actual_results) == len(cases) == 4014 and len(processes) == 502
             and len({row["pid"] for row in processes}) == 502
             and all(type(row["pid"]) is int and row["pid"] > 0 for row in processes),
             "all reference, actual and distinct native child records")
        child_names = {"native-%03d" % index for index in range(502)}
        need({p.name for p in directory.iterdir() if p.is_dir() and p.name.startswith("native-")}
             == child_names, "all and only declared native child directories")
        stream_names = {"requests.frames.bin", "responses.frames.bin", "owner-events.jsonl",
                        "transport.json", "native-terminal.json"}
        for name in sorted(child_names):
            need({p.name for p in (directory / name).iterdir()} == stream_names,
                 "five complete physical stream records for every child")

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
                     original_cases_module=original_cases_module, cases=original_cases_module.cases(),
                     additional_cases=cases, gate=gate,
                     compare=comparator.compare, check_result=comparator.check_result)
        counters = producer.new_counters()
        rows = []
        wire_refusals = 0
        completed = []
        for ordinal, process in enumerate(processes):
            first = ordinal * 8
            count = min(8, 4014 - first)
            need(process["exit_code"] == 0 and process["stdout_EOF"] is True
                 and process["stderr_EOF"] is True and process["family"] == "cross1119-mixed"
                 and process["path"] == "native-%03d" % ordinal
                 and process["first_case"] == first and process["cases"] == count,
                 "exact child identity, ordered case coverage, termination and both EOFs")
            replay = Replay(lib.inside(directory, process["path"]), process, owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
            for index in range(first, first + count):
                case = cases[index]
                reference = references[index]
                need(case["index"] == index and set(reference) == {"spec", "expected"}
                     and reference["spec"] == case and reference["expected"]["index"] == index
                     and reference["expected"]["family"] == case["family"]
                     and reference["expected"]["backward_refused"] == case.get("expected_backward_refusal", False)
                     and len(reference["expected"]["rounds"]) +
                         len(reference["expected"].get("recovery", {}).get("rounds", [])) == case["backward_rounds"],
                     "complete actual reference belongs to this exact new graph fixture")
                actual = gate.execute(state, replay, case, reference["expected"], counters)
                successful = len(actual["rounds"]) + len(actual.get("recovery", {}).get("rounds", []))
                need(actual["index"] == index and actual["backward_refused"] == case.get("expected_backward_refusal", False)
                     and successful == case["backward_rounds"],
                     "every actual new backward and complete original predicate independently replayed")
                normalized = json.loads(json.dumps(actual, sort_keys=True, allow_nan=False))
                need(normalized == actual_results[index],
                     "entire numeric, alias, metadata, release and rollback result reproduced")
                completed.append(dict(index=index, family=case["family"], successes=successful,
                    saved_refusals=int(actual["backward_refused"])))
            replay.phase = "terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"] == 1, "recorded public terminal Owner audit")
            replay.finish()
            need(replay.frames == process["frames"], "every original physical frame consumed exactly once")
            wire_refusals += replay.refusals
            rows.append(dict(path=process["path"], pid=replay.pid, frames=replay.frames,
                cases=count, first_case=first, complete_owner_sequence=True,
                all_frozen_numeric_alias_lifecycle_predicates_replayed=True))
            owners.cache.clear()
            print(json.dumps(dict(stage="pure-additional4014-complete-predicate-replay",
                                  completed=len(completed), total=4014)), flush=True)
        need(len(completed) == 4014 and len(rows) == 502
             and dict(Counter(row["family"] for row in completed)) == own["families"]
             and sum(row["successes"] for row in completed) == 5826
             and sum(row["saved_refusals"] for row in completed) == 1082,
             "entire declared new graph corpus and all5826 backwards actually replayed")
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
        result = dict(schema="heptatorch.cross1119-mixed.readback.v1",
            status="PASS_ALL_CROSS4014_GLU_PRELU_NAN_MIXED_PREDICATES",
            source_sha256=source, native_sha256=native_sha, functions=functions, cases=4014,
            families=own["families"], backward_successes=5826, saved_version_refusals=1082, backward_attempts=6908,
            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
            reader_added_after_original_execution=False, original_reader_sha256=BASELINE_READER,
            reader_derivation_sha256=args.expected_derivation_sha256,
            complete_original_reader_inverse_checked=True, whole_sealed_oracle_contract_reconstructed=True,
            frozen_replay_source_sha256=FROZEN_REPLAY, only_replay_constant_adapted="NATIVE",
            native_processes=502, batch=8, matrix_graphs=78, matrix_geometries=8, release_graphs=78,
            frames=sum(row["frames"] for row in rows), refusal_frames=wire_refusals,
            numerical_checks=counters, producer_numerical_counters_exactly_equal=True,
            physical_owner_files=len(owners.rows), physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
            complete_two_cold_and_actual_source_inverse_replayed=True,
            unchanged_original_numeric_alias_lifecycle_predicates_reused=True,
            all_invalid_packets_complete_Owner_rollback_replayed=True,
            every_original_gradient_data_metadata_and_identity_check_replayed=True,
            every_entire_actual_result_exactly_equal=True,
            complete_execution_directory_verified=True, all_original_frames_and_owner_bytes_consumed=True,
            reference_custody=reference_result, installed_wheel_custody=wheel_result,
            read_files_manifest_sha256=sha((output / "read-files.json").read_bytes()),
            evidence_files_manifest_sha256=sha((output / "evidence-files.json").read_bytes()),
            native_executed_by_reader=False, Torch_executed_by_reader=False, compiler_executed_by_reader=False,
            live_process_limits_read_or_written_by_reader=False, original1092_qualification_transferred=False,
            mutation_cases=1392, glu_mixed_cases=own["glu_mixed_cases"], prelu_mixed_cases=own["prelu_mixed_cases"],
            nan_to_num_mixed_cases=own["nan_to_num_mixed_cases"],
            complete_original_gate_inverse=verification,
            frozen_mutation_policy_sha256=own["inputs"]["reference-policy.json"],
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
