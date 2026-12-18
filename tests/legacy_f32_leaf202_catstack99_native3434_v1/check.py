#!/usr/bin/env python3
"""Complete normal99 shared3434 source admission; no compiler, native, HIA or Torch execution."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "445944c50c0cce465e11df1e6ce6623e8b476dcee8c463d077027ef1f3359c4f"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import ast
import json
import struct
import sys
import types


def replay_derivation(row, actual):
    original = row["complete_original"].encode("ascii")
    ledger = row["ledger"]
    G.need(G.identity(original) == ledger["original"], "whole original derivation source")
    current = original
    for edit in ledger["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(before and after and current.count(before) == 1 and current.find(before) == edit["at"]
               and G.identity(current) == edit["original"], "unique complete source transaction")
        current = current.replace(before, after, 1)
        G.need(G.identity(current) == edit["current"], "whole intermediate source identity")
    G.need(current == actual and G.identity(current) == ledger["current"], "entire produced receiving file")
    global_inverse = positional_inverse = current
    for edit in reversed(ledger["edits"]):
        before, after, at = edit["before"].encode("ascii"), edit["after"].encode("ascii"), edit["at"]
        G.need(global_inverse.count(after) == 1 and positional_inverse[at:at + len(after)] == after,
               "both complete source inverse contexts")
        global_inverse = global_inverse.replace(after, before, 1)
        positional_inverse = positional_inverse[:at] + before + positional_inverse[at + len(after):]
        G.need(G.identity(global_inverse) == G.identity(positional_inverse) == edit["original"],
               "both entire intermediate inverse identities")
    G.need(global_inverse == positional_inverse == original, "independent complete original source restoration")
    return dict(file=row["file"], original=G.identity(original), current=G.identity(actual),
                edits=len(ledger["edits"]), whole_global_inverse_equal=True, whole_positional_inverse_equal=True)


def derived_cold_code(raw, producer_root, producer_inputs, reads):
    origin = producer_root / "tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1/cold.py"
    row = G.parse(reads.bind(HERE / "cold-reader-edits.json"))
    original = reads.bind(origin, producer_inputs[origin.relative_to(producer_root).as_posix()])
    normalized = dict(original=row["original"], current=row["current"],
                      edits=[dict(at=e["at"], before=e["before"], after=e["after"],
                                  original=e["before_source"], current=e["after_source"]) for e in row["edits"]])
    replay_derivation(dict(file="complete-cold-reader.py", complete_original=original.decode("ascii"), ledger=normalized), raw)
    module = types.ModuleType("native22_source_only_complete_cold_reader")
    module.__file__ = str(origin) + ":source-only"
    compiled = compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0)
    exec(compiled, module.__dict__)
    expected = {c.co_name: c for c in compiled.co_consts if isinstance(c, types.CodeType)}
    functions = {k: f for k, f in vars(module).items()
                 if isinstance(f, types.FunctionType) and f.__module__ == module.__name__}
    G.need(set(expected) == set(functions) == {"check_native_arguments", "execute", "native_pair"},
           "all actual read-only cold derived functions")
    proof = {}
    for name, function in functions.items():
        G.need(G.C.code_value(function.__code__) == G.C.code_value(expected[name]),
               "complete actual cold reader CodeType")
        proof[name] = G.C.code_value(function.__code__)
    return proof


def qualified(raw):
    tree = ast.parse(raw)
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(nodes, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + node.name
                first = min([node.lineno] + [item.lineno for item in node.decorator_list])
                body = b"".join(lines[first - 1:node.end_lineno])
                G.need(name not in result, "unique entire qualified definition")
                result[name] = body
                visit(node.body, name + ".")
            else:
                for field in ("body", "orelse", "finalbody"):
                    visit(getattr(node, field, []), prefix)
                for handler in getattr(node, "handlers", []):
                    visit(handler.body, prefix)
    visit(tree.body)
    return result



def controls(qualify):
    positive, rejected = [], []
    frame = b"HTOWNR01" + struct.pack("<Q", 32) + b"HTORCH03" + struct.pack("<3Q", 0, 32, 0)
    G.need(G.raw_transport(frame, b"HTOWNR01") == [frame[16:]], "whole original empty initializer frame")
    positive.append("complete-original-empty-initializer")
    for label, value in (("missing-final-byte", frame[:-1]), ("trailing-byte", frame + b"\0"),
                         ("wrong-outer-magic", b"X" + frame[1:]),
                         ("declared-oversized-body", frame[:8] + struct.pack("<Q", (1 << 20) + 1) + frame[16:])):
        try:
            G.raw_transport(value, b"HTOWNR01")
        except ValueError:
            rejected.append(label)
        else:
            raise ValueError("invalid complete transport was admitted: " + label)
    actual = dict(dtype="torch.float32", element_size=4, shape=[1], strides=[1], numel=1,
                  storage_bytes=4, storage_offset_elements=0, version=0, requires_grad=False,
                  is_leaf=True, is_view=False, logical_bytes=4, logical_bytes_hex="00000000",
                  storage_bytes_hex="00000000", grad_fn=None)
    reference = dict(actual, device="cpu")
    qualify.tensor_equal(actual, reference)
    positive.append("equal-complete-f32-storage-layout")
    changed = dict(actual, logical_bytes_hex="00000080", storage_bytes_hex="00000080")
    try:
        qualify.tensor_equal(changed, reference)
    except ValueError:
        rejected.append("negative-zero-word-is-not-positive-zero")
    else:
        raise ValueError("a differing exact F32 sign bit was ignored")
    changed = dict(actual, storage_bytes_hex="00000001")
    try:
        qualify.tensor_equal(changed, reference)
    except ValueError:
        rejected.append("full-storage-byte-corruption")
    else:
        raise ValueError("whole physical storage corruption was ignored")
    return dict(positive=positive, rejected=rejected, host_controls_only=True,
                original_recipe_population_changed=False, native_executed=False, Torch_executed=False)



def replay_profile_derivation(row, actual):
    current = original = row["complete_original"].encode("ascii")
    ledger = row["ledger"]
    G.need(G.identity(original) == ledger["original"], "entire original profile source")
    for step in ledger["steps"]:
        before, after = step["before"].encode("ascii"), step["after"].encode("ascii")
        positions, at = [], 0
        while True:
            at = current.find(before, at)
            if at < 0:
                break
            positions.append(at)
            at += len(before)
        G.need(before and before != after and positions == step["positions"]
               and len(positions) == step["count"] and G.identity(current) == step["before_identity"],
               "all exact complete source replacement positions")
        previous = current
        current = current.replace(before, after)
        G.need(current.count(after) == step["count"] and current.replace(after, before) == previous
               and G.identity(current) == step["after_identity"], "whole profile forward and global inverse")
        reverse = current
        for index in range(len(positions) - 1, -1, -1):
            at = positions[index] + index * (len(after) - len(before))
            G.need(reverse[at:at + len(after)] == after, "entire inverse coordinate")
            reverse = reverse[:at] + before + reverse[at + len(after):]
        G.need(reverse == previous, "whole profile coordinate inverse")
    G.need(current == actual and G.identity(actual) == ledger["current"], "whole final receiving source")
    restored = actual
    for step in reversed(ledger["steps"]):
        restored = restored.replace(step["after"].encode("ascii"), step["before"].encode("ascii"))
    G.need(restored == original, "entire original profile source restored after all changes")
    return dict(file=row["file"], original=ledger["original"], current=ledger["current"],
                transactions=len(ledger["steps"]), whole_forward_equal=True,
                whole_global_inverse_equal=True, whole_coordinate_inverse_equal=True)


def source_wire_conformance(cases, wire, evidence, item):
    G.need(evidence["schema"] == "heptatorch.catstack99.original-source-public-wire-custody.v1"
           and evidence["whole_report"] == dict(bytes=3505777, sha256="88d5b442704b1effaf399b6baaf92f088b465afbbd09f6be13bb717743db808b")
           and evidence["source"] == cases.SOURCE
           and evidence["root_publication"] == "feab9cb2d2b609f87e9712748bd757e22b67936c",
           "whole previously received source-report ancestry, not native execution")
    original = evidence["complete99_public_source_histories"]
    events = item["complete_public_plan"]["events"]
    G.need(len(original) == len(events) == 99, "all original successful public source frames")
    handles, checked = {}, []
    for event, row in zip(events, original):
        command, request, words = cases.encode(event, handles, wire)
        G.need(row["label"] == event["label"] and row["status"] == event["expected_status"] == "0"
               and request.hex() == row["request_hex"] and G.identity(request) == row["request"]
               and row["request_words"] == [list(map(str, words))],
               "new Python encoder equals every whole original successful source request")
        response = bytes.fromhex(row["response_hex"])
        status, replies = wire.parse(response)
        G.need(G.identity(response) == row["response"] and status == 0 and len(replies) == 1
               and replies[0]["opcode"] == words[0] and str(replies[0]["value"]) == row["value"],
               "original complete parser reads every actual source reply and EOF")
        if event.get("bind_result"):
            handles[event["bind_result"]] = replies[0]["value"]
        else:
            G.need(replies[0]["value"] == cases.resolve(event["expected_value"], handles),
                   "whole original planned public success value")
        if event.get("whole_owner_unchanged"):
            G.need(row["before"] == row["after"], "complete source identity at each readonly endpoint")
        checked.append(dict(index=event["index"], label=event["label"], request=row["request"],
                            response=row["response"], original_source_attempts=len(row["attempts"])))
    G.need({name: str(token) for name, token in handles.items()} == evidence["complete_actual_returned_public_handles"]
           and sum(row["original_source_attempts"] for row in checked) == 100,
           "all original dynamic public handles and source-only retry census")
    return dict(complete99_request_response_checks=checked, complete_public_frames=99,
                original_source_internal_attempts=100, source_handles_sent_to_native=False,
                source_growth_trials_sent_as_public_frames=False, native_executed=False, HIA_executed=False)


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
           "exact isolated CPython3.12 source-only gate")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("baseline", "producer-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    baseline, producer_root = args.baseline.resolve(strict=True), args.producer_root.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    value = G.source_inventory(reads)
    G.need({path.name for path in HERE.iterdir()} == set(value["local_inputs"]) | {"contract.json"},
           "whole new namespace contains exactly its admitted inputs")
    for relative, pin in value["original_stage_inputs"].items():
        G.need(reads.bind(baseline / relative, pin) == reads.bind(G.ROOT / relative, pin),
               "every whole original immutable reference and transport source")
    for relative, pin in value["producer_inputs"].items():
        reads.bind(producer_root / relative, pin)
    provenance = G.parse(reads.bind(HERE / "source-provenance.json", value["local_inputs"]["source-provenance.json"]))
    G.need(provenance["schema"] == "heptatorch.catstack99.complete-source-provenance.v1"
           and provenance["source"] == value["source"] and provenance["qualification"] == "HOLD",
           "entire fixed production derivation provenance")
    inverses = [replay_profile_derivation(row, reads.bind(HERE / row["file"], value["local_inputs"][row["file"]]))
                for row in provenance["whole_source_derivations"]]
    protected = []
    for row in provenance["protected_original_definitions"]:
        original = provenance["complete_original_sources"][row["original_file"]].encode("ascii")
        current = reads.bind(HERE / row["file"], value["local_inputs"][row["file"]])
        old, new = qualified(original), qualified(current)
        for name in row["names"]:
            G.need(old[name] == new[name], "whole unchanged original definition: " + row["file"] + ":" + name)
            protected.append(dict(file=row["file"], name=name, identity=G.identity(old[name])))
    for row in provenance["unchanged_entire_original_files"]:
        G.need(reads.bind(HERE / row["file"]) == provenance["complete_original_sources"][row["original_file"]].encode("ascii"),
               "entire unchanged original custody, binding, readonly cold reader or failure implementation")
    observer_raw = reads.bind(HERE / "observer.py")
    values = [node.value for node in ast.parse(observer_raw).body if isinstance(node, ast.Assign)
              and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id == "SOURCE_ABI"]
    G.need(len(values) == 1, "one complete original69 ABI map")
    abi = ast.literal_eval(values[0])
    canonical = json.dumps(abi, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    G.need(len(abi) == 69 and G.identity(canonical) == value["original69_ABI"],
           "every whole original69 allocation/geometry/storage/version source body retained")
    module_code = {}
    for name, pin in sorted(value["local_inputs"].items()):
        if not name.endswith(".py"):
            continue
        raw = reads.bind(HERE / name, pin)
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
        if name == "complete-cold-reader.py":
            module_code[name] = derived_cold_code(raw, producer_root, value["producer_inputs"], reads)
        else:
            module, _ = G.local(name)
            module_code[name] = G.verify_actual(module, HERE / name, pin)
    cases, _ = G.local("cases.py")
    fixture = cases.load()
    G.need(len(fixture["cases"]) == value["planned_population"]["recipes"] == 1,
           "one entire normal99 source-validated recipe")
    original, runner_code = G.load(baseline / G.RUNNER, "catstack99_original_runner_source_gate",
                                  value["original_stage_inputs"][G.RUNNER])
    protocol_code = G.verify_actual(original.wire, baseline / G.PROTOCOL,
                                   value["original_stage_inputs"][G.PROTOCOL],
                                   {"Session": (original.wire.transport.OwnerSession,)})
    owner_code = G.verify_actual(original.wire.transport, baseline / G.OWNER, value["original_stage_inputs"][G.OWNER])
    source_wire = source_wire_conformance(
        cases, original.wire,
        G.parse(reads.bind(HERE / "source-public-events.json", value["local_inputs"]["source-public-events.json"])),
        fixture["cases"][0])
    qualify, _ = G.local("qualify.py")
    original_controls = controls(qualify)
    origin = G.parse(reads.bind(HERE / "source-model-origin.json", value["local_inputs"]["source-model-origin.json"]))
    G.need(origin["whole_original_report"] == value["source_model_evidence"]["whole_report"]
           and origin["source_status"] == "PASS_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE"
           and origin["failed_stage"] is None and origin["error"] is None
           and origin["actual_complete_counts"] == dict(public_commands=99, entry_attempts=100,
                    complete_states=29, public_query_read_pairs=32, boundaries=9, returned_public_references=10),
           "fixed complete original source-model origin; no runtime conclusion transferred")
    result = dict(schema="heptatorch.catstack99.native-source-check.v1",
                  status="PASS_SOURCE_ONLY_NORMAL99_SHARED3434_INTERFACES", source=value["source"],
                  declared_recipes=1, planned_native_processes=2,
                  complete_static_plan=fixture["cases"][0]["plan"], plans_are_not_native_execution=True,
                  complete_source_inverses=inverses, complete_unchanged_original_definitions=protected,
                  complete_original69_ABI={name: G.identity(body.encode("ascii")) for name, body in abi.items()},
                  whole_current3434_ABI_checked_by_future_cold_binding=True,
                  complete_actual_module_code=module_code,
                  complete_actual_original_code=dict(runner=runner_code, protocol=protocol_code, owner=owner_code),
                  unchanged_original_source_controls=original_controls, complete_normal_source_wire_review=source_wire,
                  upstream_source_model_original_report_bound=True, source_model_whole_states_redecoded_here=False,
                  complete_source_reads=reads.unchanged(), HIA_executed=False, compiler_executed=False,
                  native_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    G.dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("schema", "status", "native_executed", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
