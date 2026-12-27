#!/usr/bin/env python3
"""Execute all original 680/444/1464 dtype cases on both paired native clients."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor, as_completed
import gc
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).absolute().parent
SPEC = importlib.util.spec_from_file_location("retained_regression", HERE / "regression_r47.py")
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
UNIT_ENTRY = HERE / "native_build_binding_r48.py"
UNIT_SPEC = importlib.util.spec_from_file_location("native_unit_binding", UNIT_ENTRY)
UNIT = importlib.util.module_from_spec(UNIT_SPEC)
UNIT_SPEC.loader.exec_module(UNIT)
ORIGINAL_ROOT = "/home/qq/HeptaTorch-work/"
REFERENCES = {
    "all680": ORIGINAL_ROOT + "r46-all680-fill-root-v1/reference-v1/REPORT.json",
    "half444": ORIGINAL_ROOT + "r46-missing-dtype-root-v1/boundary-reference-v2/REPORT.json",
    "integer1464": ORIGINAL_ROOT + "r46-missing-dtype-root-v1/integer-boundary-reference-v2/REPORT.json"}
COUNTS = {"all680": 680, "half444": 444, "integer1464": 1464}
WORKER_ROOT = ORIGINAL_ROOT + "r46-remaining-dtype-scalar-protocol-precision-v1/final-client-six-preparation-v1/code/"
CURRENT_BINDING = '''raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"])
O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
for entry in q["control_inputs"].values():read(entry)
read(q["native"])
VALIDATOR=types.ModuleType("current_cold_build_validator")
VALIDATOR.__file__=q["validator"]["path"]
exec(compile(read(q["validator"]),VALIDATOR.__file__,"exec"),VALIDATOR.__dict__)
current_inputs=VALIDATOR.check_inputs(Path(q["assembly"]),Path(q["native"]["path"]))
assert current_inputs["native"]=={k:q["native"][k]for k in("bytes","sha256")}
UNIT=types.ModuleType("current_hia_unit_binding")
exec(compile(read(q["unit_validator"]),q["unit_validator"]["path"],"exec"),UNIT.__dict__)
current_units=UNIT.check_unit_binding(Path(q["assembly"]),Path(q["native"]["path"]))
for entry in q["client14"].values():read(entry)
for entry in q["owner_dependencies"].values():read(entry)
'''


def functions(source):
    lines = source.splitlines(keepends=True)
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def adapt_worker(source, kind):
    prefix_end = source.index(b"raw=sys.stdin.buffer.read();q=json.loads(raw);")
    reference_start = source.index(b'ref=json.loads(read(q["reference"]));')
    reference_end = source.index(b'H=json.loads(read(q["combined_handoff"]));')
    body_start = source.index(b"children=[]\ndef audit(event,args):")
    body = source[body_start:]
    changes = []
    if kind != "all680":
        old = (b'ba=authority(q["boundary_reference_authority"])\n'
               b'assert ba["timeout_seconds"]==300 and ba["memory_max_bytes"]==4294967296\n')
        R.require(body.count(old) == 1, "exact historical boundary authority block required")
        body = body.replace(old, b"")
        changes.append({"before": old.decode(), "after": ""})
        old = b'B["plan"]==q["boundary_plan"]'
        new = b'all(B["plan"][k]==q["boundary_plan"][k]for k in("bytes","sha256"))'
        R.require(body.count(old) == 1, "exact historical plan path binding required")
        body = body.replace(old, new)
        changes.append({"before": old.decode(), "after": new.decode()})
    before = b'report["actual_children"]=children\n'
    after = (before + b'report["current_cold_binding"]=current_inputs\n'
             b'report["current_unit_binding"]=current_units\n'
             b'report["historical_endpoint_binding_replaced"]=True\n'
             b'report["current_inputs_unchanged"]=VALIDATOR.check_inputs(Path(q["assembly"]),Path(q["native"]["path"]))==current_inputs\n'
             b'assert report["current_inputs_unchanged"]\n'
             b'assert UNIT.check_unit_binding(Path(q["assembly"]),Path(q["native"]["path"]))==current_units\n')
    R.require(body.count(before) == 1, "one final worker input check required")
    body = body.replace(before, after)
    result = source[:prefix_end] + CURRENT_BINDING.encode() + source[reference_start:reference_end] + body
    R.require(functions(result) == functions(source), "all original worker functions must remain byte-identical")
    return result, {"original": R.pin(source), "adapted": R.pin(result),
                    "all_original_functions_byte_identical": True, "function_names": sorted(functions(source)),
                    "original_reference_validation_byte_identical": True,
                    "binding_replacement": "historical build chain replaced by current 82+14+14 cold binding",
                    "boundary_binding_edits": changes, "test_population_changed": False,
                    "numerical_tolerances_changed": False}


def restore(records, descriptor, target):
    raw = records.extended(descriptor)
    R.write_exact(target, raw)
    return {"path": str(target), **R.pin(raw)}


def run_group(directory, request, count):
    process = R.run_process([sys.executable, "-I", "-S", "-B", str(directory / "worker.py")],
                            directory, "worker", 600, directory / "REQUEST.json")
    row = {"group": directory.name, "cases": count, "worker": process, "status": "FAIL"}
    result_path = directory / "actual/REPORT.json"
    if result_path.is_file():
        result_raw = R.read(result_path)
        result = R.decode(result_raw)
        row.update(result=R.pin(result_raw), matched=result.get("matched", 0),
                   observed=result.get("observed", result.get("captured", 0)),
                   original_functions_byte_identical=True, error=result.get("error"),
                   replay=result.get("replay", {}).get("all_wire_bytes_equal", False))
        if process["status"] == "PASS" and result["status"].startswith("PASS_") and row["matched"] == count:
            row["status"] = "PASS"
        del result, result_raw
    try:
        row["trace_archive"] = R.archive_cases(directory)
    except Exception as error:
        row.update(status="FAIL", archive_error=str(error), archive_traceback=traceback.format_exc())
    R.save(directory / "GROUP.json", row)
    print(json.dumps({key: row.get(key) for key in ("group", "status", "matched", "cases", "error")}), flush=True)
    return row


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("assembly", "native", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--groups", nargs="+", choices=tuple(REFERENCES), default=list(REFERENCES))
    parser.add_argument("--clients", nargs="+", choices=("canonical", "matching"), default=["canonical", "matching"])
    parser.add_argument("--max-workers", choices=(1, 2), type=int, default=2)
    args = parser.parse_args(arguments)
    R.require(sys.version_info >= (3, 12) and not sys.flags.optimize, "unoptimized Python 3.12+ required")
    assembly, native, output = args.assembly.absolute(), args.native.absolute(), args.output.absolute()
    R.nonsymlink(output)
    output.mkdir(parents=True, exist_ok=False)
    (output / "records").mkdir()
    (output / "groups").mkdir()
    checker, _ = R.verified_checker()
    inputs = checker(assembly, native)
    unit_inputs = UNIT.check_unit_binding(assembly, native)
    index = R.decode(R.read(assembly / "ASSEMBLED_FILES.json"))
    records = R.Records(output / "records", None)
    records.extended(R.MESSAGES_REFERENCE)
    archive = records.extended_archive
    report = {"schema": "heptatorch.dtype-six-native-regression.r47.v1", "status": "RUNNING", "groups": [],
              "inputs": inputs, "unit_binding": unit_inputs, "torch_executed": False, "full_pytorch_rewrite_complete": False,
              "entry": R.pin(R.read(Path(__file__).absolute())), "reference_archive": R.COMPLEX_ARCHIVE_PIN,
              "maximum_parallel_workers": args.max_workers}
    R.save(output / "REPORT.json", report)
    R.write_exact(output / "CONTROLLER.py", R.read(Path(__file__).absolute(), report["entry"]))
    prepared = []
    all_reference = restore(records, archive.pin_path(REFERENCES["all680"]), output / "records/all680-reference.json")
    reference_data = R.decode(R.read(Path(all_reference["path"])))
    original_method = reference_data["original_method"]
    del reference_data
    for kind in dict.fromkeys(args.groups):
        original_worker = archive.pin_path(WORKER_ROOT + "NATIVE_" + kind.upper() + ".py")
        source = records.extended(original_worker)
        adapted, adaptation = adapt_worker(source, kind)
        original_reference = archive.pin_path(REFERENCES[kind])
        boundary_reference = boundary_plan = None
        if kind != "all680":
            boundary_reference = restore(records, original_reference, output / "records" / (kind + "-reference.json"))
            original_plan = R.decode(R.read(Path(boundary_reference["path"])))["plan"]
            boundary_plan = restore(records, original_plan, output / "records" / (kind + "-plan.json"))
        for client in dict.fromkeys(args.clients):
            directory = output / "groups" / (kind + "-" + client)
            (directory / "helpers").mkdir(parents=True)
            dependencies = {}
            for filename, logical in R.HELPERS.items():
                path = directory / "helpers" / filename
                R.write_exact(path, records.get(logical))
                dependencies["observer" if filename == "owner_observer.py" else "client"] = {"path": str(path), **R.file_pin(path)}
            R.write_exact(directory / "worker.original.py", source)
            R.write_exact(directory / "worker.py", adapted)
            R.save(directory / "ADAPTATION.json", adaptation)
            client_root = assembly / ("client14" if client == "matching" else "canonical-client14")
            client_index = index["client14" if client == "matching" else "canonical_client14"]
            source_index = {"path": str(assembly / "ASSEMBLED_FILES.json"), **R.file_pin(assembly / "ASSEMBLED_FILES.json")}
            request = {"kind": kind, "client_kind": client, "assembly": str(assembly),
                       "native": {"path": str(native), **inputs["native"]}, "output": str(directory / "actual"),
                       "reference": all_reference, "original_method": original_method,
                       "boundary_reference": boundary_reference, "boundary_plan": boundary_plan,
                       "client_root": str(client_root),
                       "client14": {name: {"path": str(client_root / name), **value} for name, value in client_index.items()},
                       "source_index": source_index, "effective_source_index": source_index,
                       "item_overlay_handoff": None, "client_proposal": source_index,
                       "owner_dependencies": dependencies,
                       "validator": {"path": str(R.QUALIFIER), **R.file_pin(R.QUALIFIER)},
                       "unit_validator": {"path": str(UNIT_ENTRY), **R.file_pin(UNIT_ENTRY)},
                       "control_inputs": {"worker": {"path": str(directory / "worker.py"), **R.pin(adapted)},
                                          "original_worker": {"path": str(directory / "worker.original.py"), **R.pin(source)}}}
            R.save(directory / "REQUEST.json", request)
            R.save(directory / "ORIGINALS.json", {"worker": original_worker, "reference": original_reference})
            prepared.append((directory, request, COUNTS[kind]))
    report["preparation_archive_cache_bytes_released"] = sum(len(raw) for raw in archive.cache.values())
    archive.cache.clear()
    del archive, records
    gc.collect()
    R.save(output / "REPORT.json", report)
    with ThreadPoolExecutor(max_workers=args.max_workers) as pool:
        futures = [pool.submit(run_group, directory, request, count) for directory, request, count in prepared]
        for future in as_completed(futures):
            report["groups"].append(future.result())
            R.save(output / "REPORT.json", report)
    report["inputs_unchanged"] = checker(assembly, native) == inputs
    report["unit_binding_unchanged"] = UNIT.check_unit_binding(assembly, native) == unit_inputs
    report["observed"] = sum(row.get("observed", 0) for row in report["groups"])
    report["matched"] = sum(row.get("matched", 0) for row in report["groups"])
    report["status"] = "PASS" if (all(row["status"] == "PASS" for row in report["groups"])
                                  and report["inputs_unchanged"] and report["unit_binding_unchanged"]) else "FAIL"
    R.save(output / "REPORT.json", report)
    print(json.dumps({key: report[key] for key in ("status", "observed", "matched")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
