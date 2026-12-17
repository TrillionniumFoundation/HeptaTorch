#!/usr/bin/env python3
"""Complete physical source admission and bounded transport/comparison rejection controls."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "ba85b7dd3769b5b4ea1b6057149e5b41e248010646243a85d5c57a528e9c9873"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import ast
import copy
import json
import struct


def positions(raw, part):
    result, at = [], 0
    while True:
        at = raw.find(part, at)
        if at < 0:
            return result
        result.append(at)
        at += len(part)


def invert(original, current, edits):
    forward = original
    for edit in edits:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(G.identity(forward) == edit["input"] and positions(forward, before) == edit["positions_before"]
               and len(edit["positions_before"]) == edit["count"], "whole original source edit and all occurrence positions")
        forward = forward.replace(before, after)
        G.need(G.identity(forward) == edit["output"] and positions(forward, after) == edit["positions_after"],
               "whole current source edit and all occurrence positions")
    G.need(forward == current, "entire exact original-to-current source reconstruction")
    global_inverse = current
    positional_inverse = current
    for edit in reversed(edits):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(positions(global_inverse, after) == edit["positions_after"], "whole inverse unique receiving contexts")
        global_inverse = global_inverse.replace(after, before)
        for offset in reversed(edit["positions_after"]):
            G.need(positional_inverse[offset:offset + len(after)] == after, "full positional inverse source bytes")
            positional_inverse = positional_inverse[:offset] + before + positional_inverse[offset + len(after):]
        G.need(G.identity(global_inverse) == G.identity(positional_inverse) == edit["input"],
               "independent global and positional entire source inverses")
    G.need(global_inverse == positional_inverse == original, "entire original source restored twice")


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


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    baseline = args.baseline.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    value = G.contract()
    reads = G.Reads()
    G.need({path.name for path in HERE.iterdir()} == set(value["local_inputs"]) | {"contract.json"},
           "entire current physical application namespace")
    for name, fact in value["local_inputs"].items():
        reads.bind(HERE / name, fact)
    reads.bind(HERE / "contract.json")
    for relative, fact in value["original_stage_inputs"].items():
        reads.bind(baseline / relative, fact)
    for relative, fact in value["producer_inputs"].items():
        reads.bind(G.ROOT / relative, fact)
    provenance = G.parse(reads.bind(HERE / "source-provenance.json"))
    G.need(provenance["schema"] == "heptatorch.current-f32-small-reduce.native-source-provenance.v1",
           "complete explicit source provenance")
    for row in provenance["original_complete_bodies"]:
        original = reads.bind(baseline / row["origin"], row["original_file"])
        body = row["complete_body"].encode("ascii")
        current = reads.bind(HERE / row["receiving_file"])
        G.need(G.identity(body) == row["identity"] and original.count(body) == current.count(body) == 1
               and qualified(original)[row["definition"]].rstrip(b"\n") == body.rstrip(b"\n")
               == qualified(current)[row["definition"]].rstrip(b"\n"),
               "whole original protected body remains in its exact AST definition")
    for row in provenance["whole_source_derivations"]:
        original, current = row["original_text"].encode("ascii"), row["current_text"].encode("ascii")
        G.need(G.identity(original) == row["original"] and G.identity(current) == row["current"]
               and current == reads.bind(HERE / row["receiving_file"]), "whole source derivation identity")
        if "origin" in row:
            G.need(original == reads.bind(G.ROOT / row["origin"]), "entire physical original source producer")
        invert(original, current, row["edits"])
    for relative, row in provenance["complete_original_native_interfaces"].items():
        G.need(row["complete_source"].encode("ascii") ==
               reads.bind(baseline / relative, {key: row[key] for key in ("bytes", "sha256")}),
               "entire immutable original execution/interface source")
    module_code = {}
    for name in sorted(value["local_inputs"]):
        if name.endswith(".py"):
            module, proof = G.load(HERE / name, "smallreduce_preflight_" + name.replace(".", "_"), value["local_inputs"][name])
            module_code[name] = proof
    fixture = G.parse(reads.bind(HERE / "fixtures.json"))
    cases, _ = G.local("cases.py")
    G.need(fixture["cases"] == provenance["original_thirteen_recipes"] and len(fixture["cases"]) == 13
           and sum(cases.command_count(item["recipe"]) for item in fixture["cases"]) == 103
           and 2 * (103 + 13) == 232 and 232 + 2 * 6 == 244,
           "all original thirteen recipes and exact complete native/Owner populations")
    G.need(sum(bool(item["selected"]) for item in fixture["cases"]) == 5
           and [item["recipe"]["expected_status"] for item in fixture["cases"] if "refusal" in item["recipe"]] == [2, 7, 4],
           "original finite domain and unchanged protocol refusal statuses")
    original, runner_code = G.load(baseline / G.RUNNER, "smallreduce_preflight_original_runner",
                                   value["original_stage_inputs"][G.RUNNER])
    protocol_code = G.verify_actual(original.wire, baseline / G.PROTOCOL,
                                   value["original_stage_inputs"][G.PROTOCOL],
                                   {"Session": (original.wire.transport.OwnerSession,)})
    owner_code = G.verify_actual(original.wire.transport, baseline / G.OWNER, value["original_stage_inputs"][G.OWNER])
    qualify, _ = G.local("qualify.py")
    bounded_controls = controls(qualify)
    result = dict(schema="heptatorch.current-f32-small-reduce.native-source-check.v1",
                  status="PASS_COMPLETE_NATIVE_REFERENCE_SOURCE_ONLY",
                  original_recipe_count=13, planned_native_processes=26,
                  complete_source_inverses=len(provenance["whole_source_derivations"]),
                  complete_protected_bodies=len(provenance["original_complete_bodies"]),
                  complete_actual_module_code=module_code,
                  complete_actual_original_code=dict(runner=runner_code, protocol=protocol_code, owner=owner_code),
                  controls=bounded_controls, complete_source_reads=reads.unchanged(),
                  native_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    G.dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("schema", "status", "native_executed", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
