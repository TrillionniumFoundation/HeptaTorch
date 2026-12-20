#!/usr/bin/env python3
"""Compile the new execution package and inspect its exact APIs without running a child."""
import argparse
import ast
import hashlib
import inspect
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
COMMON = {"bytes":7217,"sha256":"cb8a8eab33b37107eda83df2aec06c0d250570174abb84e6accf5cfc6a3028e9"}
common_raw = (HERE / "common.py").read_bytes()
if {"bytes":len(common_raw),"sha256":hashlib.sha256(common_raw).hexdigest()} != COMMON:
    raise ValueError("complete execution source-check common")
C = types.ModuleType("original35_execution_source_common")
C.__file__ = str(HERE / "common.py")
exec(compile(common_raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def check(repository, spec, inputs):
    counts = {"process_starts":0,"Torch_imports":0,"network_connections":0,"FFI_calls":0}
    def audit(event,args):
        category = None
        if event.startswith(("subprocess.","os.exec","os.spawn")) or event in (
                "os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"):
            category = "process_starts"
        elif event == "import" and str(args[0]).split(".")[0] == "torch":
            category = "Torch_imports"
        elif event in ("socket.connect","socket.bind"):
            category = "network_connections"
        elif event == "ctypes.dlopen":
            category = "FFI_calls"
        if category is not None:
            counts[category] += 1
            raise RuntimeError("execution source checker cannot perform "+category)
    sys.addaudithook(audit)
    compiled = {}
    for name,pin in spec["execution_sources"].items():
        if not name.endswith(".py"):
            continue
        path = repository / C.NS / name
        raw = inputs.bind(path,pin)
        tree = ast.parse(raw,filename=str(path))
        code = compile(tree,str(path),"exec",dont_inherit=True,optimize=0)
        C.need(code.co_filename == str(path), "actual source filename")
        compiled[name] = {"identity":C.identity(raw),"co_filename":code.co_filename,
                         "complete_compilation":True,"executed_by_compile":False}
    modules = {name:C.module(repository / C.NS / name,spec["execution_sources"][name],inputs,
                    "original35_source_api_"+name.replace(".","_"))
               for name in ("run.py","activation.py","reference.py","source_receipts.py","archive.py")}
    expected = {
        "run.py":{"receipts":["args","spec","inputs","invoke"],
                  "active_source":["args","spec","inputs","invoke"],
                  "reference":["args","spec","inputs","invoke"],
                  "cold":["args","spec","inputs","invoke"],
                  "inputs_phase":["args","spec","inputs","invoke"],
                  "generator_phase":["args","spec","inputs","invoke","phase"],
                  "f64":["args","spec","inputs","invoke"],
                  "original35":["args","spec","inputs","invoke"],
                  "finalize":["args","spec","inputs"]},
        "activation.py":{"activate":["C","repository","spec","inputs"],
                         "admit_fresh_active402":["C","repository","path","active","inputs"],
                         "F64_complete_proof_controls":["C","repository","active","inputs"],
                         "Generator_composition_controls":["C","repository","active","inputs"]},
        "reference.py":{"install":["C","repository","output","spec","inputs","invoke","environment"]},
        "source_receipts.py":{
            "admit_original402":["repository","qualification","parent_contract_raw","inputs"],
            "admit_Generator64":["repository","active_contract_raw","common","inputs","qualification","semantic_evidence"]},
        "archive.py":{"package":["args","spec","inputs"]}}
    actual = {}
    for module_name,names in expected.items():
        actual[module_name] = {}
        for name,parameters in names.items():
            observed = list(inspect.signature(getattr(modules[module_name],name)).parameters)
            C.need(observed == parameters, "entire cross-file callable signature")
            actual[module_name][name] = observed
    C.need(modules["run.py"].PHASES == ("receipts","active-source","reference","cold","inputs",
           "generator-source","generator-prepare","f64","original35"),
           "ordered exact source/native/reference/application phases")
    disabled = dict(spec,execution_enabled=False,actual_source_activation=None)
    try:
        C.enabled(disabled)
    except ValueError:
        rejected = True
    else:
        rejected = False
    C.need(rejected,"a missing actual source activation cannot execute")
    assets = C.decode(inputs.bind(repository / C.NS / "runtime-inputs.json",spec["runtime_inputs"]))
    C.need(assets["asset_count"] == len(assets["assets"]) == 55
           and assets["asset_bytes"] == sum(pin["bytes"] for pin in assets["assets"].values())
           and assets["archive_decoded_here"] is False, "entire additional runtime asset metadata")
    repair_raw = inputs.bind(C.relative(repository,spec["F64_boundary_repair"]["path"]),spec["F64_boundary_repair"])
    repair = C.decode(repair_raw)
    before,after = (repair[key].encode("ascii") for key in ("complete_before","complete_after"))
    C.need(len(repair["complete_edits"]) == 1
           and C.identity(before) == {key:repair["original"][key] for key in ("bytes","sha256")}
           and C.identity(after) == {key:repair["current"][key] for key in ("bytes","sha256")}
           and C.git_blob(before) == repair["original"]["blob_sha"]
           and C.git_blob(after) == repair["current"]["blob_sha"], "complete exact F64 original and correction")
    edit = repair["complete_edits"][0]
    at = edit["byte_offset"]
    left,right = edit["before"].encode("ascii"),edit["after"].encode("ascii")
    C.need(at == edit["character_offset"] and before[at:at+len(left)] == left
           and after == before[:at]+right+before[at+len(left):]
           and before == after[:at]+left+after[at+len(right):],
           "one complete F64 proof expression with entire forward and reverse")
    compile(after, str(repository / repair["path"]), "exec", dont_inherit=True, optimize=0)
    if spec["actual_source_activation"] is None:
        boundary = {"status":"HOLD_COMPLETE_ACTIVATION_REQUIRED",
                    "actual_current_F64_control_executed":False}
        composition_boundary = {"status":"HOLD_COMPLETE_ACTIVATION_REQUIRED",
                                "actual_Generator_source_control_executed":False}
    else:
        active = modules["activation.py"].activate(C,repository,spec,inputs)
        boundary = modules["activation.py"].F64_complete_proof_controls(C,repository,active,inputs)
        composition_boundary = modules["activation.py"].Generator_composition_controls(
            C,repository,active,inputs)
    C.need(counts == {"process_starts":0,"Torch_imports":0,"network_connections":0,"FFI_calls":0},
           "all exact source-only audit counts remain zero")
    return {"complete_compiled_sources":compiled,"complete_actual_API_signatures":actual,
            "execution_disabled_without_actual_receipts":rejected,
            "complete_runtime_asset_metadata_identity":C.identity(inputs.bind(
                repository / C.NS / "runtime-inputs.json",spec["runtime_inputs"])),
            "runtime_archive_payloads_decoded":False,
            "complete_F64_proof_boundary_controls":boundary,
            "complete_Generator_composition_controls":composition_boundary,"audit_counts":counts,
            "old402_replayed_as_active402":False,"native_or_Torch_executed":False}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    C.isolated()
    C.need(args.repository.is_absolute() and args.repository.resolve(strict=True) == args.repository
           and args.output.is_absolute() and args.output.resolve() == args.output
           and not args.output.exists() and not args.output.is_relative_to(args.repository),
           "explicit source root and fresh external source report")
    args.output.mkdir(parents=True)
    inputs = C.Inputs()
    report = {"schema":"heptatorch.main3908.original35.execution-source-preflight.v1",
              "status":"FAIL","execution_contract_sha256":args.contract_sha256,
              "repository":str(args.repository),"CPython_executed":True,
              "native_executed":False,"Torch_executed":False,"archive_decoded":False,
              "numeric_qualification_granted":False,"error":None}
    code = 1
    try:
        unused,spec = C.contract(args.repository,args.contract_sha256,inputs)
        report.update(check(args.repository,spec,inputs))
        report["complete_input_rechecks"] = inputs.recheck()
        report["status"] = "PASS_COMPLETE_EXECUTION_PACKAGE_SOURCE_ONLY"
        code = 0
    except BaseException:
        report["error"] = traceback.format_exc()
        print(report["error"],file=sys.stderr,flush=True)
    finally:
        report["complete_inputs"] = inputs.rows
        C.report(args.output / "report.json",report)
        print(json.dumps({"status":report["status"],"report":"report.json",
              "native_executed":False,"Torch_executed":False},sort_keys=True),flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
