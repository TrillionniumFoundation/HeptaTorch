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
if hashlib.sha256(_common).hexdigest() != "745044ba302f6ca8e5666eb851eb5412b3a1e75db1291b2972aece992a90372a":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--producer-root", type=Path, default=C.ROOT)
    a = p.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    C.need(type(spec["native_execution_enabled"]) is bool
           and spec["actual_native_image"] is None and spec["native_qualification"] == "HOLD"
           and ((spec["native_execution_enabled"] is False and spec["actual_source_qualification"] is None)
                or (spec["native_execution_enabled"] is True
                    and type(spec["actual_source_qualification"]) is dict
                    and spec["actual_source_qualification"].get("candidate_source") == spec["candidate_source"]
                    and spec["actual_source_qualification"].get("status") == "PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY")),
           "SOURCE report never confers or inherits native image qualification")
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh source gate output")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.module-state.complete-source-gate.v1", "status": "FAIL_SOURCE",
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
        disabled_control_spec = dict(spec)
        disabled_control_spec["native_execution_enabled"] = False
        actual_controls = controls.verify(C, inputs, disabled_control_spec)
        report["explicit_disabled_NON_NATIVE_control"] = {
            "native_execution_enabled": False, "does_not_rewrite_production_contract": True}
        C.write(out / "complete-controls.json", actual_controls)
        composer = inputs.module(HERE / "compose.py", spec["local_inputs"]["compose.py"],
                                 "state_copy_actual_CPython_composition")
        parent_pin = spec["dependencies"]["Exp_preparer"]
        parent_path = C.relative(C.ROOT, parent_pin["path"])
        parent = inputs.module(parent_path, parent_pin, "module_state_original_Exp_preparation")
        original_argv = sys.argv
        parent_output = out / "parent-preparation"
        parent_argv = [str(parent_path), "--producer-root", str(a.producer_root.resolve(strict=True)),
                       "--output", str(parent_output)]
        try:
            sys.argv = parent_argv
            parent_status = parent.main()
        finally:
            sys.argv = original_argv
        C.need(parent_status == 0 and sys.argv is original_argv,
               "unchanged complete Exp preparation and exact restored invocation")
        report["original_parent_preparation"] = {
            "argv": parent_argv, "status": parent_status, "same_process": True,
            "sys_argv_restored": True, "module": C.identity(inputs.bind(parent_path, parent_pin))}
        source = composer.compose(spec, parent_output, out / "source", inputs)
        P = inputs.module(HERE / "partition.py", spec["local_inputs"]["partition.py"],
                          "module_state_independent_original_builder")
        independent = out / "independent-check-only"
        code = P.build.main(["--manifest", str(out / "source/manifest.json"),
            "--source-root", str(out / "source"), "--check-only", "--output", str(independent)])
        check = C.decode(inputs.bind(independent / "build.json"))
        C.need(code == 0 and check["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
               and check["functions"] == check["complete_core_bodies_matched"] == 3919
               and check["units_planned"] == 64 and check["global_exports"] == 3930
               and check["source_sha256"] == spec["candidate_source"]["sha256"]
               and check["processes"] == [] and check["units"] == []
               and check["all_inputs_unchanged"] is True
               and check["limits"] == spec["original_source_object_stack_limits"],
               "independent original builder check-only retains every bound")
        report["independent_original_build_report"] = check
        C.need(source["status"] == "PASS_COMPLETE_SOURCE_ONLY"
               and source["candidate"]["functions"] == 3919
               and source["source_calls"]["external_calls"] == 32540
               and source["qualification_calls"]["external_calls"] == 32547,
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
        C.write(out / "custody.json", {"schema": "heptatorch.module-state.complete-source-custody.v1",
            "self_exclusions": ["custody.json"], "complete_files": rows,
            "files": len(rows), "bytes": sum(row["identity"]["bytes"] for row in rows.values())})
    print(json.dumps({"status": report["status"], "native_executed": False,
                      "Tensor_copy_and_Module_load_complete": False}, sort_keys=True))


if __name__ == "__main__":
    main()
