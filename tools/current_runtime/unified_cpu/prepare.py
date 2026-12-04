#!/usr/bin/env python3
"""Compose pinned CPU operator implementations into one native HIA image."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE_SHA256 = "0b000b51288af20490162efd8e525b86359a32cdd6d2521df97ecd9cddbd7b43"
COMPONENTS = (
    "opt_in_square_f32/square.hepta",
    "opt_in_reciprocal_f32/reciprocal.hepta",
    "opt_in_sign_f32/sign.hepta",
    "opt_in_rounding_f32/rounding.hepta",
    "opt_in_rounding_f64/rounding.hepta",
    "opt_in_frac_f32/frac.hepta",
    "opt_in_frac_f64/frac.hepta",
    "opt_in_copysign_f32_broadcast/copysign.hepta",
    "opt_in_copysign_f64_broadcast/copysign.hepta",
    "opt_in_copysign_mixed_rankzero/copysign.hepta",
    "opt_in_integral_prod/prod.hepta",
    "opt_in_integral_extrema/minmax.hepta",
    "opt_in_integral_prod_last/prod_last.hepta",
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def replace_once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("projection site is absent or ambiguous: " + repr(old[:100]))
    return raw.replace(old, new, 1)


def load_partition(runtime_tools):
    spec = importlib.util.spec_from_file_location("unified_partition", runtime_tools / "partition.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(base, components_root, f64_trunc_snan="quiet"):
    if f64_trunc_snan not in {"quiet", "preserve"}:
        raise ValueError("F64 trunc signaling-NaN policy must be quiet or preserve")
    if sha(base) != BASE_SHA256:
        raise ValueError("expected the fixed 775-function base source from e9444902")
    pins = json.loads((HERE / "component-pins.json").read_bytes())
    if set(pins) != set(COMPONENTS):
        raise ValueError("component pin set changed")
    pieces, inputs = [], {}
    for relative in COMPONENTS:
        raw = (components_root / relative).read_bytes()
        if sha(raw) != pins[relative]:
            raise ValueError("native component SHA-256 mismatch: " + relative)
        inputs[relative] = sha(raw)
        if relative.startswith("opt_in_rounding_"):
            kind = "f32" if "f32/" in relative else "f64"
            raw = replace_once(raw, ('"function":"opt_in_round_' + kind + '_word"').encode(),
                               ('"function":"opt_in_round_or_frac_' + kind + '_word"').encode())
            if kind == "f64" and f64_trunc_snan == "quiet":
                # Keep the previously qualified quiet profile as the default.
                # The locked wheel's MKL EXHAynn path instead preserves sNaNs
                # for trunc; its explicit preserve profile retains the original
                # generic component branch. Floor/ceil still quiet in both.
                raw = replace_once(raw, b'''  trunc_op:u64 = const() {"value":19}
  preserve:bool = compare.eq(oq,trunc_op)
  nan_result:u64 = select(preserve,wq,q)
  ret(nan_result)
''', b'  ret(q)\n')
        pieces.append(raw)
    result = base
    for name, old in (
        ("unary", b"  branch failed failure() route(s,operation,input)\n"),
        ("binary", b"  branch failed2 failure() route(s2,o2,l2,r2)\n"),
    ):
        route = (HERE / (name + "_routes.hepta")).read_bytes()
        marker = b"\nfn " + name.encode() + b"("
        if result.count(marker) != 1:
            raise ValueError("expected a single dispatcher: " + name)
        start = result.index(marker) + 1
        end = result.index(b"\nend\n", start) + 5
        body = replace_once(result[start:end], old, route)
        result = result[:start] + body + result[end:]
        inputs[name + "_routes.hepta"] = sha(route)
    return result + b"".join(pieces), inputs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-source", type=Path, required=True)
    p.add_argument("--components-root", type=Path, default=HERE.parent)
    p.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    p.add_argument("--f64-trunc-snan", choices=("quiet", "preserve"), default="quiet")
    a = p.parse_args()
    raw, inputs = compose(a.base_source.read_bytes(), a.components_root, a.f64_trunc_snan)
    partition = load_partition(a.runtime_tools.resolve())
    parsed = partition.build.parse_source(raw)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(raw)
    command = [sys.executable, "-I", "-S", "-B", str(a.runtime_tools.resolve() / "partition.py"),
               "--runtime", str(aggregate.resolve()), "--name", "unified-cpu-forward-integral",
               "--prefix", "unifiedcpu", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    report = {"schema": "heptatorch.unified-cpu-projection.v1",
              "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "base_source_sha256": BASE_SHA256,
              "source_sha256": sha(raw), "functions": parsed["functions"], "inputs": inputs,
              "f64_trunc_snan": a.f64_trunc_snan,
              "native_corrections": (["F64 trunc quiets signaling NaNs, preserving sign and payload"]
                                     if a.f64_trunc_snan == "quiet" else []),
              "dispatch": {"unary_22": {"F32_F64": "frac", "Bool_I64": "prod"},
                           "binary_16": "rank-aware F32/F64 copysign"},
              "canonical_credit": False}
    (a.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
