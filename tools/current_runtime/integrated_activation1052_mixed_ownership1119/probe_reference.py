#!/usr/bin/env python3
"""Strict real-reference-only preflight of frozen mixed graph and saved-state rules."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STRICT = "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ORACLE = "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--gate-sha256", required=True)
    parser.add_argument("--cases-sha256", required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert Path.cwd().resolve() == ROOT and "torch" not in sys.modules
    assert sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / "NO_BYTECODE_CACHE"
    sys.pycache_prefix = str(cache)
    sources = {}
    snapshots = args.output / "source-inputs"
    snapshots.mkdir()
    def bind(path, expected=None):
        path = path.resolve(strict=True)
        raw = path.read_bytes()
        digest = sha(raw)
        assert expected is None or digest == expected, str(path)
        row = dict(bytes=len(raw), sha256=digest, mode=path.stat().st_mode & 0o777,
                   snapshot="source-inputs/" + digest + ".bin")
        assert str(path) not in sources or sources[str(path)] == row
        sources[str(path)] = row
        target = args.output / row["snapshot"]
        if target.exists():
            assert target.read_bytes() == raw
        else:
            target.write_bytes(raw)
        return raw
    def load(path, name, expected):
        raw = bind(path, expected)
        spec = importlib.util.spec_from_file_location(name, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[name] = value
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
        return value
    strict = load(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                  "mixed1052_reference_strict", STRICT)
    custody = load(ROOT / "tests/pinned_reference_custody.py", "mixed1052_reference_custody", CUSTODY)
    cases = load(HERE / "cases.py", "mixed1052_preflight_frozen_cases", args.cases_sha256)
    gate = load(HERE / "gate.py", "mixed1052_preflight_observer", args.gate_sha256)
    bind(ROOT / "tests/pytorch_oracle.py", ORACLE)
    bind(ROOT / "compatibility/pytorch-oracle-lock.json", strict.LOCK)
    bind(Path(__file__).resolve())
    contract = json.loads(bind(HERE / "oracle-contract.json"))
    rows = cases.cases()
    raw = (json.dumps(rows, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    assert sha(raw) == contract["generated_cases_sha256"] and len(rows) == 1092
    assert contract["cases_sha256"] == args.cases_sha256
    (args.output / "cases-input.json").write_bytes(raw)
    strict.dump(args.output / "source-input-manifest.json", sources)
    state = dict(strict=strict, project=strict, custody=custody, cache=cache, sources=sources)
    completed = []
    failed = None
    with args.oracle_lock.open("a+b") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            torch = strict.start_oracle(state, args.output)
            with (args.output / "reference.jsonl").open("x") as stream:
                for row in rows:
                    failed = row["index"]
                    value = gate.observe(torch, state, row)
                    stream.write(json.dumps(dict(spec=row, expected=value),
                                            sort_keys=True, allow_nan=False) + "\n")
                    stream.flush()
                    completed.append(dict(index=row["index"], family=row["family"],
                                          saved_refusal=value["backward_refused"],
                                          backwards=len(value["rounds"]) +
                                          (1 + len(value["recovery"]["rounds"])
                                           if value["backward_refused"] else 0)))
                    if len(completed) % 64 == 0:
                        strict.progress(args.output, "reference-only-mixed-preflight",
                                        completed=len(completed), total=len(rows))
            custody_result = strict.finish_oracle(state, args.output)
            assert len(completed) == 1092
            assert sum(r["saved_refusal"] for r in completed) == 154
            assert sum(r["backwards"] for r in completed) == 2002
            result = dict(schema="heptatorch.integrated1052-mixed.reference-preflight.v1",
                status="PASS_ACTUAL_REFERENCE_RULES_ONLY", cases=1092,
                backward_attempts=2002, saved_version_refusals=154,
                source_input_manifest_sha256=sha((args.output / "source-input-manifest.json").read_bytes()),
                reference_sha256=sha((args.output / "reference.jsonl").read_bytes()),
                frozen_cases_sha256=args.cases_sha256, frozen_gate_sha256=args.gate_sha256,
                reference_custody=custody_result, native_executed=False, Torch_executed=True,
                numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
            strict.dump(args.output / "report.json", result)
            print(json.dumps(result, sort_keys=True), flush=True)
        except BaseException:
            original = traceback.format_exc()
            custody_error = None
            if "wheel" in state:
                try:
                    strict.finish_oracle(state, args.output)
                except BaseException:
                    custody_error = traceback.format_exc()
            strict.dump(args.output / "failure.json", dict(status="FAIL", index=failed,
                completed_cases=len(completed), traceback=original, cleanup_error=custody_error,
                native_executed=False, numerical_qualification_transferred=False))
            raise

if __name__ == "__main__":
    main()
