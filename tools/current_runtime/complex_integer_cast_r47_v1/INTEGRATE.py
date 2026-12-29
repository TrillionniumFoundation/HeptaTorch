#!/usr/bin/env python3
"""Admit validated tracked Complex32-to-integer copies in a fresh complete110 assembly.

Original full source, physical owners, clients, limits, SSA and CFG controls are
read in full. This does not alter earlier endpoints or declare semantic closure.
The single edited HIA function and its provider import have complete inverses.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import resource
import signal
import time
import traceback
import types
import zlib

PARENT_SHA = "92dc75644bf19746563a2ea2dc49db66f9481c3e7cbd99cb5f0ca4b64f2d5cc1"
PREFIX = "tools/current_runtime/source/"
GROUPS = {"source82": ("source82", 82), "client14": ("client14", 14),
          "canonical_client14": ("canonical-client14", 14)}
GUARD_PINS = {
    "NATIVE_SSA_CAPACITY_GUARD.py": (3996, "20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"),
    "SSA_CHECK.original.py": (3762, "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"),
    "SSA_DECLARATION_UNIQUENESS.py": (6089, "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"),
    "SSA_PROFILE.json": (12361, "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"),
    "CFG_EQUIVALENCE.py": (7827, "ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd"),
    "SPEC.original.json": (11315, "ec184a9e3a08c9e69594e1dafee19e70ff5cc9ec6edb8fa0beab7c2ea1756e74"),
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def read(row):
    path = Path(row["path"])
    need(path.is_file() and not path.is_symlink(), "regular input: " + str(path))
    raw = path.read_bytes()
    need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "complete pin: " + str(path))
    return raw


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete output readback")
    return {"path": str(path), **pin(raw)}


def module(name, raw, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, result.__file__, "exec"), result.__dict__)
    return result


def replacement(body, before, after):
    a, b = before.encode(), after.encode()
    need(body.count(a) == 1, "unique complete edit: " + before[:80])
    offset = body.index(a)
    changed = body[:offset] + b + body[offset + len(a):]
    need(changed[offset:offset + len(b)] == b
         and changed[:offset] + a + changed[offset + len(b):] == body, "complete inverse")
    return changed


def native_edits(definitions):
    name = "cast_public_to_copy_r48_v1"
    before = definitions[name]
    need(pin(before) == {"bytes": 12171, "sha256": "1d9cc98107f3fe5ba336b4c896d455b10331236626cf70e42421d2f8c82f2827"}, "exact complete original public cast body")
    row = {"path": str(Path(__file__).with_name("AFTER.hepta")), "bytes": 13523,
           "sha256": "a5f6e8c90ee6d64d6ed4d1c71f1abf3b4a97febb1c178028e0807f36ff433801"}
    return {name: read(row)}





def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-index", required=True, type=Path)
    parser.add_argument("--source-index-sha256", default=PARENT_SHA)
    parser.add_argument("--guards", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(180)
    started = time.monotonic()
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    phase = "whole110 input"
    inputs = {}
    try:
        index_raw = args.source_index.read_bytes()
        need(pin(index_raw)["sha256"] == args.source_index_sha256, "immutable selected parent endpoint")
        original = json.loads(index_raw)
        groups = {}
        for group, (_, count) in GROUPS.items():
            need(len(original[group]) == count, "exact group population")
            groups[group] = {}
            for name, row in original[group].items():
                groups[group][name] = read(row)
                inputs[row["path"]] = pin(groups[group][name])
        bpath = original["source82"]["tools/current_runtime/build.py"]["path"]
        B = module("original_c32_builder", groups["source82"]["tools/current_runtime/build.py"], bpath)
        need(len(B.LIMITS) == 14 and B.LIMITS == original["limits"], "same original14")
        manifest = json.loads(groups["source82"][PREFIX + "manifest.json"])
        runtime_name = PREFIX + manifest["runtime"]["path"]
        old_parsed = B.parse_source(groups["source82"][runtime_name])
        need(all(old_parsed[k] == original[k] for k in ("functions", "blocks", "instructions")), "exact indexed parent counts")
        phase = "whole native and client route edits"
        replacements = native_edits(old_parsed["definitions"])
        newgroups = {g: dict(rows) for g, rows in groups.items()}
        inverse = {"native_functions": {}, "client_methods": {}}
        for function, after in replacements.items():
            before = old_parsed["definitions"][function]
            owners = []
            for entry in manifest["units"]:
                name = PREFIX + entry["path"]
                if before in groups["source82"][name]:
                    need(B.parse_source(groups["source82"][name], unit=True)["definitions"].get(function) == before, "whole original owner")
                    owners.append(name)
            need(len(owners) == 1, "one physical owner for " + function)
            for name in [runtime_name] + owners:
                newgroups["source82"][name] = replacement(newgroups["source82"][name], before.decode(), after.decode())
            inverse["native_functions"][function] = {"before": pin(before), "after": pin(after), "whole_before_utf8": before.decode(), "whole_after_utf8": after.decode(), "physical_owners": owners}
        function = "cast_public_to_copy_r48_v1"
        owner = inverse["native_functions"][function]["physical_owners"][0]
        anchor = b'fn to_copy_tensor(v0:mutbuf,v1:u64,v2:u64,v3:u64) -> (u64) effects(read,write,trap) external()\n'
        addition = b'fn half_copy_tensor(v0:mutbuf,v1:u64,v2:u64,v3:u64) -> (u64) effects(read,write,trap) external()\n'
        need(newgroups["source82"][owner].count(anchor) == 1 and addition not in newgroups["source82"][owner], "one new transitive provider import")
        newgroups["source82"][owner] = newgroups["source82"][owner].replace(anchor, anchor + addition)
        restored = newgroups["source82"][owner].replace(replacements[function], old_parsed["definitions"][function]).replace(addition, b"")
        need(restored == groups["source82"][owner], "entire physical owner inverse")
        inverse["unit_imports"] = {owner: {"inserted_utf8": addition.decode(), "anchor_utf8": anchor.decode(), "whole_inverse_equal": True}}
        need(all(newgroups[g] == groups[g] for g in ("client14", "canonical_client14")), "all28 client files unchanged")
        runtime = newgroups["source82"][runtime_name]
        parsed = B.parse_source(runtime)
        need(parsed["signatures"] == old_parsed["signatures"], "all aggregate ABIs unchanged")
        need({n for n in parsed["definitions"] if parsed["definitions"][n] != old_parsed["definitions"][n]} == set(replacements), "one complete public cast function change")
        manifest["name"] = "complex_integer_cast_r47_v1"
        manifest["runtime"] = {**manifest["runtime"], "sha256": pin(runtime)["sha256"], **{k: parsed[k] for k in ("functions", "blocks", "instructions")}}
        for entry in manifest["units"]:
            entry["sha256"] = pin(newgroups["source82"][PREFIX + entry["path"]])["sha256"]
        newgroups["source82"][PREFIX + "manifest.json"] = enc(manifest)
        index = {**original, "schema": "r47.complex-integer-cast.index.v1",
                 "parent_index": {"path": str(args.source_index), **pin(index_raw)},
                 "compiler": None, "native": None, "full_SOURCE_admission": None,
                 "actual_structure": True, "actual_source": False, "actual_model": None, "actual_cold": None, "actual_native": None,
                 "limits": B.LIMITS, **{k: parsed[k] for k in ("functions", "blocks", "instructions")}}
        changes = []
        for group, (directory, _) in GROUPS.items():
            index[group] = {}
            for name, raw in newgroups[group].items():
                need(not Path(name).is_absolute() and ".." not in Path(name).parts, "safe member path")
                index[group][name] = put(out / "candidate" / directory / name, raw)
                if name.endswith(".py"):
                    ast.parse(raw, filename=name)
                if raw != groups[group][name]:
                    changes.append({"group": group, "name": name, "before": pin(groups[group][name]), "after": pin(raw)})
        source_root = out / "candidate" / "source82" / PREFIX
        runtime, units, summary = B.check_sources(manifest, source_root,
             lambda p, sha: read({"path": str(p), "bytes": p.stat().st_size, "sha256": sha}))
        index["external_calls"] = sum(sum(t.decode() in u["imports"] for t in B.CALL.findall(body)) for _, _, u in units for body in u["definitions"].values())
        index["external_calls_definition"] = "all64 imported call occurrences, including both support units"
        phase = "complete original SSA declaration CFG guards"
        guards = {}
        for name, (size, sha) in GUARD_PINS.items():
            row = {"path": str(args.guards / name), "bytes": size, "sha256": sha}
            guards[name] = read(row)
            inputs[row["path"]] = pin(guards[name])
        SG = module("original_ssa_capacity", guards["NATIVE_SSA_CAPACITY_GUARD.py"], args.guards / "NATIVE_SSA_CAPACITY_GUARD.py")
        DU = module("original_unique_declarations", guards["SSA_DECLARATION_UNIQUENESS.py"], args.guards / "SSA_DECLARATION_UNIQUENESS.py")
        CFG = module("original_complete_cfg", guards["CFG_EQUIVALENCE.py"], args.guards / "CFG_EQUIVALENCE.py")
        negative_decl = DU.negative_controls()
        negative_cfg = CFG.negative_controls(json.loads(guards["SPEC.original.json"]))
        ssa = SG.verify(B, runtime, units, guards["SSA_CHECK.original.py"], guards["SSA_PROFILE.json"])
        declarations = DU.scan(B, runtime, units)
        cfg = CFG.all_cfg(B, runtime, units)
        proof_raw = enc(dict(ssa=ssa, declarations=declarations, cfg=cfg, negative_declarations=negative_decl, negative_cfg=negative_cfg))
        proof = put(out / "COMPLETE_ORIGINAL_STRUCTURE_PROOF.json.zlib", zlib.compress(proof_raw, 1))
        need(zlib.decompress(Path(proof["path"]).read_bytes()) == proof_raw, "complete structure proof readback")
        need(ssa["status"] == "PASS_ORIGINAL_NATIVE_SSA_CAPACITY" and ssa["maximum_highest_slot"] <= 2047, "original SSA capacity")
        need(declarations["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "whole declarations")
        need(cfg["status"] == "PASS_ALL_NATIVE_CFG_REACHABILITY", "all original CFGs")
        need(all(x["aggregate_functions"] == parsed["functions"] and x["unit_function_instances"] == sum(unit["functions"] for _, _, unit in units) for x in (ssa, declarations, cfg)), "complete aggregate and all64 function populations")
        inverse_pin = put(out / "WHOLE_ROUTES_INVERSE.json.zlib", zlib.compress(enc(inverse), 1))
        target = put(out / "STATIC_SOURCE_INDEX.json", enc(index))
        for group in GROUPS:
            for name, row in original[group].items():
                need(read(row) == groups[group][name], "parent final readback")
                need(read(index[group][name]) == newgroups[group][name], "fresh final readback")
        report = {"status": "PASS_COMPLEX_INTEGER_CAST_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY",
                  "source_index": target, "parent_index": index["parent_index"], "summary": summary,
                  "limits": B.LIMITS, "changed_members": changes, "changed_native_functions": sorted(replacements),
                  "structure_proof": {"compressed": proof, "decoded": pin(proof_raw)}, "whole_routes_inverse": inverse_pin,
                  "maximum_ssa_slot": ssa["maximum_highest_slot"], "original_guard_inputs": inputs,
                  "all110_input_output_readback": True, "full_SOURCE_admission": None,
                  "compiler_executed": False, "native_executed": False, "elapsed_seconds": time.monotonic() - started}
        report_pin = put(out / "REPORT.json", enc(report))
        print(json.dumps({k: report[k] for k in ("status", "source_index", "maximum_ssa_slot", "changed_native_functions", "elapsed_seconds")} | {"report": report_pin}, sort_keys=True), flush=True)
    except BaseException as error:
        put(out / "FAILURE.json", enc({"phase": phase, "type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc(), "inputs": inputs}))
        raise


if __name__ == "__main__":
    main()
