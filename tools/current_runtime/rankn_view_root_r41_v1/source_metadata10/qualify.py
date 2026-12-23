#!/usr/bin/env python3
"""Execute all33 original source stages with two explicit versioned bindings."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("consumer", "native", "baseline", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    args = p.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize and __debug__
    assert all(x.is_absolute() for x in (args.consumer, args.native, args.baseline, args.output))
    assert not args.output.is_relative_to(args.consumer) and not args.output.is_relative_to(args.native)
    args.output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).absolute().parent
    path = here / "bind.py"
    spec = importlib.util.spec_from_file_location("_root64_metadata10_binding", path)
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    previous = here.parent / "source_parameter125127/qualify.py"
    raw = previous.read_bytes()
    assert B.pin(raw) == dict(bytes=B.PARAMETER_QUALIFIER[0], sha256=B.PARAMETER_QUALIFIER[1])
    spec = importlib.util.spec_from_file_location("_root64_metadata10_parameter_qualification", previous)
    Q = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(Q)
    inputs = Q.Inputs()
    inputs.bind(Path(__file__).absolute())
    inputs.bind(path)
    inputs.bind(previous, B.PARAMETER_QUALIFIER[1])
    binding = json.loads(inputs.bind(previous.with_name("BINDING.json"), Q.BINDING_SHA256))
    baseline_raw = inputs.bind(args.baseline, "5c67b3a3211dd6e9161621f017b2bb0448ef2be7234ddf811ab6f02cc0d23fa1")
    assert len(baseline_raw) == 324825
    baseline = json.loads(baseline_raw)
    assert baseline["status"] == "FAIL_SOURCE_PREFLIGHT"
    assert len(baseline["stages"]) == 33 and len(baseline["failures"]) == 18
    for path, row in baseline["inputs"].items():
        inputs.pinned(Path(path), row)
    Q.save(args.output / "inputs-before.json", inputs.records)
    report = dict(schema="heptatorch.root64.metadata10.source33-qualification.v1",
                  status="RUNNING", numerical_qualification=False,
                  default_promotion_qualified=False, original_consumer_files_modified=False)
    result = 2
    try:
        H, API, F, PF, source, canonical, physical, logical = Q.prepare(
            args.consumer, args.native, args.output, binding, inputs)
        proof = B.derive(args.consumer, args.native, args.output / "metadata10-current", inputs)
        Q.save(args.output / "metadata10-product-binding.json", proof)
        common_path = args.output / "metadata10-current/common.py"
        common = Q.module(common_path, inputs.bind(common_path), "_root64_metadata10_current_common")
        old = inputs.bind(physical["preflight"])
        before = "        observer = load(ROOT / 'tests/current_runtime_metadata10/common.py', 'preflight_metadata10')"
        after = "        observer = CURRENT_METADATA10_PRODUCT"
        assert old.count(before.encode()) == 1 and after.encode() not in old
        changed = old.replace(before.encode(), after.encode(), 1)
        assert changed.replace(after.encode(), before.encode(), 1) == old
        final = args.output / "preflight-parameter-and-metadata.py"
        with final.open("xb") as stream:
            stream.write(changed)
        inputs.bind(final)
        cumulative = Q.module(logical["preflight"], changed, "_root64_metadata10_all33", final)
        cumulative.CURRENT_PARAMETER_POLICY = PF.CURRENT_PARAMETER_POLICY
        cumulative.CURRENT_METADATA10_PRODUCT = common
        saved = list(sys.argv)
        try:
            sys.argv = [str(final), "--output", str(args.output / "source33")]
            returned = cumulative.main()
        finally:
            sys.argv[:] = saved
        current_path = args.output / "source33/report.json"
        raw = current_path.read_bytes()
        current = json.loads(raw)
        stage = "metadata10-source"
        assert returned == 1 and current["status"] == "FAIL_SOURCE_PREFLIGHT"
        assert current["failures"] == [x for x in baseline["failures"] if x != stage]
        assert [x["name"] for x in current["stages"]] == [x["name"] for x in baseline["stages"]]
        assert sum(x["status"] == "PASS_SOURCE_ADMISSION_ONLY" for x in current["stages"]) == 16
        assert len(current["failures"]) == 17
        for key in ("source_sha256", "native_sha256", "original_case_count", "original_group_count",
                    "mandatory_f64_cases", "mandatory_f64_sessions"):
            assert current[key] == baseline[key]
        assert set(current["inputs"]) <= set(inputs.records)
        for path, row in current["inputs"].items():
            assert all(inputs.records[path][k] == row[k] for k in ("bytes", "sha256", "mode"))
        inputs.recheck()
        Q.save(args.output / "inputs-after.json", inputs.records)
        report.update(status="PASS_METADATA10_SOURCE_BINDING_OTHER17_HELD",
                      before=dict(passed=15, failed=18, report=B.pin(baseline_raw)),
                      after=dict(passed=16, failed=17, report=B.pin(raw)),
                      changed_stage=stage, all_other_stage_outcomes_preserved=True,
                      source_gate_complete=False, source_gate_exit_code=1,
                      original33_and_all_original_population_counts_preserved=True,
                      preflight_inverse=dict(before=before, after=after, original=B.pin(old),
                                             derived=B.pin(changed), whole_file_inverse_exact=True),
                      metadata_product_binding=B.pin((args.output / "metadata10-product-binding.json").read_bytes()),
                      all_inputs_unchanged=True, total_bound_inputs=len(inputs.records),
                      actual_source_sha256=B.ROOT64_SOURCE, actual_native_sha256=B.ROOT64_IMAGE)
        result = 1
    except BaseException:
        report.update(status="FAIL_METADATA10_SOURCE_BINDING", error=traceback.format_exc())
        Q.save(args.output / "inputs-on-failure.json", inputs.records)
    Q.save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], numerical_qualification=False,
                          default_promotion_qualified=False)), flush=True)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
