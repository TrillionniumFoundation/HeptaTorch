#!/usr/bin/env python3
"""Actual Torch index results, native ownership, refusals and allocation checks."""
import argparse
import copy
import gzip
import importlib.util
import json
from pathlib import Path
import time
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


s = module(HERE.parent / "rankn_index_views/support.py", "logical_native_support")
cases = module(HERE / "cases.py", "logical_native_cases")
binder = module(HERE / "binding.py", "logical_native_binding")


def read_reference(directory):
    report = json.loads((directory / "report.json").read_text())
    path = directory / "observations.jsonl.gz"
    fixed = json.loads((HERE / "inputs-lock.json").read_text())
    samples = cases.cases()
    s.need(report["schema"] == "heptatorch.rankn-logical-reduce.reference.v1"
           and report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
           and report["torch_version"] == "2.15.0+cpu"
           and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
           "actual pinned single-thread AVX2 Torch")
    s.need(s.sha(path.read_bytes()) == report["observations_sha256"]
           and report["loaded_members_before"] == report["loaded_members_after"], "complete actual reference identity")
    pin = module(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "logical_loaded_member_pins")
    for name, (size, digest) in pin.MEMBERS.items():
        member = report["loaded_members_before"][name]
        s.need((member["bytes"], member["sha256"]) == (size, digest), "exact official loaded member: " + name)
    process = json.loads((directory / "process.json").read_bytes())
    for name in ("stdout", "stderr"):
        raw = (directory / ("process." + name)).read_bytes()
        s.need(len(raw) == process[name + "_bytes"] and s.sha(raw) == process[name + "_sha256"]
               and process[name + "_EOF"] is True, "complete reference process stream: " + name)
    s.need(process["exit_code"] == 0 and process["stderr_bytes"] == 0
           and process["collector_sha256"] == s.sha((HERE / "collect_reference.py").read_bytes()),
           "actual successful pinned reference process")
    terminal = json.loads((directory / "process.stdout").read_bytes().splitlines()[-1])
    s.need(all(report[key] == value for key, value in terminal.items()), "reference terminal matches complete report")
    s.need(s.sha((HERE / "cases.py").read_bytes()) == fixed["cases_source_sha256"]
           and cases.digest(samples) == fixed["cases_sha256"] == report["cases_sha256"], "whole fixed input population")
    for relative, expected in {**fixed["inherited_sources"], **report["source_files"]}.items():
        s.need(s.sha((ROOT / relative).read_bytes()) == expected, "unchanged reference source: " + relative)
    with gzip.open(path, "rt") as stream:
        rows = [json.loads(line) for line in stream]
    refs = {row["id"]: row for row in rows}
    s.need(len(rows) == len(refs) == len(samples) == report["cases"] == fixed["cases"]
           and report["calls"] == fixed["calls"], "complete actual case and call populations")
    for sample in samples:
        row = refs[sample["id"]]
        s.need(row["input_sha256"] == cases.digest(sample) and row["calls"] == len(sample["queries"])
               and [entry["query"] for entry in row["results"]] == sample["queries"], "complete ordered actual queries")
        s.need(row["source_identity"]["requires_grad"] == sample.get("requires_grad", False), "actual input AD domain")
        for entry in row["results"]:
            s.need(entry["operation"] == cases.ACTIONS[entry["query"]["action"]]
                   and entry["status"] in ("success", "error"), "actual result operation/status")
    return samples, refs, report


def operation(source, query):
    return (60019, 1, query["action"], source, query["mode"], query["dim"] & s.MASK, query["keep"], 0)


def execute(run, sample, reference, number):
    name, recipe = sample["id"], sample["input"]
    values = run.call([s.create(run.wire, recipe),
                       (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=name + "/create")
    root = source = values[0]["value"]
    memory_type = run.observer.Memory
    current = memory_type(run.owner(name + "/created")["bytes"])
    source_tensor = s.observed_tensor(current, source, cases.snapshot(recipe), values[1], values[2], is_view=False, base_handle=0)
    current.population([source], [source])
    owned, public = [source], [source]
    if "transpose" in sample:
        values = run.call([(159, 1, 1, root, *sample["transpose"], 0, 0),
                           (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=name + "/view")
        source = values[0]["value"]
        run.call([(147, 1, 5, root)], label=name + "/release-public-root")
        current = memory_type(run.owner(name + "/retained-root")["bytes"])
        source_tensor = s.observed_tensor(current, source, reference["source"], values[1], values[2], is_view=True, base_handle=root)
        owned, public = [root, source], [source]
        current.population(owned, public)
    if sample.get("requires_grad"):
        before = run.observer.source_witness(current, source)
        run.call([(202, 1, 1, source)], label=name + "/requires-grad")
        actual = memory_type(run.owner(name + "/differentiable-leaf")["bytes"])
        expected = copy.deepcopy(before)
        words = list(expected["node"]); words[4] = 1; expected["node"] = tuple(words)
        s.need(run.observer.source_witness(actual, source) == expected,
               "requires_grad changes only the declared leaf flag in the complete observed source")
        # The original decoder remains unchanged. This narrow leaf decoder
        # validates every actual source byte against the observed factory leaf
        # plus its single requires_grad flag, then reuses the full Owner census.
        class LeafMemory(run.observer.Memory):
            def tensor(self, token, *, require_public=True, inspect_base=True):
                if token == source:
                    s.need(run.observer.source_witness(self, token) == expected, "complete differentiable leaf remains unchanged")
                    return dict(source_tensor, requires_grad=True)
                return super().tensor(token, require_public=require_public, inspect_base=inspect_base)
        memory_type = LeafMemory
        current = memory_type(actual.raw)
        current.population(owned, public)
    witnesses = {handle: run.observer.source_witness(current, handle) for handle in owned}
    outputs, success_rows, errors = [], [], 0
    for index, entry in enumerate(reference["results"]):
        query = entry["query"]
        label = name + f"/query{index}"
        if entry["status"] == "error":
            run.call([operation(source, query)], label=label, error=entry["native_status"])
            errors += 1
            continue
        values = run.call([operation(source, query), (147, 1, 2, run.wire.reference(1)),
                           (147, 1, 3, run.wire.reference(1))], label=label)
        handle = values[0]["value"]
        s.need(values[0]["payload"] == b"" and handle not in [*owned, *outputs], "fresh logical-reduction handle")
        after = memory_type(run.owner(label + "/owner")["bytes"])
        result = s.observed_tensor(after, handle, entry["snapshot"], values[1], values[2], is_view=False, base_handle=0)
        s.need(result["dtype"] == 1 and not result["requires_grad"]
               and result["storage"] != source_tensor["storage"]
               and result["version_handle"] != source_tensor["version_handle"], "independent nondifferentiable Bool result")
        for live in [*owned, *outputs]:
            s.need(run.observer.source_witness(after, live) == run.observer.source_witness(current, live),
                   "all live inputs, retained roots and previous results unchanged")
        outputs.append(handle); success_rows.append(entry)
        after.population([*owned, *outputs], [*public, *outputs])
        current = after
    for handle, witness in witnesses.items():
        s.need(run.observer.source_witness(current, handle) == witness, "entire input and retained root unchanged")
    run.call([(147, 1, 5, source)], label=name + "/release-input")
    after = run.observer.Memory(run.owner(name + "/outputs-survive")["bytes"])
    after.population(outputs, outputs)
    if outputs:
        values = run.call([command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))],
                          label=name + "/read-survivors", readonly=True)
        for index, (handle, entry) in enumerate(zip(outputs, success_rows)):
            s.observed_tensor(after, handle, entry["snapshot"], values[2 * index], values[2 * index + 1], is_view=False, base_handle=0)
    run.call([operation(source, dict(action=1, mode=0, dim=0, keep=0))], label=name + "/stale-input", error=1)
    if outputs:
        run.call([(147, 1, 5, handle) for handle in outputs], label=name + "/release-results")
    run.observer.Memory(run.owner(name + "/reclaimed")["bytes"]).population([], [])
    return dict(index=number, id=name, input_sha256=cases.digest(sample), calls=len(reference["results"]),
                success_calls=len(outputs), error_calls=errors,
                compared_elements=sum(row["snapshot"]["numel"] for row in success_rows),
                retained_view="transpose" in sample, requires_grad_input=sample.get("requires_grad", False),
                inputs_unchanged=True, outputs_survive_inputs=True, all_owners_reclaimed=True,
                end_frame=run.session.frames, status="PASS")


def controls(run, sample, reference):
    source = run.call([s.create(run.wire, sample["input"])], label="controls/create")[0]["value"]
    base_query = dict(action=1, mode=0, dim=0, keep=0)
    command = operation(source, base_query)
    count = 0
    for field, values in ((1, (0, 2, s.MASK)), (2, (0, 3, s.MASK)), (4, (2, s.MASK)),
                          (5, (1, s.MASK)), (6, (2, s.MASK)), (7, (1, s.MASK))):
        for value in values:
            bad = list(command); bad[field] = value
            run.call([bad], label=f"controls/field{field}-{value}", error=7)
            count += 1
    for action in (1, 2):
        query = dict(base_query, action=action)
        run.call([operation(0, query)], label=f"controls/invalid-handle{action}", error=1)
        run.call([operation(source, query), (65535,)], label=f"controls/late-unknown{action}", error=4)
        run.call([(147, 1, 5, source), operation(source, query)], label=f"controls/late-release{action}", error=1)
        count += 3
    run.call([operation(run.wire.reference(1), base_query)], label="controls/forward-reference", error=1)
    count += 1
    source_memory = run.observer.Memory(run.owner("controls/source-identities")["bytes"])
    source_tensor = source_memory.tensor(source)
    for index, invalid in enumerate((s.MASK, source_tensor["storage"], source_tensor["version_handle"])):
        run.call([operation(invalid, base_query)], label=f"controls/wrong-handle-kind{index}", error=1)
        count += 1
    for field, value in ((1, 0), (2, 0), (4, 2), (5, 1), (6, 2), (7, 1)):
        bad = list(operation(0, base_query)); bad[field] = value
        run.call([bad], label=f"controls/options-before-handle{field}", error=7)
        count += 1
    bad_axis = operation(source, dict(action=2, mode=1, dim=(1 << 63) - 1, keep=1))
    bad_version = list(command); bad_version[1] = 0
    for label, commands, status in (
            ("new-output-then-axis", [operation(source, base_query), bad_axis], 2),
            ("release-new-output-then-handle", [operation(source, base_query), (147, 1, 5, run.wire.reference(1)), operation(0, base_query)], 1),
            ("mutation-output-then-version", [(12, source, 0, run.wire.bits(17)), operation(source, base_query), bad_version], 7)):
        run.call(commands, label="controls/rollback-" + label, error=status)
        count += 1
    legacy = run.call([s.create(run.wire, cases.operand(0, [1, 1, 1, 1, 2]))], label="controls/legacy-rank5-source")[0]["value"]
    for opcode in (118, 119):
        run.call([(opcode, legacy, s.MASK, 0, 0, 1, 0, 0)], label=f"controls/retained-legacy-rank5-refusal{opcode}", error=7)
        count += 1
    run.call([(147, 1, 5, legacy)], label="controls/release-legacy-source")
    values = run.call([s.create(run.wire, sample["input"]), operation(run.wire.reference(1), base_query),
                       (147, 1, 2, run.wire.reference(2)), (147, 1, 3, run.wire.reference(2))], label="controls/request-local-success")
    created, result = values[0]["value"], values[1]["value"]
    expected = next(row["snapshot"] for row in reference["results"] if row["query"] == base_query)
    memory = run.observer.Memory(run.owner("controls/request-local-owner")["bytes"])
    s.observed_tensor(memory, result, expected, values[2], values[3], is_view=False, base_handle=0)
    memory.population([source, created, result], [source, created, result])
    run.call([(147, 1, 5, handle) for handle in (source, created, result)], label="controls/release")
    run.observer.Memory(run.owner("controls/reclaimed")["bytes"]).population([], [])
    return count


def resources(binary, path, cas, wire, observer, sample, reference):
    limited = SimpleNamespace(**{name: getattr(wire, name) for name in ("packet", "parse", "Payload", "reference")},
        Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=24 << 20))
    active = s.Run(binary, path, cas, limited, observer)
    try:
        active.call([], label="initialize")
        limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
        (active.path / "child-limits.txt").write_bytes(limits)
        line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "actual child allocation limit")
        recipe = dict(dtype=0, width=4, shape=[4096, 4096, 1], strides=[0, 0, 0], offset=0,
                      storage_elements=1, physical_hex="0000803f")
        source = active.call([s.create(wire, recipe)], label="resources/broadcast-input")[0]["value"]
        for action in (1, 2):
            active.call([operation(source, dict(action=action, mode=1, dim=2, keep=0))], label=f"resources/oom{action}", error=3)
        active.call([(147, 1, 5, source)], label="resources/release-large-logical-input")
        recovery = execute(active, sample, reference, -1)
        s.save(path.parent / "recovery.json", recovery)
        return dict(active.finish(), name=path.name), recovery
    except BaseException:
        active.failure()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha256", default=binder.SOURCE_SHA256)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    samples, refs, ref_report = read_reference(args.reference)
    bound = binder.bind(args.build_report, args.binary, args.expected_source_sha256)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "logical_native_wire")
    observer = s.load("tests/rankn_views/observer.py", "logical_native_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "logical_native_cas")
    args.output.mkdir(parents=True, exist_ok=False)
    names = set(s.PINS) | {"tests/rankn_index_views/support.py"}
    names |= {"tests/rankn_logical_reduce_v1/" + name for name in ("cases.py", "reference.py", "collect_reference.py", "binding.py", "run.py", "inputs-lock.json")}
    names |= set(json.loads((HERE / "inputs-lock.json").read_text())["inherited_sources"])
    production = ROOT / "tools/current_runtime/rankn_logical_reduce_v1"
    names |= {str(path.relative_to(ROOT)) for path in production.rglob("*") if path.is_file() and path.suffix in (".py", ".hepta", ".json")}
    sources = {name: s.sha((ROOT / name).read_bytes()) for name in sorted(names)}
    for name, expected in sources.items():
        raw = (ROOT / name).read_bytes()
        s.need(s.sha(raw) == expected, "complete stable native producer")
        target = args.output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources,
        reference_report_sha256=s.sha((args.reference / "report.json").read_bytes()),
        reference_observations_sha256=ref_report["observations_sha256"]))
    cas = storage.Writer(args.output / "owner-cas")
    active, sessions, records, started = None, [], [], time.monotonic()
    try:
        for index, sample in enumerate(samples):
            if active is None:
                active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                active.call([], label="initialize")
            row = execute(active, sample, refs[sample["id"]], index)
            row["session"] = active.path.name
            records.append(row)
            if len(records) % 16 == 0:
                sessions.append(dict(active.finish(), name=active.path.name)); active = None
                print(json.dumps(dict(stage="native-logical-reduce", completed=len(records))), flush=True)
        if active is not None:
            sessions.append(dict(active.finish(), name=active.path.name)); active = None
        (args.output / "cases.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
        active = s.Run(args.binary.resolve(), args.output / "controls", cas, wire, observer)
        active.call([], label="initialize")
        refusals = controls(active, samples[0], refs[samples[0]["id"]])
        sessions.append(dict(active.finish(), name=active.path.name)); active = None
        resource_session, recovery = resources(args.binary.resolve(), args.output / "resources", cas, wire, observer,
                                                samples[0], refs[samples[0]["id"]])
        sessions.append(resource_session)
        s.need(binder.bind(args.build_report, args.binary, args.expected_source_sha256) == bound, "entire actual build unchanged")
        s.need(sources == {name: s.sha((ROOT / name).read_bytes()) for name in sources}, "every producer source unchanged")
        s.need(sum(row["calls"] for row in records) == ref_report["calls"]
               and sum(row["error_calls"] for row in records) == ref_report["error_calls"], "all reference calls executed")
        report = dict(schema="heptatorch.rankn-logical-reduce.native.v1", status="PASS_NATIVE_ACTUAL_TORCH_LOGICAL_REDUCE",
            cases=len(records), calls=sum(row["calls"] for row in records),
            success_calls=sum(row["success_calls"] for row in records), error_calls=sum(row["error_calls"] for row in records),
            compared_elements=sum(row["compared_elements"] for row in records), retained_views=sum(row["retained_view"] for row in records),
            requires_grad_inputs=sum(row["requires_grad_input"] for row in records), protocol_refusals=refusals,
            stale_input_rollbacks=len(records)+1, allocation_refusals=2, smaller_recovery_calls=recovery["calls"],
            identical_request_recovery=False, request_local_successes=1,
            frames=sum(row["frames"] for row in sessions), owner_observations=sum(row["owner_observations"] for row in sessions),
            sessions=sessions, build=bound, owner_cas=cas.report(), native_executed=True, actual_torch_comparison=True,
            elapsed_seconds=time.monotonic()-started, default_runtime_changed=False, full_pytorch_rewrite_complete=False)
        s.save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "success_calls", "error_calls", "frames", "allocation_refusals")}), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(cases_completed=len(records), traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
