#!/usr/bin/env python3
"""Execute all 311 observed Bool unary cases against the actual common2778 ELF."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARGUMENTS = ("binary", "build-report", "parent-source", "parent-build-report",
    "seed-parent-source", "seed-parent-build-report", "ancestor-source", "ancestor-build-report",
    "base-build-report", "common-build-report", "donor-parent-source", "layout-build-report", "previous-build-report")
PINS = {
    "tests/rankn_minmax_v1/native.py": "2d5bedd7df536b9b7a46266eac1b227a1438c268927f03aabb1f276f30398fba",
    "tests/rankn_index_views/support.py": "5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c",
    "tests/rankn_views/controls_replay.py": "e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd",
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def file_identity(path):
    path = Path(path)
    need(not path.is_symlink(), "no source or evidence symlink")
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(stat.S_ISREG(after.st_mode) and all(getattr(before, k) == getattr(after, k) for k in fields),
         "whole stable ordinary source or evidence file")
    return dict(bytes=after.st_size, sha256=digest, mode=stat.S_IMODE(after.st_mode))


def inventory(root):
    rows = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no evidence tree escape")
        if path.is_file(): rows[str(path.relative_to(root))] = file_identity(path)
    return rows


def setup():
    for relative, digest in PINS.items():
        need(sha((ROOT / relative).read_bytes()) == digest, "complete fixed source " + relative)
    native = load(HERE / "derive.py", "bool_not_original_native_derivation").load()
    native.s.pin_helpers()
    wire = native.s.load("tests/differentiable_view_native_review/protocol.py", "bool_not_original_wire_preflight")
    need(all(callable(getattr(wire, name, None)) for name in ("Session", "packet", "parse", "Payload", "reference", "bits")),
         "entire original public protocol interface before any expensive cold readback")
    reference = load(HERE / "reference.py", "bool_not_actual_reference_reader")
    control = load(HERE / "controls.py", "bool_not_complete_unary_controls")
    binder = load(ROOT / "tests/common2778_native_v1/binding.py", "bool_not_complete_common2778_binding")
    return native, reference, control, binder


def source_paths(args, native, reference_report, binder):
    result = {path.resolve() for path in HERE.iterdir() if path.is_file() and path.suffix in (".py", ".json")}
    result.update((ROOT / name).resolve() for name in PINS)
    result.update((ROOT / name).resolve() for name in native.s.PINS)
    result.update((ROOT / name).resolve() for name in reference_report["original_inputs"])
    result.update(Path(path).resolve() for path in binder.source_paths(args))
    need(all(path.is_absolute() and path.is_file() for path in result), "all actual producer paths across both source roots")
    return sorted(result)


def capture_sources(paths, output):
    result = {}
    for path in paths:
        before = file_identity(path)
        relative = "producer/" + sha(str(path).encode()) + path.suffix
        target = output / relative; target.parent.mkdir(exist_ok=True)
        target.write_bytes(path.read_bytes()); target.chmod(before["mode"])
        need(file_identity(target) == file_identity(path) == before, "whole absolute source snapshot")
        result[str(path)] = dict(before, capture=relative)
    return result


def verify_sources(inputs, output, expected_paths):
    need(set(inputs) == {str(path) for path in expected_paths}, "entire current source closure captured")
    captured = set()
    for name, row in inputs.items():
        relative = Path(row["capture"])
        need(not relative.is_absolute() and ".." not in relative.parts and relative.parts[0] == "producer",
             "bounded explicit source capture mapping")
        need(str(relative) not in captured, "unique whole-source capture")
        captured.add(str(relative))
        expected = {k: row[k] for k in ("bytes", "sha256", "mode")}
        need(file_identity(Path(name)) == file_identity(output / relative) == expected,
             "actual absolute producer and entire captured copy remain identical")
    need(captured == {str(p.relative_to(output)) for p in (output / "producer").iterdir() if p.is_file()},
         "no unused producer snapshots")


def numerical_sessions(binary, output, cas, wire, observer, native, samples, references, run_factory, row_hook):
    rows, sessions, active, batch = [], [], None, 0
    try:
        for index, sample in enumerate(samples):
            if active is None:
                active = run_factory(binary, output / f"batch-{batch:04d}", cas, wire, observer)
                active.call([], label="initialize")
            row = native.execute(active, sample, references[sample["id"]], index)
            row["session"] = active.path.name
            row_hook(row, index)
            rows.append(row)
            if len(rows) % 16 == 0:
                sessions.append(dict(active.finish(), name=active.path.name)); active = None; batch += 1
        if active is not None: sessions.append(dict(active.finish(), name=active.path.name)); active = None
    except BaseException:
        if active is not None: active.failure()
        raise
    return rows, sessions


def total_fields(rows, controls, resources):
    return dict(cases=len(rows), calls=sum(row["calls"] for row in rows),
        success_calls=sum(row["success_calls"] for row in rows), error_calls=sum(row["error_calls"] for row in rows),
        compared_elements=sum(row["compared_elements"] for row in rows), **controls,
        allocation_refusals=len(resources["failures"]), resource_failures=resources["failures"],
        resource_recoveries=resources["recoveries"], smaller_recovery_calls=resources["smaller_recovery_calls"],
        stale_input_rollbacks=len(rows) + len(resources["recoveries"]), identical_request_recovery=False)


def parser(description):
    p = argparse.ArgumentParser(description=description)
    for name in (*ARGUMENTS, "reference", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    return p


def main():
    args = parser(__doc__).parse_args()
    need(__debug__, "all complete native assertions enabled")
    native, reference, control, binder = setup()
    binder.configure(args)
    samples, references, reference_report = reference.read(args.reference)
    reference_before = inventory(args.reference)
    paths = source_paths(args, native, reference_report, binder)
    source_before = {str(path): file_identity(path) for path in paths}
    bound = binder.bind(args)
    need(source_before == {str(path): file_identity(path) for path in paths}, "all source bytes unchanged during full binding")
    args.output.mkdir(parents=True, exist_ok=False)
    inputs = dict(build=bound, sources=capture_sources(paths, args.output),
        reference_report_sha256=sha((args.reference / "report.json").read_bytes()),
        reference_observations_sha256=reference_report["outputs"]["observations.jsonl.gz"]["sha256"])
    native.s.save(args.output / "inputs.json", inputs)
    wire = native.s.load("tests/differentiable_view_native_review/protocol.py", "bool_not_complete_native_wire")
    observer = native.s.load("tests/rankn_views/observer.py", "bool_not_complete_native_owner")
    storage = native.s.load("tests/rankn_views/owner_cas.py", "bool_not_complete_native_cas")
    cas = storage.Writer(args.output / "owner-cas")
    with (args.output / "cases.jsonl").open("x") as stream:
        def record(row, unused):
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n"); stream.flush()
        rows, sessions = numerical_sessions(args.binary, args.output, cas, wire, observer,
                                            native, samples, references, native.s.Run, record)
    controlled = next(row for row in samples if row["id"] == "d1-scalar255-word255")
    active = native.s.Run(args.binary, args.output / "controls", cas, wire, observer)
    try:
        active.call([], label="initialize")
        controls = control.controls(active, native, controlled, references[controlled["id"]])
        sessions.append(dict(active.finish(), name=active.path.name))
    except BaseException:
        active.failure(); raise
    session, resources = control.resources(args.binary, args.output / "resources", cas, wire, observer,
        native, controlled, references[controlled["id"]], native.s.Run)
    sessions.append(session)
    totals = total_fields(rows, controls, resources)
    need(totals["cases"] == totals["calls"] == totals["success_calls"] == 311
         and totals["error_calls"] == 0 and totals["compared_elements"] == 3766,
         "entire actual 311-case numerical population")
    need(binder.bind(args) == bound, "whole actual native and all original cold admissions unchanged")
    verify_sources(inputs["sources"], args.output, source_paths(args, native, reference_report, binder))
    need(reference_before == inventory(args.reference), "all complete original reference bytes and modes unchanged")
    result = dict(schema="heptatorch.bool-bitwise-not2778.native.v1",
        status="PASS_ALL311_NATIVE_ACTUAL_TORCH_BOOL_BITWISE_NOT", **totals,
        frames=sum(row["frames"] for row in sessions), owner_observations=sum(row["owner_observations"] for row in sessions),
        sessions=sessions, owner_cas=cas.report(), build=bound, native_derivation=native.DERIVATION,
        native_executed=True, actual_torch_comparison=True, torch_executed_in_native_gate=False,
        original_reference_actual_Torch_calls=622, original_reference_report_sha256=inputs["reference_report_sha256"],
        reference_scope="Whole original observations and six source producers; three loaded Torch members before/after",
        whole_installed_wheel_custody_checked=False, full_pytorch_rewrite_complete=False)
    native.s.save(args.output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "cases", "calls", "frames", "owner_observations", "allocation_refusals")}, sort_keys=True))


if __name__ == "__main__":
    main()
