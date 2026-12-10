#!/usr/bin/env python3
"""Diagnostic native LogSigmoid cases; never grants strict matrix qualification."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cases", default="0,1,718,719,1438,1439,1440,1441,1442,1443,1600,1601,2374,2375")
    args = parser.parse_args()
    args.build = args.build.resolve(strict=True)
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    q = load(HERE / "qualify_main.py", "logsigmoid_smoke_observer")
    project = q.load(HERE / "project.py", "logsigmoid_smoke_source", q.PROJECT)
    strict = q.load(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                    "logsigmoid_smoke_strict_helpers", q.STRICT)
    helper = q.load(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                    "logsigmoid_smoke_native_capture", q.HELPERS)
    cases = q.load(HERE / "cases.py", "logsigmoid_smoke_frozen_cases", q.CASES).cases()
    selected = [int(value) for value in args.cases.split(",")]
    project.need(selected and len(selected) == len(set(selected))
                 and all(0 <= i < len(cases) for i in selected), "distinct original diagnostic rows")
    common = q.load(ROOT / "tools/current_runtime/unified_cpu/qualify.py", "logsigmoid_smoke_build",
                    "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b")
    build, _ = common.admit_build(ROOT, args.build)
    project.need(build["source_sha256"] == q.SOURCE and build["functions"] == 1029,
                 "actual fixed native LogSigmoid image")
    source = (args.build / "runtime.hepta").read_bytes()
    parent = project.recover_parent(source)
    project.need(project.sha(source) == q.SOURCE and project.sha(parent) == project.PARENT
                 and project.apply_extension(parent) == source,
                 "complete actual diagnostic image source and fixed1020 byte inverse")
    for key in ("ATEN_CPU_CAPABILITY", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        project.need(os.environ.get(key) == ("avx2" if key == "ATEN_CPU_CAPABILITY" else "1"),
                     "explicit diagnostic AVX2 and one thread")
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    ctx = helper.helpers()
    owners = helper.Owners(args.output)
    native = helper.capture_session_class(ctx["wire"])(args.build / "heptatorch", args.output / "native", owners)
    state = dict(project=project, strict=strict, q=helper, ctx=ctx)
    counters = dict(words=0,finite=0,NaN_classification=0,infinity=0,zero_sign=0,
                    max_absolute_error=0.0,max_relative_error=0.0)
    completed = []
    try:
        ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
        for index in selected:
            spec = cases[index]
            strict.dump(args.output / "current-case.json", spec)
            expected = q.observe(torch, strict, spec)
            strict.dump(args.output / ("expected-%04d.json" % index), expected)
            actual = q.execute(state, native, spec, expected, counters)
            strict.dump(args.output / ("actual-%04d.json" % index), actual)
            completed.append(index)
            print(json.dumps(dict(case=index,status="PASS_DIAGNOSTIC_CASE")),flush=True)
        native.phase = "terminal-owner-audit"
        project.need(native.run([(53,)])[0]["value"] == 1, "actual final Owner audit")
        native.finish()
        report = dict(schema="heptatorch.logsigmoid-f32.diagnostic.v1",status="PASS_DIAGNOSTIC_ONLY",
            source_sha256=q.SOURCE,native_sha256=build["native_sha256"],case_indices=selected,
            cases=len(completed),numerical_checks=counters,owner_files=owners.records,
            torch_version=torch.__version__,torch_git_version=torch.version.git_version,
            strict_custody_qualified=False,full_matrix_qualified=False,
            complete_source_inverse_to_original800_replayed=False,
            full_pytorch_rewrite_complete=False)
        strict.dump(args.output / "report.json", report)
    except BaseException:
        original = traceback.format_exc()
        cleanup = None
        try:
            native.finish()
        except BaseException:
            cleanup = traceback.format_exc()
        strict.dump(args.output / "failure.json", dict(status="FAIL",traceback=original,
            completed_cases=completed,native_finish_error=cleanup,owner_files=owners.records,
            full_matrix_qualified=False))
        raise


if __name__ == "__main__":
    main()
