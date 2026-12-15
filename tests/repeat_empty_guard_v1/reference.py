#!/usr/bin/env python3
"""Collect real Torch boundary432 through the unchanged original repeat snapshot producer."""
import argparse
import gzip
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("empty_guard_inputs", HERE / "cases.py")
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)


def sources():
    paths = [*HERE.glob("*.py"), ROOT / "compatibility/pytorch-oracle-lock.json",
             HERE.parent / "rankn_repeat_v1/cases.py", HERE.parent / "rankn_repeat_v1/reference.py"]
    return {str(p.relative_to(ROOT)): cases.sha(p.read_bytes()) for p in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cases.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
               "isolated -I -B Python with assertions")
    rows = cases.cases()
    cases.need(cases.digest(rows) == cases.FROZEN_POPULATION_SHA256, "entire fixed boundary population")
    original = cases.original("reference.py", "empty_guard_original_reference")
    inputs = sources()
    lock = json.loads((ROOT / "compatibility/pytorch-oracle-lock.json").read_bytes())["oracle"]
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = "1"
    import torch
    cases.need(str(torch.__version__) == lock["version"] == "2.15.0+cpu"
               and torch.version.git_version == lock["git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
               "actual fixed CPU Torch version and build commit")
    cases.need(all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")),
               "actual CPU-only reference")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    cases.need(torch.backends.cpu.get_cpu_capability() == "AVX2", "actual AVX2 dispatch")
    args.output.mkdir(parents=True, exist_ok=False)
    for relative, digest in inputs.items():
        path = args.output / "producer" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = (ROOT / relative).read_bytes()
        cases.need(cases.sha(raw) == digest, "complete producer snapshot")
        path.write_bytes(raw)
    successes = errors = 0
    target = args.output / "observations.jsonl.gz"
    with target.open("xb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as stream:
            for number, sample in enumerate(rows):
                observed = original.actual(torch, sample)
                cases.need(observed["input"] == sample
                           and observed["input_sha256"] == cases.digest(sample)
                           and observed["torch_executed"] and observed["input_unchanged"],
                           "complete original real Torch observation")
                stream.write((json.dumps(observed, sort_keys=True, separators=(",", ":")) + "\n").encode())
                successes += observed["status"] == "success"
                errors += observed["status"] == "error"
                if (number + 1) % 72 == 0:
                    print(json.dumps(dict(stage="actual-torch-boundary", completed=number + 1)), flush=True)
    cases.need(inputs == sources(), "all complete reference source inputs unchanged")
    report = dict(schema="heptatorch.repeat-empty-guard.reference.v1",
        status="PASS_ACTUAL_TORCH_BOUNDARY_REFERENCE", cases=len(rows), successes=successes, errors=errors,
        population_revision=cases.POPULATION_REVISION, population_sha256=cases.digest(rows),
        coverage=cases.coverage(rows), observations_sha256=cases.sha(target.read_bytes()), source_files=inputs,
        original_actual_function_unchanged=True, original_2004_population_modified=False,
        torch_executed=True, torch_version=str(torch.__version__), torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),
        torch_entry_sha256=cases.sha(Path(torch.__file__).read_bytes()),
        reference_scope="Actual fixed-version CPU Torch boundary432; complete wheel custody is a separate gate.",
        whole_wheel_custody_reverified=False, native_executed=False, full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("source_files", "coverage")}, sort_keys=True))


if __name__ == "__main__":
    main()
