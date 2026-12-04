#!/usr/bin/env python3
"""Select a supported build profile from a locked Torch-only F64 trunc probe."""

import argparse
import importlib.util
import json
import os
import struct
import sys
from pathlib import Path

MASK = 0x0008000000000000
SNANS = (0x7FF0000000012345, 0xFFF0000000054321)
OTHER = (0x7FF8000000033333, 0xFFF8000000044444,
         0x400E000000000000, 0xC00E000000000000, 0, 0x8000000000000000)
OTHER_RESULT = OTHER[:2] + (0x4008000000000000, 0xC008000000000000) + OTHER[4:]


def pattern(shape):
    n = 1
    for dim in shape:
        n *= dim
    if n == 1:
        return ((SNANS[0],), (SNANS[0],))
    block = SNANS + OTHER
    expected = SNANS + OTHER_RESULT
    return (tuple(block[i % len(block)] for i in range(n)),
            tuple(expected[i % len(expected)] for i in range(n)))


def classify(words, expected, observed):
    labels = set()
    for input_word, expected_word, actual in zip(words, expected, observed, strict=True):
        if input_word in SNANS:
            label = ("preserve" if actual == input_word else
                     "quiet" if actual == input_word | MASK else "unexpected")
            labels.add(label)
        elif actual != expected_word:
            labels.add("unexpected")
    return labels


def decide(labels, requested):
    if len(labels) != 1 or not labels <= {"quiet", "preserve"}:
        raise ValueError("mixed or unsupported live Torch F64 trunc behavior: " + ", ".join(sorted(labels)))
    observed = next(iter(labels))
    if requested != "match-oracle" and requested != observed:
        raise ValueError(f"requested F64 trunc policy {requested!r} disagrees with locked Torch {observed!r}")
    return observed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repository", required=True, type=Path)
    p.add_argument("--install-report", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--requested", choices=("match-oracle", "quiet", "preserve"), required=True)
    a = p.parse_args()
    if sys.flags.optimize or not sys.flags.isolated:
        raise ValueError("run this preflight with an isolated, assertions-enabled Python")
    repo = a.repository.resolve(strict=True)
    out = a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.f64-trunc-oracle-profile.v1", "status": "FAIL",
              "requested": a.requested, "python": sys.executable, "rows": [],
              "environment": {name: os.environ.get(name) for name in (
                  "ATEN_CPU_CAPABILITY", "MKL_CBWR", "MKL_ENABLE_INSTRUCTIONS", "MKL_DEBUG_CPU_TYPE",
                  "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")},
              "native_executed": False, "qualification_credit": False}
    try:
        qualifier = Path(__file__).resolve().with_name("qualify.py")
        spec = importlib.util.spec_from_file_location("f64_policy_qualifier", qualifier)
        q = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(q)
        torch, provenance = q.oracle(repo, out, a.install_report.resolve(strict=True))
        checks = provenance["checks"]
        if len(checks) != 11 or any(result is not True for result in checks.values()):
            raise ValueError("locked Torch provenance check failed")
        report.update(oracle_checks=checks, lock_sha256=provenance["lock_sha256"],
                      qualifier_sha256=q.sha(qualifier.read_bytes()), torch_version=str(torch.__version__))
        labels = set()
        for shape in ((), (2,), (9,), (16,), (33,), (3, 11), (257,)):
            words, expected = pattern(shape)
            src = q.raw_words(4, words)
            x = q.reference_tensor(torch, 4, shape, src)
            y = torch.ops.aten.trunc.default(x)
            raw = bytes(y.untyped_storage())
            if tuple(y.shape) != shape or y.dtype != torch.float64 or bytes(x.untyped_storage()) != src:
                raise ValueError("invalid shape/dtype or mutated reference input")
            observed = tuple(w for w, in struct.iter_unpack("<Q", raw))
            found = classify(words, expected, observed)
            labels.update(found)
            report["rows"].append(dict(shape=shape, labels=sorted(found),
                words=len(words), signaling_words=sum(w in SNANS for w in words),
                input_sha256=q.sha(src), output_sha256=q.sha(raw),
                first_observed_words=[f"0x{w:016x}" for w in observed[:8]]))
        selected = decide(labels, a.requested)
        report.update(status="PASS_PROFILE_SELECTION", selected=selected)
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error))
        raise
    finally:
        (out / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(selected)


if __name__ == "__main__":
    main()
