#!/usr/bin/env python3
"""Pure complete physical readback of actual transactional ELU backward OOM.

The frozen replay engine verifies every request, response, owner byte, refused
transaction and terminal process record. This reader executes neither Torch nor
the native runtime and does not claim to reexecute resource numerical predicates.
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
        need(report["status"] == "PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM"
             and report["installed_before_members"] == report["installed_after_members"] == 12567
             and report["status_code"] == 3
             and report["complete_owner_transaction_rollback"] is True
             and report["prior_root_gradient_preserved"] is True
             and report["prior_retained_handle_preserved"] is True
             and report["in_place_marker_data_and_version_rollback"] is True
             and report["same_transaction_recovery"] is True
             and report["native_execution_performed"] is True
             and report["Torch_execution_performed"] is True,
             "complete actual transactional resource/custody report")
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
        processes = lib.jsonfile(directory / "native-processes.json")
        need(processes == report["native_processes"] and len(processes) == 1,
             "the one complete original resource native process")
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
        process = processes[0]
        need(process["exit_code"] == 0 and process["stdout_EOF"] is True
             and process["stderr_EOF"] is True and process["family"] == "backward-resource"
             and process["path"] == "backward-resource-native"
             and process["first_case"] == 0 and process["cases"] == 1,
             "exact actual resource process and normal terminal records")
        replay = Replay(lib.inside(directory, process["path"]), process, owners)
        baseline = ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
        frames = []
        getters = []
        while replay.frames < len(replay.events) - 1:
            replay.phase = replay.events[replay.frames]["phase"]
            request = replay.requests[replay.frames]
            response = replay.exchange(request)
            status, records = ctx["wire"].parse(response)
            row = dict(frame=replay.frames, phase=replay.phase, status=status,
                       request_sha256=sha(request), records=records)
            frames.append(row)
            getters.extend(record["value"] for record in records if record["opcode"] == 91)
        failed = [row for row in frames if row["frame"] == report["failure_frame"]]
        need(len(failed) == 1 and failed[0]["status"] == 3 and failed[0]["records"] == []
             and failed[0]["phase"] == "backward-resource-transaction-refusal"
             and failed[0]["request_sha256"] == report["request_sha256"],
             "exact report-bound failed mutation-plus-backward request and raw refusal")
        recovered = [row for row in frames if row["request_sha256"] == report["request_sha256"]
                     and row["phase"] == "backward-resource-recovery"]
        need(len(recovered) == 1 and recovered[0]["status"] == 0
             and len(recovered[0]["records"]) == 2
             and recovered[0]["records"][0]["opcode"] == 95
             and recovered[0]["records"][1]["opcode"] == 29
             and recovered[0]["records"][1]["value"] == 1,
             "the same failed request later commits both commands successfully")
        pressure = [row for row in frames if row["frame"] == report["pressure_refusal"]["frame"]]
        need(len(pressure) == 1 and pressure[0]["status"] == 3 and pressure[0]["records"] == []
             and pressure[0]["phase"] == "backward-resource-pressure",
             "actual bounded pressure allocation refusal is in the complete chain")
        need(len(getters) == 3 and getters[0] == getters[1] and getters[2] != getters[0],
             "repeated getter aliases the old public token and recovery publishes a distinct token")
        terminal = ctx["life"].counts(replay.owner(), ctx["Memory"])
        ctx["life"].assert_results(baseline, terminal, 0)
        need(terminal == report["terminal_counts"], "recorded terminal owner counts equal the original report")
        replay.phase = "terminal-owner-audit"
        need(replay.run([(53,)])[0]["value"] == 1, "recorded terminal public owner audit")
        replay.finish()
        need(replay.frames == process["frames"] == report["frames"]
             and owners.observed == set(owners.rows),
             "every native frame and complete original owner archive was consumed")
        refusal_frames = replay.refusals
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
        result = dict(schema="heptatorch.parameterized-elu-layout-f32.backward-resource-readback.v1",
                      status="PASS_COMPLETE_RESOURCE_PHYSICAL_REPLAY",
                      source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
                      native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
                      frozen_replay_source_sha256=FROZEN_REPLAY, only_replay_constant_adapted="NATIVE",
                      frames=report["frames"], native_processes=1, refusal_frames=refusal_frames,
                      physical_owner_files=len(owners.rows),
                      physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
                      complete_execution_directory_verified=True,
                      all_original_requests_responses_and_owner_bytes_consumed=True,
                      resource_numerical_predicates_replayed=False,
                      failure_request_identity_replayed=True,
                      exact_transaction_recovery_replayed=True,
                      retained_getter_alias_ownership_replayed=True,
                      terminal_owner_counts_replayed=True,
                      reference_custody=reference_result, installed_wheel_custody=wheel_result,
                      read_files_manifest_sha256=sha((output / "read-files.json").read_bytes()),
                      native_executed_by_reader=False, Torch_executed_by_reader=False,
                      source_portability_verified=False, full_pytorch_rewrite_complete=False)
        dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in
              ("status", "frames", "native_processes", "physical_owner_files", "refusal_frames")},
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
