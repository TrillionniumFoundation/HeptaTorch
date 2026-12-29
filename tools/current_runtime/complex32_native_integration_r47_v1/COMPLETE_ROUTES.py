#!/usr/bin/env python3
"""Complete selected C32 native routes in a fresh complete110 assembly.

Original full source, physical owners, clients, limits, SSA and CFG controls are
read in full. This does not alter earlier endpoints or declare semantic closure.
Every edited function and client method has a complete reversible record.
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

PARENT_SHA = "369d7e2c4c1641264854077b8838dfec620329b9f7b0eac736ba9a923670ae83"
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
    edits = {}
    def edit(name, before, after):
        edits[name] = replacement(edits.get(name, definitions[name]), before, after)

    edit("capacity_graph_classification_shared_r46_v1",
         "  cxg_complex_inline:bool = bool.and(cad_class_complex,half_gcl_inline)\n",
         "  cxg_complex_type:bool = call(gcl_dtype) {\"function\":\"normalization_cast_complex_type_r47_v1\"}\n"
         "  cxg_complex_inline:bool = bool.and(cxg_complex_type,half_gcl_inline)\n")
    edit("native_f32_owned_graph_query_r46_v1",
         "  hg_five:u64 = const() {\"value\":5}\n"
         "  hg_six:u64 = const() {\"value\":8}\n"
         "  hg_f16:bool = compare.ge(sg_tmp_66,hg_five)\n"
         "  hg_bf16:bool = compare.le(sg_tmp_66,hg_six)\n"
         "  hg_half:bool = bool.and(hg_f16,hg_bf16)\n",
         "  hg_half:bool = call(sg_fields_s,sg_fields_node,sg_tmp_60,sg_tmp_66,sg_tmp_63) {\"function\":\"native_half_complex_owned_graph_type_admit_r47_v1\"}\n")
    edit("native_f32_owned_graph_query_r46_v1",
         "  ag_half:bool = bool.and(ag_f16,ag_bf16)\n",
         "  ag_previous:bool = bool.and(ag_f16,ag_bf16)\n"
         "  ag_thirteen:u64 = const() {\"value\":13}\n"
         "  ag_complex32:bool = compare.eq(ax_tmp_12,ag_thirteen)\n"
         "  ag_half:bool = bool.or(ag_previous,ag_complex32)\n")
    edit("to_tensor",
         "  cft_complex:bool = bool.and(cft_low,cft_high)\n",
         "  cft_previous:bool = bool.and(cft_low,cft_high)\n"
         "  cft_thirteen:u64 = const() {\"value\":13}\n"
         "  cft_complex32:bool = compare.eq(cft_dtype,cft_thirteen)\n"
         "  cft_complex:bool = bool.or(cft_previous,cft_complex32)\n")
    edit("to_tensor",
         "  cfs_target_supported:bool = bool.or(cfs_real,cfs_reduced)\n",
         "  cfs_previous_supported:bool = bool.or(cfs_real,cfs_reduced)\n"
         "  cfs_thirteen:u64 = const() {\"value\":13}\n"
         "  cfs_complex32:bool = compare.eq(cfs_target,cfs_thirteen)\n"
         "  cfs_target_supported:bool = bool.or(cfs_previous_supported,cfs_complex32)\n")
    edit("normalization_cast_layout_valid_r46_v1",
         "  ccformat_type:bool = bool.or(cchalf,cccomplex)\n",
         "  ccprevious_type:bool = bool.or(cchalf,cccomplex)\n"
         "  ccthirteen:u64 = const() {\"value\":13}\n"
         "  ccc32:bool = compare.eq(ccdtype,ccthirteen)\n"
         "  ccformat_type:bool = bool.or(ccprevious_type,ccc32)\n")
    edit("cast_public_to_copy_r48_v1",
         "  fp8_public_previous:bool = bool.or(complex49_previous_pair,complex49_tracked)\n",
         "  cx32_public_pair:bool = bool.and(cx32_public_source,complex49_target)\n"
         "  cx32_public_admitted:bool = bool.or(complex49_tracked,cx32_public_pair)\n"
         "  fp8_public_previous:bool = bool.or(complex49_previous_pair,cx32_public_admitted)\n")
    edit("native_f32_nograd_fill_admit_v1",
         "  cf_c:bool = bool.and(cf_b,cf_cast)\n"
         "  cf_selected:bool = bool.and(cf_c,cf_plain)\n"
         "  branch cf_selected c32_fill_graph(cfs,cfn) reduced_fill_select(cfs,cfn,cfr,cfd,cfq,cfk,cfv)\n"
         "block c32_fill_graph(cfgs:mutbuf,cfgn:u64)\n"
         "  cfg_complete:u64 = call(cfgs,cfgn) {\"function\":\"normalization_cast_graph_r46_v1\"}\n"
         "  cfg_two:u64 = const() {\"value\":2}\n"
         "  cfg_valid:bool = compare.eq(cfg_complete,cfg_two)\n",
         "  cf_leaf:bool = compare.eq(cfk,cf_zero)\n"
         "  cf_kind_allowed:bool = bool.or(cf_cast,cf_leaf)\n"
         "  cf_c:bool = bool.and(cf_b,cf_kind_allowed)\n"
         "  cf_selected:bool = bool.and(cf_c,cf_plain)\n"
         "  branch cf_selected c32_fill_graph(cfs,cfn,cf_cast) reduced_fill_select(cfs,cfn,cfr,cfd,cfq,cfk,cfv)\n"
         "block c32_fill_graph(cfgs:mutbuf,cfgn:u64,cfg_cast:bool)\n"
         "  cfg_complete:u64 = call(cfgs,cfgn) {\"function\":\"normalization_cast_graph_r46_v1\"}\n"
         "  cfg_two:u64 = const() {\"value\":2}\n"
         "  cfg_one:u64 = const() {\"value\":1}\n"
         "  cfg_expected:u64 = select(cfg_cast,cfg_two,cfg_one)\n"
         "  cfg_valid:bool = compare.eq(cfg_complete,cfg_expected)\n")
    edit("f32_grad_fill_previous_tensor_v1",
         "  high_rw_preflight:bool = bool.or(rw_selected,high_rw_selected)\n",
         "  cx32_rw_kind:bool = bool.or(high_rw_leaf,rw_cast)\n"
         "  cx32_rw_typed:bool = bool.and(high_rw_complex,rw_inline)\n"
         "  cx32_rw_tracked:bool = bool.and(cx32_rw_typed,rw_tracked)\n"
         "  cx32_rw_plain:bool = bool.and(cx32_rw_tracked,rw_plain)\n"
         "  cx32_rw_graph:bool = bool.and(cx32_rw_plain,cx32_rw_kind)\n"
         "  cx32_rw_selected:bool = bool.and(cx32_rw_graph,rw_disabled)\n"
         "  cx32_rw_previous:bool = bool.or(rw_selected,high_rw_selected)\n"
         "  high_rw_preflight:bool = bool.or(cx32_rw_previous,cx32_rw_selected)\n")
    need(len(edits) == 7, "exact native function population")
    return edits


def client_edit(raw):
    text = raw.decode()
    cls = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef) and n.name == "Tensor")
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "to")
    before = "".join(text.splitlines(keepends=True)[fn.lineno-1:fn.end_lineno])
    after = replacement(before.encode(),
        "                and metadata.dtype in (complex64, complex128)\n",
        "                and metadata.dtype in (complex32, complex64, complex128)\n")
    after = replacement(after,
        "                and target in (float32, float64, float16, bfloat16, complex64, complex128) + _FLOAT8_DTYPES\n",
        "                and target in (float32, float64, float16, bfloat16, complex32, complex64, complex128) + _FLOAT8_DTYPES\n")
    after = replacement(after,
        "            if metadata.dtype in (complex32, complex64, complex128) and target not in (\n",
        "            if math.prod(metadata.shape) and metadata.dtype in (complex32, complex64, complex128) and target not in (\n")
    result = replacement(raw, before, after.decode())
    ast.parse(result)
    return result, {"method": "Tensor.to", "whole_before_utf8": before,
                    "whole_after_utf8": after.decode(), "before": pin(before.encode()), "after": pin(after)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-index", required=True, type=Path)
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
        need(pin(index_raw)["sha256"] == PARENT_SHA, "immutable previous endpoint")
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
        need(tuple(old_parsed[k] for k in ("functions", "blocks", "instructions")) == (4461, 44278, 211471), "exact source-v3")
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
        for group in ("client14", "canonical_client14"):
            newgroups[group]["heptatorch/_tensor.py"], inverse["client_methods"][group] = client_edit(groups[group]["heptatorch/_tensor.py"])
        runtime = newgroups["source82"][runtime_name]
        parsed = B.parse_source(runtime)
        need(parsed["signatures"] == old_parsed["signatures"], "all aggregate ABIs unchanged")
        need({n for n in parsed["definitions"] if parsed["definitions"][n] != old_parsed["definitions"][n]} == set(replacements), "exact seven function changes")
        manifest["name"] = "complex32_complete_native_routes_r47_v1"
        manifest["runtime"] = {**manifest["runtime"], "sha256": pin(runtime)["sha256"], **{k: parsed[k] for k in ("functions", "blocks", "instructions")}}
        for entry in manifest["units"]:
            entry["sha256"] = pin(newgroups["source82"][PREFIX + entry["path"]])["sha256"]
        newgroups["source82"][PREFIX + "manifest.json"] = enc(manifest)
        index = {**original, "schema": "r47.complex32-native-integration.index.v3",
                 "parent_index": {"path": str(args.source_index), **pin(index_raw)},
                 "compiler": None, "native": None, "full_SOURCE_admission": None,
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
        need(all(x["aggregate_functions"] == 4461 and x["unit_function_instances"] == 4489 for x in (ssa, declarations, cfg)), "all8950 functions")
        inverse_pin = put(out / "WHOLE_ROUTES_INVERSE.json.zlib", zlib.compress(enc(inverse), 1))
        target = put(out / "STATIC_SOURCE_INDEX.json", enc(index))
        for group in GROUPS:
            for name, row in original[group].items():
                need(read(row) == groups[group][name], "parent final readback")
                need(read(index[group][name]) == newgroups[group][name], "fresh final readback")
        report = {"status": "PASS_C32_COMPLETE110_ROUTES_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY",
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
