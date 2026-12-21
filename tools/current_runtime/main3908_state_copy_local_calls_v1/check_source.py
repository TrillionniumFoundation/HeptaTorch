#!/usr/bin/env python3
"""Complete CPython source gate: parse first, derive all source, execute no native."""
import argparse
import ast
import json
import sys
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "dcff7e28654b1005d2cda1c123bc49b717063b7e09e3140ad838c032698383c0":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    C.need(spec["native_execution_enabled"] is False
           and spec["actual_source_qualification"] is None
           and spec["actual_native_image"] is None
           and spec["native_qualification"] == "HOLD",
           "SOURCE profile cannot silently inherit an actual image")
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh source gate output")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.state-copy60200.complete-source-gate.v1", "status": "FAIL_SOURCE",
              "complete_compilation": [], "complete_sources": {}, "native_executed": False,
              "Torch_executed": False, "actual_native_image": None,
              "native_qualification": "HOLD", "Module_loading_complete": False}

    def bind(path, pin):
        raw = inputs.bind(path, pin)
        if path.suffix == ".py":
            tree = ast.parse(raw, filename=str(path))
            compile(tree, str(path), "exec", dont_inherit=True, optimize=0)
            report["complete_compilation"].append({"path": str(path), "identity": C.identity(raw),
                "definitions": [{"kind": type(node).__name__, "name": node.name}
                                for node in tree.body
                                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]})
        report["complete_sources"][str(path)] = C.identity(raw)
        return raw

    try:
        for name, pin in spec["local_inputs"].items():
            bind(C.relative(HERE, name), pin)
        for group in ("dependencies", "reference_inputs", "source_provenance"):
            for pin in spec[group].values():
                bind(C.relative(C.ROOT, pin["path"]), pin)
        C.need(set(spec["local_inputs"]) == set(spec["required_local_inputs"]),
               "entire declared package, not a selected summary")
        controls = inputs.module(HERE / "source_controls.py", spec["local_inputs"]["source_controls.py"],
                                  "state_copy_actual_CPython_source_controls")
        actual_controls = controls.verify(C, inputs, spec)
        C.write(out / "complete-controls.json", actual_controls)
        extra = inputs.module(HERE / "capacity_controls.py", spec["local_inputs"]["capacity_controls.py"],
                              "local_forwarder_actual_CPython_controls")
        capacity_controls = extra.verify(C, inputs, spec)
        C.write(out / "complete-local-forwarder-controls.json", capacity_controls)
        report["complete_local_forwarder_controls"] = capacity_controls
        composer = inputs.module(HERE / "compose.py", spec["local_inputs"]["compose.py"],
                                 "state_copy_actual_CPython_composition")
        source = composer.compose(spec, out / "source", inputs)
        C.need(source["status"] == "PASS_COMPLETE_SOURCE_ONLY"
               and source["candidate"]["functions"] == 3919
               and source["source_calls"]["external_calls"] == 32545
               and source["qualification_calls"]["external_calls"] == 32552
               and source["complete_local_forwarder_unit_inverse"] is True
               and source["complete_local_forwarder_aggregate_inverse"] is True,
               "complete original parser/ABI/Owner/DAG/capacity gates")
        report.update(status="PASS_COMPLETE_CPYTHON_SOURCE_ONLY",
                      complete_composition=source, complete_controls=actual_controls,
                      complete_inputs_after=inputs.recheck())
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(out / "report.json", report)
        rows = {}
        for path in sorted(out.rglob("*")):
            C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                   "complete regular source output")
            if path.is_file():
                unused, fact = C.regular(path)
                rows[path.relative_to(out).as_posix()] = fact
        C.write(out / "custody.json", {"schema": "heptatorch.state-copy60200.complete-source-custody.v1",
            "self_exclusions": ["custody.json"], "complete_files": rows,
            "files": len(rows), "bytes": sum(row["identity"]["bytes"] for row in rows.values())})
    print(json.dumps({"status": report["status"], "native_executed": False,
                      "Tensor_copy_and_Module_load_complete": False}, sort_keys=True))


if __name__ == "__main__":
    main()
