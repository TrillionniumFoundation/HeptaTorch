#!/usr/bin/env python3
"""Compile the complete fixed acquisition closure without making a network call."""
import argparse
import hashlib
import json
from pathlib import Path
import types

SUPPORT = {
    "blob_sha": "0e5f964a3a935ea19208a85c2ca2565df7a9950b",
    "bytes": 28089,
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/support.py",
    "sha256": "837b929870a22a22f69e78466c9e8229f23175de4cf6e98c9b43c773418c808a"
}

def load_support(repository):
    root = Path(repository).absolute()
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                       usedforsecurity=False).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {k: SUPPORT[k] for k in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("complete fixed acquisition support")
    module = types.ModuleType("portable_acquisition_preflight_support")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def main():
    parser = argparse.ArgumentParser()
    for name in ("repository", "input", "input-sha256", "request", "request-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    S = load_support(args.repository)
    A = S.common(args.repository)
    target = A.plain(args.output)
    A.need(target.parent.is_dir() and not target.exists()
           and not target.is_relative_to(A.plain(args.repository))
           and target != A.plain(args.request), "fresh independent preflight report")
    result = dict(schema="heptatorch.portable-source.acquisition-preflight.v1",
                  status="FAIL_COMPLETE_ACQUISITION_PREFLIGHT", **S.qualifications())
    try:
        X = S.bootstrap(args.repository, args.input, args.input_sha256,
                        args.request, args.request_sha256, "preflight", __file__)
        job = {name: __import__("os").environ.get(name) for name in A.CONTEXT_KEYS}
        runner = Path(__import__("os").environ["RUNNER_TEMP"]).resolve()
        scope = runner / (S.SCOPES["acquire"] + "-" + job["GITHUB_RUN_ID"] + "-" + job["GITHUB_RUN_ATTEMPT"])
        context, _ = S.context(X, scope, "acquire", "read" if scope.exists() else "run")
        X["custody"].stable()
        result.update(status="PASS_COMPLETE_ACQUISITION_PYTHON_PREFLIGHT",
                      context=context, input=X["input"], request=X["request_fact"],
                      complete_files=X["I"]["file_count"], complete_bytes=X["I"]["file_bytes"],
                      compiled_python_files=X["I"]["python_files"],
                      runtime_facts=X["custody"].selected(
                          [X["root"] / pin["path"] for pin in X["I"]["files"]]),
                      actual_CPython_compile=True, network_requests=0, git_fetches=0,
                      actual_producer_success_fixture=False)
        code = 0
    except BaseException as error:
        result["error"] = S.safe_error(error, "preflight")
        code = 1
    fact = A.save(target, result)
    print(json.dumps(dict(status=result["status"], report=dict(path=str(target), **A.simple(fact)),
                          exact_source_oracle_qualification=False), sort_keys=True))
    return code

if __name__ == "__main__":
    raise SystemExit(main())
