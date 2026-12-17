#!/usr/bin/env python3
"""Execute native protocol 148 against independently captured real Torch.

The driver never imports Torch or executes a HIA model. It observes its own
native child's memory without writing it. Original framed streams are retained;
selected structural checks and every refused transaction retain complete Owner
bytes. Numerical cases additionally compare the live input's full owned regions.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PINS = {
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
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


inputs = module(HERE / "cases.py", "reduce_input_recipes")


def words(raw):
    need(len(raw) % 8 == 0, "complete little-endian words")
    return struct.unpack("<" + "Q" * (len(raw)//8), raw)


def input_witness(memory, handle):
    """All input-owned bytes, excluding unrelated global allocator metadata."""
    public = memory.row(1, handle)
    node = memory.node(public[6])
    data_row, data = memory.storage(node[27])
    result = dict(public=list(public), descriptor=list(node), data_row=list(data_row),
                  data_hex=data.hex(), version_row=list(memory.row(3, node[28])))
    if node[0] > 4:
        hold = memory.row(6, node[13])
        row, geometry = memory.storage(hold[2])
        result.update(geometry_hold=list(hold), geometry_storage=list(row), geometry_hex=geometry.hex())
    return result


def lifetime_case(run, reference):
    row, wire = reference["input"], run.wire
    label = "lifetime-"+row["id"]
    source = run.call([run.create(row)], label=label+"-source")[0]["value"]
    alias_row = inputs.alias_recipe(row)
    alias = run.call([run.alias(source, alias_row)], label=label+"-alias")[0]["value"]
    state = run.owner(label+"-both-live", True)
    memory = run.observe.Memory(state["bytes"])
    a, b = memory.tensor(source), memory.tensor(alias)
    need(a["storage"] == b["storage"] and a["version_handle"] == b["version_handle"]
         and a["node"] != b["node"], (label, "alias shares data and Version, owns descriptor"))
    if len(row["shape"]) > 4:
        need(a["geometry_hold"] != b["geometry_hold"], (label, "independent alias geometry owners"))
    both_before = [input_witness(memory, h) for h in (source, alias)]
    commands = []
    for reduction in reference["reductions"]:
        ordinal = len(commands)+1
        commands += [(148, 1, reduction["action"], source), (147, 1, 2, wire.reference(ordinal)),
                     (147, 1, 3, wire.reference(ordinal))]
    output = run.call(commands, label=label+"-source-reductions")
    handles = []
    for i, reduction in enumerate(reference["reductions"]):
        handle = output[i*3]["value"]
        run.metadata(output[i*3+1], output[i*3+2], handle, reduction["result"], label+"-source-output")
        handles.append(handle)
    after_state = run.owner(label+"-source-reductions-after", True)
    after = run.observe.Memory(after_state["bytes"])
    need(both_before == [input_witness(after, h) for h in (source, alias)], (label, "both alias operands read-only"))
    run.call([(147, 1, 5, source)], label=label+"-release-source")
    run.call([(148, 1, 1, source)], label=label+"-stale-source-refusal", error=1)
    query, read = run.call([(147, 1, 2, alias), (147, 1, 3, alias)], label=label+"-surviving-alias", readonly=True)
    alias_query = run.metadata(query, read, alias, reference["alias"], label+"-alias-value")
    need(alias_query[6] == a["storage"] and alias_query[7] == a["version_handle"], (label, "shared Storage survives"))
    alias_before_state = run.owner(label+"-alias-reductions-before", True)
    alias_before = input_witness(run.observe.Memory(alias_before_state["bytes"]), alias)
    commands = []
    for reduction in reference["reductions"]:
        ordinal = len(commands)+1
        commands += [(148, 1, reduction["action"], alias), (147, 1, 2, wire.reference(ordinal)),
                     (147, 1, 3, wire.reference(ordinal))]
    output = run.call(commands, label=label+"-alias-reductions")
    for i, reduction in enumerate(reference["reductions"]):
        handle = output[i*3]["value"]
        run.metadata(output[i*3+1], output[i*3+2], handle, reduction["result"], label+"-alias-output")
        handles.append(handle)
    alias_after_state = run.owner(label+"-alias-reductions-after", True)
    memory = run.observe.Memory(alias_after_state["bytes"])
    need(alias_before == input_witness(memory, alias), (label, "surviving alias byte-stable across reductions"))
    outputs = [memory.tensor(h) for h in handles]
    for field in ("token", "storage", "version_handle"):
        need(len({o[field] for o in outputs}) == 8 and b[field] not in {o[field] for o in outputs},
             (label, "all eight outputs have fresh "+field))
    run.call([(147, 1, 5, alias)], label=label+"-release-last-input")
    sum_result = reference["reductions"][0]["result"]
    scalar = dict(dtype=2, shape=[], strides=[], offset=0, storage_elements=1)
    scalar_alias = run.call([run.alias(handles[0], scalar)], label=label+"-output-alias")[0]["value"]
    run.call([(147, 1, 5, handles[0])], label=label+"-release-output-base")
    query, read = run.call([(147, 1, 2, scalar_alias), (147, 1, 3, scalar_alias)], label=label+"-output-alias-survives", readonly=True)
    run.metadata(query, read, scalar_alias, sum_result, label+"-output-alias-value")
    for index, handle in enumerate(handles[1:], 1):
        query, read = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label=label+f"-output-survives-{index}")
        run.metadata(query, read, handle, reference["reductions"][index % 4]["result"], label+"-surviving-output")
    run.call([(147, 1, 5, h) for h in handles[1:]]+[(147, 1, 5, scalar_alias)], label=label+"-release-all-results")
    final = run.observe.Memory(run.owner(label+"-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), (label, "all descriptor and geometry owners reclaimed"))
    run.structural.append(dict(id=label, input_handles=[source, alias], output_handles=handles,
                               output_alias=scalar_alias, status="PASS"))


def refusal_cases(run, samples):
    wire = run.wire
    sample = samples["r05-gapped-wrap"]
    source = run.call([run.create(sample["input"])], label="refusal-source")[0]["value"]
    query = run.call([(147, 1, 2, source)], label="refusal-query")[0]
    q = words(query["payload"])
    for version in (0, 2, inputs.MASK):
        run.call([(148, version, 1, source)], label=f"invalid-version-{version}", error=7)
    for action in (0, 5, inputs.MASK):
        run.call([(148, 1, action, source)], label=f"invalid-action-{action}", error=7)
    for index in range(4, 8):
        for value in (1, inputs.MASK):
            command = [148, 1, 1, source, 0, 0, 0, 0]
            command[index] = value
            run.call([command], label=f"reserved-{index}-{value}", error=7)
    for action in inputs.ACTIONS:
        for index, bad in enumerate((0, inputs.MASK, q[6], q[7], q[12], wire.reference(1))):
            run.call([(148, 1, action, bad)], label=f"bad-handle-action-{action}-{index}", error=1)
    run.call([(148, 0, 1, 0)], label="version-before-handle-precedence", error=7)
    run.call([(148, 1, 0, 0)], label="action-before-handle-precedence", error=7)
    run.call([(148, 1, 1, 0, 1)], label="reserved-before-handle-precedence", error=7)
    run.call([(148, 1, 1, wire.reference(2)), run.create(sample["input"])], label="forward-result-reference", error=1)
    dtype_specs = {0: (4, 0x3f800000), 1: (1, 1), 4: (8, 0x3ff0000000000000), 5: (2, 0x3c00), 6: (2, 0x3f80)}
    dtype_handles = []
    for rank in (0, 5, 64):
        for dtype, (width, bit_pattern) in dtype_specs.items():
            row = inputs.recipe(rank, "dense", "mixed")
            row.update(dtype=dtype, width=width,
                       physical_hex=(bit_pattern.to_bytes(width, "little")*row["storage_elements"]).hex())
            handle = run.call([run.create(row)], label=f"wrong-dtype-create-{dtype}-{rank}")[0]["value"]
            for action in inputs.ACTIONS:
                run.call([(148, 1, action, handle)], label=f"wrong-dtype-{dtype}-rank-{rank}-action-{action}", error=7)
            dtype_handles.append(handle)
    legacy = run.call([wire.tensor((2,), (2, -3), requires=1)], label="legacy-grad-leaf")[0]["value"]
    for action in inputs.ACTIONS:
        run.call([(148, 1, action, legacy)], label=f"wrong-dtype-with-gradient-{action}", error=7)
    empty = run.call([run.create(samples["r64-empty-extrema"]["input"])], label="late-empty-source")[0]["value"]
    late_batches = [
        ("new-geometry-result-then-invalid-action", [run.create(samples["r64-permuted-wrap"]["input"]),
          (148, 1, 1, wire.reference(1)), (148, 1, 0, source)], 7),
        ("new-alias-result-then-invalid-version", [run.alias(source, inputs.alias_recipe(sample["input"])),
          (148, 1, 2, wire.reference(1)), (148, 2, 1, source)], 7),
        ("new-result-release-then-wrong-dtype", [(148, 1, 1, source), (147, 1, 5, wire.reference(1)),
          (148, 1, 1, dtype_handles[0])], 7),
        ("legacy-mutation-result-then-invalid-action", [(12, legacy, 0, wire.bits(9)),
          (148, 1, 3, source), (148, 1, 0, source)], 7),
        ("new-result-then-empty-amin", [(148, 1, 1, source), (148, 1, 3, empty)], 2),
        ("new-result-then-stale-handle", [(148, 1, 2, source), (148, 1, 4, 0)], 1),
        ("release-input-then-use", [(147, 1, 5, source), (148, 1, 1, source)], 1),
    ]
    for name, commands, status in late_batches:
        run.call(commands, label="late-rollback-"+name, error=status)
    query, read = run.call([(147, 1, 2, source), (147, 1, 3, source)], label="source-survives-all-refusals", readonly=True)
    run.metadata(query, read, source, sample["source"], "post-refusal-source")
    run.call([(147, 1, 5, h) for h in dtype_handles+[legacy, empty, source]], label="refusal-release-all")
    final = run.observe.Memory(run.owner("refusal-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no public or geometry owner after refusal cleanup")


class Run:
    def __init__(self, wire, observe, binary, directory):
        self.wire, self.observe = wire, observe
        self.path = directory
        directory.mkdir()
        self.session = wire.Session(binary, directory=directory / "transport")
        self.frames, self.owners, self.structural = [], [], []
        self.rollback_bytes = self.readonly_bytes = 0

    def owner(self, label, persist=False):
        state = self.session.owner()
        if persist:
            digest = sha(state["bytes"])
            root = self.path / "owners"
            root.mkdir(exist_ok=True)
            target = root / (digest + ".bin.gz")
            if not target.exists():
                target.write_bytes(gzip.compress(state["bytes"], compresslevel=6, mtime=0))
            self.owners.append(dict(label=label, frame=self.session.frames, pointer=state["pointer"],
                                    length=state["length"], sha256=digest, file="owners/"+target.name))
        return state

    def call(self, commands, *, label, error=0, readonly=False):
        before = self.owner(label+"-before", True) if error or readonly else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, result = self.wire.parse(response)
        item = dict(frame=self.session.frames, label=label, expected_status=error, observed_status=status,
                    commands=len(commands), request_sha256=sha(request), response_sha256=sha(response))
        self.frames.append(item)
        need(status == error, (label, "status", status, error))
        if error or readonly:
            after = self.owner(label+"-after", True)
            need(before["length"] == after["length"] and before["bytes"] == after["bytes"],
                 (label, "complete Owner bytes unchanged"))
            if error:
                need(before == after and not result, (label, "rollback retains exact committed Owner"))
                self.rollback_bytes += before["length"]
            else:
                self.readonly_bytes += before["length"]
            item.update(owner_before_sha256=sha(before["bytes"]), owner_after_sha256=sha(after["bytes"]),
                        owner_length=before["length"], rollback=bool(error), readonly=readonly)
        if not error:
            need(len(result) == len(commands) and [r["opcode"] for r in result] == [c[0] for c in commands],
                 (label, "complete result count and opcode order"))
        return result

    def create(self, row):
        geometry, data = inputs.geometry(row), bytes.fromhex(row["physical_hex"])
        return (147, 1, 1, self.wire.Payload(geometry), len(geometry), self.wire.Payload(data), len(data), 0)

    def alias(self, handle, row):
        geometry = inputs.geometry(row)
        return (147, 1, 6, handle, self.wire.Payload(geometry), len(geometry), 0, 0)

    def metadata(self, query, read, handle, expected, label):
        q = words(query["payload"])
        rank = len(expected["shape"])
        dtype = {"torch.int64": 2, "torch.int32": 7}[expected["dtype"]]
        width = {2: 8, 7: 4}[dtype]
        need(expected["width"] == width, (label, "actual Torch output dtype width"))
        need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle,
             (label, "query/read real handle"))
        need(len(q) == 14 + 2*rank and q[:6] == (1, dtype, rank, expected["numel"], expected["offset"],
                                               expected["storage_bytes"]//width), (label, "query dimensions"))
        need(q[8:12] == (0, 0, 0, 0) and list(q[14:14+rank]) == expected["shape"]
             and list(q[14+rank:]) == expected["strides"], (label, "geometry and noAD/version fields"))
        need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3,
             (label, "typed Tensor/Storage/Version identities"))
        need((q[12] == q[13] == 0) if rank <= 4 else
             ((q[12] >> 24 & 255) == 6 and q[13] == 64 + 16*rank), (label, "geometry ownership"))
        need(read["payload"].hex() == expected["logical_hex"], (label, "exact independent Torch bytes"))
        return q

    def save(self):
        (self.path / "observations.json").write_text(json.dumps(dict(frames=self.frames, owners=self.owners,
            structural=self.structural, rollback_bytes=self.rollback_bytes, readonly_bytes=self.readonly_bytes),
            indent=2, sort_keys=True)+"\n")

    def finish(self):
        self.session.finish()
        self.save()

    def failure(self):
        self.save()
        if self.session.poll() is None:
            self.session.close_input()
            until = time.monotonic()+5
            while self.session.poll() is None and time.monotonic() < until:
                time.sleep(.001)
        return self.session.poll()


def numerical_case(run, reference):
    row, wire = reference["input"], run.wire
    name = row["id"]
    selected = len(row["shape"]) in (0, 4, 5, 16, 32, 63, 64) and row["layout"] == "dense" and row["pattern"] == "wrap"
    first = run.call([run.create(row), (147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1))], label=name+"-create")
    handle = first[0]["value"]
    source_query = run.metadata(first[1], first[2], handle, reference["source"], name+"-input")
    before_state = run.owner(name+"-input-before", selected)
    before_memory = run.observe.Memory(before_state["bytes"])
    before = input_witness(before_memory, handle)
    physical = before_memory.tensor(handle)
    need(physical["physical_hex"] == row["physical_hex"], (name, "complete original physical Storage"))
    successes = [r for r in reference["reductions"] if r["status"] == "success"]
    commands = []
    for reduction in successes:
        ordinal = len(commands)+1
        commands += [(148, 1, reduction["action"], handle), (147, 1, 2, wire.reference(ordinal)),
                     (147, 1, 3, wire.reference(ordinal))]
    commands += [(147, 1, 2, handle), (147, 1, 3, handle)]
    output = run.call(commands, label=name+"-reductions")
    outputs = []
    for index, reduction in enumerate(successes):
        value, query, read = output[index*3:index*3+3]
        need(value["opcode"] == 148 and value["payload"] == b"", (name, "reduction response schema"))
        q = run.metadata(query, read, value["value"], reduction["result"], name+"-"+reduction["name"])
        outputs.append(dict(action=reduction["action"], handle=value["value"], storage=q[6], version=q[7],
                            logical_hex=read["payload"].hex()))
    need(run.metadata(output[-2], output[-1], handle, reference["source"], name+"-unchanged-input") == source_query,
         (name, "all input metadata unchanged after allocations"))
    after_state = run.owner(name+"-input-after", selected)
    after_memory = run.observe.Memory(after_state["bytes"])
    after = input_witness(after_memory, handle)
    need(before == after, (name, "every input descriptor/geometry/Storage/Version byte unchanged"))
    for output_row, reduction in zip(outputs, successes):
        seen = after_memory.tensor(output_row["handle"])
        need(seen["shape"] == [] and seen["dtype"] == 2 and seen["logical_hex"] == reduction["result"]["logical_hex"]
             and seen["storage_bytes"] == 8 and seen["version"] == 0, (name, "physical scalar result"))
    for field, source_value in (("handle", handle), ("storage", source_query[6]), ("version", source_query[7])):
        values = [o[field] for o in outputs]
        need(source_value not in values and len(set(values)) == len(values), (name, "fresh independent "+field))
    for reduction in reference["reductions"]:
        if reduction["status"] == "error":
            run.call([(148, 1, reduction["action"], handle)], error=2, label=name+"-empty-"+reduction["name"])
    release = run.call([(147, 1, 5, o["handle"]) for o in outputs]+[(147, 1, 5, handle)], label=name+"-release-all")
    need(all(r["value"] == 1 and not r["payload"] for r in release), (name, "all public owners released"))
    final_state = run.owner(name+"-released", selected)
    final = run.observe.Memory(final_state["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), (name, "no Tensor or geometry hold leaked"))
    result = dict(id=name, status="PASS", input_handle=handle, outputs=outputs,
                  input_regions_before_sha256=inputs.digest(before), input_regions_after_sha256=inputs.digest(after),
                  structural_owner_archive=selected, end_frame=run.session.frames)
    if selected:
        run.structural.append(dict(id=name, input_handle=handle, output_handles=[o["handle"] for o in outputs],
                                   before_owner_sha256=sha(before_state["bytes"]), after_owner_sha256=sha(after_state["bytes"]),
                                   released_owner_sha256=sha(final_state["bytes"])))
    return result


def bind_reference(directory):
    report = json.loads((directory / "report.json").read_text())
    raw = (directory / "observations.jsonl").read_bytes()
    need(report["status"] == "PASS_RANKN_I64_REDUCE_PINNED_TORCH_REFERENCE"
         and report["observations_sha256"] == sha(raw) and report["cases"] == 1263,
         "complete actual independent reference")
    need(report["torch_version"] == "2.15.0+cpu" and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
         "fixed official CPU Torch provenance")
    for name in ("cases.py", "reference.py"):
        need(report["sources"][name] == sha((HERE / name).read_bytes()), (name, "reference source binding"))
    process = json.loads((directory / "process.json").read_text())
    stdout, stderr = (directory / "process.stdout").read_bytes(), (directory / "process.stderr").read_bytes()
    need(process["exit_code"] == 0 and process["stderr_bytes"] == len(stderr) == 0
         and process["stdout_bytes"] == len(stdout) and json.loads(stdout.splitlines()[-1]) == report,
         "real reference process clean EOF and exact report")
    need(process["collector_sha256"] == sha((HERE / "collect_reference.py").read_bytes()), "pinned reference collector")
    provenance = json.loads((directory / "provenance.json").read_text())
    need(provenance["observations_sha256"] == sha(raw)
         and provenance["process_sha256"] == sha((directory / "process.json").read_bytes()), "original reference provenance")
    rows = [json.loads(line) for line in raw.splitlines()]
    need([r["input"] for r in rows] == inputs.cases() and inputs.digest(inputs.cases()) == report["cases_sha256"],
         "every independent physical recipe matches")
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
        need(sha((REPO / name).read_bytes()) == digest, (name, "unchanged reused evidence helper"))
    wire = module(REPO / "tests/differentiable_view_native_review/protocol.py", "reduce_native_wire")
    observe = module(REPO / "tests/rankn_tensor/observer.py", "reduce_owner_observer")
    build_helper = module(REPO / "tests/rankn_tensor/qualify.py", "reduce_cold_build_binder")
    args.binary, args.build_report = args.binary.resolve(), args.build_report.resolve()
    rows, reference_binding = bind_reference(args.reference.resolve())
    build_binding = build_helper.bind_build(args.build_report, args.binary)
    need(build_binding["functions"] == 1353, "expected complete 1353-function candidate")
    samples = {r["input"]["id"]: r for r in rows}
    if args.case_limit is not None:
        rows = rows[:args.case_limit]
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    identity = dict(build=build_binding, reference=reference_binding, reused_sources=PINS,
                    sources={p.name: sha(p.read_bytes()) for p in (HERE / "cases.py", HERE / "qualify.py")})
    (args.output / "inputs.json").write_text(json.dumps(identity, indent=2, sort_keys=True)+"\n")
    started, completed = time.monotonic(), 0
    active, runs, current = None, [], "initialization"
    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for batch_start in range(0, len(rows), 32):
                active = Run(wire, observe, args.binary, args.output / f"batch-{batch_start//32:03d}")
                for reference in rows[batch_start:batch_start+32]:
                    current = reference["input"]["id"]
                    result = numerical_case(active, reference)
                    result["batch"] = active.path.name
                    stream.write(json.dumps(result, sort_keys=True)+"\n")
                    completed += 1
                active.finish()
                runs.append(dict(name=active.path.name, frames=active.session.frames,
                                 exit_code=active.session.exit_code, rollback_bytes=active.rollback_bytes,
                                 readonly_bytes=active.readonly_bytes, owner_records=len(active.owners)))
                active = None
                stream.flush()
                print(json.dumps(dict(stage="native-i64-reductions", completed=completed, total=len(rows))), flush=True)
        current = "alias-lifecycle-and-failures"
        active = Run(wire, observe, args.binary, args.output / "lifecycle-and-refusals")
        for rank, layout in ((0, "dense"), (1, "broadcast"), (4, "overlap"), (5, "gapped"),
                             (16, "permuted"), (32, "singleton"), (64, "permuted")):
            lifetime_case(active, samples[f"r{rank:02d}-{layout}-wrap"])
        refusal_cases(active, samples)
        active.finish()
        runs.append(dict(name=active.path.name, frames=active.session.frames, exit_code=active.session.exit_code,
                         rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes,
                         owner_records=len(active.owners)))
        active = None
        need(sha(args.binary.read_bytes()) == identity["build"]["native_sha256"], "executed ELF unchanged")
        report = dict(status="PASS_RANKN_I64_REDUCE_NATIVE_TORCH_AND_LIFECYCLE", cases=completed,
                      reduction_calls=sum(len(r["reductions"]) for r in rows), full_matrix=completed == 1263,
                      frames=sum(r["frames"] for r in runs), native_processes=len(runs), runs=runs,
                      rollback_bytes=sum(r["rollback_bytes"] for r in runs),
                      readonly_bytes=sum(r["readonly_bytes"] for r in runs), native_executed=True,
                      torch_executed_separately=True, model_execution_used=False, identity=identity,
                      lifecycle_cases=7, late_failure_transactions=7,
                      full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic()-started)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        exit_code = active.failure() if active is not None else None
        failure = dict(status="FAIL_RANKN_I64_REDUCE_NATIVE", current=current, completed=completed,
                       active_child_exit_code=exit_code, traceback=traceback.format_exc(), identity=identity)
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True)+"\n")
        raise


if __name__ == "__main__":
    main()
