#!/usr/bin/env python3
"""Pure complete-frame/owner readback and frozen numerical predicate replay.

This reader executes neither Torch nor the native tensor runtime. Lifecycle and
resource frames receive complete physical-chain/rollback verification; their
numerical predicates are explicitly not claimed as reexecuted here.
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

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
FROZEN_REPLAY = "fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
ORIGINAL_REPLAY_NATIVE = "cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, expected):
    path = Path(path).resolve()
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete source pin: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def run(args):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "pure reader uses isolated unoptimized -I -S -B Python")
    need("torch" not in sys.modules, "reader starts without Torch")
    directory = args.directory.absolute()
    output = args.output.absolute()
    need(output != directory and directory not in output.parents, "pure reader output stays outside original evidence")
    output.mkdir(parents=True, exist_ok=False)
    sys.pycache_prefix = str(output / "NO_BYTECODE_CACHE")
    library_path = REPOSITORY / "tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    lib = load(library_path, "elu_layout_frozen_physical_replay", FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve())
        report = lib.jsonfile(directory / "report.json", args.expected_report_sha256)
        need(report["status"] == "PASS_ACTUAL_ELU_LAYOUT"
             and report["focused_cases"] == 720 and report["original_cases"] == 1536
             and report["original_totals"] == dict(forwards=1440, backwards=1440, alpha_refusals=96)
             and report["lifecycle_cases"] == 14 and report["resource_cases"] == 1
             and report["two_cold_builds_checked"] is True
             and report["installed_before_members"] == report["installed_after_members"] == 12567
             and report["native_processes"] == 73
             and report["maximum_cases_per_numerical_process"] == 32
             and report["native_exit_codes"] == [0] * 73,
             "complete actual numerical/native/custody report")
        actual_files = set()
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "no symlink in execution directory")
            if path.is_file():
                actual_files.add(str(path.relative_to(directory)))
            else:
                need(path.is_dir(), "no special file in execution directory")
        need(actual_files == set(report["evidence_files"]) | {"report.json"},
             "complete execution directory has no missing or additional file")
        for relative, row in report["evidence_files"].items():
            raw = lib.read(lib.inside(directory, relative), row["sha256"])
            need(len(raw) == row["bytes"], "complete reported evidence byte extent")
        sources = lib.jsonfile(directory / "source-input-manifest.json")
        need(sources == report["source_inputs"], "all actual admitted source/build inputs are report-bound")
        for spelling, row in sources.items():
            frozen = lib.read(lib.inside(directory, row["snapshot"]), row["sha256"])
            current = lib.read(Path(spelling), row["sha256"])
            need(len(current) == row["bytes"] and current == frozen,
                 "every current source/build entity equals its actual executed snapshot")
        qpath = HERE / "qualify.py"
        q = load(qpath, "elu_layout_replayed_qualification", sources[str(qpath)]["sha256"])
        helper_path = REPOSITORY / "tools/current_runtime/empty_saved_view_lifetime/qualify.py"
        helper = load(helper_path, "elu_layout_replayed_dependencies", q.HELPERS)
        ctx = helper.helpers()
        gate_path = REPOSITORY / "tools/current_runtime/parameterized_elu_f32/validation/qualify_captured1536.py"
        gate = load(gate_path, "elu_layout_replayed_original1536", q.ORIGINAL_GATE)
        need(gate.verify_case_body() == report["original_case_derivation"],
             "all original1536 numerical assertions remain byte-preserved")
        case_path = HERE / "cases.py"
        case_module = load(case_path, "elu_layout_replayed_cases", sources[str(case_path)]["sha256"])
        reference_path = REPOSITORY / "tools/current_runtime/parameterized_elu_f32/validation/probe_reference.py"
        reference = load(reference_path, "elu_layout_replayed_original_cases", q.REFERENCE)
        focused_cases = lib.jsonfile(directory / "focused-cases.json")
        original_cases = lib.jsonfile(directory / "original-cases.json")
        need(focused_cases == case_module.cases() and len(focused_cases) == 720,
             "complete deterministic focused input matrix and order")
        need(original_cases == reference.cases() and len(original_cases) == 1536,
             "complete unchanged original1536 inputs and order")
        focused_reference = lib.jsonlines(directory / "focused-reference.jsonl")
        focused_native = lib.jsonlines(directory / "focused-native.jsonl")
        original_reference = lib.jsonlines(directory / "original-reference.jsonl")
        original_native = lib.jsonlines(directory / "original-native.jsonl")
        need(len(focused_reference) == len(focused_native) == 720
             and len(original_reference) == len(original_native) == 1536,
             "complete reference and actual comparison rows")
        processes = lib.jsonfile(directory / "native-processes.json")
        need(len(processes) == 73 and len({row["pid"] for row in processes}) == 73,
             "all actual native process identities are distinct")
        owner_rows = lib.jsonfile(directory / "owners.json")
        need(owner_rows == report["owners"], "complete report-bound physical owner manifest")

        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory = root
                self.rows = rows
                self.cache = OrderedDict()
                self.observed = set()
                actual = {str(path.relative_to(root)) for path in (root / "owners").iterdir()}
                need(actual == {row["path"] for row in rows.values()},
                     "all and only the declared physical owner archives")

        owners = Owners(directory, owner_rows)
        need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE,
             "frozen replay library starts at its original native identity")
        lib.NATIVE = report["native_sha256"]
        Replay = lib.replay_class(ctx["wire"])
        focused_seen = original_seen = 0
        totals = dict(forwards=0, backwards=0, alpha_refusals=0)
        replay_rows = []
        refusal_frames = 0
        for ordinal, process in enumerate(processes):
            need(process["exit_code"] == 0 and process["stdout_EOF"] is True
                 and process["stderr_EOF"] is True, "each actual native child reached both EOFs normally")
            replay = Replay(lib.inside(directory, process["path"]), process, owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
            family = process["family"]
            first = process["first_case"]
            count = process["cases"]
            if family == "focused":
                need(ordinal < 23 and first == focused_seen and 0 < count <= 32
                     and process["path"] == "focused-native-%03d" % ordinal,
                     "complete bounded focused session order")
                for index in range(first, first + count):
                    need(focused_cases[index]["index"] == focused_reference[index]["index"] == index,
                         "focused reference and input indices")
                    actual = q.run_focused(focused_cases[index], focused_reference[index], replay, ctx, output)
                    need(actual == focused_native[index], "every focused numerical/metadata/lifetime predicate")
                    focused_seen += 1
            elif family == "original1536":
                need(23 <= ordinal < 71 and first == original_seen and 0 < count <= 32
                     and process["path"] == "original-native-%03d" % (ordinal - 23),
                     "complete bounded original1536 session order")
                for index in range(first, first + count):
                    need(original_cases[index]["index"] == original_reference[index]["index"] == index,
                         "original1536 reference and input indices")
                    replay.phase = "original-%04d" % index
                    first_frame = replay.frames + 1
                    actual, counts = gate.run_case(original_cases[index], original_reference[index], replay, ctx, output)
                    actual.update(first_frame=first_frame, last_frame=replay.frames)
                    need(actual == original_native[index], "every original1536 numerical and owner assertion")
                    original_seen += 1
                    for key in totals:
                        totals[key] += counts[key]
            else:
                need((ordinal, family, process["path"], count) in
                     ((71, "lifecycle", "lifecycle-native", 14), (72, "resource", "resource-native", 1))
                     and first == 0, "exact lifecycle/resource session roles")
                while replay.frames < len(replay.events) - 1:
                    replay.phase = replay.events[replay.frames]["phase"]
                    replay.exchange(replay.requests[replay.frames])
            replay.phase = "terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"] == 1, "recorded terminal public owner audit")
            replay.finish()
            need(replay.frames == process["frames"], "all native frames consumed once")
            refusal_frames += replay.refusals
            replay_rows.append(dict(path=process["path"], pid=replay.pid, frames=replay.frames,
                                    family=family, complete_physical_owner_sequence=True,
                                    numerical_predicates_replayed=family in ("focused", "original1536")))
            owners.cache.clear()
            if (ordinal + 1) % 8 == 0:
                print(json.dumps(dict(stage="pure-ELU-physical-replay", sessions=ordinal + 1, total=73)), flush=True)
        need(focused_seen == 720 and original_seen == 1536 and totals == report["original_totals"],
             "complete numeric replay census")
        need(sum(row["frames"] for row in replay_rows) == report["frames"]
             and owners.observed == set(owners.rows), "complete frame and original owner-file coverage")
        custody_path = REPOSITORY / "tests/pinned_reference_custody.py"
        custody = load(custody_path, "elu_layout_replayed_custody", q.CUSTODY)
        capsule = directory / "reference-capsule"

        def custody_bind(path, expected=None):
            path = Path(path).absolute()
            shared = (path == REPOSITORY / custody.WHEEL_ARCHIVE_PATH
                      or path.is_relative_to(REPOSITORY / custody.INSTALLED_PATH))
            if not shared:
                return lib.read(path, expected)
            raw, record = custody.stable_bytes(path)
            need(expected is None or sha(raw) == expected, "strict custody byte identity")
            row = {key: record[key] for key in ("bytes", "sha256", "mode")}
            need(str(path) not in lib.FILES or lib.FILES[str(path)] == row,
                 "shared official wheel entity remains unchanged")
            lib.FILES[str(path)] = row
            return raw

        def reference_bind(relative, expected=None):
            if relative.startswith("pytorch76/"):
                path = capsule / relative.removeprefix("pytorch76/")
            elif relative == "inputs/runtime/python.bin":
                path = capsule / "reference-inputs/python.bin"
            elif relative.startswith("inputs/repository/"):
                path = REPOSITORY / relative.removeprefix("inputs/repository/")
            else:
                raise AssertionError("unknown exact reference input role: " + relative)
            return custody_bind(path, expected)

        receipt = json.loads(custody_bind(capsule / "reference-inputs.json"))
        need(receipt["actual_process"] == report["actual_process"], "same actual original oracle process")
        reference_result = custody.read_reference(
            reference_bind, dict(oracle_provenance=report["oracle_provenance"], allow_unverified_local=False),
            dict(local_observed_oracle=False, paths=dict(repository=str(REPOSITORY))),
            receipt["actual_process"])
        wheel_result = custody.read_wheel_entities(REPOSITORY, capsule, custody_bind, receipt["actual_process"])
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "pure reader never imported Torch")
        need(not Path(sys.pycache_prefix).exists(), "pure reader neither read nor wrote a bytecode cache")
        for spelling, row in list(lib.FILES.items()):
            raw = custody_bind(Path(spelling), row["sha256"])
            need(len(raw) == row["bytes"]
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row["mode"],
                 "every source, evidence and permitted shared wheel entity remains unchanged through replay")
        final_files = set()
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "execution-directory symlink refused after replay")
            if path.is_file():
                final_files.add(str(path.relative_to(directory)))
            else:
                need(path.is_dir(), "execution-directory special file refused after replay")
        need(final_files == actual_files == set(report["evidence_files"]) | {"report.json"},
             "complete execution-directory census unchanged after all replay predicates")
        need(lib.read(Path(__file__).resolve()) == this, "reader source unchanged")
        dump(output / "read-files.json", lib.FILES)
        result = dict(schema="heptatorch.parameterized-elu-layout-f32.readback.v1",
                      status="PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY",
                      source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
                      native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
                      frozen_replay_source_sha256=FROZEN_REPLAY, only_replay_constant_adapted="NATIVE",
                      focused_cases=720, original_cases=1536, original_totals=totals,
                      frames=report["frames"], native_processes=73, refusal_frames=refusal_frames,
                      physical_owner_files=len(owners.rows),
                      physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
                      original_numeric_predicates_reused=True, complete_execution_directory_verified=True,
                      all_original_requests_responses_and_owner_bytes_consumed=True,
                      lifecycle_resource_numerical_predicates_replayed=False,
                      reference_custody=reference_result, installed_wheel_custody=wheel_result,
                      read_files_manifest_sha256=sha((output / "read-files.json").read_bytes()),
                      native_executed_by_reader=False, Torch_executed_by_reader=False,
                      source_portability_verified=False, full_pytorch_rewrite_complete=False,
                      rows=replay_rows)
        dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in
              ("status", "focused_cases", "original_cases", "frames", "native_processes", "physical_owner_files")},
              sort_keys=True), flush=True)
        return result
    except BaseException as exc:
        dump(output / "failure.json", dict(status="FAIL", exception=repr(exc),
             traceback=traceback.format_exc(), completed_read_files=len(lib.FILES),
             no_numeric_results_reclassified=True))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
