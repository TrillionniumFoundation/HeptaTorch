#!/usr/bin/env python3
"""Remove exactly two proven unreachable blocks after a whole regenerated direct-layout parent."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
ROOT = CURRENT.parents[1]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
CHANGED = ("tdl60011_contains", "tdl60011_descriptor_valid")
PARENT_FUNCTIONS = (2461, 2462, 2465, 2468)
ORIGINAL2461 = dict(bytes=7613085, sha256="78e70d3f0b61012d60907f804f0eb89edf9e35b926eebc6f83dd085bf947399f")
ORIGINAL_PATCH = CURRENT / "typed_triangle60011_direct_layout_v1/patch.py"
ORIGINAL_PATCH_ID = dict(bytes=38249, sha256="0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853")
FRAGMENTS = {
    "changes.hepta": dict(bytes=2140, sha256="11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"),
    "source-edits.json": dict(bytes=7653, sha256="550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"),
}


def need(ok, message):
    if not ok:
        raise ValueError("typed direct complete CFG source: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), "ordinary whole source")
    raw = path.read_bytes()
    after = path.stat()
    keys = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode")
    need(all(getattr(before, key) == getattr(after, key) for key in keys),
         "complete source stable across read")
    return raw


def original_module():
    raw = read(ORIGINAL_PATCH)
    need(identity(raw) == ORIGINAL_PATCH_ID, "entire unchanged original2461 source constructor")
    spec = importlib.util.spec_from_file_location("complete_frozen2461_before_CFG", ORIGINAL_PATCH)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(ORIGINAL_PATCH), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(ORIGINAL_PATCH) == raw, "unchanged complete original module after import")
    return module

def cfg(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines()
    header = re.fullmatch(r"fn ([A-Za-z_][A-Za-z_0-9]*)\(.*\) -> \(.*\) effects\(.*\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)", lines[0])
    need(header is not None, "complete original defined function header")
    entry, graph, order = header.group(2), {}, []
    current = None
    for line in lines[1:]:
        block = re.fullmatch(r"block ([A-Za-z_][A-Za-z_0-9]*)\(.*\)", line)
        if block:
            current = block.group(1)
            need(current not in graph, "unique original complete block")
            graph[current] = []
            order.append(current)
        elif line.startswith(("  jump ", "  branch ")):
            need(current is not None, "branch belongs to an actual block")
            targets = re.findall(r"([A-Za-z_][A-Za-z_0-9]*)\(", line)
            need(len(targets) == (1 if line.startswith("  jump ") else 2),
                 "all and only complete branch targets")
            graph[current].extend(targets)
    need(entry in graph and all(target in graph for edges in graph.values() for target in edges),
         "exact entry and every actual branch target exist")
    queue, reached = [entry], set()
    while queue:
        node = queue.pop()
        if node not in reached:
            reached.add(node)
            queue.extend(graph[node])
    return dict(entry=entry, blocks=len(order), reachable_blocks=len(reached),
                unreachable=[name for name in order if name not in reached])


def prepare():
    old = original_module()
    (inputs, capture, parser, ssa, audit, original_changed, original_added,
     originals, original_ledger, original_inverses, original_clones, framing) = old.prepare()
    capture(ORIGINAL_PATCH, ORIGINAL_PATCH_ID)
    need({path.name for path in HERE.iterdir() if path.is_file()} ==
         {"patch.py", "changes.hepta", "source-edits.json", "README.md"},
         "complete new four-file source package census")
    raws = {name:capture(HERE / name, pin) for name,pin in FRAGMENTS.items()}
    changes = parser.functions(raws["changes.hepta"])
    ledger = json.loads(raws["source-edits.json"])
    need(tuple(changes) == CHANGED and raws["changes.hepta"] == b"".join(changes.values())
         and ledger["schema"] == "heptatorch.typed-triangle-direct-CFG.source-edits.v1"
         and ledger["changed_functions"] == list(CHANGED)
         and ledger["added_functions"] == ledger["removed_functions"] == []
         and ledger["same_function_count"] is True
         and ledger["exact_original2461_source"] == ORIGINAL2461
         and ledger["current_native_scope"] == dict(path="changes.hepta", **FRAGMENTS["changes.hepta"]),
         "entire two-body replacement roster and exact original source boundary")
    original_kernel = capture(CURRENT / "typed_triangle60011_direct_layout_v1/kernels.hepta")
    need(ledger["original_native_scope"] == dict(
         path="tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta",
         **identity(original_kernel))
         and tuple(row["name"] for row in ledger["complete_function_inverses"]) == CHANGED,
         "whole immutable old21-function source and one complete inverse per changed body")
    before30 = {**original_changed, **original_added}
    after30 = {name:changes.get(name, body) for name,body in before30.items()}
    before_cfg = {name:cfg(body) for name,body in before30.items()}
    need(len(before30) == len(after30) == 30
         and {name:row["unreachable"] for name,row in before_cfg.items() if row["unreachable"]} ==
             {name:["zero"] for name in CHANGED},
         "the complete old9+21 population has exactly the two actual unreachable blocks")
    inverses = {}
    for row in ledger["complete_function_inverses"]:
        name = row["name"]
        before, after, edit = original_added[name], changes[name], row["edit"]
        dead = edit["before"].encode()
        ending = edit["after"].encode()
        need(row["whole_function_inverse"] and row["all_reachable_bytes_unchanged"]
             and row["removed_block"] == "zero"
             and identity(before) == row["before"] and identity(after) == row["after"]
             and row["before_complete_utf8"].encode() == before
             and row["after_complete_utf8"].encode() == after
             and edit["count"] == 1 and ending == b"end\n"
             and dead.startswith(b"block zero()\n") and dead.endswith(ending)
             and before.count(dead) == 1 and before.endswith(dead)
             and after.count(ending) == 1 and after.endswith(ending)
             and before.replace(dead, ending, 1) == after
             and after.replace(ending, dead, 1) == before
             and before[:-len(dead)] == after[:-len(ending)]
             and parser.abi(before) == parser.abi(after)
             and parser.direct(before) == parser.direct(after),
             "whole function and all reachable instruction bytes recover through exact terminal block deletion")
        old_cfg, new_cfg = cfg(before), cfg(after)
        need(old_cfg["unreachable"] == ["zero"] and not new_cfg["unreachable"]
             and old_cfg["reachable_blocks"] == new_cfg["reachable_blocks"]
             and old_cfg["blocks"] == new_cfg["blocks"] + 1,
             "one and only one unreachable block removed without changing the actual control-flow domain")
        ssa.check_ssa(name, after)
        inverses[name] = dict(before=identity(before), after=identity(after),
            full_original_inverse=True, full_reachable_bytes_unchanged=True,
            original_CFG=old_cfg, current_CFG=new_cfg)
    after_cfg = {name:cfg(body) for name,body in after30.items()}
    need(all(not row["unreachable"] for row in after_cfg.values())
         and all(before30[name] == after30[name] for name in before30 if name not in CHANGED),
         "all30 complete resulting definitions are reachable; all28 other bodies unchanged")
    capture(HERE / "patch.py")
    capture(HERE / "README.md")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    proof = dict(status="PASS_COMPLETE_DIRECT_CFG_SOURCE_AND_ORIGINAL30_INVERSES",
        source_only=True, whole_original2461_constructor=ORIGINAL_PATCH_ID,
        original_function_inverses=original_inverses, original_function_clones=original_clones,
        original_source_framing=framing, original30_CFG=before_cfg, current30_CFG=after_cfg,
        changed_functions=list(CHANGED), added_functions=[], complete_function_inverses=inverses,
        complete_inputs=inputs, native_compiler_executed=False, runtime_qualified=False)
    return old, inputs, capture, parser, ssa, audit, changes, ledger, proof


def check_sources():
    return prepare()[-1]


def apply(parent, whole_parent_identity, expected_functions):
    """The receiver must regenerate its complete declared parent before this local exact patch."""
    need(type(parent) is bytes and type(whole_parent_identity) is dict
         and set(whole_parent_identity) == {"bytes", "sha256"}
         and type(whole_parent_identity["bytes"]) is int
         and whole_parent_identity["bytes"] > 0
         and isinstance(whole_parent_identity["sha256"], str)
         and re.fullmatch(r"[0-9a-f]{64}", whole_parent_identity["sha256"])
         and type(expected_functions) is int and expected_functions in PARENT_FUNCTIONS
         and identity(parent) == whole_parent_identity,
         "one explicit whole regenerated receiving image, with no wildcard count or partial body admission")
    if expected_functions == 2461:
        need(whole_parent_identity == ORIGINAL2461, "exact actual frozen2461 source required")
    old, inputs, capture, parser, ssa, audit, changes, ledger, source_proof = prepare()
    before = parser.functions(parent)
    need(len(before) == expected_functions and HEADER + b"".join(before.values()) == parent
         and all(identity(before[name]) == row["before"]
                 for name,row in ((r["name"], r) for r in ledger["complete_function_inverses"])),
         "every actual ordered parent byte and both whole frozen replacement bodies")
    before_cfg = {name:cfg(body) for name,body in before.items()}
    need({name:row["unreachable"] for name,row in before_cfg.items() if row["unreachable"]} ==
         {name:["zero"] for name in CHANGED}, "the complete receiving image has exactly these two CFG defects")
    after = {name:changes.get(name,body) for name,body in before.items()}
    candidate = HEADER + b"".join(after.values())
    need(parser.functions(candidate) == after and list(after) == list(before)
         and len(after) == expected_functions
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(before[name] == after[name] for name in before if name not in CHANGED),
         "zero added or deleted functions; every unrelated complete parent body preserved byte for byte")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        edit = row["edit"]
        restored[row["name"]] = restored[row["name"]].replace(
            edit["after"].encode(), edit["before"].encode(), 1)
        need(restored[row["name"]] == before[row["name"]], "whole actual function inverse")
    inverse = HEADER + b"".join(restored.values())
    need(inverse == parent and identity(inverse) == whole_parent_identity,
         "the whole actual parent is recovered in original order including both original invalid blocks")
    after_cfg = {}
    for name, body in after.items():
        ssa.check_ssa(name, body)
        after_cfg[name] = cfg(body)
        need(not after_cfg[name]["unreachable"], "every block reachable in the complete final source: " + name)
        need(parser.abi(body) == parser.abi(before[name]), "entire native callable ABI unchanged")
    need(parser.external(after) == parser.external(before)
         and {name:parser.direct(body) for name,body in after.items()} ==
             {name:parser.direct(body) for name,body in before.items()},
         "no external dependency or direct native call changes anywhere in the complete image")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    calls = audit.audit(after, audit.functions(rng))
    owners = old.owner_support(before, after,
        capture(CURRENT / "integrated_is_set_to1317_v1/owners.hepta"), parser)
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete sources stable through entire receiving patch")
    proof = dict(schema="heptatorch.typed-triangle-direct-CFG.source.v1",
        status="PASS_EXACT_TWO_DEAD_BLOCKS_AND_WHOLE_PARENT_INVERSE",
        parent_functions=expected_functions, functions=expected_functions,
        parent=whole_parent_identity, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        changed_parent_functions=list(CHANGED), added_functions=[], removed_functions=[],
        unchanged_parent_functions=expected_functions - 2,
        complete_function_inverses=source_proof["complete_function_inverses"],
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        complete_regenerated_parent_admission_is_receiving_constructor_responsibility=True,
        original_full_source_CFG=before_cfg, current_full_source_CFG=after_cfg,
        every_current_block_reachable=True,
        all_reachable_instruction_bytes_and_callable_ABIs_unchanged=True,
        entire_call_graph_unchanged=True, complete_native_call_audit=calls,
        complete_Owner_support=owners, complete_source_preflight=source_proof,
        complete_inputs=inputs, original_frozen2461_source_modified=False,
        original_failed_run_reclassified=False,
        numerical_and_lifetime_semantics_changed=False,
        original_numerical_and_resource_predicates_changed=False,
        source_only=True, native_built=False, native_executed=False,
        old_build_or_numerical_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--source-sha256")
    parser.add_argument("--functions", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "unoptimized source verification")
    need(not args.output.exists(), "fresh source-proof destination")
    args.output.mkdir(parents=True)
    if args.check_only:
        need(args.source is None and args.source_sha256 is None and args.functions is None,
             "source-only preflight does not pretend to bind a complete image")
        proof = check_sources()
    else:
        need(args.source is not None and args.source_sha256 is not None and args.functions is not None,
             "complete parent source, exact hash and explicit function census required")
        raw = read(args.source)
        need(identity(raw)["sha256"] == args.source_sha256, "entire actual parent source hash")
        candidate, proof = apply(raw, identity(raw), args.functions)
        need(read(args.source) == raw, "actual parent unchanged throughout source derivation")
        (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key:proof[key] for key in ("status", "source_only", "runtime_qualified")},
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
