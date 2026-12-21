"""Two independent candidate64 compilations with unchanged tools, process, ELF and machine-stack gates."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "54f3849ccdd8899cc50a1c168f9e6a45c3819dfa94d135cf751e3ab075022445":
    raise ValueError("whole candidate common")
C = types.ModuleType("cumsum_ad_cold_common")
C.__file__ = str(_path)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), C.__dict__)
C.need(_path.read_bytes() == _raw, "common whole import readback")


def modules(inputs, base, contract):
    source = inputs.module(HERE / "source.py", "cumsum_ad_full_source", contract["local_inputs"]["source.py"])
    elf = inputs.module(HERE / "relocations.py", "cumsum_ad_full_ELF", contract["local_inputs"]["relocations.py"])
    old = inputs.module(base / "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py",
        "cumsum_ad_original_native_reader",
        contract["base_inputs"]["tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"])
    process = inputs.module(base / "tests/current_runtime_process.py", "cumsum_ad_original_supervisor",
                           contract["base_inputs"]["tests/current_runtime_process.py"])
    parent_path = C.relative(C.ROOT, contract["parent_native_namespace"])
    parent_contract = C.decode(inputs.read(parent_path / "contract.json", contract["parent_native_contract"]))
    original_cold = inputs.module(parent_path / "cold.py", "cumsum_ad_parent_argument_reader",
                                  parent_contract["local_inputs"]["cold.py"])
    parent_source = inputs.module(C.relative(C.ROOT, contract["parent_cumsum_namespace"] + "/common.py"),
        "cumsum_ad_parent_full_admission", contract["parent_cumsum_common"])
    probe = inputs.module(HERE / "probe.py", "cumsum_ad_complete_probe", contract["local_inputs"]["probe.py"])
    return source, elf, old, process, original_cold, parent_source, probe


def parent_binding(inputs, contract, parent_module, parent_gate, base, upstream, context):
    parent_env = parent_module.load(C.ROOT, contract["parent_cumsum_contract"]["sha256"], active=True)
    bound = parent_module.binding(parent_env, parent_gate, base, upstream, context)
    C.need(bound["source"] == contract["parent_source"]
           and bound["units_per_cold"] == 64 and bound["runtime_compiler_linker_children"] == 130
           and bound["fresh_linker_children"] == 8
           and bound["actual_ELF_relocation_rows_bound_per_cold"] == 32729
           and bound["strict_global_relocation_limit"] == 32768
           and bound["current_numeric_qualification"] is False,
           "entire real parent build/source/tool proof; not inherited candidate numerical acceptance")
    parent_env["inputs"].finish()
    return bound


def check_arguments(output, report, contract, original_reader):
    original_reader.check_native_arguments(output, report, contract)
    proof = report["actual_process_recording_derivation"]
    C.need(proof["explicit_candidate_source"] == C.SOURCE
           and proof["original3908_numeric_qualification_transferred"] is False
           and proof["complete_fresh_candidate_source_readback"]["complete_result"]["source"] == C.SOURCE
           and proof["complete_fresh_candidate_source_readback"]["complete_result"]["status"] ==
               "PASS_COMPLETE_CANDIDATE_SOURCE_ORIGINAL_PARSER_ONLY",
           "same candidate source receipt inside unchanged complete native process recording")


def compare_products(output, reports):
    names = ["heptatorch", "runtime.hepta", "manifest.json", "link.request.bin"]
    names += [row["name"] + suffix for row in reports["a"]["units"] for suffix in (".hepta", ".o")]
    C.need(len(names) == len(set(names)) == 132, "all132 independent cold products")
    compared = []
    for name in names:
        left, lf = C.read(output / "cold/a/native" / name)
        right, rf = C.read(output / "cold/b/native" / name)
        C.need(left == right and (lf["stat"]["st_dev"], lf["stat"]["st_ino"]) !=
               (rf["stat"]["st_dev"], rf["stat"]["st_ino"]), "whole independent cold bytes and distinct inodes " + name)
        compared.append(dict(path=name, identity=C.identity(left), distinct_inodes=True))
    return compared


def execute(base, upstream, parent_gate, output, context_path, contract):
    output = Path(output).absolute()
    C.need(output.resolve() == output and not output.exists(), "new candidate double-cold directory")
    output.mkdir(parents=True)
    result = dict(schema="heptatorch.main3908.cumsum-autograd-f32.double-cold.v1",
        status="IN_PROGRESS_CANDIDATE_DOUBLE_COLD", source=C.SOURCE, phases=[], builds={},
        native_executed=False, application_executed=False, Torch_executed=False, numeric_qualified=False,
        parent_qualification_transferred=False, complete_original_failures_preserved=True)
    try:
        inputs = C.bind_inputs(base, contract)
        source, elf, old, supervisor, original_cold, parent_module, probe = modules(inputs, base, contract)
        context_raw = inputs.read(context_path)
        context = C.decode(context_raw)
        C.need(type(context) is dict and context.get("GITHUB_REPOSITORY") == "TrillionniumFoundation/HeptaTorch",
               "complete actual parent run context")
        result.update(paths=dict(repository=str(C.ROOT), base=str(base), upstream=str(upstream),
                                 parent_gate=str(parent_gate), output=str(output), context=str(context_path)),
                      context=context, context_identity=C.identity(context_raw), contract=C.identity(inputs.read(HERE / "contract.json")))
        C.save(output / "result.json", result)
        parent_before = parent_binding(inputs, contract, parent_module, parent_gate, base, upstream, context)
        C.save(output / "complete-parent-build-before.json", parent_before)
        result["parent_build_before"] = C.identity(C.read(output / "complete-parent-build-before.json")[0])
        source.emit(base, output / "source", contract)
        fresh_source = source.readback(base, output / "source", contract)
        C.save(output / "complete-source-readback.json", fresh_source)
        result["complete_source_readback"] = C.identity(C.read(output / "complete-source-readback.json")[0])
        model = C.decode(inputs.read(HERE / "model.json", contract["local_inputs"]["model.json"]))
        reports, physical, audits = {}, {}, {}
        for side in ("a", "b"):
            parent_native = parent_gate / "cold" / side / "native"
            compiler = parent_native / "toolchain/stack-module-compiler"
            linker = parent_native / "toolchain/stack-linker-session"
            inputs.read(compiler, contract["compiler"])
            inputs.read(linker, contract["linker"])
            native = output / "cold" / side / "native"
            command = [sys.executable, "-I", "-S", "-B", str(HERE / "native_build.py"),
                "--base", str(base), "--upstream", str(upstream),
                "--manifest", str(output / "source/manifest.json"),
                "--source-root", str(output / "source"), "--compiler", str(compiler),
                "--linker", str(linker), "--output", str(native)]
            directory = output / "processes" / ("native-" + side)
            directory.mkdir(parents=True)
            intent = dict(side=side, argv=command, cwd=str(base), timeout_seconds=1800,
                          status="ENTERED_OUTCOME_PENDING")
            result["phases"].append(intent)
            result["native_executed"] = None
            C.save(output / "result.json", result)
            receipt = supervisor.execute(command, directory, 1800, cwd=base)
            intent["complete_process_receipt"] = receipt
            C.save(output / "result.json", result)
            old.check_receipt(receipt, directory)
            C.need(receipt["argv"] == command and receipt["timeout_seconds"] == 1800,
                   "unchanged exact native phase argument vector and timeout")
            reports[side], physical[side] = old.check_native(native, contract)
            check_arguments(native, reports[side], contract, original_cold)
            audits[side] = elf.audit(native, base, contract, model, reports[side])
            C.need(reports[side]["profile"] == model["manifest"]["name"]
                   and reports[side]["manifest_sha256"] == model["manifest_identity"]["sha256"]
                   and all(reports[side][key] == value for key, value in
                           fresh_source["complete_result"]["complete_original_source_check"].items()),
                   "all actual candidate source-check fields")
            intent["status"] = "PASS_COMPLETE_NATIVE_SIDE"
            result["builds"][side] = dict(report=C.identity(C.read(native / "build.json")[0]),
                native=dict(bytes=reports[side]["native_bytes"], sha256=reports[side]["native_sha256"]),
                physical=physical[side], complete_ELF_stack_audit=audits[side])
            C.save(output / "result.json", result)
        for field in ("units", "source_sha256", "functions", "blocks", "instructions", "units_planned",
                      "complete_core_bodies_matched", "global_exports", "module_dependencies", "limits",
                      "native_sha256", "native_bytes", "stack", "linker_image16_derivation",
                      "qualified_streamed_linker_derivation"):
            C.need(reports["a"][field] == reports["b"][field], "complete candidate deterministic field " + field)
        C.need(all(row["actual_ELF_relocation_rows"] == 32760 < row["strict_limit"] == 32768
                   and row["all_source_calls"] == 43627 for row in audits.values())
               and audits["a"]["original_machine_stack"] == audits["b"]["original_machine_stack"],
               "all actual complete ELF rows and original full stack predicates")
        compared = compare_products(output, reports)
        C.need(sum(len(row["processes"]) for row in reports.values()) == 130,
               "all128 independent compiler children plus two linkers; parent8 kept separate")
        native_roots = {side:output / "cold" / side / "native" for side in ("a", "b")}
        probe_result = probe.prepare(inputs, base, output / "probe64", contract, model,
                                     source, elf, reports, native_roots)
        probe_readback = probe.readback(inputs, base, output / "probe64", contract, model,
                                       source, elf, reports, native_roots)
        C.need(C.canonical(probe_readback) == C.canonical(probe_result),
               "whole independent two-probe source, compile, ELF and machine-stack readback")
        result["probe64_result"] = C.identity(C.read(output / "probe64/result.json")[0])
        parent_after = parent_binding(inputs, contract, parent_module, parent_gate, base, upstream, context)
        C.need(C.canonical(parent_after) == C.canonical(parent_before), "whole admitted parent tool/image source unchanged")
        C.save(output / "complete-parent-build-after.json", parent_after)
        C.need(source.readback(base, output / "source", contract) == fresh_source,
               "all actual candidate source and original parser records unchanged")
        result.update(status="PASS_CUMSUM_AD_F32_COMPLETE_DOUBLE_COLD_BUILD_ONLY",
            native=dict(bytes=reports["a"]["native_bytes"], sha256=reports["a"]["native_sha256"]),
            native_executed=True, core_functions=3912, units=64, newly_compiled_objects=128,
            candidate_compiler_linker_children=130, parent_fresh_linker_children=8,
            additional_probe_compiler_children=2, actual_probe_external_rows_per_side=32767,
            actual_probe_all_calls_per_side=43635, probe_application_executed=False,
            Generator131_qualified=False,
            original_strict_external_limit=32768, actual_external_rows_per_cold=32760,
            complete_compared_files=compared,
            parent_build_after=C.identity(C.read(output / "complete-parent-build-after.json")[0]),
            complete_fixed_inputs=inputs.finish(), all_fixed_inputs_unchanged=True)
    except BaseException as error:
        result.update(status="FAIL_CUMSUM_AD_CANDIDATE_DOUBLE_COLD",
                      failure=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        C.save(output / "failure.json", result["failure"])
    C.save(output / "result.json", result)
    return result


def readback(base, upstream, parent_gate, output, context, contract):
    inputs = C.bind_inputs(base, contract)
    source, elf, old, _, original_cold, parent_module, probe = modules(inputs, base, contract)
    raw = inputs.read(output / "result.json")
    report = C.decode(raw)
    C.need(report["schema"] == "heptatorch.main3908.cumsum-autograd-f32.double-cold.v1"
           and report["status"] == "PASS_CUMSUM_AD_F32_COMPLETE_DOUBLE_COLD_BUILD_ONLY"
           and report["source"] == C.SOURCE and report["context"] == context
           and report["contract"] == C.identity(inputs.read(HERE / "contract.json"))
           and report["paths"] == dict(repository=str(C.ROOT), base=str(base), upstream=str(upstream),
                parent_gate=str(parent_gate), output=str(output), context=report["paths"]["context"])
           and report["native_executed"] is True and report["all_fixed_inputs_unchanged"] is True
           and all(report[key] is False for key in
                   ("application_executed", "Torch_executed", "numeric_qualified", "parent_qualification_transferred")),
           "complete new candidate build-only status and original provenance")
    C.need(C.decode(inputs.read(Path(report["paths"]["context"]), report["context_identity"])) == context,
           "whole actual same-workspace original context")
    parent = parent_binding(inputs, contract, parent_module, parent_gate, base, upstream, context)
    for name, key in (("before", "parent_build_before"), ("after", "parent_build_after")):
        saved = C.decode(inputs.read(output / ("complete-parent-build-" + name + ".json"), report[key]))
        C.need(C.canonical(saved) == C.canonical(parent), "full original same-workspace parent proof")
    fresh_source = source.readback(base, output / "source", contract)
    C.need(C.canonical(C.decode(inputs.read(output / "complete-source-readback.json",
           report["complete_source_readback"]))) == C.canonical(fresh_source), "full candidate source check")
    model = C.decode(inputs.read(HERE / "model.json", contract["local_inputs"]["model.json"]))
    C.need([row["side"] for row in report["phases"]] == ["a", "b"]
           and all(row["status"] == "PASS_COMPLETE_NATIVE_SIDE" for row in report["phases"]),
           "exact two actual candidate sides")
    builds, images = {}, {}
    for row in report["phases"]:
        side = row["side"]
        native = output / "cold" / side / "native"
        parent_native = parent_gate / "cold" / side / "native"
        command = [sys.executable, "-I", "-S", "-B", str(HERE / "native_build.py"),
            "--base", str(base), "--upstream", str(upstream),
            "--manifest", str(output / "source/manifest.json"), "--source-root", str(output / "source"),
            "--compiler", str(parent_native / "toolchain/stack-module-compiler"),
            "--linker", str(parent_native / "toolchain/stack-linker-session"), "--output", str(native)]
        receipt = row["complete_process_receipt"]
        C.need(row["argv"] == receipt["argv"] == command and row["cwd"] == str(base)
               and row["timeout_seconds"] == receipt["timeout_seconds"] == 1800,
               "complete actual candidate native phase identity")
        old.check_receipt(receipt, output / "processes" / ("native-" + side))
        builds[side], physical = old.check_native(native, contract)
        inputs.read(native / "build.json", report["builds"][side]["report"])
        check_arguments(native, builds[side], contract, original_cold)
        elf.readback(native, contract, model, builds[side], report["builds"][side]["complete_ELF_stack_audit"])
        C.need(C.canonical(physical) == C.canonical(report["builds"][side]["physical"])
               and dict(bytes=builds[side]["native_bytes"], sha256=builds[side]["native_sha256"]) ==
                   report["builds"][side]["native"] == report["native"],
               "every candidate source/object/image physical and complete content identity")
        image_raw, fact = C.read(native / "heptatorch", report["native"])
        images[side] = dict(path=str(native / "heptatorch"), identity=C.identity(image_raw), physical=fact)
    C.need(compare_products(output, builds) == report["complete_compared_files"]
           and (report["core_functions"], report["units"], report["newly_compiled_objects"],
                report["candidate_compiler_linker_children"], report["parent_fresh_linker_children"],
                report["original_strict_external_limit"], report["actual_external_rows_per_cold"])
               == (3912, 64, 128, 130, 8, 32768, 32760),
           "all132 current products and exact candidate versus parent populations")
    inputs.read(output / "probe64/result.json", report["probe64_result"])
    probe_result = probe.readback(inputs, base, output / "probe64", contract, model, source, elf,
        builds, {side:output / "cold" / side / "native" for side in ("a", "b")})
    C.need(report["additional_probe_compiler_children"] == 2
           and report["actual_probe_external_rows_per_side"] == 32767
           and report["actual_probe_all_calls_per_side"] == 43635
           and report["probe_application_executed"] is False and report["Generator131_qualified"] is False,
           "new two probe compilation children counted separately from original130 and parent8")
    for path, fact in report["complete_fixed_inputs"].items():
        _, current = C.read(path, {key:fact[key] for key in ("bytes", "sha256")})
        C.need(current == fact, "complete original candidate input custody remains unchanged")
    C.need(inputs.read(output / "result.json") == raw, "full actual candidate receipt unchanged")
    return dict(schema="heptatorch.main3908.cumsum-autograd-f32.complete-build-admission.v1",
        status="PASS_COMPLETE_CANDIDATE_SOURCE_TOOL_ELF_STACK_DOUBLE_COLD_ONLY",
        source=C.SOURCE, native=report["native"], images=images, complete_result=report,
        whole_cold_products_compared=132, fresh_runtime_children=130,
        parent_fresh_linker_children=8, actual_ELF_relocation_rows_per_cold=32760,
        additional_probe_compiler_children=2, actual_probe_ELF_rows_per_side=32767,
        complete_probe64_ELF_stack_admission=probe_result,
        probe_application_executed=False, Generator131_qualified=False,
        original_strict_global_relocation_limit=32768, all_source_call_sites=43627,
        complete_parent_build_admission=parent, complete_source_readback=fresh_source,
        complete_readback_custody=inputs.finish(), native_executed_here=False,
        application_executed_here=False, Torch_executed_here=False, numeric_qualified=False)


def main():
    C.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("base", "upstream", "parent-gate", "output", "context"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    contract_raw, _ = C.read(HERE / "contract.json")
    C.need(C.identity(contract_raw)["sha256"] == args.contract_sha256, "exact candidate contract CLI")
    contract = C.decode(contract_raw)
    paths = [getattr(args, key).absolute() for key in ("base", "upstream", "parent_gate", "context")]
    C.need(all(path.resolve(strict=True) == path for path in paths), "canonical original runtime inputs")
    result = execute(paths[0], paths[1], paths[2], args.output, paths[3], contract)
    print(json.dumps({key:result.get(key) for key in ("status", "source", "native", "failure")}), flush=True)
    return int(result["status"] != "PASS_CUMSUM_AD_F32_COMPLETE_DOUBLE_COLD_BUILD_ONLY")


if __name__ == "__main__":
    raise SystemExit(main())
