#!/usr/bin/env python3
"""Execute the fixed retained60025/logical_not60026 coexistence population."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("common2671_retained_coexistence_engine", HERE / "engine.py")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
support, s = engine.support, engine.s
need = support.need
COUNT_FIELDS = ("logical_calls", "retention_calls", "backward_calls", "gradient_getters",
                "complete_prefix_rollbacks", "old_F32_AD_refusals", "malformed_retained_refusals",
                "stale_capability_refusals")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "parent-source", "donor-parent-source", "reference", "output", "temporary-root"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated native-only producer with assertions and raw source")
    output = args.output.absolute()
    support.configure(args, output)
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.common2671.retained-unary-coexistence.native.v1", status="RUNNING",
                  source_sha256=support.binding.SOURCE_SHA256, native_sha256=support.binding.NATIVE_SHA256,
                  native_executed=True, torch_executed_here=False, historical_results_transferred=False,
                  F64_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    active, cas = None, None
    results, sessions, resource_samples = [], [], []
    started = time.monotonic()
    try:
        initial = support.resources(output, initial=True)
        paths = support.source_paths()
        pins = {str(p.relative_to(ROOT)): support.identity(p) for p in paths}
        bound = support.bind(args)
        rows, actual, reference = support.read_reference(args.reference)
        for path in paths:
            raw = path.read_bytes()
            need(support.sha(raw) == pins[str(path.relative_to(ROOT))]["sha256"], "complete captured source unchanged")
            target = output / "producer" / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        support.save(output / "inputs.json", dict(sources=pins, binding=bound, reference=reference,
                     case_order=[row["id"] for row in rows], cases_sha256=support.cases.digest(rows),
                     resource_profile=initial, complete_owner_derivation=support.owner.DERIVATION,
                     unchanged_original_wire_predicate_sha256=support.sha(engine.wire_body.encode())))
        wire = s.load("tests/differentiable_view_native_review/protocol.py", "coexistence_complete_original_wire")
        storage = s.load("tests/rankn_views/owner_cas.py", "coexistence_complete_original_cas")
        cas = storage.Writer(output / "cas")
        for index, (sample, expected) in enumerate(zip(rows, actual)):
            active = s.Run(args.binary.resolve(), output / ("session-%03d" % index), cas, wire, support.owner)
            active.call([], label="initialize")
            result = engine.execute(active, sample, expected, index)
            results.append(result)
            with (output / "cases.jsonl").open("a") as stream:
                stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
            sessions.append(active.finish())
            active = None
            resource_samples.append(dict(support.resources(output), completed_cases=len(results)))
        counts = {key: sum(row[key] for row in results) for key in COUNT_FIELDS}
        need(len(results) == 8 and [row["id"] for row in results] == [row["id"] for row in rows]
             and counts == dict(logical_calls=40, retention_calls=32, backward_calls=16, gradient_getters=32,
                                complete_prefix_rollbacks=64, old_F32_AD_refusals=40,
                                malformed_retained_refusals=8, stale_capability_refusals=64),
             "entire fixed focused event and control census")
        need({row["source_release_order"] for row in results} == {"leaf-first", "target-first"},
             "both actual public source-release orders")
        need(support.bind(args) == bound and support.read_reference(args.reference)[2] == reference,
             "entire current build and actual reference unchanged after all native execution")
        need(pins == {str(p.relative_to(ROOT)): support.identity(p) for p in paths}, "all complete producers unchanged")
        report.update(status="PASS_COMMON2671_RETAINED_UNARY_COEXISTENCE", cases=len(results),
                      cases_sha256=support.cases.digest(rows), counts=counts, sessions=sessions, cas=cas.report(),
                      frames=sum(row["frames"] for row in sessions),
                      owner_observations=sum(row["owner_observations"] for row in sessions),
                      reference=reference, binding=bound, all_raw_streams_and_whole_Owners_retained=True,
                      all_actual_Torch_numeric_gradient_and_graph_states_compared=True,
                      complete_retained_F32_and_Bool_decoders=True, fields_projected=False,
                      all_owners_reclaimed=True, final_resources=support.resources(output))
    except BaseException:
        if active is not None:
            active.failure()
        report.update(status="FAIL_RETAINED_COMMON2671_COEXISTENCE_ATTEMPT", completed_cases=len(results),
                      sessions=sessions, cas=None if cas is None else cas.report(), traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        support.save(output / "resource-samples.json", resource_samples)
        support.save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "counts", "frames", "owner_observations")}, sort_keys=True))


if __name__ == "__main__":
    main()
