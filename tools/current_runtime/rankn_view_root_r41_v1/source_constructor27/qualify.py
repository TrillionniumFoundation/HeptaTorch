#!/usr/bin/env python3
"""Run every original33 stage with the complete constructor27 old-domain binding."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

BIND_SHA = "2f0aeb34f7d00daed935e1fbca096f83bb8a535832599b807380c786e199ce53"
Q_SHA = "e806ec4cb71ced200165fefaa14d700d359ee20daa89e6326b5815abbc76f5b1"
M_SHA = "0b7fdf8a9472cc9af3a57f2c1872815a412a31e17bf25967fd71a11974c0202f"
BASELINE = (270957, "0ec3d1a9d7cee7407f5bcb39333a1cee2c02a2d84a4c7c24464e0a0d61400245")
CLOSED = ("actual-original35-constructor-observer-configure",)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("consumer", "native", "baseline", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    assert sys.flags.isolated and __debug__ and not sys.flags.optimize
    assert all(p.is_absolute() and p.resolve() == p
               for p in (args.consumer, args.native, args.baseline, args.output))
    assert not args.output.is_relative_to(args.consumer) and not args.output.is_relative_to(args.native)
    args.output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).absolute().parent
    qp = here.parent / "source_parameter125127/qualify.py"
    import hashlib
    assert len(qp.read_bytes()) == 13310 and hashlib.sha256(qp.read_bytes()).hexdigest() == Q_SHA
    Q = load(qp, "_unary12_fixed_parameter_qualification")
    inputs = Q.Inputs()
    inputs.bind(Path(__file__).absolute())
    inputs.bind(qp, Q_SHA)
    CB = Q.module(here / "bind.py", inputs.bind(here / "bind.py", BIND_SHA), "_constructor27_source_binding")
    inventory = json.loads(inputs.bind(here / "INPUTS.json", "a16fc0b182edf93075e0d3055bc72a2ffbb2b5df17ce0c794abeef396316f960"))
    for name, pin in inventory["files"].items():
        inputs.pinned(here / name, pin)
    ub = here.parent / "source_unary12/bind.py"
    B = Q.module(ub, inputs.bind(ub, "90d01d2794232d19fd95dceb1e9b1123c1202804b404887443f359f2642516e8"), "_unary12_source_binding")
    mp = here.parent / "source_metadata10/bind.py"
    M = Q.module(mp, inputs.bind(mp, M_SHA), "_unary12_frozen_metadata_binding")
    baseline_raw = inputs.bind(args.baseline, BASELINE[1])
    assert len(baseline_raw) == BASELINE[0]
    previous = json.loads(baseline_raw)
    assert previous["status"] == "FAIL_SOURCE_PREFLIGHT"
    assert len(previous["stages"]) == 33 and len(previous["failures"]) == 15
    assert all(x in previous["failures"] for x in CLOSED)
    for path, row in previous["inputs"].items():
        inputs.pinned(Path(path), row)
        if "mode" in row:
            assert inputs.records[path]["mode"] == row["mode"]
    Q.save(args.output / "inputs-before.json", inputs.records)
    report = dict(
        schema="heptatorch.root64.constructor27.source33-qualification.v1",
        status="RUNNING", argv=list(sys.orig_argv), consumer=str(args.consumer),
        native=str(args.native), baseline=str(args.baseline), output=str(args.output),
        original_consumer_files_modified=False, original_observers_preserved=True,
        source_gate_complete=False, numerical_qualification=False,
        native_execution_performed=False, strict_reference_still_required=True,
        default_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    returned = 2
    try:
        pb = json.loads(inputs.bind(qp.with_name("BINDING.json"), Q.BINDING_SHA256))
        H, API, F, PF, source, canonical, physical, logical = Q.prepare(
            args.consumer, args.native, args.output, pb, inputs)
        metadata = M.derive(args.consumer, args.native, args.output / "metadata10-current", inputs)
        Q.save(args.output / "metadata10-product-binding.json", metadata)
        common_path = args.output / "metadata10-current/common.py"
        common = Q.module(common_path, inputs.bind(common_path), "_unary12_metadata_common")
        base = inputs.bind(physical["preflight"])
        before = "        observer = load(ROOT / 'tests/current_runtime_metadata10/common.py', 'preflight_metadata10')"
        after = "        observer = CURRENT_METADATA10_PRODUCT"
        assert base.count(before.encode()) == 1 and after.encode() not in base
        cumulative = base.replace(before.encode(), after.encode(), 1)
        assert cumulative.replace(after.encode(), before.encode(), 1) == base
        cumulative_path = args.output / "preflight-parameter-and-metadata.py"
        with cumulative_path.open("xb") as stream:
            stream.write(cumulative)
        inputs.bind(cumulative_path)
        products = B.Products(args.consumer, args.native, args.output / "unary12-current",
                              Q, inputs, PF.CURRENT_PARAMETER_POLICY)
        unary_raw, unary_inverse = B.bind_preflight(cumulative)
        constructor_products = CB.Products(args.consumer, args.native, args.output / "constructor27-current", Q, inputs)
        final_raw, inverse = CB.bind_preflight(unary_raw)
        Q.save(args.output / "preflight-unary12-binding.json", unary_inverse)
        final = args.output / "preflight-parameter-metadata-unary12.py"
        with final.open("xb") as stream:
            stream.write(final_raw)
        inputs.bind(final)
        Q.save(args.output / "preflight-constructor27-binding.json", inverse)
        runner = Q.module(logical["preflight"], final_raw, "_unary12_complete_original33", final)
        runner.CURRENT_PARAMETER_POLICY = PF.CURRENT_PARAMETER_POLICY
        runner.CURRENT_METADATA10_PRODUCT = common
        runner.CURRENT_UNARY12_PRODUCTS = products
        runner.CURRENT_CONSTRUCTOR27_PRODUCTS = constructor_products
        saved = list(sys.argv)
        try:
            sys.argv = [str(final), "--output", str(args.output / "source33")]
            source_exit = runner.main()
        finally:
            sys.argv[:] = saved
        current_raw = (args.output / "source33/report.json").read_bytes()
        current = json.loads(current_raw)
        assert source_exit == 1 and current["status"] == "FAIL_SOURCE_PREFLIGHT"
        assert current["failures"] == [name for name in previous["failures"] if name not in CLOSED]
        assert [x["name"] for x in current["stages"]] == [x["name"] for x in previous["stages"]]
        assert len(current["stages"]) == 33 and len(current["failures"]) == 14
        assert sum(x["status"] == "PASS_SOURCE_ADMISSION_ONLY" for x in current["stages"]) == 19
        for key in ("source_sha256", "native_sha256", "original_case_count",
                    "original_group_count", "mandatory_f64_cases", "mandatory_f64_sessions"):
            assert current[key] == previous[key]
        assert current["native_executable_executed"] is False
        assert current["numerical_execution_performed"] is False
        for path, row in current["inputs"].items():
            inputs.pinned(Path(path), row)
            if "mode" in row:
                assert inputs.records[path]["mode"] == row["mode"]
        inputs.recheck()
        Q.save(args.output / "inputs-after.json", inputs.records)
        report.update(
            status="PASS_CONSTRUCTOR27_SOURCE_BINDING_OTHER14_HELD",
            before=dict(passed=18, failed=15, report=B.pin(baseline_raw)),
            after=dict(passed=19, failed=14, report=B.pin(current_raw)),
            closed_source_stages=list(CLOSED), all_other_stage_outcomes_preserved=True,
            original_source_stage_count=33, original_groups=35, original_cases=16365,
            mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
            source_gate_exit_code=1, complete_original_stage_assertions_preserved=True,
            preflight_provider_sites_changed=4, preflight_whole_inverse=inverse,
            source_derivation_report=B.pin((args.output / "unary12-current/derivation-report.json").read_bytes()),
            all_inputs_unchanged=True, total_bound_inputs=len(inputs.records),
            actual_source_sha256=B.PINS["source"][1], actual_native_sha256=B.PINS["native"][1])
        returned = 1  # The original complete gate is intentionally still HOLD.
    except BaseException:
        report.update(status="FAIL_CONSTRUCTOR27_SOURCE_BINDING", error=traceback.format_exc())
        Q.save(args.output / "inputs-on-failure.json", inputs.records)
        try:
            inputs.recheck()
            report["all_bound_inputs_unchanged_after_failure"] = True
        except BaseException:
            report["input_recheck_error"] = traceback.format_exc()
    Q.save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], source_gate_complete=False,
                          native_execution_performed=False,
                          default_promotion_qualified=False)), flush=True)
    return returned


if __name__ == "__main__":
    raise SystemExit(main())
