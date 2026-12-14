#!/usr/bin/env python3
"""Run original fixed3 on one admitted current ELF, then replay all physical bytes."""
import argparse
import json
import os
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from support import (bound_owner, build_admission, frozen_modules, identity, need,
                     original_case_runner, producer_inventory, read, save, sha)
import reference_binding
import replay


def population(cases, image_sha):
    need(len(cases) == 3 and [r["index"] for r in cases] == [0, 1, 2]
         and [r["spec"]["dtype"] for r in cases] == [5, 6, 4]
         and all(r["status"] == "PASS" and r["children"] == 1 and not r["errors"]
                 and r["failed_checks"] == 0 and not r["public_roles_remaining"]
                 and r["actual_proc_exe_sha256"] == image_sha for r in cases),
         "all original three cases, complete original checks and selected actual image")
    need(len({(r["pid"], r["start_ticks"]) for r in cases}) == 3, "three distinct observed child lifetimes")
    totals = {key: sum(row["lifecycle"][field] for row in cases) for key, field in (
        ("data_aliases", "data_aliases"), ("fills", "fills"), ("releases", "public_releases"),
        ("reference_snapshots", "reference_snapshot_count"), ("reference_fields", "reference_field_count"))}
    need(totals == dict(data_aliases=6, fills=12, releases=9,
                       reference_snapshots=48, reference_fields=672), "exact original finite3 denominator")
    return dict(cases=3, children=3, **totals,
                frames=sum(row["transport"]["frames"] for row in cases),
                checks=sum(row["check_count"] for row in cases))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=HERE.parents[1])
    parser.add_argument("--build-admission", type=Path)
    parser.add_argument("--build-admission-sha256")
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and not sys.flags.optimize and __debug__, "isolated Python3.12 native reader")
    os.umask(0o077)
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    library = None
    report = dict(schema="heptatorch.current-data-alias.native.v1", status="FAIL",
        cases=[], replay_cases=[], actual_native_children=0, actual_replay_children=0,
        original47_48_entrances_integrated=False, full_pytorch_rewrite_complete=False,
        torch_imported_in_native_reader=False, independent_replay_numerical_oracle=False)
    try:
        sources = producer_inventory()
        bound, build, source = build_admission(args.repository, args.build_report, args.binary,
                                              args.build_admission, args.build_admission_sha256)
        report.update(build=build, sources=sources)
        rows, reference = reference_binding.verify(args.reference)
        report["reference"] = reference
        library = frozen_modules()
        recipe = library.case.DenseDataAlias(rows, reference, library.physical)
        owner, adaptation = bound_owner(bound["source_sha256"], bound["native_sha256"], bound["functions"])
        report["owner_adaptation"] = adaptation
        selected_source = out / "admitted-source"
        selected_source.mkdir()
        with (selected_source / "aggregate.hepta").open("xb") as stream:
            stream.write(source)
        need(sha(read(selected_source / "aggregate.hepta")) == bound["source_sha256"], "complete admitted source copy")
        binary = args.binary.resolve(strict=True)
        need(binary.name == "heptatorch", "original runner's admitted executable name")
        meta = dict(build_directory=str(binary.parent), source_directory=str(selected_source),
                    native_sha256=bound["native_sha256"], source_sha256=bound["source_sha256"])
        actual = out / "native"
        actual.mkdir()
        runner, runner_sha = original_case_runner(library, library.native.Native)
        for index, row in enumerate(rows):
            result = runner(actual, index, row, recipe, owner, meta)
            report["cases"].append(result)
            report["actual_native_children"] += result["children"]
            print(json.dumps(dict(stage="actual-fixed3", index=index, status=result["status"])), flush=True)
        counts = population(report["cases"], bound["native_sha256"])
        replay_out = out / "replay"
        replay_out.mkdir()
        recordings = {("case-%04d" % i): actual / ("case-%04d" % i) / "native" for i in range(3)}
        replay_native = replay.native_class(library.native.Native, recordings)
        replay_runner, replay_sha = original_case_runner(library, replay_native)
        need(replay_sha == runner_sha, "entire original lifecycle function used in both passes")
        for index, row in enumerate(rows):
            result = replay_runner(replay_out, index, row, recipe, owner, meta)
            report["replay_cases"].append(result)
        replay_counts = population(report["replay_cases"], bound["native_sha256"])
        need(replay_counts == counts and report["replay_cases"] == report["cases"],
             "all original case results reproduced from complete recorded bytes")
        for index in range(3):
            case = "case-%04d" % index
            for name in ("checks.jsonl", "events.jsonl", "native/owner-frames.jsonl",
                         "native/owner-blob-manifest.json"):
                need(read(actual / case / name) == read(replay_out / case / name),
                     "byte-identical complete semantic and physical replay: " + case + "/" + name)
        again, again_proof, again_source = build_admission(args.repository, args.build_report, args.binary,
                                                         args.build_admission, args.build_admission_sha256)
        need(again == bound and again_proof == build and again_source == source,
             "entire source, ELF, ancestry and cold artifacts still admitted")
        again_rows, again_reference = reference_binding.verify(args.reference)
        need(again_rows == rows and again_reference == reference and producer_inventory() == sources,
             "all complete reference and adapter inputs unchanged")
        need("torch" not in sys.modules, "native reader never imported Torch")
        report.update(status="PASS_CURRENT_FIXED3_DATA_ALIAS_AND_COMPLETE_PHYSICAL_REPLAY",
            counts=counts, original_run_case_sha256=runner_sha, all_inputs_unchanged=True,
            replay=dict(complete=True, frames=counts["frames"], checks=counts["checks"],
                        actual_children_spawned=0, historical_child_identity_fields_retained=True,
                        original_semantic_predicates_reexecuted=True, complete_owner_blobs_consumed=True),
            source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"])
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    finally:
        report["seconds"] = time.monotonic() - start
        artifacts = {str(p.relative_to(out)): identity(p) for p in sorted(out.rglob("*")) if p.is_file()}
        save(out / "evidence-files.json", artifacts)
        save(out / "report.json", library.driver.serial(report) if library else report)
        print(json.dumps(dict(status=report["status"], counts=report.get("counts"),
                              report=str(out / "report.json")), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_CURRENT_FIXED3_DATA_ALIAS_AND_COMPLETE_PHYSICAL_REPLAY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
