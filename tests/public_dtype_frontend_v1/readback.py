#!/usr/bin/env python3
"""Independently re-read every original/public raw outcome without executing it."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_dtype_independent_join", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def read(args):
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "the original isolated unoptimized readback host")
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh complete independent receipt")
    output.parent.mkdir(parents=True, exist_ok=True)
    result = dict(schema="heptatorch.public.dtype-complete-readback.v1",
        status="FAIL_INCOMPLETE_PUBLIC_DTYPE_READBACK", complete_readback=[],
        native_executed=False, Torch_executed=False, producer_executed=False,
        full_frontend_qualified=False, canonical_runtime_changed=False, acceptance_registry_changed=False)
    ctx = c.context(args.legacy_root, args.installation)
    try:
        application = args.application.resolve(strict=True)
        upstream = args.upstream.resolve(strict=True)
        report = ctx["inputs"].json(application / "report.json")
        c.need(report["schema"] == "heptatorch.public.dtype-complete-execution.v1"
               and report["status"] == "PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE"
               and report["original_source_commit"] == "670904d2fa16aa29a18d986ae4f2b7d1a0842bf4"
               and report["original_root"] == str(ctx["root"])
               and report["frontend_root"] == str(HERE.parents[1])
               and report["installation"] == str(ctx["installation_path"])
               and report["application"] == ctx["installation"]["application"]
               and report["upstream"] == str(upstream) and report["output"] == str(application)
               and report["qualification_seconds"] == c.SECONDS and report["environment"] == c.ENVIRONMENT
               and report["expected_processes"] == report["actual_processes_started"] == 6
               and report["original_matrix_reexecuted_through_public_entry"] is True
               and all(report[key] is False for key in ("native_library_rebuilt_here",
                   "actual_Torch_reexecuted_here", "full_frontend_qualified", "canonical_runtime_changed",
                   "acceptance_registry_changed", "Python_dtype_tables_added", "original_native_sources_changed")),
               "the full actual public producer and honest execution scope")
        expected_order = [(name, kind) for name in ("first", "second")
                          for kind in ("arguments", "objects", "pickle")]
        c.need(len(report["records"]) == len(report["complete_readback"]) == 6
               and [(row["cold"], row["kind"]) for row in report["records"]] == expected_order,
               "the complete original two-cold order and distinct public/serialization stages")
        for ordinal, record in enumerate(report["records"]):
            side = application / record["cold"]
            runtime = Path(ctx["installation"]["application"]) / record["cold"]
            c.need(record["output"] == str(side / record["kind"])
                   and record["process_directory"] == str(side / (record["kind"] + "-process"))
                   and record["runtime"] == str(runtime)
                   and record["status"] == "PASS_COMPLETE_ORIGINAL_PUBLIC_ENTRY_READBACK"
                   and record["actual_stderr"] == c.identity(ctx["inputs"].read(Path(record["process_directory"]) / "stderr.raw")),
                   "every exact source-owned public process path and complete stderr identity")
            actual = c.review_case(ctx, record, upstream)
            c.need(c.canonical(actual) == c.canonical(report["complete_readback"][ordinal]),
                   "entire independently reread comparison, maps, journals and original ownership fields")
            result["complete_readback"].append(actual)
        joined = c.join(ctx, report["records"], result["complete_readback"])
        c.need(joined == report["complete_two_cold_join"] and ctx["reader_edits"] == report["complete_reader_derivations"],
               "complete two-cold result and two exact argv-only inverse derivations")
        for path, expected in report["inputs"].items():
            ctx["inputs"].read(path, expected)
        result.update(status="PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE_READBACK",
            original_producer=dict(path=str(application / "report.json"),
                **c.identity(ctx["inputs"].read(application / "report.json"))),
            original_complete_runtime_qualification=ctx["installation"]["qualification"],
            complete_two_cold_join=joined, complete_reader_derivations=ctx["reader_edits"],
            actual_public_entry_receipts_received=True, all_original_semantic_assertions_retained=True,
            original_reference_not_reexecuted_here=True, all_complete_inputs_unchanged=True,
            inputs=c.finish(ctx))
        ctx["base"].dump(output, result)
        print(json.dumps(dict(status=result["status"], complete_original_cases_per_cold=30186,
            complete_property_observations_per_cold=329, complete_object_controls_per_cold=1252,
            complete_surviving_owner_modes_per_cold=4, actual_owned_processes=6,
            native_executed=False, full_frontend_qualified=False), sort_keys=True), flush=True)
        return result
    except BaseException:
        result["traceback"] = traceback.format_exc()
        result["inputs"] = dict(ctx["inputs"].rows)
        ctx["base"].dump(output, result)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("legacy-root", "upstream", "installation", "application", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    return read(parser.parse_args())


if __name__ == "__main__":
    main()
