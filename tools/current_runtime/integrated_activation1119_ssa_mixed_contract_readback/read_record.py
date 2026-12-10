#!/usr/bin/env python3
"""Replay all1092 frozen mixed graph, alias, mutation, release and rollback predicates.

This pure reader consumes complete recorded requests, responses and Owner states.
It executes no Torch, native image or compiler and grants no wider dtype or AD claim.
"""
import argparse
from collections import Counter, OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

SUPPLEMENT = Path(__file__).resolve().parent
HERE = SUPPLEMENT.parent / "integrated_activation1052_mixed_ownership1119_ssa"
ROOT = HERE.parents[2]
FROZEN_REPLAY = "fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
ORIGINAL_REPLAY_NATIVE = "cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"
SOURCE = "10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71"
NATIVE = None
FAMILIES = dict(matrix=732, mutation=264, release=72, rollback=24)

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

def run(args):
    global NATIVE
    need(type(args.expected_native_sha256) is str and len(args.expected_native_sha256) == 64
         and set(args.expected_native_sha256) <= set("0123456789abcdef"),
         "independent exact native SHA256 is mandatory; no wildcard admission")
    NATIVE = args.expected_native_sha256
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "pure reader uses isolated unoptimized CPython3.12 -I -S -B")
    need("torch" not in sys.modules, "reader starts without Torch")
    directory = args.directory.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and output != directory and directory not in output.parents,
         "new readback output stays outside immutable execution evidence")
    output.mkdir(parents=True, exist_ok=False)
    sys.pycache_prefix = str(output / "NO_BYTECODE_CACHE")
    library_path = ROOT / "tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    lib = load(library_path, "mixed1052_frozen_physical_replay", FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve(), args.expected_reader_sha256)
        supplement = lib.jsonfile(SUPPLEMENT / "source-contract.json", args.expected_reader_contract_sha256)
        need(supplement["schema"] == "heptatorch.integrated1119-ssa-mixed-contract-reader.source.v1"
             and supplement["original_reader_sha256"] == "b7084aaaf86b38a36cf3cb8448bee63fb3fcd5398b0b91f1f71a78ccb87aa608"
             and supplement["producer_source_contract_sha256"] == "51f276ac802415dfef3f4849d8d99305279f497945ceb71b0ab90a571350ae41"
             and supplement["source_sha256"] == SOURCE and supplement["native_sha256"] is None
             and supplement["external_native_sha256_required"] is True
             and supplement["functions"] == 1119 and supplement["cases"] == 1092
             and supplement["derived_reader_inside_original_producer_contract"] is False
             and set(supplement["inputs"]) == {"prepare.py", "source_controls.py", "read_record.py", "reader-derivation.json"},
             "independently pinned supplemental reader; immutable original producer contract")
        original_reader = lib.read(HERE / "read_record.py", supplement["original_reader_sha256"])
        for name, digest in supplement["inputs"].items():
            lib.read(SUPPLEMENT / name, digest)
        reader_bridge = load(SUPPLEMENT / "prepare.py", "mixed1083_exact_contract_reader_derivation",
                             supplement["inputs"]["prepare.py"])
        source_derivation = reader_bridge.verify_source(original_reader, this)
        need(supplement["inputs"]["read_record.py"] == sha(this),
             "entire derived reader is independently declared before replay")
        report = lib.jsonfile(directory / "report.json", args.expected_report_sha256)
        need(report["schema"] == "heptatorch.integrated1052-mixed.strict.v1"
             and report["status"] == "PASS_STRICT_MIXED_GRAPHS_ALIASES_RELEASE_AND_ROLLBACK"
             and report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE
             and report["functions"] == 1119 and report["cases"] == 1092
             and report["families"] == FAMILIES and report["batch"] == 8
             and report["backward_attempts"] == 2002 and report["backward_successes"] == 1848
             and report["saved_version_refusals"] == 154 and report["native_processes"] == 137
             and report["two_complete_cold_builds_checked"] is True
             and report["native_executed"] is True and report["Torch_executed"] is True
             and report["frozen_cases_unchanged"] is True
             and report["all_first_gradient_alias_relationships_matched_reference"] is True
             and report["actual_native_forward_bits_storage_and_versions_unchanged_across_backward"] is True
             and report["all_wire_refusals_leave_complete_owner_unchanged"] is True
             and report["all_saved_refusals_followed_by_successful_fresh_graph"] is True
             and report["NaN_payload_identity_claimed"] is False
             and report["higher_order_AD_claimed"] is False
             and report["full_pytorch_rewrite_complete"] is False,
             "complete actual mixed1092 native report and bounded claims")
        custody_summary = report["reference_custody"]
        need(custody_summary["installed_before_members"] == custody_summary["installed_after_members"] == 12567
             and len(custody_summary["original_eleven_checks"]) == 11
             and all(value is True for value in custody_summary["original_eleven_checks"].values()),
             "all original eleven live reference provenance checks and wheel members")
        actual_files = census(directory)
        evidence_manifest = {}
        for relative in sorted(actual_files):
            raw = lib.read(lib.inside(directory, relative))
            evidence_manifest[relative] = dict(bytes=len(raw), sha256=sha(raw))
        sources = lib.jsonfile(directory / "source-input-manifest.json",
                               report["source_input_manifest_sha256"])
        expected_snapshots = set()
        for spelling, row in sources.items():
            need(set(row) == {"bytes", "sha256", "mode", "snapshot"}
                 and row["snapshot"] == "source-inputs/" + row["sha256"] + ".bin",
                 "exact complete original source snapshot record")
            frozen = lib.read(lib.inside(directory, row["snapshot"]), row["sha256"])
            current = lib.read(Path(spelling), row["sha256"])
            need(current == frozen and len(current) == row["bytes"]
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row["mode"],
                 "every actual source/build input matches the executed snapshot")
            expected_snapshots.add(row["snapshot"])
        need({name for name in actual_files if name.startswith("source-inputs/")} == expected_snapshots,
             "all and only the declared complete source snapshots")

        def pinned_module(path, role, expected=None):
            path = Path(path).resolve(strict=True)
            need(str(path) in sources, "module must belong to the actual producer source closure")
            digest = sources[str(path)]["sha256"]
            need(expected is None or expected == digest, "predeclared imported module identity")
            lib.read(path, digest)
            return load(path, role, digest)

        producer = pinned_module(HERE / "qualify.py", "mixed1052_replayed_actual_producer")
        own_path = HERE / "source-contract.json"
        own = lib.jsonfile(own_path, sources[str(own_path)]["sha256"])
        need(own["candidate_source_sha256"] == SOURCE and own["candidate_functions"] == 1119
             and own["candidate_project_sha256"] == producer.CANDIDATE_PROJECT
             and own["candidate_contract_sha256"] == producer.CANDIDATE_CONTRACT
             and own["inputs"]["qualify.py"] == sources[str(HERE / "qualify.py")]["sha256"]
             and own["inputs"]["read_record.py"] == supplement["original_reader_sha256"] == sha(original_reader)
             and sha(lib.read(own_path)) == supplement["producer_source_contract_sha256"]
             and own["inputs"]["cases.py"] == producer.CASES
             and own["inputs"]["oracle-contract.json"] == producer.ORACLE_CONTRACT,
             "one sealed candidate, producer and independent reader source closure")
        for name, digest in own["inputs"].items():
            path = HERE / name
            need(sources[str(path)]["sha256"] == digest, "every sealed mixed input was actually captured")
            lib.read(path, digest)
        q = pinned_module(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                          "mixed1052_replayed_helpers", producer.HELPERS)
        ctx = q.helpers()
        strict = pinned_module(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                               "mixed1052_replayed_strict_helpers", producer.STRICT)
        candidate = HERE.parent / "integrated_activation1119_ssa"
        lib.read(candidate / "source-contract.json", producer.CANDIDATE_CONTRACT)
        project = pinned_module(candidate / "project.py", "mixed1052_replayed_candidate",
                                producer.CANDIDATE_PROJECT)
        cases_module = pinned_module(HERE / "cases.py", "mixed1052_replayed_cases", producer.CASES)
        gate = pinned_module(HERE / "gate.py", "mixed1052_replayed_full_gate", own["inputs"]["gate.py"])
        comparator_root = HERE.parent / "tanhshrink_f32"
        lib.read(comparator_root / "source-contract.json", producer.COMPARATOR_CONTRACT)
        comparator = pinned_module(comparator_root / "qualify_main.py", "mixed1052_replayed_original_comparator",
                                   producer.COMPARATOR)
        profile_module = pinned_module(ROOT / "tools/current_runtime/successor_admission/profile.py",
                                       "mixed1052_replayed_two_cold_reader", producer.PROFILE)
        profile = lib.jsonfile(directory / "profile.json")
        physical = lib.jsonfile(directory / "two-cold-admission.json")
        need(profile["source_sha256"] == SOURCE and profile["native_sha256"] == NATIVE
             and profile["functions"] == 1119 and physical["profile"] == profile
             and physical["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
             and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True
             and physical["compiler_executed"] is physical["native_execution_performed"]
                 is physical["Torch_executed"] is False,
             "complete recorded source inverse and both independent physical cold builds")
        print(json.dumps(dict(stage="pure-mixed-two-cold-and-complete-source-inverse")), flush=True)
        replay_profile, replay_physical = profile_module.admit_pair(
            Path(profile["build_directory"]), Path(profile["second_build_directory"]),
            project.verify_source,
            expected_build_sha256=(profile["build_sha256"], profile["second_build_sha256"]),
            bind=lib.read)
        need(replay_profile == profile and replay_physical == physical,
             "independent pure replay of every original cold-build and source-inverse predicate")
        contract = lib.jsonfile(HERE / "oracle-contract.json", producer.ORACLE_CONTRACT)
        cases_source = lib.read(HERE / "cases.py", producer.CASES)
        expected_contract = reader_bridge.expected_oracle_contract(cases_module, cases_source)
        need(reader_bridge.canonical_contract(contract) == reader_bridge.canonical_contract(expected_contract)
             and contract["families"] == FAMILIES
             and contract["frozen_cases"] == 1092
             and contract["expected_total_backward_attempts"] == 2002
             and contract["expected_total_backward_successes"] == 1848
             and contract["expected_saved_version_refusals"] == 154,
             "complete premeasurement input and comparison contract")
        cases_raw = lib.read(directory / "cases-input.json", contract["generated_cases_sha256"])
        reader_bridge.require_original_cases(contract, cases_raw, cases_module)
        cases = json.loads(cases_raw)
        need(cases == cases_module.cases() and len(cases) == 1092
             and dict(Counter(row["family"] for row in cases)) == FAMILIES,
             "all frozen case bytes, families and exact order")
        lib.read(directory / "reference.jsonl", report["reference_rows_sha256"])
        lib.read(directory / "actual.jsonl", report["actual_rows_sha256"])
        references = lib.jsonlines(directory / "reference.jsonl")
        actual_rows = lib.jsonlines(directory / "actual.jsonl")
        processes = lib.jsonfile(directory / "native-processes.json", report["native_processes_sha256"])
        need(len(references) == len(actual_rows) == 1092 and len(processes) == 137
             and len({row["pid"] for row in processes}) == 137
             and all(type(row["pid"]) is int and row["pid"] > 0 for row in processes),
             "all comparison rows and distinct actual native children")
        expected_native_directories = {"native-%03d" % ordinal for ordinal in range(137)}
        need({p.name for p in directory.iterdir() if p.is_dir() and p.name.startswith("native-")}
             == expected_native_directories, "all and only the declared native process directories")
        stream_names = {"requests.frames.bin", "responses.frames.bin", "owner-events.jsonl",
                        "transport.json", "native-terminal.json"}
        for name in expected_native_directories:
            need({p.name for p in (directory / name).iterdir()} == stream_names,
                 "every native child has the complete original five physical stream records")

        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory = root
                self.rows = rows
                self.cache = OrderedDict()
                self.observed = set()
                need(bool(rows), "nonempty complete actual Owner population")
                actual = {str(path.relative_to(root)) for path in (root / "owners").iterdir()}
                need(actual == {row["path"] for row in rows.values()},
                     "all and only the declared physical Owner archives")

        owners = Owners(directory, report["owner_files"])
        need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE, "unchanged complete original replay library")
        lib.NATIVE = NATIVE
        Replay = lib.replay_class(ctx["wire"])
        state = dict(ctx=ctx, project=project, strict=strict, cases_module=cases_module,
                     compare=comparator.compare, check_result=comparator.check_result)
        counters = producer.new_counters()
        seen = saved_refusals = backward_successes = wire_refusals = 0
        families = Counter()
        replay_rows = []
        for ordinal, process in enumerate(processes):
            need(process["exit_code"] == 0 and process["stdout_EOF"] is True
                 and process["stderr_EOF"] is True and process["family"] == "mixed1052"
                 and process["path"] == "native-%03d" % ordinal
                 and process["first_case"] == seen == ordinal * 8
                 and process["cases"] == min(8, 1092 - seen),
                 "complete bounded mixed session order, exit and both EOFs")
            replay = Replay(lib.inside(directory, process["path"]), process, owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
            first = seen
            for index in range(first, first + process["cases"]):
                reference = references[index]
                need(set(reference) == {"spec", "expected"} and reference["spec"] == cases[index]
                     and reference["expected"]["index"] == cases[index]["index"] == index
                     and reference["expected"]["family"] == cases[index]["family"],
                     "every native case is bound to its actual frozen reference row")
                result = gate.execute(state, replay, cases[index], reference["expected"], counters)
                normalized = json.loads(json.dumps(result, sort_keys=True, allow_nan=False))
                need(normalized == actual_rows[index],
                     "all original numerical, layout, alias, version, release, rollback and recovery predicates")
                successes = len(result["rounds"])
                refused = int(result["backward_refused"])
                if refused:
                    need(cases[index]["family"] == "mutation"
                         and cases[index]["expected_backward_refusal"] is True
                         and result["recovery"]["backward_refused"] is False
                         and len(result["recovery"]["rounds"]) == 1,
                         "every saved-version refusal has a complete successful fresh-graph recovery")
                    successes += len(result["recovery"]["rounds"])
                families[cases[index]["family"]] += 1
                saved_refusals += refused
                backward_successes += successes
                seen += 1
            replay.phase = "terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"] == 1, "recorded public terminal Owner audit")
            replay.finish()
            need(replay.frames == process["frames"], "every physical frame consumed exactly once")
            wire_refusals += replay.refusals
            replay_rows.append(dict(path=process["path"], pid=replay.pid, frames=replay.frames,
                family=process["family"], first_case=first, cases=process["cases"],
                complete_physical_owner_sequence=True, all_original_case_predicates_replayed=True))
            owners.cache.clear()
            if (ordinal + 1) % 8 == 0 or ordinal + 1 == len(processes):
                print(json.dumps(dict(stage="pure-mixed-complete-predicate-replay",
                    sessions=ordinal + 1, total_sessions=137, cases=seen, total_cases=1092)), flush=True)
        need(seen == 1092 and dict(families) == FAMILIES and saved_refusals == 154
             and backward_successes == 1848 and backward_successes + saved_refusals == 2002
             and owners.observed == set(owners.rows),
             "complete mixed families, backward outcomes and all physical Owner files")
        need(counters == report["numerical_checks"],
             "every producer numerical comparison reexecuted in order with exactly equal complete counters")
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
        result = dict(schema="heptatorch.integrated1119-mixed-contract-readback.v1",
            status="PASS_ALL1092_NUMERICAL_LIFECYCLE_AND_COMPLETE_PHYSICAL_REPLAY",
            source_sha256=SOURCE, native_sha256=NATIVE, functions=1119,
            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
            supplemental_reader_contract_sha256=args.expected_reader_contract_sha256,
            complete_original_reader_inverse=source_derivation,
            original_producer_source_contract_sha256=supplement["producer_source_contract_sha256"],
            derived_reader_inside_original_producer_contract=False,
            oracle_contract_includes_actual_captured_cases_source_sha256=True,
            oracle_contract_all_fields_compared_after_canonical_serialization=True,
            unknown_oracle_contract_fields_accepted=False,
            frozen_replay_source_sha256=FROZEN_REPLAY, only_replay_constant_adapted="NATIVE",
            cases=1092, families=FAMILIES, native_processes=137,
            backward_attempts=2002, backward_successes=1848, saved_version_refusals=154,
            frames=sum(row["frames"] for row in replay_rows), refusal_frames=wire_refusals,
            numerical_checks=counters, producer_numerical_counters_exactly_equal=True,
            physical_owner_files=len(owners.rows),
            physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
            complete_two_cold_and_actual_source_inverse_replayed=True,
            original_numeric_predicates_reused=True, independently_reimplemented_all_predicates=False,
            all_mutation_release_rollback_and_recovery_predicates_replayed=True,
            complete_execution_directory_verified=True,
            all_original_requests_responses_and_owner_bytes_consumed=True,
            reference_custody=reference_result, installed_wheel_custody=wheel_result,
            read_files_manifest_sha256=sha((output / "read-files.json").read_bytes()),
            evidence_files_manifest_sha256=sha((output / "evidence-files.json").read_bytes()),
            native_executed_by_reader=False, Torch_executed_by_reader=False,
            compiler_executed_by_reader=False, full_pytorch_rewrite_complete=False, rows=replay_rows)
        dump(output / "report.json", result)
        print(json.dumps({key:result[key] for key in
            ("status", "cases", "frames", "native_processes", "physical_owner_files")}, sort_keys=True), flush=True)
        return result
    except BaseException as exc:
        dump(output / "failure.json", dict(status="FAIL", exception=repr(exc),
            traceback=traceback.format_exc(), completed_read_files=len(lib.FILES),
            no_numeric_results_reclassified=True))
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--expected-native-sha256", required=True)
    parser.add_argument("--expected-reader-sha256", required=True)
    parser.add_argument("--expected-reader-contract-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    run(parser.parse_args())

if __name__ == "__main__":
    main()
