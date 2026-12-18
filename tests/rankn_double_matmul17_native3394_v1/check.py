#!/usr/bin/env python3
"""Complete current3394 original17 source admission; no compiler, native, HIA or Torch execution."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "1f8fd0f43c85a3174098332a710cb0099df2d55fcc0ddbff60c52952d7781d90"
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
    origin = producer_root / "tools/current_runtime/rankn_f32_leaf_fill_native3394_v1/cold.py"
    row = G.parse(reads.bind(HERE / "cold-reader-edits.json"))
    original = reads.bind(origin, producer_inputs[origin.relative_to(producer_root).as_posix()])
    normalized = dict(original=row["original"], current=row["current"],
                      edits=[dict(at=e["at"], before=e["before"], after=e["after"],
                                  original=e["before_source"], current=e["after_source"]) for e in row["edits"]])
    replay_derivation(dict(file="complete-cold-reader.py", complete_original=original.decode("ascii"), ledger=normalized), raw)
    module = types.ModuleType("native17_source_only_complete_cold_reader")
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
           "entire ordinary local application namespace without hidden code")
    for relative, pin in value["original_stage_inputs"].items():
        G.need(reads.bind(baseline / relative, pin) == reads.bind(G.ROOT / relative, pin),
               "every full original immutable reference and transport source")
    for relative, pin in value["producer_inputs"].items():
        reads.bind(producer_root / relative, pin)
    provenance = G.parse(reads.bind(HERE / "source-provenance.json"))
    G.need(provenance["schema"] == "heptatorch.rankn-double-matmul17.complete-source-provenance.v1"
           and provenance["source"] == value["source"]
           and provenance["qualification"] == "HOLD", "complete fixed source provenance")
    inverses = [replay_derivation(row, reads.bind(HERE / row["file"], value["local_inputs"][row["file"]]))
                for row in provenance["whole_source_derivations"]]
    protected = []
    for row in provenance["protected_original_definitions"]:
        original = provenance["complete_original_native_sources"][row["original_file"]].encode("ascii")
        current = reads.bind(HERE / row["file"], value["local_inputs"][row["file"]])
        old, new = qualified(original), qualified(current)
        for name in row["names"]:
            G.need(old[name] == new[name], "whole unchanged original definition: " + row["file"] + ":" + name)
            protected.append(dict(file=row["file"], name=name, identity=G.identity(old[name])))
    for name in provenance["unchanged_entire_original_files"]:
        G.need(reads.bind(HERE / name) == provenance["complete_original_native_sources"][name].encode("ascii"),
               "whole original failure or archival implementation")
    observer_raw = reads.bind(HERE / "observer.py")
    values = [node.value for node in ast.parse(observer_raw).body if isinstance(node, ast.Assign)
              and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id == "SOURCE_ABI"]
    G.need(len(values) == 1, "entire unique original69 source ABI map")
    abi = ast.literal_eval(values[0])
    canonical = json.dumps(abi, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    G.need(abi == provenance["complete_original69_ABI"] and G.identity(canonical) == value["original69_ABI"],
           "every original owner/geometry/storage/version ABI body is preserved, not a widened whitelist")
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
    plan, _ = G.local("plan.py")
    fixture = cases.load()
    G.need(fixture["native_target"] == value["source"]
           and fixture["source_case_constructor"]["packet"] == provenance["source_case_packet"]["blob"]
           and fixture["source_case_constructor"]["original_runner"] ==
           G.identity(provenance["complete_source_model_runner"].encode("ascii")),
           "whole original17 public source constructor provenance; no historical qualification transfer")
    G.need(len(fixture["cases"]) == len(provenance["original17_cases"])
           == len(provenance["original17_reference_results"]) == 17, "entire original17 literal population")
    plans = []
    for index, item in enumerate(fixture["cases"]):
        original = provenance["original17_cases"][index]
        reference = provenance["original17_reference_results"][index]
        G.need(item["recipe"] == original and item["reference"] == reference["reference"]
               and item["recipe"]["name"] == reference["name"], "all unchanged literal shapes, physical bits and independent references")
        derived = plan.plan(item["recipe"], index)
        G.need(derived == item["plan"], "every original public event and tensor observation in exact order")
        G.need(all(row["opcode"] != 93 for row in derived["complete_noninitial_event_templates"]),
               "no active nonleaf retention setter in the original no-retain population")
        plans.append(derived)
    totals = {key: sum(row[key] for row in plans)
              for key in ("public_frames", "public_commands", "refusals", "owner_observations", "tensors")}
    G.need(totals == dict(public_frames=1544, public_commands=1527, refusals=202,
                         owner_observations=1948, tensors=331)
           and totals == value["planned_population"]["per_cold"], "complete original path census, source planning only")
    G.need(fixture["cases"][15]["recipe"]["forward_refusal"]["error"] == 7,
           "original third-layer status7 is never rewritten to accept an observed status9")
    original, runner_code = G.load(baseline / G.RUNNER, "native17_original_runner_source_gate",
                                  value["original_stage_inputs"][G.RUNNER])
    protocol_code = G.verify_actual(original.wire, baseline / G.PROTOCOL,
                                   value["original_stage_inputs"][G.PROTOCOL],
                                   {"Session": (original.wire.transport.OwnerSession,)})
    owner_code = G.verify_actual(original.wire.transport, baseline / G.OWNER,
                                value["original_stage_inputs"][G.OWNER])
    qualify, _ = G.local("qualify.py")
    bounded_controls = controls(qualify)
    result = dict(schema="heptatorch.rankn-double-matmul17.native-source-check.v1",
                  status="PASS_COMPLETE_ORIGINAL17_APPLICATION_SOURCE_ONLY",
                  source=value["source"], original_recipes=17,
                  planned_native_processes=34, complete_static_plans=plans, per_cold_planned_totals=totals,
                  plans_are_not_native_execution=True, complete_source_inverses=inverses,
                  complete_unchanged_original_definitions=protected,
                  complete_original69_ABI={name: G.identity(body.encode("ascii")) for name, body in abi.items()},
                  whole_current3394_ABI_checked_only_by_future_cold_binding=True,
                  complete_actual_module_code=module_code,
                  complete_actual_original_code=dict(runner=runner_code, protocol=protocol_code, owner=owner_code),
                  unchanged_original_source_controls=bounded_controls,
                  complete_source_reads=reads.unchanged(), HIA_executed=False,
                  compiler_executed=False, native_executed=False, Torch_executed=False,
                  runtime_qualified=False, qualification="HOLD")
    G.dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("schema", "status", "native_executed", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
