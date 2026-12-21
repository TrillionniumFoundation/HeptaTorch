#!/usr/bin/env python3
"""Complete SOURCE-only gate for the3940 Float64 Linear image.

It starts no compiler, linker, native image, archived producer or Torch process.
The original whole-runtime builder's complete check_sources body is imported
unchanged and reapplied; actual native eligibility remains false.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[3]
CONTRACT = {"bytes":52685,"sha256":"8a215e71e4c4052be7f284c90d62b9f778f3d84a96a299aaa686a6cbfaa18241"}
SOURCE = {"bytes":12949240,"sha256":"57c6f82f5d37173390b78842afaad9b675126d27440973e196266aa21a9b2e35"}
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
    need(C["schema"] == "heptatorch.linear-f64.source-contract.v1"
         and C["profile"] == "main3908-linear-f64-source-v1"
         and C["status"] == "SOURCE_ONLY_NO_IMAGE"
         and C["native_execution_enabled"] is False and C["native_image"] is None
         and C["source"] == SOURCE, "one exact new source profile, no old image admission")
    need(C["complete_counts"] == dict(core_functions=3940,native_definitions=3968,
         global_exports=3951,all_calls=43937,external_calls=32758,objects=64,
         changed_units=6,whole_unchanged_units=58), "entire composed source population")
    need(C["limits"] == dict(strict_external_calls=32768,packing_definitions=65,
         packing_blocks=1000,packing_instructions=3600,source_bytes=1048576,
         object_bytes=1048576,compiler_functions=256,compiler_blocks=2560,
         compiler_blocks_per_function=256,compiler_instructions=8192,parameters=16,
         results=3,objects=64,request_bytes=1048576,response_bytes=1048576,
         stack_path_bytes=8384512,stack_bytes=8388608,stack_reserve_bytes=4096),
         "all unchanged original strict limits")
    units, parts = C["complete_units"], C["aggregate_parts"]
    need(len(units) == 64 and len(parts) == 18
         and len({row["name"] for row in units}) == 64
         and len({row["path"] for row in units + parts}) == 82,
         "complete unique64 units and18 raw aggregate pieces")
    need([row["path"].rsplit("/",1)[-1] for row in parts]
         == ["runtime.part-" + str(i).zfill(3) + ".hepta" for i in range(18)]
         and all(0 < row["bytes"] <= 750000 for row in parts)
         and sum(row["bytes"] for row in parts) == SOURCE["bytes"],
         "exact aggregate order, bytes and unchanged bounded piece sizes")


def run(output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated CPython3.12 SOURCE only")
    facts, originals = {}, {}
    report = dict(schema="heptatorch.linear3940.actual-python-source.v1",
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
        C = decode(bind(dict(path="tools/current_runtime/main3908_linear_f64_source_v1/contract.json",
                             **CONTRACT)))
        validate_contract(C)
        builder_raw = bind(C["original_builder"])
        tree = ast.parse(builder_raw, filename=C["original_builder"]["path"])
        builder = types.ModuleType("linear3940_unchanged_source_builder")
        builder.__file__ = str(relative(C["original_builder"]["path"]))
        exec(compile(tree,builder.__file__,"exec",dont_inherit=True,optimize=0),builder.__dict__)
        manifest_raw = bind(C["manifest"])
        manifest = decode(manifest_raw)
        need(manifest["name"] == C["profile"] and "expected_native_sha256" not in manifest
             and all("expected_object_sha256" not in p for p in manifest["units"]),
             "no prior native or object identities inherited")
        aggregate = b"".join(bind(p) for p in C["aggregate_parts"])
        need(identity(aggregate) == SOURCE, "whole source reassembled exactly once")
        source_root = relative("tools/current_runtime/main3908_linear_f64_source_v1")
        by_path = {str(relative(p["path"])):p for p in C["complete_units"]}
        def virtual_bind(path, wanted):
            if path == source_root / "runtime.hepta":
                need(wanted == SOURCE["sha256"], "complete aggregate virtual source identity")
                return aggregate
            pin = by_path[str(path)]
            need(pin["sha256"] == wanted, "original manifest and whole unit pin agree")
            return bind(pin)
        runtime, units, summary = builder.check_sources(manifest,source_root,virtual_bind)
        need(identity(runtime) == SOURCE and summary["functions"] == 3940
             and summary["units_planned"] == 64 and summary["global_exports"] == 3951
             and summary["complete_core_bodies_matched"] == 3940,
             "unchanged original full-body/ABI/provider/DAG source gate")
        all_calls = external_calls = imports = definitions = 0
        complete = []
        for entry, raw, parsed in units:
            all_targets = [target.decode("ascii") for body in parsed["definitions"].values()
                           for target in builder.CALL.findall(body)]
            external = sum(target in parsed["imports"] for target in all_targets)
            all_calls += len(all_targets)
            external_calls += external
            imports += len(parsed["imports"])
            definitions += parsed["functions"]
            if entry["name"] not in builder.SUPPORT:
                need(parsed["functions"] <= 65 and parsed["blocks"] <= 1000
                     and parsed["instructions"] <= 3600, "whole original packing caps")
            complete.append(dict(name=entry["name"],source=identity(raw),
                functions=parsed["functions"],blocks=parsed["blocks"],
                instructions=parsed["instructions"],all_calls=len(all_targets),
                external_calls=external,imports=len(parsed["imports"])))
        need(all_calls == 43937 and external_calls == 32758 < 32768
             and definitions == 3968, "exact full graph census and original strict external cap")
        pm = decode(bind(C["complete_plan_manifest"]))
        need([p["ordinal"] for p in pm["ordered_parts"]]
             == list(range(len(pm["ordered_parts"]))), "complete plan order")
        plan_raw = b"".join(bind(dict(p, path="tools/current_runtime/main3908_linear_f64_source_v1/" + p["path"]))
                            for p in pm["ordered_parts"])
        need(identity(plan_raw) == {k:pm["logical_output"][k] for k in ("bytes","sha256")},
             "entire saved plan, never logical aggregate GET")
        plan = decode(plan_raw)
        need(plan["source"] == SOURCE and plan["complete_function_count"] == 3940
             and plan["total_call_sites"] == all_calls
             and plan["predicted_external_call_sites"] == external_calls
             and plan["module_dependencies"] == summary["module_dependencies"]
             and plan["global_exports"] == 3951 and plan["total_native_defined_functions"] == 3968
             and plan["unit_roster"] and len(plan["unit_roster"]) == 64,
             "entire current plan source and graph interface")
        original_functions = decode(bind(C["complete_original_state_functions"]))
        for name,row in original_functions["functions"].items():
            matches = [parsed for entry,raw,parsed in units if name in parsed["definitions"]]
            need(len(matches) == 1 and matches[0]["definitions"][name] == row["body"].encode()
                 and identity(matches[0]["definitions"][name]) == row["identity"],
                 "complete original state address/retention validator body")
        # Reconstruct every original body and the original aggregate order.
        prior_definitions, prior_signatures = {}, {}
        for old_pin in C["parent_units"]:
            old_raw = bind(old_pin)
            old = builder.parse_source(old_raw, unit=True)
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
        need(len(prior_definitions) == len(original_order) == 3924
             and len(set(original_order)) == 3924
             and identity(parent_raw) == C["parent_source"], "entire original3924 inverse")
        model = decode(bind(C["complete_changed_function_model"]))
        need(model["source"] == SOURCE and model["parent_source"] == C["parent_source"]
             and len(model["changed_original"]) == 11 and len(model["new_functions"]) == 16,
             "exact complete change population")
        for name, body in prior_definitions.items():
            need(current["signatures"][name] == prior_signatures[name],
                 "every original typed ABI preserved")
            need((current["definitions"][name] != body) == (name in model["changed_original"]),
                 "every unchanged body and exact changed set")
        need(set(current["definitions"]) - set(prior_definitions) == set(model["new_functions"]),
             "only sixteen new native functions")
        for name, row in model["functions"].items():
            need(current["definitions"][name] == row["body"].encode("ascii")
                 and identity(current["definitions"][name]) == row["identity"],
                 "whole changed/new implementation bound")
        for old, alias in (("linear", "linear_f64_previous_linear"),
                           ("rng_uniform_tensor", "linear_f64_previous_rng_uniform_tensor")):
            need(current["definitions"][alias].replace(("fn " + alias + "(").encode(),
                 ("fn " + old + "(").encode(), 1) == prior_definitions[old],
                 "entire old F32 implementation preserved under exact alias")
        def source_module(pin, label):
            source_raw = bind(pin)
            module = types.ModuleType(label)
            module.__file__ = str(relative(pin["path"]))
            exec(compile(source_raw, module.__file__, "exec",
                         dont_inherit=True, optimize=0), module.__dict__)
            return module
        structural = source_module(C["structure"], "linear3940_original_structure")
        slots = source_module(C["SSA"], "linear3940_original_SSA")
        typed_calls = source_module(C["typed_calls"], "linear3940_original_typed_calls")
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
        need(len(structure_rows) == len(call_rows) == 3968
             and sum(row["calls"] for row in call_rows) == 43937,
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
        need(ordered == plan["whole_original_topological_function_order"],
             "original sorted-callee deterministic DFS")
        position = {name: index for index, name in enumerate(ordered)}
        for row in plan["unit_roster"]:
            if row["name"] not in builder.SUPPORT:
                names = row["complete_defined_function_order"]
                need(names == sorted(names, key=position.__getitem__),
                     "each complete unit follows original DFS")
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
        report.update(status="PASS_COMPLETE3940_SOURCE_ONLY",source=SOURCE,
            original_builder=C["original_builder"],complete_original_source_summary=summary,
            complete_unit_metrics=complete,all_calls=all_calls,external_calls=external_calls,
            imports=imports,native_definitions=definitions,original_functions_bound=len(original_functions["functions"]),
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
