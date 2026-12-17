#!/usr/bin/env python3
"""Run all eight literal counterexamples through the unchanged complete clone gate."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if path.read_bytes() != raw:
        raise ValueError("whole imported dependency changed")
    return value


def identity(path):
    path = Path(path)
    before = path.stat()
    count, digest = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            count += len(block)
            digest.update(block)
    after = path.stat()
    fields = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                            value.st_mtime_ns, value.st_ctime_ns)
    if fields(before) != fields(after) or count != before.st_size:
        raise ValueError("entire identity input changed while streaming to EOF")
    return dict(bytes=count, sha256=digest.hexdigest())


base = load(ROOT / "tests/rankn_clone_autograd_v1/run.py", "overlap_whole_original_native_clone_gate")
binding = load(HERE / "binding.py", "overlap_whole_actual_build_admission")
cases = load(HERE / "probe_inputs.py", "overlap_exact_eight_probe_cases")
reference = load(HERE / "probe_reference.py", "overlap_whole_actual_probe_capture")
need = base.s.need


class Runner(base.Runner):
    def finish(self):
        super().finish()
        session = self.session
        need(session.exit_code == 0 and session.input is session.output is session.stderr is None,
             "whole original EOF observer returned after verified clean exit and stream closure")
        record = dict(pid=session.pid, frames=self.calls, owner_observations=self.owners,
                      exit_code=session.exit_code, stdin_EOF=True, stdout_EOF=True, stderr_EOF=True,
                      stderr_bytes=0, extra_stdout_bytes=0, owner_session_finish_returned=True,
                      transport_sha256=identity(self.output / "transport/transport.json")["sha256"],
                      owner_client_sha256=identity(ROOT / "tests/differentiable_view_native_review/owner_client.py")["sha256"])
        (self.output / "termination.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")


def source_paths():
    return sorted(set(binding.source_paths() + [HERE / name for name in
        ("probe_successor.py", "probe_inputs.py", "probe_reference.py")] +
        [ROOT / "tests/rankn_clone_autograd_v1/run.py", ROOT / "tests/rankn_clone_autograd_v1/observer.py",
         *[ROOT / name for name in base.reference.inventory()]]))


def resources(output):
    free = shutil.disk_usage(output).free
    need(free >= 512*(1 << 20), "actual output filesystem512MiB reserve")
    total = sum(path.stat().st_blocks*512 for path in output.rglob("*") if path.is_file())
    need(total <= 24*(1 << 20), "eight-case native diagnostic24MiB actual allocation cap")
    return dict(free_bytes=free, allocated_bytes=total)


def read_reference(directory):
    directory = directory.absolute()
    report = json.loads((directory / "report.json").read_bytes())
    process = json.loads((directory / "process.json").read_bytes())
    rows = cases.cases()
    need(report["status"] == "PASS_ACTUAL_PINNED_TORCH_PREIMPLEMENTATION_PROBE"
         and report["cases"] == 8 and report["calls"] == 40
         and report["cases_sha256"] == cases.digest(rows), "complete fixed actual8/40 reference")
    need(report["torch_version"] == "2.15.0+cpu" and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
         "actual fixed single-thread Torch process")
    need(report["source_files"] == reference.sources(base.reference), "all actual reference sources current and frozen")
    for name, digest in report["source_files"].items():
        need((directory / "producer" / name).read_bytes() == (ROOT / name).read_bytes()
             and identity(ROOT / name)["sha256"] == digest, "every whole captured reference producer")
    need(report["loaded_members_before"] == report["loaded_members_after"], "all loaded identities unchanged")
    fixed = load(ROOT / "tests/rankn_float_unary_v1/reference_identity.py", "overlap_actual_reference_member_pins")
    need(set(report["loaded_members_before"]) == set(fixed.MEMBERS), "complete fixed loaded-member population")
    for name, record in report["loaded_members_before"].items():
        need(identity(Path(record["path"])) == {key: record[key] for key in ("bytes", "sha256")}
             and (record["bytes"], record["sha256"]) == fixed.MEMBERS[name], "whole actual pinned loaded Torch member")
    need(process["exit_code"] == 0 and process["timed_out"] is False
         and process["stdout_EOF"] is process["stderr_EOF"] is True and process["stderr_bytes"] == 0,
         "actual process success, both EOFs and complete empty stderr")
    need(process["collector_sha256"] == identity(HERE / "probe_reference.py")["sha256"], "whole actual collector source")
    need(process["argv"][1:] == ["-I", "-B", str(HERE / "probe_reference.py"), "--child", "--output", str(directory)]
         and str(Path(process["argv"][0]).resolve()) == report["interpreter"], "entire actual isolated collector invocation")
    for channel in ("stdout", "stderr"):
        need(identity(directory / ("process." + channel)) == dict(bytes=process[channel + "_bytes"], sha256=process[channel + "_sha256"]),
             "every byte of the actual collector process streams")
    terminal = json.loads((directory / "process.stdout").read_bytes().splitlines()[-1])
    need(all(report[name] == value for name, value in terminal.items()), "actual complete terminal and reference report agree")
    need(identity(directory / "observations.jsonl.gz")["sha256"] == report["observations_sha256"], "complete actual observations")
    with gzip.open(directory / "observations.jsonl.gz", "rt") as stream:
        observed = [json.loads(line) for line in stream]
    need(len(observed) == 8 and len({row["id"] for row in observed}) == 8, "complete observation gzip EOF and unique population")
    for row, actual in zip(rows, observed):
        need(actual["id"] == row["id"] and actual["recipe_sha256"] == cases.digest(row)
             and actual["actual_torch_executed"] is True and len(actual["backward"]) == 4
             and all(step["status"] == "success" for step in actual["backward"])
             and actual["seeds_before"] == actual["seeds_after"], "entire ordered literal successful reference")
    return rows, observed, report


def retained_refusal(run, row, actual):
    """Keep the complete overlapping leaf outside the unchanged60025 domain."""
    label = row["id"] + ":retained-domain"
    leaf = run.call([base.s.create(row["leaf"]), (202, 1, 1, base.s.wire.reference(1))],
                    label + ":leaf")[0]["value"]
    initial = run.memory(label + ":before").state(leaf, [], None, None, [leaf], [leaf])
    need(not base.observer.compare_state(initial, actual["initial"], label),
         "entire actual overlapping leaf before the retained-domain refusal")
    geometry = row["leaf"]
    words = [0, len(geometry["shape"]), geometry["offset"], geometry["storage_elements"],
             *geometry["shape"], *geometry["strides"]]
    raw = struct.pack("<" + "Q" * len(words), *words)
    run.call([(60025, 1, 1, leaf, base.s.wire.Payload(raw), len(raw), 0, 0)],
             label + ":unchanged-refusal", status=7)
    need(run.memory(label + ":after").state(leaf, [], None, None, [leaf], [leaf]) == initial,
         "entire original leaf geometry, values, Storage, Version and graph after refusal")
    run.call([base.command(7, leaf)], label + ":release")
    run.memory(label + ":reclaimed").population([], [])
    run.call([base.command(5, leaf)], label + ":stale", status=1)
    return dict(id=row["id"], status="PASS", retained_status=7, stale_status=1,
                complete_owner_rollbacks=2, all_owners_reclaimed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "parent-source", "parent-build-report", "donor-parent-source",
                 "typed-build-report", "common-build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    report = dict(status="FAIL_NEW_NATIVE_EIGHT_CASE_ATTEMPT_PRESERVED", numerical_qualification=False,
                  results=[], retained_controls=[])
    active = None
    def bind():
        return binding.bind(args.build_report, args.binary, args.parent_source, args.parent_build_report,
                            args.donor_parent_source, args.typed_build_report, args.common_build_report)
    try:
        report["initial_resources"] = resources(output)
        paths = source_paths()
        pins = {str(path.relative_to(ROOT)): identity(path) for path in paths}
        for path in paths:
            target = output / "producer" / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
        bound = bind()
        rows, observed, actual_reference = read_reference(args.reference)
        for index, (row, actual) in enumerate(zip(rows, observed)):
            directory = output / ("session-%02d" % index)
            directory.mkdir()
            active = Runner(args.binary.resolve(), directory, owner_cas=True)
            result = base.execute(active, row, actual)
            result.update(frames=active.calls, owner_observations=active.owners,
                          full_unchanged_original_execute=True, owner_cas=active.cas.report())
            active.finish()
            active = None
            report["results"].append(result)
            resources(output)
        for index, (row, actual) in enumerate(zip(rows, observed)):
            directory = output / ("retained-%02d" % index)
            directory.mkdir()
            active = Runner(args.binary.resolve(), directory, owner_cas=True)
            result = retained_refusal(active, row, actual)
            result.update(frames=active.calls, owner_observations=active.owners, owner_cas=active.cas.report())
            active.finish()
            active = None
            report["retained_controls"].append(result)
            resources(output)
        need(bound == bind() and read_reference(args.reference)[2] == actual_reference,
             "entire actual new/baseline builds and reference unchanged after all native execution")
        need(pins == {str(path.relative_to(ROOT)): identity(path) for path in paths}, "all complete producer sources unchanged")
        need(len(report["results"]) == 8 and sum(row["backward_calls"] for row in report["results"]) == 32
             and all(row["all_owners_reclaimed"] for row in report["results"]), "all original8clones/32backwards/clears/releases")
        need(len(report["retained_controls"]) == 8 and all(row["retained_status"] == 7
             and row["all_owners_reclaimed"] for row in report["retained_controls"]),
             "all eight original retained-overlap refusals and complete reclamation")
        sessions = report["results"] + report["retained_controls"]
        report.update(status="PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS", cases=8,
                      clone_calls=8, backward_calls=32, gradient_clears=8,
                      binding=bound, reference_report=identity(args.reference / "report.json"),
                      source_files=pins, frames=sum(row["frames"] for row in sessions), sessions=len(sessions),
                      owner_observations=sum(row["owner_observations"] for row in sessions),
                      retained_overlap_refusals=8, retained_domain_complete_rollback_and_release=True,
                      all_original_numeric_Owner_Version_layout_graph_and_rollback_predicates_unchanged=True,
                      all_original_failures_still_preserved=True, final_resources=resources(output))
    except BaseException:
        report["traceback"] = traceback.format_exc()
        if active is not None:
            try:
                active.owner("failure-complete-committed-Owner")
            except BaseException:
                report["failure_owner_capture_traceback"] = traceback.format_exc()
        raise
    finally:
        if active is not None:
            try:
                active.finish()
            except BaseException:
                report["failure_process_finish_traceback"] = traceback.format_exc()
        report["elapsed_seconds"] = time.monotonic() - started
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "clone_calls", "backward_calls", "frames", "owner_observations")}))


if __name__ == "__main__":
    main()
