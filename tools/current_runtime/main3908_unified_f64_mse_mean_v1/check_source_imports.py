#!/usr/bin/env python3
"""Complete SOURCE-only P0+MSE image gate, with the immutable3963 ancestry.

The whole64 current image is reconstructed from exact unit files. One complete
six-replacement/28-addition/one-body-move inverse precedes the original3963
checker, which retains its full3960 and3940 checks. No compiler/native/Torch
process is started by this module.
"""
import argparse
import ast
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[3]
CONTRACT = {"bytes":88763,"sha256":"daf3dd1f0fe646bade889833a6ee2e1c58e2f65829d67c198850b2e1f4c11ce8"}
SOURCE = {"bytes":13219091,"sha256":"af33a965d94e5757474dcc3d7c523d9b8066f699be9efd10f6551329c08f6e54"}
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
CONTRACT_PATH = "tools/current_runtime/main3908_unified_f64_mse_mean_v1/contract_imports.json"
SOURCE_ROOT = "tools/current_runtime/main3908_unified_f64_mse_mean_v1"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON source key")
        result[key] = value
    return result

def decode(raw):
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda word: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def relative(name):
    need(type(name) is str and name and "\\" not in name, "canonical source path")
    part = PurePosixPath(name)
    need(not part.is_absolute() and str(part) == name and ".." not in part.parts,
         "canonical relative source path")
    path = ROOT
    for piece in part.parts:
        path /= piece
        need(not path.is_symlink(), "every source path component is nonsymlink")
    return path

def full_identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                     + b"\0" + raw).hexdigest(), **identity(raw))

def read_saved_parts(manifest, expected, count, logical_path, bind):
    need(manifest["schema"] == "heptatorch.Root72.complete-evidence-parts.v1"
         and manifest["logical_path"] == logical_path
         and manifest["whole"] == {k:expected[k] for k in ("blob_sha","bytes","sha256")}
         and manifest["encoding"] == "UTF-8"
         and manifest["physical_part_max_bytes"] == 675000
         and manifest["logical_aggregate_blob_created"] is False
         and manifest["logical_aggregate_GET_permitted"] is False
         and manifest["complete_original_bytes_verified"] is True,
         "complete immutable physical-parts descriptor; no logical object read")
    parts = manifest["complete_ordered_parts"]
    need(len(parts) == count and len({p["path"] for p in parts}) == count,
         "every complete source/plan physical piece exactly once")
    chunks, offset = [], 0
    for ordinal,pin in enumerate(parts):
        raw = bind(pin)
        need(pin["ordinal"] == ordinal and pin["start"] == offset
             and 0 < len(raw) <= 675000 and pin["end_exclusive"] == offset + len(raw)
             and pin["bytes"] == len(raw)
             and raw.decode("utf-8").encode("utf-8") == raw,
             "whole physical piece identity, continuous bytes and exact UTF-8")
        chunks.append(raw)
        offset += len(raw)
    joined = b"".join(chunks)
    need(offset == expected["bytes"] and full_identity(joined) == manifest["whole"],
         "entire logical source/plan EOF, SHA256 and Git identity from physical parts")
    return joined

def source_module(pin, bind, label):
    raw = bind(pin)
    module = types.ModuleType(label)
    module.__file__ = str(relative(pin["path"]))
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    need(bind(pin) == raw, "whole source module unchanged after import")
    return module


def validate_contract(C):
    need(identity(encode(C)) == CONTRACT, "entire exact current SOURCE descriptor")
    need(C["schema"] == "heptatorch.unified-f64-mse3991.source-contract.v1"
         and C["profile"] == "main3908-unified-f64-mse-mean-v1"
         and C["status"] == "SOURCE_ONLY_NO_IMAGE"
         and C["source"] == SOURCE
         and C["native_execution_enabled"] is False and C["native_image"] is None,
         "own3991 SOURCE only; no transferred image")
    need(C["complete_counts"] == dict(core_functions=3991,native_definitions=4019,
         global_exports=4002,all_calls=44969,external_calls=32313,objects=64,
         changed_units=4,whole_unchanged_units=60)
         and C["qualification_only_counts"] == dict(core_functions=3991,
         native_definitions=4020,global_exports=4003,all_calls=44977,
         external_calls=32320,objects=64), "exact separate main and Owner/probe populations")
    need(C["limits"] == dict(strict_external_calls=32768,source_bytes=1048576,
         object_bytes=1048576,compiler_functions=256,compiler_signatures=256,
         compiler_blocks=2560,compiler_blocks_per_function=256,compiler_instructions=8192,
         parameters=16,results=3,objects=64,request_bytes=1048576,response_bytes=1048576,
         stack_path_bytes=8384512,stack_bytes=8388608,stack_reserve_bytes=4096),
         "every original compiler, protocol, object and stack hard bound")
    need(len(C["complete_units"]) == 64
         and len({p["name"] for p in C["complete_units"]}) == 64
         and len({p["path"] for p in C["complete_units"]}) == 64
         and C["aggregate_storage_mode"] == "complete64-unit-exact-body-reconstruction-v1"
         and "aggregate_parts" not in C and "aggregate_storage_manifest" not in C
         and C["packing_strategy"]["old_function_moves"] == 1
         and C["packing_strategy"]["legacy_heuristic"]["applies_to_this_strategy"] is False
         and C["packing_strategy"]["legacy_heuristic"]["legacy_profiles_unchanged"] is True,
         "strict64 physical inputs, one unchanged-body move, and independent strategy")


def read_source_interface(C, bind):
    I = decode(bind(C["source_interface"]))
    need(I["schema"] == "heptatorch.unified3991.f64-mse-source-candidate-interface.v1"
         and I["status"] == "PASS_COMPLETE_SOURCE_CANDIDATE_NATIVE_AND_PUBLIC_ADMISSION_PENDING"
         and I["source_only"] is True and I["source"] == C["complete_source_identity"]
         and I["complete_units"] == C["complete_units"]
         and I["complete_counts"] == dict(core_functions=3991,native_definitions=4019,
             global_exports=4002,units=64,all_calls=44969,external_calls=32313)
         and I["owner_probe"]["all_calls"] == 44977
         and I["owner_probe"]["external_calls"] == 32320
         and I["owner_probe"]["storage"] == C["owners_probe_storage"]
         and I["whole_unchanged_units"] == 60
         and I["changed_units"] == C["packing_strategy"]["changed_units"]
         and I["complete_parent_unit_and_aggregate_inverses"] is True
         and I["complete_body_homes_preserved_except_one_declared_move"] is True
         and I["affected_units_local_dependency_first"] is True
         and I["all_original_support_bytes_unchanged"] is True
         and all(I[k] is False for k in ("actual_CPython","actual_compiler",
             "actual_native","actual_Torch","qualification_granted"))
         and I["formal_acceptance_increment"] == 0,
         "whole Root SOURCE candidate, exact current graph, no actual qualification")
    need(I["aggregate_storage"]["mode"] == "reconstruct-exact-whole-from64-complete-units"
         and I["aggregate_storage"]["logical_aggregate_GET_permitted"] is False
         and I["aggregate_storage"]["logical_aggregate_blob_created"] is False,
         "no logical aggregate or obsolete parts fallback")
    return I


def reconstruct_current_aggregate(C, plan, builder, bind):
    validate_contract(C)
    I = read_source_interface(C, bind)
    D = decode(bind(C["aggregate_reconstruction"]))
    need(D == C["complete_aggregate_reconstruction_descriptor"]
         and D["schema"] == "heptatorch.f64-mse.strict-unit-source-reconstruction.v1"
         and D["storage"] == "exact-core-bodies-from-complete64-units"
         and D["source"] == C["complete_source_identity"]
         and D["source_interface"] == C["source_interface"]
         and D["plan_manifest"] == C["complete_plan_manifest"]
         and D["plan"] == C["complete_plan_identity"] and D["plan_parts"] == 7
         and D["plan_logical_path"] == C["complete_plan_logical_path"]
         and D["complete_units"] == C["complete_units"]
         and D["core_function_order_field"] == "whole_current_aggregate_definition_order"
         and D["core_functions"] == 3991 and D["excluded_support_units"] == ["rng03","owners"]
         and D["logical_aggregate_GET_permitted"] is False
         and D["logical_aggregate_blob_created"] is False
         and D["any_stream_decoder_called"] is False,
         "one full fixed unit reconstruction descriptor")
    need(plan["schema"] == "heptatorch.f64-mse.complete-source-plan.v1"
         and plan["source"] == C["complete_source_identity"]
         and plan["source_interface"] == C["source_interface"]
         and plan["complete_counts"] == I["complete_counts"]
         and plan["qualification_calls"] == I["owner_probe"]
         and plan["original_physical_unit_order"] == [p["name"] for p in C["complete_units"]]
         and plan["old_function_moves"] == 1
         and plan["actual_native"] is False and plan["actual_objects_ELF_stack_pending"] is True,
         "entire earlier-read plan binds this independently unqualified image")
    order = plan["whole_current_aggregate_definition_order"]
    need(order == I["aggregate_storage"]["complete_definition_order"]
         and len(order) == len(set(order)) == 3991
         and plan["whole_current_topological_function_order"]
             == I["complete_topological_function_order"],
         "complete current aggregate and DFS orders are fixed")
    bodies, rows = {}, []
    for pin in C["complete_units"]:
        raw = bind(pin)
        need(full_identity(raw) == {k:pin[k] for k in ("blob_sha","bytes","sha256")},
             "whole physical unit includes full Git identity")
        parsed = builder.parse_source(raw, unit=True)
        if pin["name"] in builder.SUPPORT:
            need(builder.sha(raw) == builder.SUPPORT[pin["name"]],
                 "whole original support, including private functions")
        else:
            for name, body in parsed["definitions"].items():
                need(name not in bodies, "one complete current core body")
                bodies[name] = body
        rows.append(dict(name=pin["name"],source=full_identity(raw),
                         definitions=len(parsed["definitions"])))
    need(set(bodies) == set(order), "exact complete3991 function population")
    header = D["fixed_header"].encode("ascii")
    need(header == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
         and D["fixed_header"] == I["aggregate_storage"]["complete_header"],
         "one exact original aggregate header")
    raw = header + b"".join(bodies[name] for name in order)
    need(full_identity(raw) == C["complete_source_identity"],
         "complete current source byte identity after all64 whole reads")
    return raw, dict(schema="heptatorch.f64-mse.strict-unit-reconstruction-proof.v1",
        descriptor=C["aggregate_reconstruction"],source_interface=C["source_interface"],
        complete_plan=C["complete_plan_identity"],complete_units=rows,
        source=full_identity(raw),core_functions=3991,
        complete_definition_order=order,logical_aggregate_read=False,
        obsolete_parts_fallback=False,actual_native=False)


def report_dependencies(C, bind):
    validate_contract(C)
    correction = C["reporting_successor"]
    historical_raw = bind(correction["historical_source_contract"])
    need(full_identity(historical_raw) == {
             k:correction["historical_source_contract"][k] for k in ("blob_sha","bytes","sha256")},
         "whole immutable historical3991 SOURCE descriptor")
    restored = decode(encode(C))
    del restored["reporting_successor"]
    restored["lineage"] = correction["historical_lineage"]
    need(encode(restored) == historical_raw,
         "complete3991 descriptor inverse changes only lineage and explicit reporting provenance")
    L = source_module(C["lineage"], bind, "mse_complete_reporting_lineage")
    historical = source_module(C["immediate_parent_checker"], bind,
                               "mse_immutable3963_source_ancestry")
    parent = decode(bind(C["immediate_parent_contract"]))
    historical.validate_contract(parent)
    L.validate_binding(C["parent3963_binding"])
    need(correction["parent_reporting_checker"] == L.REPORTING_PARENT_CHECKER
         and correction["parent_reporting_inverse"] == L.REPORTING_PARENT_INVERSE
         and correction["parent_reporting_proof"] == L.REPORTING_PARENT_PROOF,
         "one complete literal reporting lineage and preserved source ancestry")
    reporting = L.load_reporting_parent(bind, relative, parent)
    return L, reporting, parent


def validate_complete_source_report(value, C, bind):
    L, original, parent = report_dependencies(C, bind)
    L.validate_three_layer_source_report(value,C["parent3963_binding"],original,parent)
    need("complete_failure" not in value, "no failed current SOURCE report is admitted")
    need(value["reporting_successor"] == C["reporting_successor"]
         and type(value["imports"]) is int
         and value["imports"] == sum(row["imports"] for row in value["complete_unit_metrics"]),
         "explicit reporting source and complete current64 integer imports census")
    need(value["all_calls"] == 44969 and value["external_calls"] == 32313
         and value["native_definitions"] == 4019
         and value["original_functions_bound"] == 35
         and value["whole_original_Owner_bound"] is True
         and len(value["complete_unit_metrics"]) == 64
         and len(value["complete_structure_and_SSA"]) == 4019
         and len(value["complete_typed_calls"]) == 4019
         and sum(r["calls"] for r in value["complete_typed_calls"]) == 44969
         and len(value["complete_ordered_provider_ABIs"]) == 4002
         and len(value["complete_original_DFS"]) == 3991
         and len(value["complete_new_unit_inverses"]) == 64
         and all(r["whole_inverse"] is True for r in value["complete_new_unit_inverses"])
         and sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 60
         and value["new_packing_strategy"] == C["packing_strategy"]
         and value["changed_original_functions"] == list(L.REPLACEMENTS)
         and value["new_native_functions"] == list(L.ADDITIONS),
         "complete new-source structural populations and all whole inverses")
    names = ["old-source","old-population","native-enabled","old-image",
             "relaxed-call-limit","missing-unit","duplicate-unit","changed-reconstruction"]
    need(value["complete_contract_controls"] == [
         dict(name=n,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL") for n in names],
         "all eight current descriptor controls, separate from unchanged ancestors")
    need(value["complete_main_source_graph"]["source_call_prediction"] == dict(
             all_calls=44969,external_calls=32313,strict_limit=32768,actual_ELF_rows_received=False)
         and value["complete_probe_source_graph"]["source_call_prediction"] == dict(
             all_calls=44977,external_calls=32320,strict_limit=32768,actual_ELF_rows_received=False)
         and value["complete_lineage_controls"]["status"]
             == "PASS_FINITE_CPYTHON_NON_NATIVE_CONTROLS",
         "both complete source graphs and meaningful finite new-layer controls")
    return True


def compare_complete_source_reports(left, right, C, bind):
    validate_complete_source_report(left,C,bind)
    validate_complete_source_report(right,C,bind)
    L, original, parent = report_dependencies(C,bind)
    return L.compare_complete_source_reports(
        left,right,C["parent3963_binding"],original,parent)

def run(output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated CPython3.12 SOURCE only")
    facts, originals = {}, {}
    report = dict(schema="heptatorch.f64-mse.actual-python-source.v1",
        status="FAIL_SOURCE", actual_CPython_SOURCE=True, actual_compiler=False,
        actual_linker=False, actual_native=False, actual_Torch=False, native_image=None,
        actual_qualification_inherited=False, complete_inputs=facts)
    def bind(pin):
        path = relative(pin["path"])
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
             "canonical regular complete input")
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            need(all(getattr(opened,k) == getattr(before,k) for k in FIELDS),
                 "opened source descriptor agrees")
            raw = stream.read()
            after = os.fstat(stream.fileno())
        final = path.lstat()
        need(len(raw) == before.st_size and all(getattr(before,k) == getattr(after,k)
             == getattr(final,k) for k in FIELDS), "whole stable source bytes")
        got = identity(raw)
        need(got == {k:pin[k] for k in ("bytes","sha256")}, "fixed whole source identity")
        if "blob_sha" in pin:
            git = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            need(git == pin["blob_sha"], "complete established Git blob identity")
        row = dict(identity=got,physical={k:getattr(final,k) for k in FIELDS})
        name = str(path.relative_to(ROOT))
        need(name not in facts or facts[name] == row, "repeated source read has full identity")
        facts[name] = row
        originals[name] = pin
        return raw
    try:
        own = Path(__file__).resolve().relative_to(ROOT).as_posix()
        self_raw = relative(own).read_bytes()
        bind(dict(path=own,**identity(self_raw)))
        C = decode(bind(dict(path=CONTRACT_PATH,**CONTRACT)))
        validate_contract(C)
        builder = source_module(C["original_builder"],bind,"mse_unchanged_source_builder")
        L, _reporting_checker, _reporting_parent = report_dependencies(C,bind)
        controls_module = source_module(C["lineage_controls"],bind,"mse_finite_lineage_controls")
        manifest_raw = bind(C["manifest"])
        manifest = decode(manifest_raw)
        need(manifest["name"] == C["profile"] and "expected_native_sha256" not in manifest
             and all("expected_object_sha256" not in row for row in manifest["units"]),
             "new manifest has no inherited object or image identities")
        pm = decode(bind(C["complete_plan_manifest"]))
        plan_raw = read_saved_parts(pm,C["complete_plan_identity"],7,
                                    C["complete_plan_logical_path"],bind)
        plan = decode(plan_raw)
        aggregate,reconstruction = reconstruct_current_aggregate(C,plan,builder,bind)
        report["complete_current_source_reconstruction"] = reconstruction
        source_root = relative(SOURCE_ROOT)
        need([row["name"] for row in manifest["units"]]
             == [row["name"] for row in C["complete_units"]], "full64 materialization order")
        by_virtual_path = {}
        for row,pin in zip(manifest["units"],C["complete_units"]):
            virtual = builder.relative(source_root,row["path"])
            need(str(virtual) not in by_virtual_path, "unique manifest materialization path")
            by_virtual_path[str(virtual)] = pin
        def virtual_bind(path,wanted):
            if path == source_root / "runtime.hepta":
                need(wanted == SOURCE["sha256"], "one complete virtual source identity")
                return aggregate
            pin = by_virtual_path[str(path)]
            need(pin["sha256"] == wanted, "virtual unit maps to its exact physical source")
            return bind(pin)
        runtime,units,summary = builder.check_sources(manifest,source_root,virtual_bind)
        need(identity(runtime) == SOURCE and summary["functions"] == 3991
             and summary["units_planned"] == 64 and summary["global_exports"] == 4002
             and summary["complete_core_bodies_matched"] == 3991,
             "unchanged original whole-source/body/provider/ABI/DAG gate")
        I = read_source_interface(C,bind)
        all_calls = external_calls = imports = definitions = 0
        complete = []
        need(len(plan["unit_roster"]) == 64, "all current plan unit records")
        for fixed,pin,(entry,raw,parsed) in zip(
                plan["unit_roster"],C["complete_units"],units):
            targets = [target.decode("ascii") for body in parsed["definitions"].values()
                       for target in builder.CALL.findall(body)]
            external = sum(target in parsed["imports"] for target in targets)
            all_calls += len(targets); external_calls += external
            imports += len(parsed["imports"]); definitions += parsed["functions"]
            need(0 < parsed["functions"] <= 256 and len(parsed["signatures"]) <= 256
                 and parsed["blocks"] <= 2560 and parsed["instructions"] <= 8192
                 and len(raw) <= 1048576
                 and all(0 < body.count(b"\nblock ") <= 256
                         for body in parsed["definitions"].values()),
                 "every actual complete unit and function retains compiler hard bounds")
            abi = lambda sig:dict(parameters=[v.decode("ascii") for v in sig[0]],
                results=[v.decode("ascii") for v in sig[1]],
                effects=[v.decode("ascii") for v in sig[2]])
            metric = dict(name=entry["name"],pin=full_identity(raw),
                definitions=parsed["functions"],signatures=len(parsed["signatures"]),
                blocks=parsed["blocks"],instructions=parsed["instructions"],
                all_calls=len(targets),external_calls=external)
            need(fixed["name"] == entry["name"] == pin["name"]
                 and fixed["source"] == pin
                 and fixed["definition_order"] == list(parsed["definitions"])
                 and fixed["exports"] == parsed["exports"]
                 and fixed["imports"] == [dict(name=n,ABI=abi(sig))
                                         for n,sig in parsed["imports"].items()]
                 and fixed["metrics"] == metric,
                 "whole actual unit order, body inventory, imports and metrics match plan")
            complete.append(dict(name=entry["name"],source=identity(raw),
                functions=parsed["functions"],signatures=len(parsed["signatures"]),
                blocks=parsed["blocks"],instructions=parsed["instructions"],
                all_calls=len(targets),external_calls=external,imports=len(parsed["imports"]),
                maximum_function_blocks=max(b.count(b"\nblock ")
                                            for b in parsed["definitions"].values())))
        need(all_calls == 44969 and external_calls == 32313 < 32768
             and definitions == 4019, "actual whole64 main population and strict external bound")
        current = builder.parse_source(aggregate)
        original_functions = decode(bind(C["complete_original_state_functions"]))
        need(len(original_functions["functions"]) == 35, "all original state/Owner functions")
        for name,row in original_functions["functions"].items():
            matches = [parsed for entry,raw,parsed in units if name in parsed["definitions"]]
            need(len(matches) == 1 and matches[0]["definitions"][name] == row["body"].encode()
                 and identity(matches[0]["definitions"][name]) == row["identity"],
                 "whole original state address/retention validator body")
        def parent_source_module(pin,label):
            return source_module(pin,bind,label)
        parent_context = L.load_parent(C["parent3963_binding"],bind,parent_source_module)
        component_raw = bind(C["authored_component"])
        candidate_raw = bind(C["complete_candidate_functions"])
        inverse = L.complete_inverse(C["parent3963_binding"],parent_context,
            component_raw,candidate_raw,aggregate,plan_raw,units)
        report["complete_immediate_component_inverse"] = inverse
        L.validate_inverse_proof(inverse,C["parent3963_binding"])
        component = decode(component_raw)
        structural = source_module(C["structure"],bind,"mse_original_structure")
        slots = source_module(C["SSA"],bind,"mse_original_SSA")
        typed = source_module(C["typed_calls"],bind,"mse_complete_typed_calls")
        modules = {"aggregate":current}
        for entry,raw,parsed in units:
            if entry["name"] in builder.SUPPORT:
                modules[entry["name"]] = parsed
        structure_rows = []
        for scope,parsed in modules.items():
            for name,body in parsed["definitions"].items():
                structural.check_function(name,body)
                highest = slots.highest_slot(body)
                need(highest <= 2047, "original per-function highest SSA slot")
                structure_rows.append(dict(scope=scope,function=name,
                    body=identity(body),highest_ssa_slot=highest))
        call_rows = typed.scoped_calls(modules)
        need(len(structure_rows) == len(call_rows) == 4019
             and sum(row["calls"] for row in call_rows) == 44969,
             "every current core and private support body receives full SSA and typed-call checks")
        ordered,done,active = [],set(),set()
        rng_exports = set(modules["rng03"]["exports"])
        def visit(name):
            if name in rng_exports:
                return
            need(name in current["definitions"] and name not in active,
                 "missing or cyclic current function")
            if name in done:
                return
            active.add(name)
            for called in builder.CALL.findall(current["definitions"][name]):
                visit(called.decode("ascii"))
            active.remove(name); done.add(name); ordered.append(name)
        for name in current["definitions"]:
            visit(name)
        need(ordered == plan["whole_current_topological_function_order"]
             == I["complete_topological_function_order"]
             and list(current["definitions"]) == plan["whole_current_aggregate_definition_order"],
             "exact current aggregate-root and call-site-encounter-order DFS")
        headers = {name:body.splitlines(keepends=True)[0]
                   for name,body in current["definitions"].items()}
        for entry,raw,parsed in units:
            if entry["name"] in builder.SUPPORT:
                for name in parsed["exports"]:
                    need(name not in headers, "one full exported provider")
                    headers[name] = parsed["definitions"][name].splitlines(keepends=True)[0]
        old_units = {p["name"]:(r,q) for p,r,q in parent_context["units"]}
        changed_units = []
        ordinal = {entry["name"]:i for i,(entry,raw,parsed) in enumerate(units)}
        homes = plan["placements"]
        providers = dict(homes)
        for entry,raw,parsed in units:
            if entry["name"] in builder.SUPPORT:
                providers.update({name:entry["name"] for name in parsed["exports"]})
        for entry,raw,parsed in units:
            name = entry["name"]
            old_raw,old = old_units[name]
            extra = [r["name"] for r in component["additions"] if r["placement"]["unit"] == name]
            outgoing = [r["name"] for r in component["moves"] if r["from_unit"] == name]
            incoming = [r["name"] for r in component["moves"] if r["to_unit"] == name]
            roots = [n for n in old["definitions"] if n not in outgoing] + extra + incoming
            exports = [n for n in old["exports"] if n not in outgoing] + extra + incoming
            affected = bool(extra or outgoing or incoming or any(
                n in L.REPLACEMENTS for n in old["definitions"]))
            if not affected:
                need(raw == old_raw, "whole unaffected unit and private support bytes unchanged")
                continue
            need(name not in builder.SUPPORT, "support cannot be a changed unit")
            local,visiting,finished,local_order = set(roots),set(),set(),[]
            def visit_local(n):
                if n in finished:
                    return
                need(n not in visiting, "acyclic local complete function dependencies")
                visiting.add(n)
                for target in builder.CALL.findall(current["definitions"][n]):
                    target = target.decode("ascii")
                    if target in local:
                        visit_local(target)
                visiting.remove(n); finished.add(n); local_order.append(n)
            for n in roots:
                visit_local(n)
            declared = sorted({t.decode("ascii") for n in roots
                               for t in builder.CALL.findall(current["definitions"][n])} - local)
            need(local_order == list(parsed["definitions"])
                 and exports == parsed["exports"] and declared == list(parsed["imports"])
                 and all(homes[n] == name for n in roots)
                 and all(ordinal[providers[n]] < ordinal[name] for n in declared),
                 "actual complete local DFS, export/import order and earlier module providers")
            declaration = lambda n:re.sub(rb" entry\([^)]*\)\n$",b" external()\n",headers[n])
            reproduced = old_raw[:old_raw.index(b"\n")+1]
            reproduced += b"exports(" + ",".join(exports).encode("ascii") + b")\n"
            reproduced += b"".join(declaration(n) for n in declared)
            reproduced += b"".join(current["definitions"][n] for n in local_order)
            need(reproduced == raw, "entire changed unit regenerated from complete bodies")
            changed_units.append(name)
        need(changed_units == I["changed_units"]
             and sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 60,
             "exact four changed and sixty unchanged whole units")
        report["complete_lineage_controls"] = controls_module.run(
            L,builder,component_raw,candidate_raw,bind(C["immediate_parent_checker"]))
        report["complete_parent3963_source"] = {}
        L.execute_parent(C["parent3963_binding"],parent_context,inverse,output,
                         bind,relative,report["complete_parent3963_source"])
        Q = source_module(C["probe_composer"],bind,"mse_original_probe_composer")
        adapter = types.SimpleNamespace(need=need,identity=identity)
        packing = dict(functions=256,blocks=2560,instructions=8192)
        records = [dict(name=e["name"],path=e["path"],raw=r,parsed=p) for e,r,p in units]
        actual_graph = Q.check_global(builder,records,adapter,packing,32768)
        need(actual_graph["source_call_prediction"] == dict(all_calls=44969,
             external_calls=32313,strict_limit=32768,actual_ELF_rows_received=False),
             "complete actual main graph, ABI and unchanged strict external-call bound")
        provider_rows = [dict(name=n,unit=r["unit"],
            ABI=dict(parameters=r["ABI"][0],results=r["ABI"][1],effects=r["ABI"][2]))
            for n,r in actual_graph["complete_provider_ABIs"].items()]
        need(provider_rows == plan["complete_provider_ABIs"],
             "all4002 complete exported provider ABIs and exact order")
        probe_raw = bind(C["probe"])
        owners = next(raw for entry,raw,parsed in units if entry["name"] == "owners")
        need(builder.sha(owners) == builder.SUPPORT["owners"], "whole original Owner unchanged")
        joint,joint_parsed,joint_inverse = Q.compose_sources(builder,owners,probe_raw,adapter)
        Q.check_inverse(joint,joint_inverse,adapter)
        need(identity(joint) == C["owners_probe"]
             and full_identity(joint) == C["owners_probe_storage"],
             "full unchanged original Owner/probe bytes and storage identity")
        need(joint_parsed["functions"] <= 256 and len(joint_parsed["signatures"]) <= 256
             and joint_parsed["blocks"] <= 2560 and joint_parsed["instructions"] <= 8192
             and len(joint) <= 1048576 and all(0 < b.count(b"\nblock ") <= 256
                 for b in joint_parsed["definitions"].values()),
             "actual complete Owner/probe also obeys all per-unit and per-function bounds")
        variant = records[:-1] + [dict(name="owners_probe",
            path="qualification/owners_probe.hepta",raw=joint,parsed=joint_parsed)]
        joint_graph = Q.check_global(builder,variant,adapter,packing,32768)
        need(joint_graph["source_call_prediction"] == dict(all_calls=44977,
             external_calls=32320,strict_limit=32768,actual_ELF_rows_received=False),
             "separate complete qualification graph; no transfer of actual ELF results")
        report["complete_new_unit_inverses"] = [
            dict(name=r["name"],original=r["before"],current=r["after"],whole_inverse=True)
            for r in inverse["complete_unit_inverses"]]
        report["complete_ordered_provider_ABIs"] = actual_graph["complete_provider_ABIs"]
        report["complete_main_source_graph"] = actual_graph
        report["complete_probe_source_graph"] = joint_graph
        report["complete_probe_source_inverse"] = joint_inverse
        report["new_packing_strategy"] = C["packing_strategy"]
        report["complete_structure_and_SSA"] = structure_rows
        report["complete_typed_calls"] = call_rows
        report["complete_original_DFS"] = ordered
        report["changed_original_functions"] = list(L.REPLACEMENTS)
        report["new_native_functions"] = list(L.ADDITIONS)
        report["source_interface"] = C["source_interface"]
        controls = []
        for label,modify in (
            ("old-source",lambda c:c["source"].update(bytes=13100707)),
            ("old-population",lambda c:c["complete_counts"].update(core_functions=3963)),
            ("native-enabled",lambda c:c.update(native_execution_enabled=True)),
            ("old-image",lambda c:c.update(native_image={"bytes":1,"sha256":"0"*64})),
            ("relaxed-call-limit",lambda c:c["limits"].update(strict_external_calls=32769)),
            ("missing-unit",lambda c:c["complete_units"].pop()),
            ("duplicate-unit",lambda c:c["complete_units"].__setitem__(1,c["complete_units"][0])),
            ("changed-reconstruction",lambda c:c["aggregate_reconstruction"].update(sha256="0"*64)),
        ):
            mutated = decode(encode(C)); modify(mutated)
            try:
                validate_contract(mutated)
            except ValueError:
                controls.append(dict(name=label,rejected=True,
                                     classification="SOURCE_DESCRIPTOR_CONTROL"))
            else:
                raise ValueError("source descriptor control accepted " + label)
        report.update(status="PASS_COMPLETE_F64_MSE_SOURCE_ONLY",source=SOURCE,
            original_builder=C["original_builder"],complete_original_source_summary=summary,
            complete_unit_metrics=complete,all_calls=all_calls,external_calls=external_calls,
            imports=imports,native_definitions=definitions,original_functions_bound=35,
            complete_contract_controls=controls,whole_original_Owner_bound=True,
            actual_native_qualification="HOLD")
        report["reporting_successor"] = C["reporting_successor"]
        before = dict(facts)
        for name,pin in list(originals.items()):
            bind(pin)
        need(facts == before, "all complete source bytes and seven physical fields unchanged")
        report["complete_inputs_after"] = dict(facts)
        validate_complete_source_report(report,C,bind)
        need(facts == before, "report validation introduces no unchecked source input")
    except BaseException as error:
        report["status"] = "FAIL_SOURCE"
        report["complete_failure"] = dict(type=type(error).__name__,message=str(error),
                                         traceback=traceback.format_exc())
        raise
    finally:
        raw = encode(report)
        with (output / "source-report.json").open("xb") as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        need((output / "source-report.json").read_bytes() == raw,
             "complete source report readback")


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    run(args.output.resolve(strict=True))


if __name__ == "__main__":
    main()
