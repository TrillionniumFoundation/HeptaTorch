#!/usr/bin/env python3
"""Check whole source inverses, original CodeTypes and physical routes before bootstrap."""
import argparse
import ast
import copy
import json
import sys

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "789145481d3cf592dbf01d14a7b01f2ed4542dc9e64c2f907c99bace7262005b"
_admission_spec = importlib.util.spec_from_file_location("f32_public_interop_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

routing = admission.load(HERE / "routing.py", "f32_public_interop_source_check_routing",
                         "97f03e600af0b6a60a32ba1782c8e850aa90a8bc0819178af2631fb519a67988")
plan = routing.plan


def admission_inverse(ledger):
    original = (ROOT / ledger["original_admission"]["path"]).read_bytes()
    admission.need(admission.gate_identity(original) ==
                   {key: ledger["original_admission"][key] for key in ("bytes", "sha256")},
                   "complete frozen predecessor admission bytes")
    current = original
    for edit in ledger["edits"]:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        admission.need(before != after and count > 0 and current.count(before) == count,
                       "unique complete admission source edit")
        current = current.replace(before, after)
    admission.need(current == (HERE / "admission.py").read_bytes()
                   and admission.gate_identity(current) ==
                       {key: ledger["derived_admission"][key] for key in ("bytes", "sha256")},
                   "entire derived admission equals the actual imported source")
    inverse = current
    for edit in reversed(ledger["edits"]):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        admission.need(inverse.count(after) == count, "unique full admission inverse")
        inverse = inverse.replace(after, before)
    admission.need(inverse == original, "every original admission byte recovered")
    return dict(original=ledger["original_admission"], derived=ledger["derived_admission"],
                edits=ledger["edits"], complete_original_source_inverse=True)


class RecordingTransport:
    def __init__(self):
        self.calls = 0
        self.recorded = []

    def call(self, commands, label, status=0):
        admission.need(status == 0, "dry routing controls do not simulate native error outcomes")
        self.calls += 1
        self.recorded.append(dict(commands=[list(row) for row in commands], label=label))
        return [dict(opcode=row[0], value=0, payload=b"") for row in commands]


class DryRouting(routing.Routing, RecordingTransport):
    def __init__(self):
        self.route_initialize()
        super().__init__()


def complete_dry_route(schedule):
    run = DryRouting()
    run.begin_case(dict(id="actual-routing-control"), schedule)
    sources = (101, 102, 103)
    getters = [row for handle in sources for row in ((59, handle), (91, handle))]
    run.call(getters, "actual-routing-control:initial-gradients:get")
    for index, keep in enumerate((1, 1, 0, 0)):
        replies = run.call([(57, 103, 201, keep)], f"actual-routing-control:backward-{index}")
        admission.need(replies[0]["opcode"] == schedule[index % 3],
                       "actual physical response opcode is not projected to synthetic legacy57")
        run.call(getters, f"actual-routing-control:backward-{index}:gradients:get")
    row = run.end_case()
    admission.need([item["entry"] for item in row["backward"]] == list(schedule) + list(schedule[:1]),
                   "complete three-entry routing order")
    admission.need(all(set(item["entries"]) == set(plan.ENTRIES) for item in row["gradient_getters"]),
                   "each dry group exercises all three physical getters")
    admission.need(len(run.recorded) == run.calls == 9, "no extra hidden physical request group")
    return dict(schedule=list(schedule), physical_groups=len(run.recorded),
                route_sha256=plan.digest(row))


def protocol_plan_controls():
    """Check the bounded request plan only; never invent a native error or response."""
    arguments = dict(commands=[(60011, 2, 1, 0)], label="control:version",
                     status=7, active=None, migrations=[])
    expected = [
        dict(label="migration:60011-v2-missing-handle", status=1, commands=[[60011, 2, 1, 0]]),
        dict(label="control:version", status=7, commands=[[60011, 3, 1, 0]]),
    ]
    admission.need(routing.protocol_control_plan(**arguments) == expected,
                   "the exact original protocol control expands into both real physical requests")
    altered = [
        ("active-original-graph", dict(active={})),
        ("already-migrated", dict(migrations=[{}])),
        ("different-label", dict(label="control:action0")),
        ("different-expected-status", dict(status=0)),
        ("boolean-expected-status", dict(status=True)),
        ("different-opcode", dict(commands=[(60012, 2, 1, 0)])),
        ("different-version", dict(commands=[(60011, 1, 1, 0)])),
        ("different-action", dict(commands=[(60011, 2, 2, 0)])),
        ("nonzero-handle", dict(commands=[(60011, 2, 1, 1)])),
        ("additional-word", dict(commands=[(60011, 2, 1, 0, 0)])),
        ("additional-request", dict(commands=[(60011, 2, 1, 0), (60011, 2, 1, 0)])),
        ("boolean-action", dict(commands=[(60011, 2, True, 0)])),
    ]
    refused = []
    for label, change in altered:
        current = copy.deepcopy(arguments)
        current.update(change)
        admission.need(routing.protocol_control_plan(**current) is None,
                       "an unrelated original request must not enter protocol migration: " + label)
        refused.append(label)
    admission.need(len(refused) == len(set(refused)) == 12
                   and routing.protocol_control_plan(**arguments) == expected,
                   "all12 exact protocol eligibility controls leave the original plan unchanged")
    return dict(schema="heptatorch.acquire2440.protocol-control-plan-source-check.v1",
        policy=plan.PROTOCOL_CONTROL_MIGRATION, totals=plan.PROTOCOL_MIGRATION_TOTALS,
        supported_plan=expected, rejected_migration_conditions=refused,
        rejected_condition_count=len(refused), original20_source_controls_unchanged=True,
        original_recording_transport_unchanged=True, native_error_response_simulated=False,
        actual_native_migration_executed=False, actual_complete_Owner_migration_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.flags.dont_write_bytecode, "host Python -I -S -B")
    own = {path.name for path in HERE.iterdir() if path.is_file()}
    admission.need(own == set(admission.OWN_FILES), "complete explicit gate file census")
    parsed = []
    for name in admission.OWN_FILES:
        if name.endswith(".py"):
            raw = (HERE / name).read_bytes()
            ast.parse(raw, filename=str(HERE / name))
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            parsed.append(name)
    admission.need(len(parsed) == 9, "all nine complete current Python sources parsed")
    for relative, expected in admission.ORIGINAL_PINS.items():
        admission.need(admission.sha((ROOT / relative).read_bytes()) == expected,
                       "every complete predecessor producer: " + relative)
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    proof = admission_inverse(ledger)
    successor_proof = admission.successor_source_proof()
    negative = (HERE / "negative.py").read_bytes()
    original_negative = (ROOT / ledger["original_negative"]["path"]).read_bytes()
    budget = dict(original_seconds=180, current_seconds=1800, outer_supervision_seconds=2400,
                  complete_original_negative_inverse=True, native_request_and_memory_limits_changed=False)
    admission.need(admission.gate_identity(original_negative) ==
                       {key: ledger["original_negative"][key] for key in ("bytes", "sha256")}
                   and admission.gate_identity(negative) ==
                       {key: ledger["derived_negative"][key] for key in ("bytes", "sha256")}
                   and ledger["negative_host_reader_budget"] == budget
                   and ledger["negative_host_reader_edits"] ==
                       [dict(before="timeout=180, check=False", after="timeout=1800, check=False", count=1)]
                   and original_negative.count(b"timeout=180, check=False") == 1
                   and negative.count(b"timeout=1800, check=False") == 1
                   and negative.replace(b"timeout=1800, check=False", b"timeout=180, check=False") == original_negative,
                   "whole original gradient corruption predicate recovered; only its pure-host reader budget changes")
    census = routing.predicate_census()
    code_stability = routing.code_reference_stability()
    payload_abi = routing.wire_abi()
    controls = []

    def rejected(name, fn):
        try:
            fn()
        except (AssertionError, ValueError, KeyError, TypeError):
            controls.append(name)
        else:
            raise AssertionError("accepted source or physical-route corruption: " + name)

    for index in (0, 2, 5, 8):
        changed = copy.deepcopy(ledger)
        changed["edits"][index]["count"] += 1
        rejected("wrong-whole-source-occurrence-" + str(index),
                 lambda changed=changed: admission_inverse(changed))
    changed = copy.deepcopy(ledger)
    changed["edits"][0]["after"] += " changed"
    rejected("changed-entire-derived-admission", lambda: admission_inverse(changed))
    changed = copy.deepcopy(ledger)
    changed["original_admission"]["sha256"] = "0" * 64
    rejected("changed-original-admission-digest", lambda: admission_inverse(changed))
    # A fresh import of identical source still creates a distinct Payload class.
    # Exercise that real historical failure mode without running or simulating a native process.
    protocol_path = ROOT / "tests/differentiable_view_native_review/protocol.py"
    foreign = admission.load(protocol_path, "f32_interop_explicit_foreign_Payload_control",
                             admission.ORIGINAL_PINS[protocol_path.relative_to(ROOT).as_posix()])
    admission.need(foreign.Payload is not routing.original.s.wire.Payload,
                   "source-identical independent import has distinct real class identity")
    rejected("foreign-Payload-rejected-by-original-reader",
             lambda: routing.original_replay.s.wire.packet([(1, foreign.Payload(b"raw", 4))]))
    rejected("original-Payload-rejected-by-foreign-reader",
             lambda: foreign.packet([(1, routing.original.s.wire.Payload(b"raw", 4))]))
    successful_routes = [complete_dry_route(schedule) for schedule in plan.SCHEDULES]
    protocol_plan = protocol_plan_controls()

    def fresh():
        run = DryRouting()
        run.begin_case(dict(id="case"), plan.SCHEDULES[0])
        return run

    rejected("invalid-permutation", lambda: DryRouting().begin_case(dict(id="case"), (57, 57, 221)))
    rejected("missing-original-rounds", lambda: fresh().end_case())
    rejected("out-of-order-backward",
             lambda: fresh().call([(57, 103, 201, 1)], "case:backward-1"))
    rejected("changed-retain-flag",
             lambda: fresh().call([(57, 103, 201, 0)], "case:backward-0"))
    rejected("changed-original-backward-opcode",
             lambda: fresh().call([(217, 103, 201, 1)], "case:backward-0"))
    rejected("unpaired-gradient-getter",
             lambda: fresh().call([(91, 101)], "case:initial-gradients:get"))
    rejected("mismatched-presence-and-getter",
             lambda: fresh().call([(59, 101), (91, 102)], "case:initial-gradients:get"))
    rejected("duplicate-gradient-source",
             lambda: fresh().call([(59, 101), (91, 101), (59, 101), (91, 101)],
                                  "case:initial-gradients:get"))
    rejected("hidden-unrouted-backward",
             lambda: fresh().call([(57, 103, 201, 1)], "case:unlisted"))
    run = fresh()
    run.call([(57, 103, 201, 1)], "case:backward-0")
    rejected("changed-actual-graph", lambda: run.call([(57, 104, 201, 1)], "case:backward-1"))
    for name, fn in (("numeric-comparator", routing.original.compare),
                     ("physical-reader", routing.original_replay.Replay.call)):
        code = fn.__code__
        try:
            fn.__code__ = (lambda *args, **kwargs: None).__code__
            admission.need(routing.predicate_census() != census,
                           "actual original callable mutation is detected")
            controls.append("changed-CodeType-" + name)
        finally:
            fn.__code__ = code
    admission.need(len(controls) == len(set(controls)) == 20
                   and routing.predicate_census() == census
                   and routing.code_reference_stability() == code_stability,
                   "all20 controls and every typed immutable CodeType field restored")
    coverage = plan.coverage()
    admission.need(coverage["native_cases"] == 5436 and coverage["native_backward_calls"] == 21744
                   and coverage["matrix_sessions"] == 174 and coverage["total_native_sessions"] == 175,
                   "full unchanged906 cross six order denominators")
    identities = {str(path): admission.gate_identity(path.read_bytes()) for path in admission.producer_paths()}
    report = dict(schema="heptatorch.f32-public-ad-v2.same-graph-source-admission.v1",
        status="PASS_F32_PUBLIC_V2_SAME_GRAPH_SOURCE_AND_ROUTE_ADMISSION",
        admission_inverse=proof, original_negative_source=ledger["original_negative"],
        complete_current_negative_source=admission.gate_identity(negative), negative_host_reader_budget=budget,
        complete_gate_source_inverse=successor_proof,
        own_python_source_count=len(parsed), parsed_sources=parsed,
        original_predicate_code_census=census, complete_CodeType_reference_stability=code_stability,
        coverage=coverage, complete_payload_abi=payload_abi,
        explicit_protocol_control_plan=protocol_plan,
        dry_physical_request_routes=successful_routes, rejected_controls=controls,
        rejected_source_and_route_control_count=len(controls), sources=identities,
        every_original_execute_gradient_owner_and_replay_predicate_unchanged=True,
        physical_response_projection_used=False, native_executed=False, torch_executed=False,
        dry_routes_claimed_as_numeric_evidence=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in
        ("status", "own_python_source_count", "rejected_source_and_route_control_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
