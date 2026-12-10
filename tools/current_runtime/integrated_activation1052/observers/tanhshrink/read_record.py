#!/usr/bin/env python3
"""Replay every recorded Tanhshrink frame/Owner and all frozen matrix predicates.

This is a pure reader: it executes neither Torch nor the tensor runtime.
Lifecycle and resource frames receive complete physical-chain and rollback
verification; their numerical predicates are not claimed as reexecuted.
"""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

ADMISSION = Path(__file__).resolve().parent
INTEGRATION = ADMISSION.parents[1]
HERE = ADMISSION.parents[2] / 'tanhshrink_f32'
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
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "pure reader uses isolated unoptimized -I -S -B Python")
    need("torch" not in sys.modules, "reader starts without Torch")
    directory = args.directory.resolve(strict=True)
    output = args.output.absolute()
    need(output != directory and directory not in output.parents,
         "readback output stays outside immutable execution evidence")
    output.mkdir(parents=True, exist_ok=False)
    sys.pycache_prefix = str(output / "NO_BYTECODE_CACHE")
    library_path = ROOT / "tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    lib = load(library_path, "tanhshrink_frozen_physical_replay", FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve())
        derivation = load(INTEGRATION / "derive_components.py",
                          "combined_tanhshrink_reader_source_derivation", '95da753147fd5a6c3eb764444803d6ae26fb132e7c068aa28c320fb08b301a3e')
        derivation.verify_generated(Path(__file__).resolve(), 'tanhshrink', 'read_main',
                                    '73e92e9775440b9479da80a5f5fb335ab9606c4682f7b246eca60a506d68cf9e')
        lib.read(INTEGRATION / "derive_components.py", '95da753147fd5a6c3eb764444803d6ae26fb132e7c068aa28c320fb08b301a3e')
        lib.read(INTEGRATION / "qualification-contract.json", '73e92e9775440b9479da80a5f5fb335ab9606c4682f7b246eca60a506d68cf9e')
        lib.read(INTEGRATION / "component-observers.json", '797b59e313adc72f0f030eea98bcb942a076ea6eee2df88befe0c30912725da1')
        lib.read(HERE / 'read_record.py', 'e6a5ae59af2cfe4a1b1696fc5fabb194473d539d0eb44dae79d5b2ca90d86c35')
        report = lib.jsonfile(directory / "report.json", args.expected_report_sha256)
        need(report["status"] == "PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE"
             and report["functions"] == 1052 and report["cases"] == 2376
             and report["first_backwards"] == 1192 and report["direct_leaf_cases"] == 928
             and report["native_processes"] == 151 and report["lifecycle_cases"] == 23
             and report["two_cold_builds_checked"] is True
             and report["native_executed"] is True and report["Torch_executed"] is True
             and report["all_inputs_unchanged"] is True
             and report["frozen_input_matrix_unchanged"] is True
             and report["reference_custody"]["installed_before_members"] ==
                 report["reference_custody"]["installed_after_members"] == 12567
             and all(value is True for value in
                     report["reference_custody"]["original_eleven_checks"].values())
             and report["additional_lifecycle_and_resource_gates_completed"] is True,
             "complete actual numerical/native/custody report")
        actual_files = census(directory)
        evidence_manifest = {}
        for relative in sorted(actual_files):
            raw = lib.read(lib.inside(directory, relative))
            evidence_manifest[relative] = dict(bytes=len(raw), sha256=sha(raw))
        sources = lib.jsonfile(directory / "source-input-manifest.json",
                               report["source_input_manifest_sha256"])
        for spelling, row in sources.items():
            frozen = lib.read(lib.inside(directory, row["snapshot"]), row["sha256"])
            current = lib.read(Path(spelling), row["sha256"])
            need(current == frozen and len(current) == row["bytes"]
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row["mode"],
                 "every actual source/build input matches the executed snapshot")
        path = ADMISSION / "qualify_main.py"
        gate = load(path, "tanhshrink_replayed_frozen_qualifier", sources[str(path)]["sha256"])
        helper_path = ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py"
        helper = load(helper_path, "tanhshrink_replayed_dependencies", gate.HELPERS)
        ctx = helper.helpers()
        project = load(HERE / "project.py", "tanhshrink_replayed_source", gate.COMPONENT_PROJECT)
        strict = load(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                      "tanhshrink_replayed_comparison_helpers", gate.STRICT)
        case_module = load(HERE / "cases.py", "tanhshrink_replayed_frozen_inputs", gate.CASES)
        contract = lib.jsonfile(INTEGRATION / "source-contract.json")
        profile = lib.jsonfile(directory / "profile.json")
        need(report["source_sha256"] == gate.SOURCE == contract["source_sha256"]
             == profile["source_sha256"]
             and report["native_sha256"] == profile["native_sha256"]
             and profile["functions"] == 1052,
             "all actual source/image identities agree")
        cases = lib.jsonfile(directory / "cases-input.json")
        need(cases == case_module.cases() and len(cases) == 2376
             and sum(row["requires_grad"] for row in cases) == 1192
             and sum(row["direct_leaf"] for row in cases) == 928,
             "all unchanged frozen input rows and exact order")
        actual_rows = lib.jsonlines(directory / "actual-cases.jsonl")
        need(len(actual_rows) == 2376, "all actual comparison results")
        processes = lib.jsonfile(directory / "native-processes.json")
        need(len(processes) == 151 and len({row["pid"] for row in processes}) == 151,
             "all distinct actual native children")

        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory = root
                self.rows = rows
                self.cache = OrderedDict()
                self.observed = set()
                actual = {str(path.relative_to(root)) for path in (root / "owners").iterdir()}
                need(actual == {row["path"] for row in rows.values()},
                     "all and only the declared physical Owner archives")

        owners = Owners(directory, report["owner_files"])
        need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE, "unchanged original replay library identity")
        lib.NATIVE = report["native_sha256"]
        Replay = lib.replay_class(ctx["wire"])
        state = dict(ctx=ctx, project=project, strict=strict)
        counters = dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                        max_absolute_error=0.0, max_relative_error=0.0)
        seen = refusals = 0
        replay_rows = []
        for ordinal, process in enumerate(processes):
            need(process["exit_code"] == 0 and process["stdout_EOF"] is True
                 and process["stderr_EOF"] is True,
                 "actual child exited normally after complete stdout/stderr EOF")
            replay = Replay(lib.inside(directory, process["path"]), process, owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
            family, first, count = process["family"], process["first_case"], process["cases"]
            if family == "tanhshrink-main":
                need(ordinal < 149 and first == seen and 0 < count <= gate.BATCH
                     and process["path"] == "native-%03d" % ordinal,
                     "complete bounded matrix session order")
                for index in range(first, first + count):
                    expected = lib.jsonfile(directory / "expected" / ("case-%04d.json" % index))
                    need(cases[index]["index"] == expected["index"] == index,
                         "input and actual reference indices agree")
                    actual = gate.execute(state, replay, cases[index], expected, counters)
                    need(actual == actual_rows[index],
                         "all original numerical, metadata, storage and cleanup assertions")
                    seen += 1
            else:
                need((ordinal, family, process["path"], count) in
                     ((149, "tanhshrink-lifecycle", "lifecycle-native", 23),
                      (150, "tanhshrink-resource", "resource-native", 1))
                     and first == 0, "exact lifecycle/resource process roles")
                while replay.frames < len(replay.events) - 1:
                    replay.phase = replay.events[replay.frames]["phase"]
                    replay.exchange(replay.requests[replay.frames])
            replay.phase = "terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"] == 1, "recorded public terminal Owner audit")
            replay.finish()
            need(replay.frames == process["frames"], "every recorded frame consumed once")
            refusals += replay.refusals
            replay_rows.append(dict(path=process["path"], pid=replay.pid, frames=replay.frames,
                family=family, complete_physical_owner_sequence=True,
                numerical_predicates_replayed=family == "tanhshrink-main"))
            owners.cache.clear()
            if (ordinal + 1) % 8 == 0:
                print(json.dumps(dict(stage="pure-tanhshrink-physical-replay",
                                      sessions=ordinal + 1, total=151)), flush=True)
        need(seen == 2376 and owners.observed == set(owners.rows),
             "all frozen matrix predicates and original physical Owner files consumed")
        # The producer's counters additionally include lifecycle/resource checks.
        need(all(counters[key] <= report["numerical_checks"][key] for key in counters),
             "replayed main matrix is a subset of producer numerical predicates")
        custody_path = ROOT / "tests/pinned_reference_custody.py"
        custody = load(custody_path, "tanhshrink_replayed_official_custody", gate.CUSTODY)
        capsule = directory / "reference-capsule"

        def custody_bind(path, expected=None):
            path = Path(path).absolute()
            shared = (path == ROOT / custody.WHEEL_ARCHIVE_PATH
                      or path.is_relative_to(ROOT / custody.INSTALLED_PATH))
            if not shared:
                return lib.read(path, expected)
            raw, record = custody.stable_bytes(path)
            need(expected is None or sha(raw) == expected, "strict shared custody byte identity")
            row = {key: record[key] for key in ("bytes", "sha256", "mode")}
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
            need(len(raw) == row["bytes"]
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row["mode"],
                 "every complete source, evidence and shared wheel entity survived readback unchanged")
        need(census(directory) == actual_files, "complete execution-directory census unchanged")
        need(lib.read(Path(__file__).resolve()) == this, "reader itself unchanged")
        dump(output / "evidence-files.json", evidence_manifest)
        dump(output / "read-files.json", lib.FILES)
        result = dict(schema="heptatorch.integrated-activation1052.tanhshrink.readback.v1",
            status="PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY",
            source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
            frozen_replay_source_sha256=FROZEN_REPLAY, only_replay_constant_adapted="NATIVE",
            cases=2376, first_backwards=1192, native_processes=151,
            frames=sum(row["frames"] for row in replay_rows), refusal_frames=refusals,
            main_matrix_numerical_checks=counters,
            physical_owner_files=len(owners.rows),
            physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
            original_numeric_predicates_reused=True, independently_reimplemented_all_predicates=False,
            complete_execution_directory_verified=True,
            all_original_requests_responses_and_owner_bytes_consumed=True,
            lifecycle_resource_numerical_predicates_replayed=False,
            reference_custody=reference_result, installed_wheel_custody=wheel_result,
            read_files_manifest_sha256=sha((output / "read-files.json").read_bytes()),
            evidence_files_manifest_sha256=sha((output / "evidence-files.json").read_bytes()),
            native_executed_by_reader=False, Torch_executed_by_reader=False,
            full_pytorch_rewrite_complete=False, rows=replay_rows)
        dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in
              ("status", "cases", "frames", "native_processes", "physical_owner_files")},
              sort_keys=True), flush=True)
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
    parser.add_argument("--output", required=True, type=Path)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
