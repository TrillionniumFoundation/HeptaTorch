"""Run only the complete unchanged original NLL252 reference worker.

The OS child is this wrapper. Its real argv is retained separately from the
worker's delivered argparse vector. The three unused native arguments name no
materialized client/image/identity. No native comparison or qualification runs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/nll252_fixed_reference_only_v1/"
CONTRACT = {
  "path": "continuation/nll252_fixed_reference_only_v1/contract.py",
  "blob_sha": "1a4caa8b38b2f02cf2742941b90f096809d4529e",
  "bytes": 14780,
  "sha256": "5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"
}

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repo = Path.cwd().resolve(strict=True)
    if Path(__file__).resolve(strict=True) != repo / PREFIX / "reference.py":
        raise ValueError("exact fixed NLL reference wrapper role")
    path = repo / CONTRACT["path"]
    raw = path.read_bytes()
    if (len(raw) != CONTRACT["bytes"] or hashlib.sha256(raw).hexdigest() != CONTRACT["sha256"]
            or hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest() != CONTRACT["blob_sha"]):
        raise ValueError("complete fixed contract module")
    K = types.ModuleType("nll252_reference_only_contract")
    K.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), K.__dict__)
    K.complete(path, {key: CONTRACT[key] for key in ("blob_sha", "bytes", "sha256")})
    before_sources = K.source_set(repo)
    plan, worker_raw, control_facts = K.controls(repo)
    out = args.output
    K.need(out.is_absolute() and out.resolve() == out and out.parent.is_dir(),
           "fresh canonical reference output under an existing parent")
    out.mkdir(exist_ok=False)
    K.need(__debug__ and not os.environ.get("ATEN_CPU_CAPABILITY"), "original default CPU dispatch; no override")
    unused_before = K.check_unused(out)
    C = K.load_source(repo, PREFIX + "reference_custody.py", "nll252_reference_only_custody")
    state = C.begin(repo, out, __file__, False)
    try:
        import torch
    finally:
        C.finish_capture(state)
    K.need(not os.environ.get("ATEN_CPU_CAPABILITY"), "Torch import did not introduce a CPU override")
    provenance = K.strict_provenance(C, repo, torch, __file__)
    K.need(str(torch.__version__) == plan["torch_version"] and torch.version.git_version == plan["torch_git"],
           "same fixed original worker Torch version and build")
    custody_fact = C.capture(repo, out, __file__, torch, provenance, False, state)
    actual = C.actual_process(__file__)
    worker_args = K.worker_argv(repo, out)
    invocation = dict(
        schema="heptatorch.nll252.reference-only.worker-invocation.v1",
        actual_process=actual, actual_OS_argv=list(sys.orig_argv),
        worker_source=control_facts["worker"], delivered_worker_argv=worker_args,
        mode="complete-original-source-exec-in-this-reference-child",
        control_sources=control_facts, unused_native_arguments=unused_before,
        native_image_bound=False, native_comparator_executed=False, native_qualification=False)
    invocation_fact = K.save_json(out / "worker-invocation.json", invocation)
    saved_argv = sys.argv
    worker_exit = None
    try:
        sys.argv = list(worker_args)
        namespace = dict(__name__="__main__", __file__=worker_args[0], __package__=None)
        try:
            exec(compile(worker_raw, worker_args[0], "exec", dont_inherit=True, optimize=0), namespace)
        except SystemExit as error:
            K.need(type(error.code) is int and error.code in (0, 1),
                   "the exact original worker's actual exit convention")
            worker_exit = error.code
    finally:
        sys.argv = saved_argv
        C.finish_reference(state)
    K.need(worker_exit is not None, "original worker reached its own explicit exit")
    exit_fact = K.save_json(out / "worker-exit.json", dict(
        schema="heptatorch.nll252.reference-only.worker-exit.v1",
        actual_exit_code=worker_exit, original_worker_source_sha256=control_facts["worker"]["sha256"],
        actual_process_unchanged=C.actual_process(__file__) == actual,
        numerical_comparison_performed=False, native_qualification=False))
    K.need(K.source_set(repo) == before_sources, "all complete fixed source entities unchanged after worker")
    K.need(K.check_unused(out) == unused_before, "no ignored native argument became an executed native identity")
    K.need(C.actual_process(__file__) == actual and state["reference_finished"] is True,
           "same complete actual reference process and finished installed-member/map custody")
    if worker_exit != 0:
        raise SystemExit(worker_exit)
    originals = K.worker_originals(repo, out)
    K.need(originals["report"]["python"] == sys.version
           and originals["report"]["cpu"] == torch.backends.cpu.get_cpu_capability()
           and torch.get_num_threads() == 1 and torch.get_num_interop_threads() == 1,
           "original reference worker's actual interpreter, default CPU dispatch and two one-thread settings")
    report = dict(
        schema=K.REFERENCE_SCHEMA, status="SAVED_COMPLETE_FIXED_REFERENCE_ORIGINALS",
        actual_process=actual, oracle_provenance=provenance, reference_custody=custody_fact,
        complete_source_inputs=before_sources, original_control_sources=control_facts,
        worker_invocation=invocation_fact, worker_exit=exit_fact,
        original_worker_report=originals["report_fact"], original_worker_files=originals["files"],
        original_cases=K.EXPECTED_CASES, captured=originals["report"]["captured"],
        actual_reference_interpreter=dict(executable=sys.executable, prefix=sys.prefix, base_prefix=sys.base_prefix),
        reference_cpu_dispatch=dict(ATEN_CPU_CAPABILITY=None, observed=originals["report"]["cpu"],
                                    intra_threads=1, interop_threads=1),
        unused_native_arguments=unused_before, original_worker_bytes_unchanged=True,
        all_original_reference_bytes_saved=True, independent_read_completed=False,
        original_qualification_STATUS_reused=False, numerical_comparison_performed=False,
        native_qualification=False, full_PyTorch_qualification=False)
    report_fact = K.save_json(out / "REFERENCE.json", report)
    print(json.dumps(dict(status=report["status"], reference_report_sha256=report_fact["sha256"],
                          native_qualification=False), sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
