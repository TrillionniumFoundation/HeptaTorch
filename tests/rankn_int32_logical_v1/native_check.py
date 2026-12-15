#!/usr/bin/env python3
"""Validate whole original logical executors, extended populations and source-only imports."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ADAPTER_SHA = "947a4a92f3219dddddbb621097760e6dabc52a6d3f609611e3b90c3a7ea3b873"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check():
    need(__debug__, "all complete source assertions enabled")
    adapter_path = HERE / "native_adapters.py"
    need(identity(adapter_path.read_bytes())["sha256"] == ADAPTER_SHA, "exact complete native adapter")
    adapter = load(adapter_path, "int32_logical_full_native_adapters")
    sources, proof = adapter.derive()
    reader = load(HERE / "references.py", "int32_logical_complete_reference_readers")
    observer = load(HERE / "observer.py", "int32_logical_complete_width4_reader")
    original_observer = load(ROOT / "tests/rankn_tensor/observer.py", "int32_logical_original_widths")
    need(observer.WIDTH == {**original_observer.WIDTH, 7: 4},
         "one explicit32-bit physical width with all original widths retained")
    functions = {}
    for family, count, calls, structural in ((230, 568, 1704, 24), (231, 330, 13960, 330)):
        body = sources["tests/rankn_int32_logical" + str(family) + "_v1/native.py"]
        text = body.decode()
        declarations = [node for node in ast.parse(text).body
                        if isinstance(node, ast.FunctionDef) and node.name == "bind_reference"]
        need(len(declarations) == 1, "one complete native reference admission function")
        exact_reference_body = ast.get_source_segment(text, declarations[0]).encode()
        _, reader_proof = reader.reader(family)
        need(identity(exact_reference_body) == reader_proof["current_complete_function"],
             "all reference custody predicates equal the separately validated entire original function")
        module = adapter.program(family, "native")
        replay = adapter.program(family, "replay")
        need(callable(module.main) and callable(replay.main)
             and len(module.inputs.cases()) == count and len(module.inputs.WIDTH) == 7,
             "whole original execution and replay modules import with the complete extended population")
        need(module.PINS["tests/rankn_int32_logical_v1/observer.py"] ==
             identity((HERE / "observer.py").read_bytes())["sha256"],
             "physical complete Owner reader pinned by both full executors")
        if family == 230:
            selected = [row for row in module.inputs.cases()
                        if (len(row["shape"]) in (0, 5, 64) and row["layout"] == "dense"
                            and row["pattern"] == "mixed") or row["layout"] == "all-words-vector"]
            need(len(selected) == structural, "complete retained physical structural population")
        observed_calls = 3 * count if family == 230 else sum(
            len(module.inputs.reductions(row)) for row in module.inputs.cases())
        need(observed_calls == calls, "entire declared reduction population")
        functions[str(family)] = dict(cases=count, reduction_calls=calls,
            original_grad_input_cases=5, structural_numerical_cases=structural,
            complete_reference_function_inverse=reader_proof,
            complete_execution_and_replay_imported=True)
    ast_sources = {}
    for folder in (HERE, ROOT / "tests/rankn_int32_logical230_v1",
                   ROOT / "tests/rankn_int32_logical231_v1"):
        for path in sorted(folder.glob("*.py")):
            raw = path.read_bytes()
            ast.parse(raw, filename=str(path))
            ast_sources[str(path.resolve())] = identity(raw)
    need(adapter.derive()[1] == proof, "all full source inverses unchanged after imports")
    return dict(schema="heptatorch.int32-logical.native-source-preflight.v1",
        status="PASS_COMPLETE_SEVEN_DTYPE_LOGICAL_NATIVE_SOURCES",
        functions=2360, complete_original_source_derivations=proof,
        full_native_populations=functions, complete_python_sources=ast_sources,
        native_application_executed=False, actual_Torch_executed=False,
        native_numerical_qualification=False, full_pytorch_rewrite_complete=False)


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], functions=report["functions"],
        populations={key: {name: row[name] for name in ("cases", "reduction_calls", "structural_numerical_cases")}
                     for key, row in report["full_native_populations"].items()}), sort_keys=True))


if __name__ == "__main__":
    main()
