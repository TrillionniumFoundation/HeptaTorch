#!/usr/bin/env python3
"""Execute native opcode157 against recorded actual Torch outputs and ownership."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise AssertionError(message)

inputs = module(HERE / "cases.py", "unary_independent_cases")
support = module(REPO / "tests/rankn_i64_reduce/qualify.py", "unary_unchanged_observer")
binding = module(HERE / "build_binding.py", "unary_exact_build")
Run = support.Run

def read_reference(path):
    report = json.loads((path / "report.json").read_text())
    process = json.loads((path / "process.json").read_text())
    raw = (path / "observations.jsonl.gz").read_bytes()
    need(report["status"] == "PASS_RANKN_I64_UNARY_PINNED_TORCH_REFERENCE"
         and report["observations_sha256"] == sha(raw), "complete pinned Torch stream identity")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2", "fixed actual CPU reference version and backend")
    official_path = REPO / "compatibility/pytorch-official-wheel-members.json"
    official_raw = official_path.read_bytes()
    need(sha(official_raw) == "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0", "unchanged official wheel member inventory")
    official = json.loads(official_raw)["members"]
    package_files = report["package_files_before"]
    need(package_files == report["package_files_after"] and len(package_files) == 3,
         "three actual core files stable across reference execution")
    seen = set()
    for path_name, observation in package_files.items():
        relative = "torch/" + path_name.split("/torch/", 1)[1]
        seen.add(relative)
        need(observation["sha256"] == official[relative]["sha256"]
             and observation["bytes"] == official[relative]["bytes"], "actual core file equals pinned official wheel member")
    need(seen == {"torch/__init__.py", "torch/_C.cpython-312-x86_64-linux-gnu.so", "torch/lib/libtorch_cpu.so"},
         "exact three-file identity scope; not full installation provenance")
    need(process["exit_code"] == process["stderr_bytes"] == 0 and process["stdout_EOF"] and process["stderr_EOF"],
         "actual reference process clean exit and both EOFs")
    for name in ("stdout", "stderr"):
        data = (path / ("process." + name)).read_bytes()
        need(sha(data) == process[name + "_sha256"] and len(data) == process[name + "_bytes"], "exact original reference stream")
    need(json.loads((path / "process.stdout").read_bytes().splitlines()[-1]) == report, "report matches actual reference stdout")
    rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    wanted = inputs.cases()
    need(len(rows) == report["cases"] == len(wanted) and [r["input"] for r in rows] == wanted,
         "complete unchanged literal input population")
    need(report["cases_sha256"] == inputs.digest(wanted), "fixed input population digest")
    for name in ("cases.py", "base_cases.py", "reference.py"):
        source = HERE / name
        need(sha(source.read_bytes()) == report["sources"][name], "unchanged reference producer " + name)
    return report, rows


def operations(run, handle, results):
    commands = []
    for result in results:
        ordinal = len(commands) + 1
        commands.extend([(157, 1, result["action"], handle),
                         (147, 1, 2, run.wire.reference(ordinal)),
                         (147, 1, 3, run.wire.reference(ordinal))])
    return commands


def output_records(run, records, results, label):
    outputs = []
    for index, result in enumerate(results):
        value, query, read = records[index*3:index*3+3]
        need(value["opcode"] == 157 and value["payload"] == b"", "unary response schema")
        metadata = run.metadata(query, read, value["value"], result["result"], label + "-" + result["name"])
        outputs.append(dict(action=result["action"], handle=value["value"], storage=metadata[6], version=metadata[7]))
    return outputs


def numerical_case(run, reference):
    row, label = reference["input"], reference["input"]["id"]
    selected = (len(row["shape"]) in (0, 4, 5, 16, 32, 63, 64) and row["pattern"] == "extrema")
    selected |= row["layout"] == "huge-empty"
    records = run.call([run.create(row), (147, 1, 2, run.wire.reference(1)),
                        (147, 1, 3, run.wire.reference(1))], label=label + "-create")
    handle = records[0]["value"]
    query = run.metadata(records[1], records[2], handle, reference["source"], label + "-source")
    before = run.owner(label + "-before", selected)
    before_memory = run.observe.Memory(before["bytes"])
    witness = support.input_witness(before_memory, handle)
    need(before_memory.tensor(handle)["physical_hex"] == row["physical_hex"], "complete physical input")
    successful = [r for r in reference["results"] if r["status"] == "success"]
    outputs = []
    if successful:
        records = run.call(operations(run, handle, successful) + [(147, 1, 2, handle), (147, 1, 3, handle)],
                           label=label + "-unary")
        outputs = output_records(run, records, successful, label)
        need(run.metadata(records[-2], records[-1], handle, reference["source"], label + "-unchanged") == query,
             "all source metadata unchanged")
    for result in reference["results"]:
        if result["status"] == "error":
            run.call([(157, 1, result["action"], handle)], label=label + "-refused-" + result["name"], error=2)
    after = run.owner(label + "-after", selected)
    memory = run.observe.Memory(after["bytes"])
    need(support.input_witness(memory, handle) == witness, "every input-owned byte unchanged")
    for output, expected in zip(outputs, successful):
        tensor = memory.tensor(output["handle"])
        need(tensor["dtype"] == 2 and tensor["version"] == tensor["offset"] == 0, "fresh I64 output")
        for field in ("shape", "strides", "logical_hex", "physical_hex", "storage_bytes", "numel", "width"):
            need(tensor[field] == expected["result"][field], (label, expected["name"], "physical result", field))
    for field, source in (("handle", handle), ("storage", query[6]), ("version", query[7])):
        identities = [o[field] for o in outputs]
        need(source not in identities and len(set(identities)) == len(identities), "independent result " + field)
    run.call([(147, 1, 5, o["handle"]) for o in outputs] + [(147, 1, 5, handle)], label=label + "-release")
    final = run.owner(label + "-released", selected)
    final_memory = run.observe.Memory(final["bytes"])
    need(final_memory.live_tensor_count() == 0 and not final_memory.geometry_holds(), "all owners reclaimed")
    if selected:
        run.structural.append(dict(id=label, input_handle=handle, output_handles=[o["handle"] for o in outputs],
            before_owner_sha256=sha(before["bytes"]), after_owner_sha256=sha(after["bytes"]),
            released_owner_sha256=sha(final["bytes"])))
    return dict(id=label, status="PASS", source=handle, outputs=outputs, end_frame=run.session.frames,
                input_witness_sha256=inputs.digest(witness), physical_results_checked=len(outputs),
                structural_owner_archive=selected)


def controls(run, sample):
    row = sample["input"]
    source = run.call([run.create(row)], label="control-create")[0]["value"]
    query = run.call([(147, 1, 2, source)], label="control-query")[0]
    q = support.words(query["payload"])
    for version in (0, 2, inputs.MASK):
        run.call([(157, version, 1, source)], label=f"invalid-version-{version}", error=7)
    for action in (0, 5, inputs.MASK):
        run.call([(157, 1, action, source)], label=f"invalid-action-{action}", error=7)
    for field in range(4, 8):
        for value in (1, inputs.MASK):
            command = [157, 1, 1, source, 0, 0, 0, 0]
            command[field] = value
            run.call([command], label=f"reserved-{field}-{value}", error=7)
    for action in inputs.ACTIONS:
        for ordinal, bad in enumerate((0, inputs.MASK, q[6], q[7], q[12], run.wire.reference(1))):
            run.call([(157, 1, action, bad)], label=f"invalid-handle-{action}-{ordinal}", error=1)
    for action in inputs.ACTIONS:
        run.call([(157, 1, action, source), (157, 1, 5, source)],
                 label=f"late-operation-rollback-{action}", error=7)
    run.call([run.create(row), (157, 1, 0, run.wire.reference(1))], label="late-create-rollback", error=7)
    run.call([(157, 0, 1, 0)], label="version-before-handle", error=7)
    run.call([(157, 1, 0, 0)], label="action-before-handle", error=7)
    for dtype, width in ((0, 4), (1, 1), (4, 8), (5, 2), (6, 2)):
        wrong = dict(row, dtype=dtype, width=width, physical_hex=(b'\1' * (row["storage_elements"] * width)).hex())
        handle = run.call([run.create(wrong)], label=f"wrong-dtype-{dtype}-create")[0]["value"]
        for action in inputs.ACTIONS:
            run.call([(157, 1, action, handle)], label=f"wrong-dtype-{dtype}-action-{action}", error=7)
        run.call([(147, 1, 5, handle)], label=f"wrong-dtype-{dtype}-release")
    alias = run.call([run.alias(source, row)], label="input-alias-create")[0]["value"]
    before = run.observe.Memory(run.owner("input-alias-both-live", True)["bytes"])
    need(before.tensor(source)["storage"] == before.tensor(alias)["storage"], "real shared source Storage")
    run.call([(147, 1, 5, source)], label="release-input-base")
    run.call([(157, 1, 1, source)], label="released-input-refused", error=1)
    records = run.call(operations(run, alias, sample["results"]), label="surviving-alias-unary")
    outputs = output_records(run, records, sample["results"], "surviving-alias")
    run.call([(147, 1, 5, alias)], label="release-last-input")
    for output, expected in zip(outputs, sample["results"]):
        query, read = run.call([(147, 1, 2, output["handle"]), (147, 1, 3, output["handle"])],
                               label=f"result-survives-{output['action']}", readonly=True)
        run.metadata(query, read, output["handle"], expected["result"], "result-survives-input")
    run.call([(147, 1, 5, o["handle"]) for o in outputs], label="control-release-results")
    reference = run.wire.reference
    records = run.call([run.create(row), (157, 1, 1, reference(1)),
        (147, 1, 2, reference(2)), (147, 1, 3, reference(2)),
        (147, 1, 5, reference(1)), (147, 1, 5, reference(2))], label="same-frame-create-unary-release")
    run.metadata(records[2], records[3], records[1]["value"], sample["results"][0]["result"], "same-frame-output")
    final = run.observe.Memory(run.owner("control-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no protocol or lifecycle ownership leak")


def resources(run, sample):
    row = dict(dtype=2, width=8, shape=[4096, 4096] + [1]*62, strides=[0]*64,
               offset=0, storage_elements=1, physical_hex=(1).to_bytes(8, "little").hex())
    handle = run.call([run.create(row)], label="resource-tiny-input")[0]["value"]
    limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path / "child-limits.txt").write_bytes(limits)
    line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
    need(line.split()[-3:-1] == [str(48 << 20)]*2, "observed actual child address-space limit")
    for action in inputs.ACTIONS:
        run.call([(157, 1, action, handle)], label=f"actual-allocation-failure-{action}", error=3)
    run.call([(147, 1, 5, handle)], label="resource-release")
    numerical_case(run, sample)
    final = run.observe.Memory(run.owner("resource-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "recovery and failed allocation ownership reclaimed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case-filter", help="Diagnostic subset, never complete qualification")
    args = parser.parse_args()
    need(not sys.flags.optimize, "unoptimized validation")
    for path, digest in support.PINS.items():
        need(sha((REPO / path).read_bytes()) == digest, "unchanged observation dependency " + path)
    bound = binding.bind_build(args.build_report.resolve(), args.binary.resolve())
    ref_report, rows = read_reference(args.reference.resolve())
    all_rows = rows
    if args.case_filter:
        rows = [r for r in rows if args.case_filter in r["input"]["id"]]
        need(rows, "nonempty diagnostic subset")
    wire = module(REPO / "tests/differentiable_view_native_review/protocol.py", "unary_native_wire")
    observe = module(REPO / "tests/rankn_tensor/observer.py", "unary_physical_memory")
    args.output.mkdir(parents=True, exist_ok=False)
    identity = dict(build=bound, reference_report_sha256=sha((args.reference / "report.json").read_bytes()),
                    reference_observations_sha256=ref_report["observations_sha256"],
                    reference_sources=ref_report["sources"], original_observer_pins=support.PINS,
                    producer_sha256=sha(Path(__file__).read_bytes()))
    (args.output / "inputs.json").write_text(json.dumps(identity, indent=2, sort_keys=True) + "\n")
    active, runs, completed, current = None, [], 0, "initialization"
    started = time.monotonic()

    def finish():
        nonlocal active
        active.finish()
        runs.append(dict(name=active.path.name, frames=active.session.frames, exit_code=active.session.exit_code,
                         rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes,
                         owner_records=len(active.owners)))
        active = None

    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for first in range(0, len(rows), 32):
                active = Run(wire, observe, args.binary.resolve(), args.output / f"batch-{first//32:03d}")
                for row in rows[first:first+32]:
                    current = row["input"]["id"]
                    result = numerical_case(active, row)
                    result["batch"] = active.path.name
                    stream.write(json.dumps(result, sort_keys=True) + "\n")
                    completed += 1
                finish()
                stream.flush()
                print(json.dumps(dict(stage="native-i64-unary", completed=completed, total=len(rows))), flush=True)
        sample = next(r for r in all_rows if r["input"]["id"] == "r64-permuted-wrap")
        current = "protocol-and-lifecycle"
        active = Run(wire, observe, args.binary.resolve(), args.output / "controls")
        controls(active, sample)
        finish()
        current = "actual-resource-failure-and-recovery"
        limited = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload, reference=wire.reference,
            Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=48 << 20))
        active = Run(limited, observe, args.binary.resolve(), args.output / "resources")
        resources(active, sample)
        finish()
        need(sha(args.binary.read_bytes()) == bound["native_sha256"], "executed image unchanged")
        report = dict(status="PASS_DIAGNOSTIC_SUBSET" if args.case_filter else "PASS_RANKN_I64_UNARY_NATIVE",
            cases=completed, unary_calls=sum(len(r["results"]) for r in rows), full_matrix=not bool(args.case_filter),
            native_executed=True, model_execution_used=False, actual_torch_reference=True,
            frames=sum(r["frames"] for r in runs), native_processes=len(runs), runs=runs, identity=identity,
            rollback_bytes=sum(r["rollback_bytes"] for r in runs), readonly_bytes=sum(r["readonly_bytes"] for r in runs),
            actual_allocation_failures=4, recovery_results=4, address_limit_bytes=48 << 20,
            full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic()-started)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        code = active.failure() if active else None
        failure = dict(status="FAIL_RANKN_I64_UNARY_NATIVE", completed=completed, current=current,
                       child_exit=code, traceback=traceback.format_exc(), identity=identity)
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()

