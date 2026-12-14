#!/usr/bin/env python3
"""Run HIA opcode 151 against independently captured real PyTorch observations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


inputs = module(HERE / "cases.py", "dim_physical_inputs")
binder = module(HERE / "build_binding.py", "dim_complete_build_binding")
SUPPORT_PATH = REPO / "tests/rankn_i64_reduce/qualify.py"
SUPPORT_SHA = "3fcd3d84625343a4d1f4bd4c42b536063bfaf459f88fbc38ce17181b047a56b6"
need(sha(SUPPORT_PATH.read_bytes()) == SUPPORT_SHA, "unchanged native transport/Owner helper")
support = module(SUPPORT_PATH, "dim_native_transport_support")
PINS = dict(support.PINS, **{"tests/rankn_i64_reduce/qualify.py": SUPPORT_SHA})


def command(reduction, handle):
    return (151, 1, reduction["action"], handle, reduction["dim_bits"], int(reduction["keepdim"]))


def operation_commands(run, reductions, handle):
    commands = []
    for reduction in reductions:
        ordinal = len(commands) + 1
        commands += [command(reduction, handle), (147, 1, 2, run.wire.reference(ordinal)),
                     (147, 1, 3, run.wire.reference(ordinal))]
    return commands


def check_outputs(run, records, reductions, memory, input_handles, label):
    need(len(records) == 3 * len(reductions), (label, "complete result triples"))
    outputs = []
    input_tensors = [memory.tensor(handle) for handle in input_handles]
    for index, reduction in enumerate(reductions):
        value, query, read = records[3 * index:3 * index + 3]
        need(value["opcode"] == 151 and not value["payload"], (label, "new result response"))
        expected = reduction["result"]
        q = run.metadata(query, read, value["value"], expected, label)
        observed = memory.tensor(value["value"])
        need(observed["dtype"] == 2 and observed["shape"] == expected["shape"]
             and observed["strides"] == expected["strides"]
             and observed["physical_hex"] == expected["physical_hex"]
             and observed["logical_hex"] == expected["logical_hex"]
             and observed["storage_bytes"] == expected["storage_bytes"]
             and observed["version"] == 0, (label, "actual physical output agrees with Torch"))
        outputs.append(dict(handle=value["value"], storage=q[6], version=q[7],
                            action=reduction["action"], dim=reduction["dim"],
                            keepdim=reduction["keepdim"], logical_hex=read["payload"].hex()))
    for field, physical_field in (("handle", "token"), ("storage", "storage"), ("version", "version_handle")):
        ids = [out[field] for out in outputs]
        need(len(set(ids)) == len(ids) and not set(ids).intersection(t[physical_field] for t in input_tensors),
             (label, "fresh independent " + field))
    return outputs


def numerical_case(run, reference):
    row, wire = reference["input"], run.wire
    name = row["id"]
    selected = (len(row["shape"]) in (0, 4, 5, 16, 32, 63, 64)
                and row["layout"] == "dense" and row["pattern"] == "wrap"
                and not row.get("axis_sweep"))
    records = run.call([run.create(row), (147, 1, 2, wire.reference(1)),
                        (147, 1, 3, wire.reference(1))], label=name + "-create")
    handle = records[0]["value"]
    original_query = run.metadata(records[1], records[2], handle, reference["source"], name + "-source")
    before_state = run.owner(name + "-before", selected)
    before_memory = run.observe.Memory(before_state["bytes"])
    original = support.input_witness(before_memory, handle)
    need(before_memory.tensor(handle)["physical_hex"] == row["physical_hex"], (name, "entire source Storage"))
    successes = [r for r in reference["reductions"] if r["status"] == "success"]
    outputs = []
    for start in range(0, len(successes), 32):
        batch_reductions = successes[start:start + 32]
        label = name + f"-reductions-{start // 32:03d}"
        records = run.call(operation_commands(run, batch_reductions, handle)
                           + [(147, 1, 2, handle), (147, 1, 3, handle)], label=label)
        need(run.metadata(records[-2], records[-1], handle, reference["source"], label + "-input") == original_query,
             (label, "source metadata remains unchanged"))
        state = run.owner(label + "-after", selected)
        memory = run.observe.Memory(state["bytes"])
        need(support.input_witness(memory, handle) == original, (label, "all input-owned bytes unchanged"))
        batch = check_outputs(run, records[:-2], batch_reductions, memory, [handle], label)
        outputs += batch
        if selected:
            run.structural.append(dict(kind="numeric-batch", id=name, input_handle=handle,
                                       output_handles=[item["handle"] for item in batch],
                                       reduction_start=start, reduction_count=len(batch),
                                       before_owner_sha256=sha(before_state["bytes"]),
                                       after_owner_sha256=sha(state["bytes"])))
        release = run.call([(147, 1, 5, item["handle"]) for item in batch], label=label + "-release")
        need(all(item["value"] == 1 and not item["payload"] for item in release), (label, "release every result"))
    errors = [r for r in reference["reductions"] if r["status"] == "error"] + reference["invalid_axes"]
    for index, reduction in enumerate(errors):
        run.call([command(reduction, handle)], error=2, label=name + f"-refusal-{index:03d}")
    after_state = run.owner(name + "-after", selected)
    need(support.input_witness(run.observe.Memory(after_state["bytes"]), handle) == original,
         (name, "all reductions preserve input regions"))
    run.call([(147, 1, 5, handle)], label=name + "-release-input")
    final_state = run.owner(name + "-released", selected)
    final = run.observe.Memory(final_state["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), (name, "no Tensor or geometry leak"))
    if selected:
        run.structural.append(dict(kind="numeric-cleanup", id=name,
                                   released_owner_sha256=sha(final_state["bytes"])))
    return dict(id=name, status="PASS", input_handle=handle, outputs=outputs,
                successful_calls=len(successes), rejected_calls=len(errors),
                input_regions_before_sha256=inputs.digest(original),
                input_regions_after_sha256=inputs.digest(support.input_witness(
                    run.observe.Memory(after_state["bytes"]), handle)),
                structural_owner_archive=selected, end_frame=run.session.frames)


def lifetime_case(run, reference):
    row = reference["input"]
    name = "lifetime-" + row["id"]
    source = run.call([run.create(row)], label=name + "-source")[0]["value"]
    # Equal geometry permits direct comparison with captured Torch, while
    # separately owned high-rank metadata tests alias/data lifetime.
    alias = run.call([run.alias(source, row)], label=name + "-alias")[0]["value"]
    both_state = run.owner(name + "-both-live", True)
    both = run.observe.Memory(both_state["bytes"])
    a, b = both.tensor(source), both.tensor(alias)
    need(a["storage"] == b["storage"] and a["version_handle"] == b["version_handle"]
         and a["node"] != b["node"], (name, "alias shares data and Version only"))
    if len(row["shape"]) > 4:
        need(a["geometry_hold"] != b["geometry_hold"], (name, "separate high-rank geometry ownership"))
    expected = [r for r in reference["reductions"] if r["status"] == "success"][:8]
    need(len(expected) == 8, (name, "four actions and both keep modes"))
    records = run.call(operation_commands(run, expected, source), label=name + "-source-reductions")
    first_state = run.owner(name + "-source-results", True)
    first = run.observe.Memory(first_state["bytes"])
    for handle in (source, alias):
        need(support.input_witness(both, handle) == support.input_witness(first, handle), (name, "aliased operands unchanged"))
    first_outputs = check_outputs(run, records, expected, first, [source, alias], name)
    run.call([(147, 1, 5, source)], label=name + "-release-source")
    run.call([command(expected[0], source)], label=name + "-stale-source", error=1)
    records = run.call([(147, 1, 2, alias), (147, 1, 3, alias)], label=name + "-alias-survives", readonly=True)
    run.metadata(records[0], records[1], alias, reference["source"], name + "-alias")
    before_alias_state = run.owner(name + "-alias-before", True)
    records = run.call(operation_commands(run, expected, alias), label=name + "-alias-reductions")
    second_state = run.owner(name + "-alias-results", True)
    second = run.observe.Memory(second_state["bytes"])
    need(support.input_witness(run.observe.Memory(before_alias_state["bytes"]), alias)
         == support.input_witness(second, alias), (name, "last alias unchanged"))
    second_outputs = check_outputs(run, records, expected, second, [alias], name)
    outputs = first_outputs + second_outputs
    for field in ("handle", "storage", "version"):
        need(len({out[field] for out in outputs}) == 16, (name, "all independently allocated outputs"))
    run.call([(147, 1, 5, alias)], label=name + "-release-last-input")
    requests = []
    for out in outputs:
        requests += [(147, 1, 2, out["handle"]), (147, 1, 3, out["handle"])]
    records = run.call(requests, label=name + "-outputs-survive", readonly=True)
    for index, out in enumerate(outputs):
        run.metadata(records[2 * index], records[2 * index + 1], out["handle"],
                     expected[index % len(expected)]["result"], name + "-surviving-result")
    result = expected[0]["result"]
    result_geometry = dict(dtype=2, shape=result["shape"], strides=result["strides"],
                           offset=0, storage_elements=result["storage_bytes"] // 8)
    output_alias = run.call([run.alias(outputs[0]["handle"], result_geometry)], label=name + "-output-alias")[0]["value"]
    run.call([(147, 1, 5, outputs[0]["handle"])], label=name + "-release-output-base")
    records = run.call([(147, 1, 2, output_alias), (147, 1, 3, output_alias)], label=name + "-output-alias-survives", readonly=True)
    run.metadata(*records, output_alias, result, name + "-output-alias-value")
    run.call([(147, 1, 5, out["handle"]) for out in outputs[1:]] + [(147, 1, 5, output_alias)], label=name + "-release-results")
    final_state = run.owner(name + "-final", True)
    final = run.observe.Memory(final_state["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), (name, "reclaim all Tensor and geometry owners"))
    run.structural.append(dict(kind="lifecycle", id=name, input_handles=[source, alias],
                               output_handles=[out["handle"] for out in outputs], output_alias=output_alias,
                               before_owner_sha256=sha(both_state["bytes"]),
                               first_owner_sha256=sha(first_state["bytes"]),
                               alias_before_owner_sha256=sha(before_alias_state["bytes"]),
                               second_owner_sha256=sha(second_state["bytes"]),
                               released_owner_sha256=sha(final_state["bytes"])))


def refusal_cases(run, samples):
    wire = run.wire
    sample = samples["r05-gapped-wrap"]
    source = run.call([run.create(sample["input"])], label="control-source")[0]["value"]
    q = support.words(run.call([(147, 1, 2, source)], label="control-query")[0]["payload"])
    for version in (0, 2, inputs.MASK):
        run.call([(151, version, 1, source, 0, 0)], label=f"invalid-version-{version}", error=7)
    for action in (0, 5, inputs.MASK):
        run.call([(151, 1, action, source, 0, 0)], label=f"invalid-action-{action}", error=7)
    for keep in (2, inputs.MASK):
        run.call([(151, 1, 1, source, 0, keep)], label=f"invalid-keepdim-{keep}", error=7)
    for index in (6, 7):
        for value in (1, inputs.MASK):
            cmd = [151, 1, 1, source, 0, 0, 0, 0]
            cmd[index] = value
            run.call([cmd], label=f"reserved-{index}-{value}", error=7)
    for action in inputs.ACTIONS:
        for index, bad in enumerate((0, inputs.MASK, q[6], q[7], q[12], wire.reference(1))):
            run.call([(151, 1, action, bad, 0, 0)], label=f"bad-handle-{action}-{index}", error=1)
    for label, cmd in (("version", (151, 0, 1, 0)), ("action", (151, 1, 0, 0)),
                       ("keepdim", (151, 1, 1, 0, 0, 2)), ("reserved", (151, 1, 1, 0, 0, 0, 1))):
        run.call([cmd], label=label + "-before-handle", error=7)
    run.call([(151, 1, 1, wire.reference(2)), run.create(sample["input"])], label="forward-local-reference", error=1)
    types = {0: (4, 0x3f800000), 1: (1, 1), 4: (8, 0x3ff0000000000000), 5: (2, 0x3c00), 6: (2, 0x3f80)}
    wrong = []
    for rank in (0, 5, 64):
        for dtype, (width, bits) in types.items():
            row = inputs.base.recipe(rank, "dense", "mixed")
            row.update(dtype=dtype, width=width, physical_hex=(bits.to_bytes(width, "little") * row["storage_elements"]).hex())
            handle = run.call([run.create(row)], label=f"wrong-dtype-create-{dtype}-{rank}")[0]["value"]
            for action in inputs.ACTIONS:
                run.call([(151, 1, action, handle, 0, 0)], label=f"wrong-dtype-{dtype}-{rank}-{action}", error=7)
            run.call([(151, 1, 1, handle, inputs.MAX, 0)], label=f"dtype-before-axis-{dtype}-{rank}", error=7)
            wrong.append(handle)
    legacy = run.call([wire.tensor((2,), (2, -3), requires=1)], label="legacy-gradient-leaf")[0]["value"]
    for action in inputs.ACTIONS:
        run.call([(151, 1, action, legacy, 0, 0)], label=f"wrong-gradient-dtype-{action}", error=7)
    empty = run.call([run.create(samples["multiple-empty-01"]["input"])], label="late-empty-input")[0]["value"]
    late = [
        ("new-high-rank-output-then-invalid-action", [run.create(samples["r64-permuted-wrap"]["input"]),
          (151, 1, 1, wire.reference(1), 0, 1), (151, 1, 0, source)], 7),
        ("new-alias-output-then-invalid-version", [run.alias(source, sample["input"]),
          (151, 1, 2, wire.reference(1), 0, 1), (151, 2, 1, source)], 7),
        ("new-output-release-then-wrong-dtype", [(151, 1, 1, source), (147, 1, 5, wire.reference(1)),
          (151, 1, 1, wrong[0])], 7),
        ("legacy-mutation-output-then-invalid-axis", [(12, legacy, 0, wire.bits(9)),
          (151, 1, 3, source), (151, 1, 1, source, inputs.MAX)], 2),
        ("new-output-then-empty-minimum", [(151, 1, 1, source), (151, 1, 3, empty)], 2),
        ("new-output-then-stale-handle", [(151, 1, 2, source), (151, 1, 4, 0)], 1),
        ("release-input-then-use", [(147, 1, 5, source), (151, 1, 1, source)], 1),
        ("new-output-then-invalid-keepdim", [(151, 1, 1, source), (151, 1, 1, source, 0, 2)], 7),
    ]
    for label, commands, status in late:
        run.call(commands, label="late-rollback-" + label, error=status)
    records = run.call([(147, 1, 2, source), (147, 1, 3, source)], label="source-survives-refusals", readonly=True)
    run.metadata(*records, source, sample["source"], "post-refusal-source")
    run.call([(147, 1, 5, handle) for handle in wrong + [legacy, empty, source]], label="control-release-all")
    final = run.observe.Memory(run.owner("control-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "control cleanup reclaims all public geometry")


def bind_reference(directory):
    report = json.loads((directory / "report.json").read_text())
    raw = (directory / "observations.jsonl").read_bytes()
    need(report["status"] == "PASS_RANKN_I64_DIM_REDUCE_PINNED_TORCH_REFERENCE"
         and report["observations_sha256"] == sha(raw) and report["cases"] == 1334,
         "complete independent real reference")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed official CPU reference")
    for name in ("base_cases.py", "cases.py", "reference.py"):
        need(report["sources"][name] == sha((HERE / name).read_bytes()), (name, "exact reference producer source"))
    process = json.loads((directory / "process.json").read_text())
    stdout, stderr = (directory / "process.stdout").read_bytes(), (directory / "process.stderr").read_bytes()
    need(process["exit_code"] == 0 and process["stderr_bytes"] == len(stderr) == 0
         and process["stdout_bytes"] == len(stdout) and json.loads(stdout.splitlines()[-1]) == report,
         "actual successful reference terminal output")
    need(process["collector_sha256"] == sha((HERE / "collect_reference.py").read_bytes()), "reference collector identity")
    provenance = json.loads((directory / "provenance.json").read_text())
    need(provenance["observations_sha256"] == sha(raw)
         and provenance["process_sha256"] == sha((directory / "process.json").read_bytes()), "reference original provenance")
    rows = [json.loads(line) for line in raw.splitlines()]
    need([row["input"] for row in rows] == inputs.cases()
         and inputs.digest(inputs.cases()) == report["cases_sha256"], "all original physical input recipes")
    for row in rows:
        actual = [{key: result[key] for key in ("action", "name", "dim", "dim_bits", "keepdim")}
                  for result in row["reductions"]]
        need(actual == inputs.requests(row["input"]), (row["input"]["id"], "every requested axis/action/keep mode"))
    need(sum(len(row["reductions"]) for row in rows) == report["reduction_calls"] == 108368
         and sum(len(row["invalid_axes"]) for row in rows) == report["invalid_axis_errors"] == 480,
         "complete independent request totals")
    return rows, dict(report_sha256=sha((directory / "report.json").read_bytes()), observations_sha256=sha(raw),
                      process_sha256=sha((directory / "process.json").read_bytes()), provenance=provenance,
                      torch_version=report["torch_version"], torch_git=report["torch_git"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case-limit", type=int)
    args = parser.parse_args()
    need(not sys.flags.optimize, "unoptimized qualification")
    for name, digest in PINS.items():
        need(sha((REPO / name).read_bytes()) == digest, (name, "unchanged reused observation support"))
    wire = module(REPO / "tests/differentiable_view_native_review/protocol.py", "dim_native_wire")
    observer = module(REPO / "tests/rankn_tensor/observer.py", "dim_native_owner_decoder")
    rows, reference_binding = bind_reference(args.reference.resolve())
    args.binary, args.build_report = args.binary.resolve(), args.build_report.resolve()
    build = binder.bind_build(args.build_report, args.binary)
    samples = {row["input"]["id"]: row for row in rows}
    if args.case_limit is not None:
        need(0 < args.case_limit <= len(rows), "valid diagnostic case limit")
        rows = rows[:args.case_limit]
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    identity = dict(build=build, reference=reference_binding, reused_sources=PINS,
                    sources={p.name: sha(p.read_bytes()) for p in (HERE / "cases.py", HERE / "qualify.py", HERE / "build_binding.py")})
    (args.output / "inputs.json").write_text(json.dumps(identity, indent=2, sort_keys=True) + "\n")
    active, runs, current, completed = None, [], "initialization", 0
    started = time.monotonic()
    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for offset in range(0, len(rows), 32):
                active = support.Run(wire, observer, args.binary, args.output / f"batch-{offset // 32:03d}")
                for reference in rows[offset:offset + 32]:
                    current = reference["input"]["id"]
                    result = numerical_case(active, reference)
                    result["batch"] = active.path.name
                    stream.write(json.dumps(result, sort_keys=True) + "\n")
                    completed += 1
                active.finish()
                runs.append(dict(name=active.path.name, frames=active.session.frames, exit_code=active.session.exit_code,
                                 rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes,
                                 owner_records=len(active.owners)))
                active = None
                stream.flush()
                print(json.dumps(dict(stage="native-i64-single-dimension", completed=completed, total=len(rows))), flush=True)
        current = "lifecycle-and-refusals"
        active = support.Run(wire, observer, args.binary, args.output / current)
        for rank, layout in ((0, "dense"), (1, "broadcast"), (4, "overlap"), (5, "gapped"),
                             (16, "permuted"), (32, "singleton"), (64, "permuted")):
            lifetime_case(active, samples[f"r{rank:02d}-{layout}-wrap"])
        refusal_cases(active, samples)
        active.finish()
        runs.append(dict(name=active.path.name, frames=active.session.frames, exit_code=active.session.exit_code,
                         rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes,
                         owner_records=len(active.owners)))
        active = None
        need(sha(args.binary.read_bytes()) == build["native_sha256"], "executed ELF unchanged")
        report = dict(status="PASS_RANKN_I64_DIM_REDUCE_NATIVE_TORCH_AND_LIFECYCLE", cases=completed,
                      full_matrix=completed == 1334, reduction_calls=sum(len(row["reductions"]) for row in rows),
                      successful_matrix_reductions=sum(sum(r["status"] == "success" for r in row["reductions"]) for row in rows),
                      invalid_axis_calls=sum(len(row["invalid_axes"]) for row in rows),
                      frames=sum(run["frames"] for run in runs), native_processes=len(runs), runs=runs,
                      rollback_bytes=sum(run["rollback_bytes"] for run in runs),
                      readonly_bytes=sum(run["readonly_bytes"] for run in runs),
                      native_executed=True, torch_executed_separately=True, model_execution_used=False,
                      identity=identity, lifecycle_cases=7, late_failure_transactions=8,
                      allocation_pressure_gate_complete=False, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - started)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        code = active.failure() if active is not None else None
        failure = dict(status="FAIL_RANKN_I64_DIM_REDUCE_NATIVE", current=current, completed=completed,
                       active_child_exit_code=code, traceback=traceback.format_exc(), identity=identity)
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
