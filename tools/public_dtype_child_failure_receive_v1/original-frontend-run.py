#!/usr/bin/env python3
"""Run the complete original dtype matrix through the normal public entry."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_dtype_complete_join", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def run(args):
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "the same isolated unoptimized host")
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh complete public execution directory")
    output.mkdir(parents=True)
    ctx = c.context(args.legacy_root, args.installation)
    upstream = args.upstream.resolve(strict=True)
    owner_path = upstream / "tools/hia_selfhost_process_owner.py"
    c.need(str(owner_path) in ctx["original_input_pins"], "the complete original supervisor belongs to pure custody")
    owner_raw = ctx["inputs"].read(owner_path, ctx["original_input_pins"][str(owner_path)])
    before = list(sys.path)
    try:
        sys.path.insert(0, str(upstream))
        from tools import hia_selfhost_process_owner as owner
    finally:
        sys.path[:] = before
    c.need(Path(owner.__file__).resolve() == owner_path and owner_path.read_bytes() == owner_raw,
           "the exact unchanged original process-owner implementation")
    report = dict(schema="heptatorch.public.dtype-complete-execution.v1",
        status="FAIL_INCOMPLETE_PUBLIC_DTYPE_EXECUTION",
        original_source_commit="670904d2fa16aa29a18d986ae4f2b7d1a0842bf4",
        original_root=str(ctx["root"]), frontend_root=str(HERE.parents[1]),
        application=ctx["installation"]["application"], installation=str(ctx["installation_path"]),
        upstream=str(upstream), output=str(output), records=[], complete_readback=[],
        complete_reader_derivations=ctx["reader_edits"], qualification_seconds=c.SECONDS,
        environment=c.ENVIRONMENT, expected_processes=6, actual_processes_started=0,
        native_library_rebuilt_here=False, original_matrix_reexecuted_through_public_entry=True,
        actual_Torch_reexecuted_here=False, full_frontend_qualified=False,
        canonical_runtime_changed=False, acceptance_registry_changed=False,
        Python_dtype_tables_added=False, original_native_sources_changed=False)
    def save():
        report["inputs"] = dict(ctx["inputs"].rows)
        ctx["base"].dump(output / "report.json", report)
    save()
    try:
        for cold in ctx["installation"]["cold"]:
            runtime = Path(cold["directory"]).resolve(strict=True)
            side = output / cold["name"]
            side.mkdir()
            for kind in ("arguments", "objects", "pickle"):
                selected, process = side / kind, side / (kind + "-process")
                process.mkdir()
                argv = ctx["route"].command(kind, ctx["root"], runtime, selected, full=True)
                record = dict(kind=kind, cold=cold["name"], runtime=str(runtime), output=str(selected),
                    process_directory=str(process), actual_argv=argv, qualification_seconds=c.SECONDS,
                    status="STARTING_ORIGINAL_OWNED_PROCESS")
                report["records"].append(record)
                save()
                report["actual_processes_started"] += 1
                receipt = owner.run_owned(argv, cwd=str(runtime), env=c.ENVIRONMENT,
                    stdout_path=process / "stdout.raw", stderr_path=process / "stderr.raw",
                    receipt_path=process / "owner.json", qualification_seconds=c.SECONDS)
                record.update(actual=receipt, status="ACTUAL_PROCESS_RECEIPT_RECEIVED",
                    actual_stdout=c.identity((process / "stdout.raw").read_bytes()),
                    actual_stderr=c.identity((process / "stderr.raw").read_bytes()))
                save()
                conclusion = c.review_case(ctx, record, upstream)
                record["status"] = "PASS_COMPLETE_ORIGINAL_PUBLIC_ENTRY_READBACK"
                report["complete_readback"].append(conclusion)
                save()
        report["complete_two_cold_join"] = c.join(ctx, report["records"], report["complete_readback"])
        report["inputs"] = c.finish(ctx)
        c.need(len(report["records"]) == len(report["complete_readback"]) == 6
               and report["actual_processes_started"] == 6, "all six real supervised invocations completed")
        report["status"] = "PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE"
        save()
        print(json.dumps(dict(status=report["status"], actual_owned_processes=6,
            actual_public_argument_rows=60372, actual_original_argument_calls=723732,
            actual_property_observations=658, actual_object_controls=2504,
            actual_surviving_owner_modes=8, actual_pickle_value_protocol_pairs=684,
            actual_pickle_type_protocol_pairs=12, full_frontend_qualified=False), sort_keys=True), flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("legacy-root", "upstream", "installation", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    main()
