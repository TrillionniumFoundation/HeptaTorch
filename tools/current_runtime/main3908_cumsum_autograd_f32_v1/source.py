"""Exact cumsum-AD source emission and original complete parser admission; no native invocation."""
import argparse
import collections
import hashlib
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
_COMMON = {"bytes":6515,"sha256":"54f3849ccdd8899cc50a1c168f9e6a45c3819dfa94d135cf751e3ab075022445"}
_path = HERE / "common.py"
_raw = _path.read_bytes()
if len(_raw) != _COMMON["bytes"] or hashlib.sha256(_raw).hexdigest() != _COMMON["sha256"]:
    raise ValueError("complete candidate common source")
C = types.ModuleType("cumsum_ad_complete_common")
C.__file__ = str(_path)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), C.__dict__)
C.need(_path.read_bytes() == _raw, "common import readback")
HEADER = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\)\n", re.M)
NEW = ("cumsumad_f32_v1_check", "cumsumad_f32_v1_back", "cumsumad_f32_v1_getw", "cumsumad_f32_v1_make")
CHANGED = ("partial_apply_node", "partial_check_node", "u1524_rankn_i64_cumsum_tensor")


def config(expected):
    raw, _ = C.read(HERE / "contract.json")
    C.need(C.identity(raw)["sha256"] == expected, "exact caller-bound candidate contract")
    value = C.decode(raw)
    return value


def definitions(raw):
    result = {}
    for match in HEADER.finditer(raw):
        name = match[1].decode("ascii")
        end = raw.find(b"\nend\n", match.end())
        C.need(end >= 0 and name not in result, "complete unique defined HIA body")
        result[name] = raw[match.start():end + 5]
    C.need(result, "nonempty complete definition population")
    return result


def pin(value):
    return {key:value[key] for key in ("bytes", "sha256")}


def original_builder(inputs, base, contract):
    original = inputs.module(base / "tools/current_runtime/linker_image16_v1/portable.py",
        "cumsum_ad_unchanged_image16_wrapper",
        contract["base_inputs"]["tools/current_runtime/linker_image16_v1/portable.py"])
    module, derived, proof = original.module()
    ledger_path = C.relative(C.ROOT, contract["parent_native_namespace"] + "/native-build-edits.json")
    ledger = C.decode(inputs.read(ledger_path, contract["repository_inputs"][ledger_path.relative_to(C.ROOT).as_posix()]))
    recorded = C.apply_edits(derived, ledger)
    C.need(C.identity(recorded) == contract["recorded_builder"], "unchanged complete recorded image16 builder")
    result = types.ModuleType("cumsum_ad_original_recorded_builder")
    result.__file__ = module.__file__
    result.__dict__.update({key:value for key,value in module.__dict__.items() if key.startswith("_IMAGE16_")})
    exec(compile(recorded, str(HERE / "source.py") + ":original-parser-only", "exec",
                 dont_inherit=True, optimize=0), result.__dict__)
    C.need(result.LIMITS == contract["limits"] and result.COMPILER == contract["compiler"]["sha256"]
           and result.LINKER == contract["linker"]["sha256"]
           and result.SUPPORT["owners"] == contract["Owner_source"]["sha256"]
           and result.SUPPORT["rng03"] == contract["RNG_source"]["sha256"],
           "all original budgets and exact existing native tools/support")
    return result, derived, recorded, proof


def reconstruct(inputs, contract):
    model = C.decode(inputs.read(HERE / "model.json", contract["local_inputs"]["model.json"]))
    parent = C.decode(inputs.read(C.relative(C.ROOT, model["parent_plan"]["path"]), pin(model["parent_plan"])))
    C.need(model["source"] == C.SOURCE and model["kind"] == 63290 and model["opcode"] == 193
           and model["complete_function_count"] == 3912 and model["global_exports"] == 3923
           and model["total_native_defined_functions"] == 3940 and model["units_planned"] == 64
           and model["total_call_sites"] == 43627 and model["predicted_external_call_sites"] == 32760
           and model["original_strict_threshold"] == 32768
           and parent["source"] == model["parent_source"] == contract["parent_source"],
           "separate exact F32 cumsum derivative candidate; no parent numerical qualification")
    ledger = C.decode(inputs.read(HERE / "unit-edits.json", contract["local_inputs"]["unit-edits.json"]))
    layers = {row["unit"]:row for row in ledger["layers"]}
    C.need(len(layers) == 6 and len(ledger["layers"]) == 6 and ledger["edits"] == 12,
           "six complete parent units and twelve exact source edits")
    originals, current, old_functions, new_functions = {}, {}, {}, {}
    for row in parent["unit_roster"]:
        name = row["name"]
        original = inputs.read(C.relative(C.ROOT, contract["parent_source_namespace"] + "/" + row["path"]), row["source"])
        originals[name] = original
        C.need(b"63290" not in original, "new node tag absent from every original unit")
        if name in layers:
            layer = layers[name]
            C.need(C.identity(original) == pin(layer["before"]), "whole unit beforeimage")
            edited = original
            for item in layer["edits"]:
                before, after = item["before"].encode("ascii"), item["after"].encode("ascii")
                at = item["character_offset"]
                C.need(type(at) is int and 0 <= at <= len(edited)
                       and edited[at:at + len(before)] == before,
                       "complete exact running source edit coordinates")
                edited = edited[:at] + after + edited[at + len(before):]
            inverse = edited
            for item in reversed(layer["edits"]):
                before, after = item["before"].encode("ascii"), item["after"].encode("ascii")
                at = item["character_offset"]
                C.need(inverse[at:at + len(after)] == after, "complete reverse source edit")
                inverse = inverse[:at] + before + inverse[at + len(after):]
            independent = original
            for item in sorted(layer["edits"], key=lambda item:item["original_character_offset"], reverse=True):
                before, after = item["before"].encode("ascii"), item["after"].encode("ascii")
                at = item["original_character_offset"]
                C.need(independent[at:at + len(before)] == before, "independent original-coordinate context")
                independent = independent[:at] + after + independent[at + len(before):]
            C.need(inverse == original and independent == edited and C.identity(edited) == pin(layer["after"]),
                   "whole forward and both independent coordinate routes")
            actual = inputs.read(HERE / "units" / (name + ".hepta"), pin(layer["after"]))
            C.need(actual == edited, "complete frozen afterimage equals derived unit")
        else:
            actual = original
        current[name] = actual
        if name.startswith("main_"):
            for target, body in definitions(original).items():
                C.need(target not in old_functions, "one complete original core definition")
                old_functions[target] = body
            for target, body in definitions(actual).items():
                C.need(target not in new_functions, "one complete candidate core definition")
                new_functions[target] = body
    C.need(set(new_functions) == set(old_functions) | set(NEW)
           and len(old_functions) == 3908 and len(new_functions) == 3912,
           "all original definitions plus exactly four new real HIA definitions")
    changed = sorted(name for name in old_functions if old_functions[name] != new_functions[name])
    C.need(changed == sorted(CHANGED)
           and current["rng03"] == originals["rng03"] and current["owners"] == originals["owners"],
           "exact three existing bodies changed; all3905 other bodies and both support units unchanged")
    for name in (*NEW, *CHANGED):
        fragment = inputs.read(HERE / "bodies" / (name + ".hia"),
                               contract["local_inputs"]["bodies/" + name + ".hia"])
        C.need(new_functions[name] == fragment, "complete exact declared body fragment")
    order = parent["whole_original_topological_function_order"]
    C.need(len(order) == len(set(order)) == 3908 and set(order) == set(old_functions)
           and model["new_body_order"] == list(NEW), "complete declared aggregate body order")
    aggregate = ("hia-asm.v1 hepta.hia.program.v8 " + model["runtime_name"] + "\n").encode("ascii")
    aggregate += b"".join(new_functions[name] for name in (*order, *NEW))
    C.need(C.identity(aggregate) == C.SOURCE, "whole explicit new unit-body aggregate")
    manifest_raw = inputs.read(HERE / "manifest.json", contract["local_inputs"]["manifest.json"])
    C.need(C.decode(manifest_raw) == model["manifest"] and C.identity(manifest_raw) == model["manifest_identity"],
           "complete original-format candidate manifest")
    C.need(set(current) == {row["name"] for row in model["unit_roster"]} and len(current) == 64,
           "same64 module population")
    for row in model["unit_roster"]:
        C.need(C.identity(current[row["name"]]) == row["source"], "every complete unit identity")
    return model, aggregate, current, manifest_raw


def verify_original_parser(inputs, base, contract, model, directory, aggregate, units, manifest_raw):
    builder, _, _, _ = original_builder(inputs, base, contract)
    expected = {directory / "runtime.hepta":aggregate, directory / "manifest.json":manifest_raw}
    expected.update({C.relative(directory, row["path"]):units[row["name"]] for row in model["unit_roster"]})
    def bind(path, digest=None):
        C.need(path in expected, "original complete parser requested only declared source")
        data = inputs.read(path, C.identity(expected[path]))
        C.need(data == expected[path] and (digest is None or C.identity(data)["sha256"] == digest),
               "whole source content and original parser digest")
        return data
    runtime, parsed, summary = builder.check_sources(model["manifest"], directory, bind)
    C.need(runtime == aggregate and len(parsed) == 64
           and summary == dict(source_sha256=C.SOURCE["sha256"],
                functions=3912, blocks=model["manifest"]["runtime"]["blocks"],
                instructions=model["manifest"]["runtime"]["instructions"],
                units_planned=64, complete_core_bodies_matched=3912,
                global_exports=3923, module_dependencies=model["module_dependencies"]),
           "all complete original check_sources fields and exact full-body/ABI/module-DAG coverage")
    metrics = []
    for entry, raw, unit in parsed:
        count = external = 0
        for body in unit["definitions"].values():
            for target in builder.CALL.findall(body):
                count += 1
                if target.decode("ascii") in unit["imports"]:
                    external += 1
        if entry["name"].startswith("main_"):
            for key in ("functions", "blocks", "instructions"):
                C.need(unit[key] <= model["packing_limits"][key], "unchanged original source packing " + key)
        metrics.append(dict(name=entry["name"], all_call_sites=count, predicted_external_call_sites=external))
    C.need(metrics == model["complete_unit_call_metrics"]
           and sum(row["all_call_sites"] for row in metrics) == 43627
           and sum(row["predicted_external_call_sites"] for row in metrics) == 32760 < 32768,
           "complete occurrence-based call census; unchanged strict external cap")
    return summary, metrics


def complete_probe_source(inputs, base, contract, model):
    probe = inputs.module(HERE / "probe.py", "cumsum_ad_probe_source_only",
                          contract["local_inputs"]["probe.py"])
    source = types.SimpleNamespace(original_builder=original_builder, reconstruct=reconstruct)
    _, _, joint, ledger, facts = probe.original_variant(inputs, base, contract, model, source)
    return dict(schema="heptatorch.main3908.cumsum-autograd-f32.complete-probe-source.v1",
                source=C.SOURCE, complete_composition=ledger, complete_source_facts=facts,
                joint=C.identity(joint), compiler_executed=False, probe_executed=False,
                native_qualified=False, Generator131_qualified=False)


def emit(base, directory, contract):
    directory = Path(directory).absolute()
    C.need(directory.resolve() == directory and not directory.exists(), "fresh canonical candidate source directory")
    inputs = C.bind_inputs(base, contract)
    model, aggregate, units, manifest_raw = reconstruct(inputs, contract)
    directory.mkdir(parents=True)
    C.write_new(directory / "runtime.hepta", aggregate)
    C.write_new(directory / "manifest.json", manifest_raw)
    for row in model["unit_roster"]:
        C.write_new(C.relative(directory, row["path"]), units[row["name"]])
    summary, metrics = verify_original_parser(inputs, base, contract, model, directory, aggregate, units, manifest_raw)
    probe_source = complete_probe_source(inputs, base, contract, model)
    C.save(directory / "probe-source-report.json", probe_source)
    probe_pin = C.identity(C.read(directory / "probe-source-report.json")[0])
    report = dict(schema="heptatorch.main3908.cumsum-autograd-f32.actual-CPython-source.v1",
        status="PASS_COMPLETE_CANDIDATE_SOURCE_ORIGINAL_PARSER_ONLY", source=C.SOURCE,
        complete_original_source_check=summary, complete_unit_call_metrics=metrics,
        complete_probe_source_report=probe_pin, probe_all_calls=43635, probe_external_calls=32767,
        original_units=64, changed_units=6, original_unchanged_core_bodies=3905,
        changed_original_core_bodies=3, new_core_bodies=4, complete_unit_inverse=True,
        complete_input_custody=inputs.finish(), CPython_source_executed=True,
        compiler_executed=False, native_executed=False, Torch_executed=False, numeric_qualified=False)
    C.save(directory / "source-report.json", report)
    return report


def readback(base, directory, contract):
    inputs = C.bind_inputs(base, contract)
    model, aggregate, units, manifest_raw = reconstruct(inputs, contract)
    summary, metrics = verify_original_parser(inputs, base, contract, model, directory, aggregate, units, manifest_raw)
    raw, physical = C.read(directory / "source-report.json")
    report = C.decode(raw)
    C.need(report["schema"] == "heptatorch.main3908.cumsum-autograd-f32.actual-CPython-source.v1"
           and report["status"] == "PASS_COMPLETE_CANDIDATE_SOURCE_ORIGINAL_PARSER_ONLY"
           and report["source"] == C.SOURCE and report["complete_original_source_check"] == summary
           and report["complete_unit_call_metrics"] == metrics and report["complete_unit_inverse"] is True
           and (report["original_units"], report["changed_units"], report["original_unchanged_core_bodies"],
                report["changed_original_core_bodies"], report["new_core_bodies"]) == (64, 6, 3905, 3, 4)
           and report["CPython_source_executed"] is True
           and all(report[key] is False for key in ("compiler_executed", "native_executed", "Torch_executed", "numeric_qualified")),
           "entire successful fresh source receipt remains SOURCE-only")
    probe_raw = inputs.read(directory / "probe-source-report.json", report["complete_probe_source_report"])
    probe_source = complete_probe_source(inputs, base, contract, model)
    C.need(C.canonical(C.decode(probe_raw)) == C.canonical(probe_source)
           and report["probe_all_calls"] == 43635 and report["probe_external_calls"] == 32767,
           "full original probe composition, all ABI/provider/call records and unchanged strict cap")
    for path, fact in report["complete_input_custody"].items():
        actual, current = C.read(path, {key:fact[key] for key in ("bytes", "sha256")})
        C.need(current == fact, "all original source-producer physical inputs unchanged")
    C.need(C.read(directory / "source-report.json") == (raw, physical), "complete source receipt physical stability")
    return dict(report=C.identity(raw), complete_result=report,
                complete_probe_source=probe_source, complete_readback=inputs.finish())


def main():
    C.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    contract = config(args.contract_sha256)
    result = emit(args.base.absolute(), args.output, contract)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
