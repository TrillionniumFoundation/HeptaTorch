#!/usr/bin/env python3
"""Execute unchanged component matrices on the explicitly bound combined image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ARG_QUALIFIER = "8976fd27fc1874987987f8681a232785d1535ea3014f2749af142312d8998d01"
ROUND_QUALIFIER = "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24"
COMMON_QUALIFIER = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
EXPECTED_CASES = {"round": 120, "floating-arg": 2400, "product": 648,
                  "extrema": 1296, "logical": 3648, "common": 1093,
                  "arg": 1384, "scan": 668, "count": 1064}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name, expected=None):
    if expected is not None and sha(path) != expected:
        raise ValueError("original helper source changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def admit(a, common, projection):
    source = projection.source_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes())
    built, bound = common.admit_build(a.repository, a.build)
    parent, parent_bound = common.admit_build(a.repository, a.parent_build)
    assert parent["source_sha256"] == projection.PARENT
    assert (a.parent_build / "runtime.hepta").read_bytes() == a.parent_source.read_bytes()
    assert built["source_sha256"] == source["source_sha256"]
    return source, built, parent, {**bound, **parent_bound}


def mixed(a, q, m, roundq, wire, decoder, torch):
    prod, count, life, extrema = (m[k] for k in ("product", "count", "life", "extrema"))
    session = wire.Session(a.candidate, directory=a.output / "mixed")
    baseline = count.initialize(prod, wire, session, decoder, life)
    rows = []
    for dtype, ty in ((0, torch.float32), (4, torch.float64), (5, torch.float16),
                      (6, torch.bfloat16), (2, torch.int64)):
        values = (-2.5, -1.5, 0.5, 1.5, 2.5, 3.5) if dtype != 2 else (-7, 0, 7, 8, -8, 1)
        x = torch.tensor(values, dtype=ty).reshape(2, 3)
        source = prod.create(wire, session, dtype, tuple(x.shape), bytes(x.untyped_storage()))
        original = prod.meta(wire, session, source)
        initial_storage = prod.physical(session, decoder, source, original)
        first = torch.round(x)
        second = torch.argmax(first, dim=-1)
        third = torch.cumsum(second, dim=0)
        fourth = torch.count_nonzero(third)
        opcode = 132 if dtype == 2 else 139
        records = session.run([(3, 27, source), (opcode, wire.reference(1), -1, 0, 1, 0, 0, 0),
                               (136, wire.reference(2), 0, 0), count.command(wire, wire.reference(3), None),
                               (98, wire.reference(4), 0, fourth.numel())])
        assert records[-1]["payload"] == bytes(fourth.untyped_storage())
        parents = [original]
        round_meta, _ = roundq.output(prod, wire, decoder, session, records[0]["value"], first, dtype, parents)
        parents.append(round_meta)
        for record, expected in zip(records[1:4], (second, third, fourth)):
            metadata, wanted = extrema.check_output(wire, prod, decoder, session, record["value"], expected, 2, parents)
            parents.append(metadata)
        assert prod.meta(wire, session, source) == original
        assert prod.physical(session, decoder, source, original) == initial_storage
        # A later invalid axis must undo both successful preceding outputs.
        before = session.owner()
        session.error([(3, 27, source), (opcode, wire.reference(1), -1, 0, 1, 0, 0, 0),
                       (opcode, wire.reference(1), 99, 0, 1, 0, 0, 0)], 7)
        assert session.owner() == before
        session.run([(41, source)] + [(41, record["value"]) for record in records[:3]])
        assert prod.physical(session, decoder, records[3]["value"], parents[-1])[0] == wanted
        session.run([(41, records[3]["value"])])
        terminal = life.counts(session.owner(), decoder)
        assert terminal["valid_descriptors"] == 0 and all(terminal["live_objects"][i] == 0 for i in (0, 2, 3, 6))
        rows.append({"dtype": dtype, "operators": ["round", "argmax", "cumsum", "count_nonzero"],
                     "same_frame_operations": 4, "round_words": first.numel(),
                     "integral_result_words": second.numel() + third.numel() + fourth.numel(),
                     "all_physical_outputs_compared": True, "fresh_storage_and_version": True,
                     "input_unchanged": True, "output_survives_input_release": True,
                     "successful_prefix_full_rollback": True, "terminal_counts": terminal})
    assert session.run([(53,)])[0]["value"] == 1
    session.finish()
    return rows, {"pipelines": len(rows), "full_owner_rollback_controls": len(rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--suite", required=True, choices=("round", "floating-arg", "floating-resources", "arg", "scan",
                        "count", "logical", "product", "extrema", "common", "mixed", "arg-resources", "scan-resources"))
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.candidate = a.build / "heptatorch"
    a.runtime_source = a.build / "runtime.hepta"
    a.build_report = a.build / "build.json"
    a.output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.unified-round-arg-qualification.v1", "suite": a.suite,
              "status": "RUNNING", "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    try:
        runtime = a.repository / "tools/current_runtime"
        projection = load(HERE / "compose.py", "combined_projection")
        common = load(runtime / "unified_cpu/qualify.py", "combined_common", COMMON_QUALIFIER)
        q = load(runtime / "opt_in_floating_arg_axis/qualify.py", "combined_arg_qualifier", ARG_QUALIFIER)
        roundq = load(runtime / "opt_in_round_rne/qualify.py", "combined_round_qualifier", ROUND_QUALIFIER)
        source, built, parent, bound = admit(a, common, projection)
        m = q.dependencies(a)
        wire, decoder = q.runtime(a, m)
        watched = {str(path): sha(path) for path in (Path(__file__), HERE / "compose.py",
                    runtime / "opt_in_round_rne/qualify.py", runtime / "opt_in_floating_arg_axis/qualify.py",
                    a.parent_source, a.install_report)}
        watched.update({str(runtime / path): digest for path, digest in q.PINS.values()})
        watched.update({str(runtime / path): digest for path, digest in roundq.PINS.items()})
        prod, extrema, logical, count, life = (m[k] for k in ("product", "extrema", "logical", "count", "life"))
        resources = []
        if a.suite == "round":
            observer_path = runtime / "opt_in_round_rne/observe.py"
            observer = load(observer_path, "combined_round_observer", roundq.PINS["opt_in_round_rne/observe.py"])
            oracle = observer.observe(a.repository, a.output / "oracle", a.install_report)
            provenance = oracle["oracle_checks"]
        else:
            _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
        import torch
        if a.suite == "round":
            rows, terminal = roundq.positives(a, prod, observer, count, life, wire, decoder, torch, oracle)
            save(a.output / "positive-cases.json", {"cases": len(rows), "rows": rows, "terminal_counts": terminal})
            guards, control_terminal, parent_terminal = roundq.controls(a, prod, observer, count, life, wire, decoder, torch)
            resources = roundq.exhaustion(a, prod, observer, count, life, wire, decoder, torch)
            report.update(elements=sum(row["elements"] for row in rows),
                          exhaustive_F16_and_BF16_all_65536_encodings=True,
                          positive_terminal_counts=terminal, control_terminal_counts=control_terminal,
                          parent_terminal_counts=parent_terminal)
        elif a.suite == "floating-arg":
            rows = q.run_cases(a, m, wire, decoder, torch)
            guards = q.controls(a, m, wire, decoder, torch)
        elif a.suite == "floating-resources":
            resource_path = runtime / "opt_in_floating_arg_axis/resources.py"
            watched[str(resource_path)] = sha(resource_path)
            resource = load(resource_path, "combined_arg_resources")
            resources = [resource.exercise(a, q, m, wire, decoder, torch, dtype, requires, mode)
                         for dtype in q.DTYPES for requires in ((False, True) if dtype == 0 else (False,)) for mode in (0, 1)]
            rows, guards = [], {}
        elif a.suite in ("arg", "scan"):
            a.kind = a.suite
            legacy = m["recovered"]
            rows = legacy.run_cases(a, prod, m["axes"], extrema, count, life, wire, decoder, torch)
            guards = legacy.controls(a, prod, extrema, count, life, wire, decoder, torch)
        elif a.suite in ("arg-resources", "scan-resources"):
            a.kind = a.suite.split("-")[0]
            resource_path = runtime / "resources_integral_axis_recovery.py"
            watched[str(resource_path)] = "6890da621876bb86f4dc596251a414c7b43c1b626333f5cde7c16b8e63b42f71"
            resource = load(resource_path, "combined_integer_resources", watched[str(resource_path)])
            resources = [resource.exercise(a, m["recovered"], count, prod, logical, life, wire, decoder, torch, dtype, mode)
                         for dtype in ((2,) if a.kind == "arg" else (1, 2)) for mode in (0, 1)]
            rows, guards = [], {}
        elif a.suite == "count":
            rows = count.run_cases(a, prod, extrema, logical, wire, decoder, life, torch)
            guards = count.controls(a, prod, extrema, logical, wire, decoder, life, torch)
        elif a.suite == "logical":
            logical.source_admission(a)
            rows = logical.run_cases(a, prod, extrema, wire, decoder, torch)
            guards = logical.controls(a, prod, extrema, wire, decoder, torch)
        elif a.suite == "product":
            rows = m["axes"].run_cases(a, prod, wire, decoder, torch)
            guards = m["axes"].controls(a, prod, wire, decoder, torch)
        elif a.suite == "extrema":
            rows = extrema.run_cases(a, prod, m["axes"], wire, decoder, torch)
            guards = extrema.controls(a, prod, wire, decoder, torch)
        elif a.suite == "common":
            rows = []
            session = wire.Session(a.candidate, directory=a.output / "common")
            common.exercise_unary(torch, wire, session, decoder, rows)
            common.exercise_copysign(torch, wire, session, decoder, rows)
            common.exercise_integral(torch, wire, session, decoder, rows)
            guards = common.controls(wire, session, torch, True)
            session.finish()
        else:
            rows, guards = mixed(a, q, m, roundq, wire, decoder, torch)
        if a.suite in EXPECTED_CASES:
            assert len(rows) == EXPECTED_CASES[a.suite], (a.suite, len(rows))
        assert common.admit_build(a.repository, a.build)[0] == built
        assert common.admit_build(a.repository, a.parent_build)[0] == parent
        assert all(path.read_bytes() == raw for path, raw in bound.items())
        assert all(sha(path) == digest for path, digest in watched.items())
        # Recheck whole native source against the same full explicit projection.
        assert projection.source_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes()) == source
        transports = []
        for path in sorted(a.output.rglob("transport.json")):
            receipt = json.loads(path.read_text())
            expected = parent["native_sha256"] if path.parent.name == "parent-controls" else built["native_sha256"]
            assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
            assert receipt["executable_sha256"] == expected
            transports.append({"name": str(path.parent.relative_to(a.output)), "frames": receipt["frames"],
                               "native_sha256": expected, "receipt_sha256": sha(path),
                               "requests_sha256": sha(path.parent / "requests.frames.bin"),
                               "responses_sha256": sha(path.parent / "responses.frames.bin")})
        report.update(status="SCOPED_PASS", source_admission=source, native_sha256=built["native_sha256"],
                      source_sha256=built["source_sha256"], build_report_sha256=sha(a.build_report),
                      parent_native_sha256=parent["native_sha256"], native_executed=True, pytorch_executed=True,
                      oracle_checks=provenance, cases=len(rows), controls=guards, rows=rows,
                      all_original_helper_case_and_control_assertions_executed_unchanged=True,
                      admission="New exact combined projection and full fresh-build admission; previous standalone statuses are not inherited.",
                      actual_resource_controls=len(resources), resource_results=resources,
                      input_pins=watched, transports=transports, frames=sum(row["frames"] for row in transports))
    except BaseException as error:
        report.update(status="FAIL", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        save(a.output / "qualification.json", report)
    print(json.dumps({k: report[k] for k in ("suite", "status", "cases", "actual_resource_controls", "frames", "native_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()
