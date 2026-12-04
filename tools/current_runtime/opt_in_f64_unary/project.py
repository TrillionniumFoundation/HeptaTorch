#!/usr/bin/env python3
"""Add F64 square, reciprocal and sign to an explicit HIA runtime candidate."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def project(parent):
    """Add two complete native functions and preserve the old fallback route."""
    if re.search(rb"^fn opt_in_f64_unary", parent, re.M):
        raise ValueError("F64 unary operators were already projected")
    definitions = list(re.finditer(rb"^fn unary\(", parent, re.M))
    if len(definitions) != 1:
        raise ValueError("expected one unary dispatcher")
    start = definitions[0].start()
    end = parent.index(b"\nend\n", start) + 5
    body = parent[start:end]
    route = re.compile(rb"  branch failed failure\(\) ([A-Za-z_][A-Za-z_0-9]*)\(s,operation,input\)\n")
    sites = list(route.finditer(body))
    if len(sites) != 1:
        raise ValueError("expected one admitted unary entry route")
    previous = sites[0][1]
    addition = b'''  branch failed failure() f64u_select(s,operation,input)
block f64u_select(f64u_s:mutbuf,f64u_op:u64,f64u_x:u64)
  f64u_dtype:u64 = call(f64u_s,f64u_x) {"function":"tensor_dtype"}
  f64u_code:u64 = const() {"value":4}
  f64u_first:u64 = const() {"value":16}
  f64u_last:u64 = const() {"value":18}
  f64u_type_ok:bool = compare.eq(f64u_dtype,f64u_code)
  f64u_atleast:bool = compare.ge(f64u_op,f64u_first)
  f64u_atmost:bool = compare.le(f64u_op,f64u_last)
  f64u_op_ok:bool = bool.and(f64u_atleast,f64u_atmost)
  f64u_selected:bool = bool.and(f64u_type_ok,f64u_op_ok)
  branch f64u_selected f64u_execute(f64u_s,f64u_op,f64u_x) ''' + previous + b'''(f64u_s,f64u_op,f64u_x)
block f64u_execute(f64u_se:mutbuf,f64u_oe:u64,f64u_xe:u64)
  f64u_result:u64 = call(f64u_se,f64u_xe,f64u_oe) {"function":"opt_in_f64_unary"}
  ret(f64u_result)
'''
    body = body[:sites[0].start()] + addition + body[sites[0].end():]
    return parent[:start] + body + parent[end:] + (HERE / "unary.hepta").read_bytes()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--parent-sha256", required=True)
    p.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    if sha(parent) != a.parent_sha256:
        raise ValueError("parent source digest mismatch")
    candidate = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    command = [sys.executable, "-I", "-S", "-B", str(a.runtime_tools.resolve() / "partition.py"),
               "--runtime", str(aggregate.resolve()), "--name", "native-f64-square-reciprocal-sign",
               "--prefix", "f64unary", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    report = {"schema": "heptatorch.f64-unary-projection.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
              "parent_source_sha256": sha(parent), "source_sha256": sha(candidate),
              "kernel_sha256": sha((HERE / "unary.hepta").read_bytes()),
              "projector_sha256": sha(Path(__file__).read_bytes()),
              "new_functions": 2, "unary_operations": {16: "square", 17: "reciprocal", 18: "sign"},
              "canonical_credit": False}
    (a.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
