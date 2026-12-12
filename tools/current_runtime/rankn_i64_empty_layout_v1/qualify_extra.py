#!/usr/bin/env python3
"""Native comparison of actual fixed-Torch last/adjacent-negative stride cases."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    raw = (a.reference/"observations.json").read_bytes()
    ref = json.loads(raw)
    read = json.loads((a.reference/"read.json").read_bytes())
    status = json.loads((a.reference/"status.json").read_bytes())
    launch = json.loads((a.reference/"launch.json").read_bytes())
    request = json.loads((a.reference/"launcher-input.json").read_bytes())
    source = (HERE/"extra_reference.py").read_bytes()
    need(raw == bytes.fromhex(read["stdout"]["bytes_hex"]) == read["stdout"]["text"].encode()
         and len(raw) == read["stdout"]["size"] == status["log_bytes"]["stdout"]["stored"]
         and read["stdout"]["eof"] and read["stderr"]["size"] == 0, "complete original stdout/stderr")
    need(status["state"] == "succeeded" and status["exit_code"] == 0 and status["output_complete"]
         and status["output_durable"] and read["job_id"] == status["job_id"] == launch["job"]["id"], "actual terminal process")
    need(request["stdin"].encode() == source and request["args"] == ["-I", "-B", "-", sha(source)]
         == launch["job"]["args"] and ref["source_sha256"] == sha(source), "exact executed producer")
    need(ref["status"] == "PASS_FIXED_TORCH_EXTRA_EMPTY_CAPTURE" and ref["torch_version"] == "2.15.0+cpu"
         and ref["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and ref["layout_conversion_used"] is False and len(ref["rows"]) == 2, "actual original fixed Torch")
    binding = load(HERE/"build_binding.py", "extra_binding").bind_build(a.build_report.resolve(), a.binary.resolve())
    support = load(ROOT/"tests/rankn_tensor/qualify.py", "extra_test")
    observe = load(ROOT/"tests/rankn_tensor/observer.py", "extra_observe")
    wire = load(ROOT/"tests/wrapped_scalar_resource_review/portable07b/protocol.py", "extra_wire")
    controls = load(HERE.parent/"rankn_i64_default_binary_v1/geometry_control.py", "extra_regions")
    a.output.mkdir(parents=True, exist_ok=False)
    run = support.Test(wire, a.binary.resolve(), a.output/"native")
    results = []
    try:
        for row in ref["rows"]:
            label = row["id"]
            right = dict(dtype=2, shape=[], strides=[], offset=0, storage_elements=1, physical_hex="0300000000000000")
            handles = [run.one(run.create_command(recipe), label=label+"-create-"+side)["value"]
                       for side, recipe in (("left", row["input"]), ("right", right))]
            before = observe.Memory(run.owner(label+"-before")["bytes"])
            regions = [controls.regions(before, h) for h in handles]
            outcomes = []
            for result in row["results"]:
                out = run.one((150, 1, result["action"], *handles), label=label+"-action")
                expected = dict(result["original"], logical_hex=result["original"]["physical_hex"])
                actual = run.check_tensor(out["value"], expected, label+"-exact-result", readonly=True)
                after = observe.Memory(run.owner(label+"-after")["bytes"])
                need([controls.regions(after, h) for h in handles] == regions, "complete inputs unchanged")
                run.release(out["value"], label+"-release-result")
                outcomes.append(dict(action=result["action"], output=actual))
            for h in handles:
                run.release(h, label+"-release-input")
            final = observe.Memory(run.owner(label+"-released")["bytes"])
            need(final.live_tensor_count() == 0 and not final.geometry_holds(), "all owners reclaimed")
            results.append(dict(id=label, outcomes=outcomes, status="PASS"))
        run.finish()
    except BaseException:
        run.failure()
        raise
    report = dict(status="PASS_EXTRA_EMPTY_NATIVE_FIXED_TORCH", build=binding, cases=results,
                  frames=run.session.frames, native_executed=True, torch_executed_separately=True,
                  source_sha256=sha(Path(__file__).read_bytes()), observations_sha256=sha(raw),
                  producer_sha256=sha(source), remote_job_id=status["job_id"], full_pytorch_rewrite_complete=False)
    (a.output/"report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k != "cases"}, sort_keys=True))


if __name__ == "__main__":
    main()
