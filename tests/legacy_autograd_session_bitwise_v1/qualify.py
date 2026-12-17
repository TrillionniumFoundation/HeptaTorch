#!/usr/bin/env python3
"""Execute real native 158 against actual Torch values and default output layout."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PINS = {
    "tests/rankn_i64_reduce/qualify.py": "3fcd3d84625343a4d1f4bd4c42b536063bfaf459f88fbc38ce17181b047a56b6",
    "tests/rankn_i64_reduce/cases.py": "f6346d92d832036c900ce12a297118b365123b1bcd131816faa8381439b9d219",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_int32_logical_v1/observer.py": "b3c2e3b6467041e9dd5985f0a469ba040efdbbdec19388a62fc0f6ddea6a3024",
    "tests/rankn_tensor/qualify.py": "ad71b4a04124c06e471c2547ac589cb83160c97473c8d046d465a120f7214ba1",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
}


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


inputs = module(HERE / "cases.py", "binary_input_recipes")


def create_pair(run, reference, label):
    row, wire = reference["input"], run.wire
    commands = [run.create(row["left"])]
    if row["relation"] == "independent":
        commands.append(run.create(row["right"]))
    elif row["relation"] == "shared-storage":
        commands.append(run.alias(wire.reference(1), row["right"]))
    else:
        need(row["relation"] == "same-handle", "known operand relation")
    right_index = len(commands)
    commands += [(147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1)),
                 (147, 1, 2, wire.reference(right_index)), (147, 1, 3, wire.reference(right_index))]
    records = run.call(commands, label=label+"-create")
    handles = [records[0]["value"], records[right_index-1]["value"]]
    queries = [run.metadata(records[-4], records[-3], handles[0], reference["left"], label+"-left"),
               run.metadata(records[-2], records[-1], handles[1], reference["right"], label+"-right")]
    shared = row["relation"] != "independent"
    need((queries[0][6] == queries[1][6]) == shared and (queries[0][7] == queries[1][7]) == shared,
         (label, "declared data/Version alias relationship"))
    need((handles[0] == handles[1]) == (row["relation"] == "same-handle"), (label, "declared Tensor identity"))
    return handles, queries


def operation_commands(run, handles, results):
    commands = []
    for result in results:
        ordinal = len(commands)+1
        commands += [(158, 1, result["action"], *handles), (147, 1, 2, run.wire.reference(ordinal)),
                     (147, 1, 3, run.wire.reference(ordinal))]
    return commands


def output_records(run, records, expected, label):
    output = []
    for index, reference in enumerate(expected):
        value, query, read = records[index*3:index*3+3]
        need(value["opcode"] == 158 and value["payload"] == b"", (label, "binary response schema"))
        q = run.metadata(query, read, value["value"], reference["default"], label+"-"+reference["name"])
        need(q[4] == 0, (label, "fresh default output starts at Storage offset zero"))
        output.append(dict(action=reference["action"], handle=value["value"], storage=q[6], version=q[7],
                           logical_hex=read["payload"].hex(), default_strides_differ=reference["default_strides_differ_from_contract"]))
    return output


def numerical_case(run, reference, support):
    row, label = reference["input"], reference["input"]["id"]
    selected = row["rank"] in (0, 4, 5, 16, 32, 63, 64) and (
        (row["mode"] == "shared-alias" and row["pattern"] == "wrap")
        or (row["mode"] == "permuted" and row["pattern"] == "extrema")) or row["id"].startswith("extra-")
    handles, original_queries = create_pair(run, reference, label)
    before_state = run.owner(label+"-inputs-before", selected)
    memory = run.observe.Memory(before_state["bytes"])
    before = [support.input_witness(memory, h) for h in handles]
    for side, handle in zip(("left", "right"), handles):
        need(memory.tensor(handle)["physical_hex"] == row[side]["physical_hex"], (label, side, "whole original Storage"))
    successes = [result for result in reference["results"] if result["status"] == "success"]
    outputs = []
    if successes:
        commands = operation_commands(run, handles, successes)
        for handle in handles:
            commands += [(147, 1, 2, handle), (147, 1, 3, handle)]
        records = run.call(commands, label=label+"-operations")
        outputs = output_records(run, records, successes, label)
        for i, (side, handle) in enumerate(zip(("left", "right"), handles)):
            start = len(successes)*3+i*2
            observed = run.metadata(records[start], records[start+1], handle, reference[side], label+"-unchanged-"+side)
            need(observed == original_queries[i], (label, side, "all metadata unchanged"))
    for result in reference["results"]:
        if result["status"] == "error":
            run.call([(158, 1, result["action"], *handles)], label=label+"-incompatible-"+result["name"], error=2)
    after_state = run.owner(label+"-inputs-after", selected)
    memory = run.observe.Memory(after_state["bytes"])
    after = [support.input_witness(memory, h) for h in handles]
    need(before == after, (label, "both complete owned input regions unchanged"))
    for output, expected in zip(outputs, successes):
        tensor = memory.tensor(output["handle"])
        wanted = expected["default"]
        need(tensor["physical_hex"] == wanted["physical_hex"] and tensor["logical_hex"] == wanted["logical_hex"]
             and tensor["shape"] == wanted["shape"] and tensor["strides"] == wanted["strides"]
             and tensor["version"] == tensor["offset"] == 0, (label, "physical default-layout result"))
    for field, original in (("handle", handles), ("storage", [q[6] for q in original_queries]),
                            ("version", [q[7] for q in original_queries])):
        values = [o[field] for o in outputs]
        need(len(set(values)) == len(values) and not set(values).intersection(original), (label, "fresh output "+field))
    run.call([(147, 1, 5, h) for h in [o["handle"] for o in outputs]+list(dict.fromkeys(handles))], label=label+"-release-all")
    final_state = run.owner(label+"-released", selected)
    final = run.observe.Memory(final_state["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), (label, "no public or geometry ownership leak"))
    if selected:
        run.structural.append(dict(id=label, input_handles=handles, output_handles=[o["handle"] for o in outputs],
                                   before_owner_sha256=sha(before_state["bytes"]), after_owner_sha256=sha(after_state["bytes"]),
                                   released_owner_sha256=sha(final_state["bytes"])))
    return dict(id=label, status="PASS", handles=handles, outputs=outputs, end_frame=run.session.frames,
                input_regions_before_sha256=inputs.digest(before), input_regions_after_sha256=inputs.digest(after),
                structural_owner_archive=selected)


def lifetime_case(run, reference, support):
    label = "lifetime-"+reference["input"]["id"]
    handles, queries = create_pair(run, reference, label)
    before_state = run.owner(label+"-before", True)
    before = [support.input_witness(run.observe.Memory(before_state["bytes"]), h) for h in handles]
    expected = reference["results"]
    records = run.call(operation_commands(run, handles, expected), label=label+"-operations")
    outputs = output_records(run, records, expected, label)
    after_state = run.owner(label+"-after", True)
    memory = run.observe.Memory(after_state["bytes"])
    need(before == [support.input_witness(memory, h) for h in handles], (label, "both inputs unchanged"))
    for field, originals in (("token", handles), ("storage", [q[6] for q in queries]),
                             ("version_handle", [q[7] for q in queries])):
        values = [memory.tensor(o["handle"])[field] for o in outputs]
        need(len(set(values)) == 3 and not set(values).intersection(originals), (label, "independent outputs"))
    run.call([(147, 1, 5, h) for h in dict.fromkeys(handles)], label=label+"-release-inputs")
    run.call([(158, 1, 1, *handles)], label=label+"-stale-input-refusal", error=1)
    commands = []
    for out in outputs:
        commands += [(147, 1, 2, out["handle"]), (147, 1, 3, out["handle"])]
    records = run.call(commands, label=label+"-outputs-survive", readonly=True)
    for index, out in enumerate(outputs):
        run.metadata(records[index*2], records[index*2+1], out["handle"], expected[index]["default"], label+"-surviving-output")
    wanted = expected[0]["default"]
    geometry = dict(dtype=7, shape=wanted["shape"], strides=wanted["strides"], offset=0, storage_elements=wanted["numel"])
    alias = run.call([run.alias(outputs[0]["handle"], geometry)], label=label+"-output-alias")[0]["value"]
    run.call([(147, 1, 5, outputs[0]["handle"])], label=label+"-release-output-base")
    query, read = run.call([(147, 1, 2, alias), (147, 1, 3, alias)], label=label+"-output-alias-survives", readonly=True)
    run.metadata(query, read, alias, wanted, label+"-surviving-output-alias")
    run.call([(147, 1, 5, o["handle"]) for o in outputs[1:]]+[(147, 1, 5, alias)], label=label+"-release-all-results")
    final_state = run.owner(label+"-final", True)
    final = run.observe.Memory(final_state["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), (label, "all ownership released"))
    run.structural.append(dict(id=label, input_handles=handles, output_handles=[o["handle"] for o in outputs],
                               before_owner_sha256=sha(before_state["bytes"]), after_owner_sha256=sha(after_state["bytes"]),
                               released_owner_sha256=sha(final_state["bytes"]), output_alias=alias))


def chain_cases(run, reference):
    wire = run.wire
    for result in reference["results"]:
        label = "positive-chain-"+result["name"]
        commands = [run.create(reference["input"]["left"]), run.create(reference["input"]["right"]),
                    (158, 1, result["action"], wire.reference(1), wire.reference(2)),
                    (147, 1, 2, wire.reference(3)), (147, 1, 3, wire.reference(3))]
        records = run.call(commands, label=label)
        handles = [r["value"] for r in records[:3]]
        run.metadata(records[3], records[4], handles[2], result["default"], label)
        memory = run.observe.Memory(run.owner(label+"-physical", True)["bytes"])
        for side, handle in zip(("left", "right"), handles[:2]):
            need(memory.tensor(handle)["physical_hex"] == reference["input"][side]["physical_hex"], (label, "physical operand"))
        need(memory.tensor(handles[2])["physical_hex"] == result["default"]["physical_hex"], (label, "physical result"))
        run.call([(147, 1, 5, h) for h in handles], label=label+"-release")


def refusal_cases(run, samples):
    wire = run.wire
    sample = samples["r05-dense-wrap"]
    handles, queries = create_pair(run, sample, "refusal-baseline")
    left, right = handles
    for version in (0, 2, inputs.MASK):
        run.call([(158, version, 1, left, right)], label=f"invalid-version-{version}", error=7)
    for action in (0, 4, inputs.MASK):
        run.call([(158, 1, action, left, right)], label=f"invalid-action-{action}", error=7)
    for index in range(5, 8):
        for value in (1, inputs.MASK):
            command = [158, 1, 1, left, right, 0, 0, 0]
            command[index] = value
            run.call([command], label=f"reserved-{index}-{value}", error=7)
    bad_handles = (0, inputs.MASK, queries[0][6], queries[0][7], queries[0][12], wire.reference(1))
    for action in inputs.ACTIONS:
        for index, bad in enumerate(bad_handles):
            run.call([(158, 1, action, bad, right)], label=f"bad-left-{action}-{index}", error=1)
            run.call([(158, 1, action, left, bad)], label=f"bad-right-{action}-{index}", error=1)
    run.call([(158, 0, 1, 0, 0)], label="version-before-lookups", error=7)
    run.call([(158, 1, 0, 0, 0)], label="action-before-lookups", error=7)
    run.call([(158, 1, 1, 0, 0, 1)], label="reserved-before-lookups", error=7)
    run.call([(158, 1, 1, wire.reference(2), right), run.create(sample["input"]["left"])], label="forward-result-reference", error=1)
    specs = {0: (4, 0x3f800000), 1: (1, 1), 2: (8, 1), 4: (8, 0x3ff0000000000000), 5: (2, 0x3c00), 6: (2, 0x3f80)}
    wrong = []
    for rank in (0, 5, 64):
        for dtype, (width, bits) in specs.items():
            row = inputs.operand(inputs.base_shape(rank), "dense", "mixed")
            row.update(dtype=dtype, width=width, physical_hex=(bits.to_bytes(width, "little")*row["storage_elements"]).hex())
            handle = run.call([run.create(row)], label=f"wrong-dtype-create-{rank}-{dtype}")[0]["value"]
            for action in inputs.ACTIONS:
                run.call([(158, 1, action, handle, right)], label=f"wrong-dtype-left-{rank}-{dtype}-{action}", error=7)
                run.call([(158, 1, action, left, handle)], label=f"wrong-dtype-right-{rank}-{dtype}-{action}", error=7)
            wrong.append(handle)
    run.call([(158, 1, 1, wrong[0], 0)], label="right-lookup-before-left-dtype", error=1)
    run.call([(158, 1, 1, 0, wrong[0])], label="left-lookup-before-right-dtype", error=1)
    legacy = run.call([wire.tensor((2,), (2, -3), requires=1)], label="legacy-grad-input")[0]["value"]
    for action in inputs.ACTIONS:
        run.call([(158, 1, action, legacy, right)], label=f"grad-dtype-left-{action}", error=7)
        run.call([(158, 1, action, left, legacy)], label=f"grad-dtype-right-{action}", error=7)
    mismatch = run.call([run.create(samples["r05-incompatible-extrema"]["input"]["left"])], label="late-mismatch-input")[0]["value"]
    empty = run.call([run.create(samples["r05-empty-left-extrema"]["input"]["left"])], label="empty-mismatch-input")[0]["value"]
    for action in inputs.ACTIONS:
        run.call([(158, 1, action, left, empty)], label=f"zero-versus-two-{action}", error=2)
    late = [
        ("two-new-inputs-result-invalid-action", [run.create(sample["input"]["left"]), run.create(sample["input"]["right"]),
          (158, 1, 1, wire.reference(1), wire.reference(2)), (158, 1, 0, left, right)], 7),
        ("new-alias-result-invalid-version", [run.alias(left, sample["input"]["left"]),
          (158, 1, 2, wire.reference(1), right), (158, 2, 1, left, right)], 7),
        ("result-release-wrong-dtype", [(158, 1, 3, left, right), (147, 1, 5, wire.reference(1)),
          (158, 1, 1, left, wrong[0])], 7),
        ("legacy-mutation-result-invalid-action", [(12, legacy, 0, wire.bits(9)),
          (158, 1, 1, left, right), (158, 1, 0, left, right)], 7),
        ("result-then-incompatible", [(158, 1, 2, left, right), (158, 1, 1, left, mismatch)], 2),
        ("result-then-bad-right", [(158, 1, 3, left, right), (158, 1, 1, left, 0)], 1),
        ("release-left-then-use", [(147, 1, 5, left), (158, 1, 1, left, right)], 1),
        ("release-right-then-use", [(147, 1, 5, right), (158, 1, 1, left, right)], 1),
    ]
    for label, commands, status in late:
        run.call(commands, label="late-rollback-"+label, error=status)
    records = run.call([(147, 1, 2, left), (147, 1, 3, left), (147, 1, 2, right), (147, 1, 3, right)],
                       label="both-inputs-survive-refusals", readonly=True)
    for i, side in enumerate(("left", "right")):
        run.metadata(records[i*2], records[i*2+1], handles[i], sample[side], "surviving-"+side)
    run.call([(147, 1, 5, h) for h in handles+wrong+[legacy, mismatch, empty]], label="refusal-cleanup")
    final = run.observe.Memory(run.owner("refusal-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no ownership leaks after refusals")


def resource_case(run, sample):
    # Each source has only four physical bytes. Their legal broadcast result
    # has 16,777,216 Int32 elements (64 MiB), exceeding this child's actual
    # 56 MiB RLIMIT_AS. This does not assume that the Owner's slot table is fixed.
    template = dict(dtype=7, width=4, offset=0, storage_elements=1, strides=[0, 0],
                    physical_hex=(1).to_bytes(4, "little").hex())
    left, right = dict(template, shape=[4096, 1]), dict(template, shape=[1, 4096])
    records = run.call([run.create(left), run.create(right)], label="resource-operands")
    # The first native response proves the forked child has applied its limit
    # and executed the ELF; an immediate post-fork read can observe the parent
    # limits before the child's pre-exec setup has run.
    limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path / "child-limits.txt").write_bytes(limits)
    line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
    need(line.split()[-3:-1] == [str(56 << 20)]*2, "observed native child soft/hard RLIMIT_AS")
    handles = [record["value"] for record in records]
    before = run.owner("resource-live-inputs", True)
    need(run.observe.Memory(before["bytes"]).live_tensor_count() == 2, "two actual tiny broadcast inputs")
    for action in inputs.ACTIONS:
        run.call([(158, 1, action, *handles)], label=f"resource-failure-action-{action}", error=3)
    run.call([(147, 1, 5, handle) for handle in handles], label="resource-release-all")
    final = run.observe.Memory(run.owner("resource-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no failed allocation ownership leak")
    handles, _ = create_pair(run, sample, "resource-recovery")
    records = run.call(operation_commands(run, handles, sample["results"]), label="resource-recovery-operations")
    outputs = output_records(run, records, sample["results"], "resource-recovery")
    run.call([(147, 1, 5, h) for h in handles+[o["handle"] for o in outputs]], label="resource-recovery-release")
    recovered = run.observe.Memory(run.owner("resource-recovered", True)["bytes"])
    need(recovered.live_tensor_count() == 0 and not recovered.geometry_holds(), "small operations and cleanup recover after real allocation failure")


def bind_reference(directory):
    raw = (directory / "observations.jsonl").read_bytes()
    report = json.loads((directory / "report.json").read_text())
    need(report["status"] == "PASS_RANKN_INT32_BITWISE_PINNED_TORCH_REFERENCE" and report["cases"] == 2559
         and report["observations_sha256"] == sha(raw), "complete actual Torch reference")
    need(report["torch_version"] == "2.15.0+cpu" and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
         "fixed official CPU Torch process")
    for name in ("cases.py", "reference.py", "base_cases.py"):
        need(report["sources"][name] == sha((HERE / name).read_bytes()), (name, "exact reference producer"))
    process = json.loads((directory / "process.json").read_text())
    module(HERE / "reference_identity.py", "bitwise_reference_identity").check(directory, report, process)
    stdout, stderr = (directory / "process.stdout").read_bytes(), (directory / "process.stderr").read_bytes()
    need(process["exit_code"] == 0 and process["stdout_bytes"] == len(stdout) and process["stderr_bytes"] == len(stderr) == 0
         and json.loads(stdout.splitlines()[-1]) == report, "original successful reference process and streams")
    need(process["collector_sha256"] == sha((HERE / "collect_reference.py").read_bytes()), "reference collector source")
    provenance = json.loads((directory / "provenance.json").read_text())
    need(provenance["observations_sha256"] == sha(raw)
         and provenance["process_sha256"] == sha((directory / "process.json").read_bytes()), "reference transfer provenance")
    rows = [json.loads(line) for line in raw.splitlines()]
    need([r["input"] for r in rows] == inputs.cases() and inputs.digest(inputs.cases()) == report["cases_sha256"], "all exact input recipes")
    return rows, dict(observations_sha256=sha(raw), report_sha256=sha((directory / "report.json").read_bytes()),
                      process_sha256=sha((directory / "process.json").read_bytes()), provenance=provenance,
                      torch_version=report["torch_version"], torch_git=report["torch_git"],
                      default_stride_differences=report["default_stride_differences"])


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
        need(sha((REPO / name).read_bytes()) == digest, (name, "unchanged reused helper"))
    support = module(HERE / "support.py", "binary_native_protocol_support")
    wire = module(REPO / "tests/differentiable_view_native_review/protocol.py", "binary_native_wire")
    observe = module(REPO / "tests/rankn_int32_logical_v1/observer.py", "binary_owner_observer")
    source_reader = module(REPO / "tests/legacy_autograd_session_bitwise_v1/sources.py", "complete2469_bitwise_numerical_sources")
    source_proof = source_reader.check()
    builder = module(HERE / "build_binding.py", "bitwise_cold_build_binder")
    args.binary, args.build_report = args.binary.resolve(), args.build_report.resolve()
    rows, reference_binding = bind_reference(args.reference.resolve())
    build_binding = builder.bind_build(args.build_report, args.binary)
    need(build_binding["functions"] == 2487, "complete legacy-session2487 bitwise union candidate")
    active_modules = (SimpleNamespace(**globals()), support, support.inputs, wire, wire.transport, observe, inputs, inputs.base, builder)
    active_source_census = source_reader.capture_active(active_modules, source_proof)
    samples = {r["input"]["id"]: r for r in rows}
    if args.case_limit is not None:
        rows = rows[:args.case_limit]
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    identity = dict(build=build_binding, reference=reference_binding, reused_sources=PINS,
                    complete_source_admission=source_proof, active_source_census=active_source_census,
                    sources={p.name: sha(p.read_bytes()) for p in (HERE / "cases.py", HERE / "base_cases.py", HERE / "qualify.py", HERE / "build_binding.py")})
    (args.output / "inputs.json").write_text(json.dumps(identity, indent=2, sort_keys=True)+"\n")
    active, runs, current, completed = None, [], "initialization", 0
    started = time.monotonic()

    def finish():
        active.finish()
        runs.append(dict(name=active.path.name, frames=active.session.frames, exit_code=active.session.exit_code,
                         rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes,
                         owner_records=len(active.owners)))

    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for batch_start in range(0, len(rows), 32):
                active = support.Run(wire, observe, args.binary, args.output / f"batch-{batch_start//32:03d}")
                for reference in rows[batch_start:batch_start+32]:
                    current = reference["input"]["id"]
                    result = numerical_case(active, reference, support)
                    result["batch"] = active.path.name
                    stream.write(json.dumps(result, sort_keys=True)+"\n")
                    completed += 1
                finish()
                active = None
                stream.flush()
                print(json.dumps(dict(stage="native-int32-bitwise", completed=completed, total=len(rows))), flush=True)
        current = "lifecycle-and-refusals"
        active = support.Run(wire, observe, args.binary, args.output / current)
        for rank in (0, 1, 4, 5, 16, 32, 64):
            lifetime_case(active, samples[f"r{rank:02d}-shared-alias-wrap"], support)
        lifetime_case(active, samples["r64-empty-both-extrema"], support)
        for extra in ("extra-channels-00-cl-cl", "extra-channels-shared-swapped", "extra-huge-r64-0-alias", "extra-empty-r64-a32-left"):
            lifetime_case(active, samples[extra], support)
        chain_cases(active, samples["r64-permuted-wrap"])
        refusal_cases(active, samples)
        finish()
        active = None
        current = "resource-failure"
        limited_wire = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload,
            reference=wire.reference, Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=56 << 20))
        active = support.Run(limited_wire, observe, args.binary, args.output / current)
        resource_case(active, samples["r00-dense-wrap"])
        finish()
        active = None
        need(sha(args.binary.read_bytes()) == build_binding["native_sha256"], "executed ELF unchanged")
        need(source_reader.check() == source_proof, "all whole original and receiving producers unchanged across actual native execution")
        need(source_reader.capture_active(active_modules, source_proof) == active_source_census,
             "all actual numerical transport observer and source callables unchanged after every native child")
        report = dict(status="PASS_RANKN_INT32_BITWISE_NATIVE_TORCH_AND_LIFECYCLE" if completed == 2559
                      else "PASS_DIAGNOSTIC_SUBSET", cases=completed,
                      calls=sum(len(r["results"]) for r in rows), full_matrix=completed == 2559,
                      default_stride_differences=sum(x["default_strides_differ_from_contract"] for r in rows
                                                     for x in r["results"] if x["status"] == "success"),
                      output_contract="fixed Torch default output shape, strides, logical values and physical bytes on qualified bounded domain",
                      default_torch_stride_identity_claimed=True, frames=sum(r["frames"] for r in runs),
                      native_processes=len(runs), runs=runs, rollback_bytes=sum(r["rollback_bytes"] for r in runs),
                      readonly_bytes=sum(r["readonly_bytes"] for r in runs), native_executed=True,
                      torch_executed_separately=True, model_execution_used=False, identity=identity,
                      lifecycle_cases=12, positive_local_reference_chains=3, late_failure_transactions=8,
                      resource_refusals=3, resource_address_limit_bytes=56 << 20,
                      full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic()-started)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        exit_code = active.failure() if active is not None else None
        failure = dict(status="FAIL_RANKN_INT32_BITWISE_NATIVE", current=current, completed=completed,
                       active_child_exit_code=exit_code, traceback=traceback.format_exc(), identity=identity)
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True)+"\n")
        raise


if __name__ == "__main__":
    main()
