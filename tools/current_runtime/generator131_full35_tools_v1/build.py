#!/usr/bin/env python3
"""Build the three separately admitted HIA tools for the original Generator cases.

All application cold products remain read-only inputs of the surrounding
qualification. This program performs three native HIA compilations and three
native tool links. It starts no application and no Torch reference process.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def build(repository, output):
    root = Path(repository).resolve(strict=True)
    common = module(HERE / "common.py", "generator_full35_tools_common")
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                and sys.flags.dont_write_bytecode and not sys.flags.optimize,
                "isolated Python with all assertions and without bytecode")
    audit_path = root / "tools/ci/linker_lookup_hoist_v1/audit.py"
    bootstrap_path = root / "tools/ci/linker_lookup_hoist_v1/bootstrap.py"
    for path in (audit_path, bootstrap_path):
        raw, _ = common.regular(path)
        relative = path.relative_to(root).as_posix()
        pin = common.SOURCE_FILES[relative]
        common.need((len(raw), common.git_blob(raw)) == tuple(pin),
                    "whole pinned build helper before import")
    audit_module = module(audit_path, "generator_full35_original_native_audit")
    bootstrap = module(bootstrap_path, "generator_full35_original_bootstrap")
    audit = audit_module.Audit(Path(output))
    out = audit.output
    report = dict(schema=common.SCHEMA, status="FAIL_SEPARATE_TOOLS_BUILD",
        processes=audit.processes, inputs=audit.inputs, error=None,
        compiler_rebuilt=False, bridge_rebuilt=False,
        application_executed=False, torch_executed=False, old_cold_build_modified=False,
        runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False,
        original_entry_deadline_seconds=30, native_tool_build_deadline_seconds=120,
        actual_native_processes=0, actual_compiler_processes=0, actual_linker_processes=0)
    try:
        for path in (Path(__file__).resolve(), HERE / "common.py", audit_path, bootstrap_path):
            audit.bind(path)
        source_values, proofs = common.sources(root, audit.bind)
        for name in common.SOURCE_FILES:
            audit.retain("sources/" + name, audit.bind(root / name), 0o400)
        audit.retain("executed/build.py", audit.bind(Path(__file__).resolve()), 0o400)
        audit.retain("executed/common.py", audit.bind(HERE / "common.py"), 0o400)
        source_replay, proof_replay = common.sources(out / "sources", audit.bind)
        common.need(source_values == source_replay and proofs == proof_replay,
                    "complete source proofs reproduce from retained independent copies")
        report["source_inverses"] = proofs
        audit_module.save(out / "source-inverses.json", proofs)
        capsule = root / "tools/ci/linker_lookup_hoist_v1/inputs/bootstrap/bootstrap.tar.xz"
        compiler, bridge = bootstrap.tools(audit, capsule)
        audit.retain("stack-build/native/stack-module-compiler", audit.bind(compiler), 0o700)
        products = {}
        for kind in ("entropy", "runtime", "legacy"):
            original = source_values[kind]
            compiled_source = common.compilation_source(kind, original)
            audit.retain("derived/" + kind + ".hepta", original, 0o400)
            audit.retain("derived/" + kind + "-compile.hepta", compiled_source, 0o400)
            obj, err, row = audit.native("compile-" + kind, compiler, compiled_source, 120)
            common.need(row["exit_code"] == 0 and row["stdout_EOF"] is True
                        and row["stderr_EOF"] is True and not row["timed_out"]
                        and not err and obj.startswith(b"\x7fELF"),
                        "complete actual " + kind + " HIA compilation")
            value, err, row = audit.native("link-" + kind, bridge, common.request(obj), 120)
            common.need(row["exit_code"] == 0 and row["stdout_EOF"] is True
                        and row["stderr_EOF"] is True and not row["timed_out"] and not err,
                        "complete actual " + kind + " tool link")
            common.pinned(value, common.NATIVE_PINS[kind], kind + " complete native tool")
            relative = common.PRODUCTS[kind]
            product = audit.retain(relative, value, 0o700)
            audit.bind(product, common.NATIVE_PINS[kind][1])
            products[kind] = dict(path=relative, **common.identity(value),
                                 mode=stat.S_IMODE(product.stat().st_mode))
            if kind == "entropy":
                audit.retain("stack-build/native/stack-linker-entropy", value, 0o700)
        common.need(len(audit.processes) == 6, "exact six native tool-build children")
        report.update(status=common.STATUS, actual_native_processes=6,
                      actual_compiler_processes=3, actual_linker_processes=3, products=products,
                      all_inputs_unchanged=audit.stable())
    except BaseException:
        report["error"] = traceback.format_exc()
        report["status"] = "FAIL_SEPARATE_TOOLS_BUILD"
    finally:
        report["actual_native_processes"] = len(audit.processes)
        report["actual_compiler_processes"] = sum(
            row["label"].startswith("compile-") and row["started"] for row in audit.processes)
        report["actual_linker_processes"] = sum(
            row["label"].startswith("link-") and row["started"] for row in audit.processes)
        try:
            report["all_inputs_unchanged"] = audit.stable()
        except BaseException:
            report["all_inputs_unchanged"] = False
            report["stability_error"] = traceback.format_exc()
            report["status"] = "FAIL_SEPARATE_TOOLS_BUILD"
        audit_module.save(out / "build.json", report)
        audit.custody()
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    result = build(args.repository, args.output)
    print(json.dumps({key: result.get(key) for key in (
        "status", "actual_native_processes", "actual_compiler_processes",
        "actual_linker_processes", "all_inputs_unchanged", "products", "error")}, sort_keys=True))
    return 0 if result["status"] == "PASS_SIX_NATIVE_TOOL_BUILD_PROCESSES_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
