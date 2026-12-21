#!/usr/bin/env python3
"""Complete SOURCE-only gate for the unified3960 training image.

The new whole-function strategy is distinct from the immutable old65/1000/3600
heuristic. All original compiler, object, call and stack bounds remain in force.
No compiler, native image or Torch process is started here.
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
CONTRACT = {"bytes":56858,"sha256":"909c6c3b001b9fb4a666983d3a43117f372bb994ef85752d49811e403dcda777"}
SOURCE = {"bytes":13070319,"sha256":"611b4dbf98bfe91db3c6cf91607b2b8c25431b058cef689564eb57a293002dea"}
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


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


def validate_contract(C):
    need(C["schema"] == "heptatorch.unified-training3960.source-contract.v1"
         and C["profile"] == "main3908-unified-training-headroom-v1"
         and C["status"] == "SOURCE_ONLY_NO_IMAGE"
         and C["native_execution_enabled"] is False and C["native_image"] is None
         and C["source"] == SOURCE, "one own3960 source profile; no old image admission")
    need(C["complete_counts"] == {"core_functions":3960,"native_definitions":3988,"global_exports":3971,"all_calls":44405,"external_calls":31812,"objects":64,"changed_units":58,"whole_unchanged_units":6}, "entire composed source population")
    need(C["qualification_only_counts"] == {"core_functions":3960,"native_definitions":3989,"global_exports":3972,"all_calls":44413,"external_calls":31819,"objects":64}, "separate Owner/probe population")
    need(C["limits"] == {"strict_external_calls":32768,"source_bytes":1048576,"object_bytes":1048576,"compiler_functions":256,"compiler_signatures":256,"compiler_blocks":2560,"compiler_blocks_per_function":256,"compiler_instructions":8192,"parameters":16,"results":3,"objects":64,"request_bytes":1048576,"response_bytes":1048576,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}, "all original compiler and runtime hard bounds")
    need(C["packing_strategy"] == {"name":"deterministic-adjacent-whole-function-repartition-v1","unit_definition_order":"old surviving definitions in original order, then incoming definitions in complete aggregate order","unit_export_order":"old surviving exports in original order, then incoming definitions in complete aggregate order","unit_import_order":"sorted unique complete callees outside the local definition set","function_DFS":"original aggregate-root order and sorted unique callee names","legacy_heuristic":{"functions":65,"blocks":1000,"instructions":3600,"applies_to_this_strategy":False,"legacy_profiles_unchanged":True},"hard_limits":{"functions":256,"signatures":256,"blocks":2560,"instructions":8192,"blocks_per_function":256,"source_bytes":1048576,"object_bytes":1048576,"objects":64,"strict_external_calls":32768},"body_bytes_changed_by_placement":0,"all_original_exported_symbols_preserved":True},
         "one explicit new strategy; original profiles retain their old heuristic")
    units, parts = C["complete_units"], C["aggregate_parts"]
    need(len(units) == 64 and len(parts) == 18
         and len({row["name"] for row in units}) == 64
         and len({row["path"] for row in units + parts}) == 82,
         "complete unique64 units and18 raw aggregate pieces")
    need([row["path"].rsplit("/",1)[-1] for row in parts]
         == ["part-" + str(i).zfill(4) + ".txt" for i in range(18)]
         and [row["ordinal"] for row in parts] == list(range(18))
         and [row["offset"] for row in parts] == [750000*i for i in range(18)]
         and all(0 < row["bytes"] <= 750000 for row in parts)
         and sum(row["bytes"] for row in parts) == SOURCE["bytes"],
         "exact aggregate order, bytes and unchanged bounded pieces")


def run(output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated CPython3.12 SOURCE only")
    facts, originals = {}, {}
    report = dict(schema="heptatorch.unified3960.actual-python-source.v1",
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
        C = decode(bind(dict(path="tools/current_runtime/main3908_unified_f64_headroom_v1/contract.json",
                             **CONTRACT)))
        validate_contract(C)
        builder_raw = bind(C["original_builder"])
        tree = ast.parse(builder_raw, filename=C["original_builder"]["path"])
        builder = types.ModuleType("unified3960_unchanged_source_builder")
        builder.__file__ = str(relative(C["original_builder"]["path"]))
        exec(compile(tree,builder.__file__,"exec",dont_inherit=True,optimize=0),builder.__dict__)
        manifest_raw = bind(C["manifest"])
        manifest = decode(manifest_raw)
        need(manifest["name"] == C["profile"] and "expected_native_sha256" not in manifest
             and all("expected_object_sha256" not in p for p in manifest["units"]),
             "no prior native or object identities inherited")
        aggregate = b"".join(bind(p) for p in C["aggregate_parts"])
        need(identity(aggregate) == SOURCE, "whole source reassembled exactly once")
        source_root = relative("tools/current_runtime/main3908_unified_f64_headroom_v1")
        by_path = {str(relative(p["path"])):p for p in C["complete_units"]}
        def virtual_bind(path, wanted):
            if path == source_root / "runtime.hepta":
                need(wanted == SOURCE["sha256"], "complete aggregate virtual source identity")
                return aggregate
            pin = by_path[str(path)]
            need(pin["sha256"] == wanted, "original manifest and whole unit pin agree")
            return bind(pin)
        runtime, units, summary = builder.check_sources(manifest,source_root,virtual_bind)
        need(identity(runtime) == SOURCE and summary["functions"] == 3960
             and summary["units_planned"] == 64 and summary["global_exports"] == 3971
             and summary["complete_core_bodies_matched"] == 3960,
             "unchanged original full-body/ABI/provider/DAG source gate")
        all_calls = external_calls = total_imports = definitions = 0
        complete = []
        for entry, raw, parsed in units:
            all_targets = [target.decode("ascii") for body in parsed["definitions"].values()
                           for target in builder.CALL.findall(body)]
            external = sum(target in parsed["imports"] for target in all_targets)
            all_calls += len(all_targets)
            external_calls += external
            total_imports += len(parsed["imports"])
            definitions += parsed["functions"]
            need(0 < parsed["functions"] <= 256 and len(parsed["signatures"]) <= 256
                 and parsed["blocks"] <= 2560 and parsed["instructions"] <= 8192
                 and len(raw) <= 1048576
                 and all(0 < body.count(b"\nblock ") <= 256
                         for body in parsed["definitions"].values()),
                 "actual complete unit and per-function compiler hard bounds")
            complete.append(dict(name=entry["name"],source=identity(raw),
                functions=parsed["functions"],blocks=parsed["blocks"],
                instructions=parsed["instructions"],all_calls=len(all_targets),
                external_calls=external,imports=len(parsed["imports"])))
        need(all_calls == 44405 and external_calls == 31812 < 32768
             and definitions == 3988, "exact full graph census and original strict external cap")
        pm = decode(bind(C["complete_plan_manifest"]))
        need([p["ordinal"] for p in pm["ordered_parts"]]
             == list(range(len(pm["ordered_parts"]))), "complete plan order")
        plan_raw = b"".join(bind(dict(p, path="tools/current_runtime/main3908_unified_f64_headroom_v1/" + p["path"]))
                            for p in pm["ordered_parts"])
        need(identity(plan_raw) == {k:pm["logical_output"][k] for k in ("bytes","sha256")},
             "entire saved plan, never logical aggregate GET")
        plan = decode(plan_raw)
        need(plan["source"] == SOURCE and plan["complete_function_count"] == 3960
             and plan["total_call_sites"] == all_calls
             and plan["predicted_external_call_sites"] == external_calls
             and plan["module_dependencies"] == summary["module_dependencies"]
             and plan["global_exports"] == 3971 and plan["total_native_defined_functions"] == 3988
             and plan["unit_roster"] and len(plan["unit_roster"]) == 64,
             "entire current plan source and graph interface")
        original_functions = decode(bind(C["complete_original_state_functions"]))
        for name,row in original_functions["functions"].items():
            matches = [parsed for entry,raw,parsed in units if name in parsed["definitions"]]
            need(len(matches) == 1 and matches[0]["definitions"][name] == row["body"].encode()
                 and identity(matches[0]["definitions"][name]) == row["identity"],
                 "complete original state address/retention validator body")
        # Reconstruct every original body and the original aggregate order.
        prior_definitions, prior_signatures, prior_units = {}, {}, {}
        for old_pin in C["parent_units"]:
            old_raw = bind(old_pin)
            old = builder.parse_source(old_raw, unit=True)
            prior_units[old_pin["name"]] = (old_raw, old)
            if old_pin["name"] in builder.SUPPORT:
                continue
            for name, body in old["definitions"].items():
                need(name not in prior_definitions, "unique complete parent definition")
                prior_definitions[name] = body
                prior_signatures[name] = old["signatures"][name]
        current = builder.parse_source(aggregate)
        original_order = plan["whole_original_aggregate_definition_order"]
        parent_raw = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
        parent_raw += b"".join(prior_definitions[name] for name in original_order)
        need(len(prior_definitions) == len(original_order) == 3940
             and len(set(original_order)) == 3940
             and identity(parent_raw) == C["parent_source"], "entire original3940 inverse")
        model = decode(bind(C["complete_changed_function_model"]))
        need(model["source"] == SOURCE and model["parent_source"] == C["parent_source"]
             and len(model["changed_original"]) == 25 and len(model["new_functions"]) == 20,
             "exact complete change population")
        for name, body in prior_definitions.items():
            need(current["signatures"][name] == prior_signatures[name],
                 "every original typed ABI preserved")
            need((current["definitions"][name] != body) == (name in model["changed_original"]),
                 "every unchanged body and exact changed set")
        need(set(current["definitions"]) - set(prior_definitions) == set(model["new_functions"]),
             "only twenty declared new native functions")
        for name, row in model["functions"].items():
            need(current["definitions"][name] == row["body"].encode("ascii")
                 and identity(current["definitions"][name]) == row["identity"],
                 "whole changed/new implementation bound")
        for name in ("linear", "linear_f64_previous_linear",
                     "rng_uniform_tensor", "linear_f64_previous_rng_uniform_tensor"):
            need(current["definitions"][name] == prior_definitions[name],
                 "whole existing F32/F64 public route and alias preserved")
        alias = "f64leafviewad_previous_node_valid_v1"
        need(current["definitions"][alias].replace(("fn " + alias + "(").encode(),
             b"fn f64ad_node_valid(", 1) == prior_definitions["f64ad_node_valid"],
             "complete own3940 Linear validator retained under exact new alias")
        for name in model["changed_original"]:
            row = model["functions"][name]
            old = row["complete_before"].encode("ascii")
            e = row["complete_literal_edit"]
            need(old == prior_definitions[name] and identity(old) == row["before_identity"]
                 and e["offset"] == len(e["prefix"])
                 and (e["prefix"] + e["before"] + e["suffix"]).encode("ascii") == old
                 and (e["prefix"] + e["after"] + e["suffix"]).encode("ascii")
                     == current["definitions"][name],
                 "whole changed function, exact literal forward and inverse")
        def source_module(pin, label):
            source_raw = bind(pin)
            module = types.ModuleType(label)
            module.__file__ = str(relative(pin["path"]))
            exec(compile(source_raw, module.__file__, "exec",
                         dont_inherit=True, optimize=0), module.__dict__)
            return module
        structural = source_module(C["structure"], "unified3960_original_structure")
        slots = source_module(C["SSA"], "unified3960_original_SSA")
        typed_calls = source_module(C["typed_calls"], "unified3960_original_typed_calls")
        modules = {"aggregate": current}
        for entry, raw, parsed in units:
            if entry["name"] in builder.SUPPORT:
                modules[entry["name"]] = parsed
        structure_rows = []
        for scope, parsed in modules.items():
            for name, body in parsed["definitions"].items():
                structural.check_function(name, body)
                highest = slots.highest_slot(body)
                need(highest <= 2047, "original per-function highest SSA slot")
                structure_rows.append(dict(scope=scope, function=name,
                    body=identity(body), highest_ssa_slot=highest))
        call_rows = typed_calls.scoped_calls(modules)
        need(len(structure_rows) == len(call_rows) == 3988
             and sum(row["calls"] for row in call_rows) == 44405,
             "complete new aggregate/support SSA and typed-call population")
        external = set(modules["rng03"]["exports"])
        ordered, done, active = [], set(), set()
        def visit(name):
            if name in external:
                return
            need(name in current["definitions"] and name not in active,
                 "missing or cyclic function in original DFS")
            if name in done:
                return
            active.add(name)
            for called in sorted(set(builder.CALL.findall(current["definitions"][name]))):
                visit(called.decode("ascii"))
            active.remove(name)
            done.add(name)
            ordered.append(name)
        for name in current["definitions"]:
            visit(name)
        need(ordered == plan["whole_current_topological_function_order"],
             "original sorted-callee deterministic DFS")
        need(plan["strategy"] == C["packing_strategy"]
             and plan["whole_current_aggregate_definition_order"] == list(current["definitions"])
             and [row["name"] for row in plan["unit_roster"]]
                 == [entry["name"] for entry,raw,parsed in units],
             "complete new strategy and original aggregate-root order")
        all_headers = {name: body.splitlines(keepends=True)[0]
                       for name,body in current["definitions"].items()}
        for entry,raw,parsed in units:
            if entry["name"] in builder.SUPPORT:
                for name in parsed["exports"]:
                    need(name not in all_headers, "unique support export")
                    all_headers[name] = parsed["definitions"][name].splitlines(keepends=True)[0]
        whole_inverse_rows = []
        for fixed,(entry,raw,parsed) in zip(plan["unit_roster"],units):
            old_raw,old = prior_units[entry["name"]]
            need(fixed["source"] == identity(raw)
                 and fixed["functions"] == parsed["functions"]
                 and fixed["signatures"] == len(parsed["signatures"])
                 and fixed["blocks"] == parsed["blocks"]
                 and fixed["instructions"] == parsed["instructions"]
                 and fixed["exports"] == parsed["exports"]
                 and fixed["path"] == entry["path"]
                 and fixed["complete_import_order"] == list(parsed["imports"])
                 and fixed["imports"] == {n:[[t.decode("ascii") for t in p] for p in sig]
                                           for n,sig in parsed["imports"].items()}
                 and fixed["maximum_function_blocks"] == max(
                     b.count(b"\nblock ") for b in parsed["definitions"].values())
                 and fixed["all_calls"] == sum(len(builder.CALL.findall(b))
                     for b in parsed["definitions"].values())
                 and fixed["external_calls"] == sum(t.decode("ascii") in parsed["imports"]
                     for b in parsed["definitions"].values() for t in builder.CALL.findall(b))
                 and fixed["complete_defined_function_order"] == list(parsed["definitions"]),
                 "every physical unit agrees with its complete saved plan")
            if entry["name"] in builder.SUPPORT:
                need(raw == old_raw, "complete original support including private functions")
            else:
                members = set(parsed["definitions"])
                inherited = set(old["definitions"])
                names = [n for n in old["definitions"] if n in members]
                names += [n for n in current["definitions"] if n in members and n not in inherited]
                exports = [n for n in old["exports"] if n in members]
                exports += [n for n in current["definitions"] if n in members and n not in inherited]
                imports = sorted({t.decode("ascii") for body in parsed["definitions"].values()
                                  for t in builder.CALL.findall(body)} - members)
                need(names == list(parsed["definitions"]) and exports == parsed["exports"]
                     and imports == list(parsed["imports"])
                     and all(plan["placements"][n] == entry["name"] for n in names),
                     "deterministic complete incoming/export/import placement order")
                declaration = lambda n: re.sub(rb" entry\([^)]*\)\n$", b" external()\n", all_headers[n])
                reconstructed = old_raw[:old_raw.index(b"\n")+1]
                reconstructed += b"exports(" + ",".join(exports).encode("ascii") + b")\n"
                reconstructed += b"".join(declaration(n) for n in imports)
                reconstructed += b"".join(current["definitions"][n] for n in names)
                need(reconstructed == raw, "whole new unit exactly regenerated from complete functions")
                old_first = next(iter(old["definitions"].values()))
                need(old_raw.count(old_first) == 1, "one whole first original body")
                restored = old_raw[:old_raw.index(old_first)]
                restored += b"".join(model["functions"][n]["complete_before"].encode("ascii")
                                    if n in model["changed_original"] else current["definitions"][n]
                                    for n in old["definitions"])
                need(restored == old_raw, "whole original unit inverse including every import and export")
            whole_inverse_rows.append(dict(name=entry["name"], original=identity(old_raw),
                                           current=identity(raw), whole_inverse=True))
        Q = source_module(C["probe_composer"], "unified3960_original_probe_composer")
        adapter = types.SimpleNamespace(need=need, identity=identity)
        packing = dict(functions=256,blocks=2560,instructions=8192)
        records = [dict(name=e["name"],path=e["path"],raw=r,parsed=p) for e,r,p in units]
        actual_graph = Q.check_global(builder,records,adapter,packing,32768)
        need(actual_graph["source_call_prediction"] == dict(all_calls=44405,external_calls=31812,
             strict_limit=32768,actual_ELF_rows_received=False),
             "actual whole64 source graph, ordered providers and strict external bound")
        provider_map = {n:dict(unit=r["unit"],ordinal=r["ordinal"],
            ABI=dict(parameters=r["ABI"][0],results=r["ABI"][1],effects=r["ABI"][2]))
            for n,r in actual_graph["complete_provider_ABIs"].items()}
        need(provider_map == plan["complete_provider_ABIs"]
             and plan["fixed_core_unit_order"] == [e["name"] for e,r,p in units
                                                  if e["name"] not in builder.SUPPORT],
             "every complete provider ABI, external entry and fixed unit order")
        probe_raw = bind(C["probe"])
        owners = next(raw for entry,raw,parsed in units if entry["name"] == "owners")
        joint,joint_parsed,joint_inverse = Q.compose_sources(builder,owners,probe_raw,adapter)
        Q.check_inverse(joint,joint_inverse,adapter)
        need(identity(joint) == C["owners_probe"], "whole original Owner/probe identity")
        variant = records[:-1] + [dict(name="owners_probe",path="qualification/owners_probe.hepta",
                                      raw=joint,parsed=joint_parsed)]
        joint_graph = Q.check_global(builder,variant,adapter,packing,32768)
        need(joint_graph["source_call_prediction"] == dict(all_calls=44413,external_calls=31819,
             strict_limit=32768,actual_ELF_rows_received=False)
             and plan["qualification_graph"] == dict(all_calls=44413,external_calls=31819,strict_limit=32768),
             "separate actual full64 probe source graph and original strict bound")
        report["complete_new_unit_inverses"] = whole_inverse_rows
        report["complete_ordered_provider_ABIs"] = actual_graph["complete_provider_ABIs"]
        report["complete_probe_source_graph"] = joint_graph
        report["complete_probe_source_inverse"] = joint_inverse
        report["new_packing_strategy"] = C["packing_strategy"]
        report["complete_structure_and_SSA"] = structure_rows
        report["complete_typed_calls"] = call_rows
        report["complete_original_DFS"] = ordered
        report["changed_original_functions"] = model["changed_original"]
        report["new_native_functions"] = model["new_functions"]
        owners = next(raw for entry,raw,parsed in units if entry["name"] == "owners")
        need(builder.sha(owners) == builder.SUPPORT["owners"], "whole original Owner unchanged")
        controls = []
        for label, modify in (
            ("old-source",lambda c:c["source"].update(bytes=12856311)),
            ("old-population",lambda c:c["complete_counts"].update(core_functions=3919)),
            ("native-enabled",lambda c:c.update(native_execution_enabled=True)),
            ("old-image",lambda c:c.update(native_image={"bytes":1,"sha256":"0"*64})),
            ("relaxed-call-limit",lambda c:c["limits"].update(strict_external_calls=32769)),
            ("missing-unit",lambda c:c["complete_units"].pop()),
            ("duplicate-unit",lambda c:c["complete_units"].__setitem__(1,c["complete_units"][0])),
            ("swapped-pieces",lambda c:c["aggregate_parts"].reverse()),
        ):
            mutated = decode(encode(C))
            modify(mutated)
            try:
                validate_contract(mutated)
            except ValueError:
                controls.append(dict(name=label,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL"))
            else:
                raise ValueError("source descriptor control accepted " + label)
        report.update(status="PASS_COMPLETE3960_SOURCE_ONLY",source=SOURCE,
            original_builder=C["original_builder"],complete_original_source_summary=summary,
            complete_unit_metrics=complete,all_calls=all_calls,external_calls=external_calls,
            imports=total_imports,native_definitions=definitions,original_functions_bound=len(original_functions["functions"]),
            complete_contract_controls=controls,whole_original_Owner_bound=True)
        before = dict(facts)
        for name,pin in list(originals.items()):
            bind(pin)
        need(facts == before, "all complete source bytes and seven physical fields unchanged")
        report["complete_inputs_after"] = dict(facts)
        report["actual_native_qualification"] = "HOLD"
    except BaseException as error:
        report["complete_failure"] = dict(type=type(error).__name__,message=str(error),
                                         traceback=traceback.format_exc())
        raise
    finally:
        raw = encode(report)
        with (output / "source-report.json").open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need((output / "source-report.json").read_bytes() == raw, "complete source report readback")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    run(args.output.resolve(strict=True))


if __name__ == "__main__":
    main()
