#!/usr/bin/env python3
"""Share the native product traversal with explicit per-axis amin and amax."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PREVIOUS_KERNEL = "a2d2b4a563b23a0e9d1c9bec505a1b51be29b1653f4d797d6e95e5f1151fcbfa"
NAME = rb"[A-Za-z_][A-Za-z_0-9]*"
PRODUCT_WRAPPER = b'''fn opt_in_integral_prod_axis(s:mutbuf,x:u64,dim:u64,keep:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,x:u64,dim:u64,keep:u64)
  product:u64 = const() {"value":0}
  result:u64 = call(s,x,dim,keep,product) {"function":"opt_in_integral_reduce_axis"}
  ret(result)
end
'''


def body(data, name):
    matches = list(re.finditer(rb"^fn " + re.escape(name) + rb"\(", data, re.M))
    if len(matches) != 1:
        raise ValueError(f"expected one {name!r} definition")
    start = matches[0].start()
    return data[start:data.index(b"\nend\n", start) + 5]


def source_contract():
    contract = json.loads((HERE / "source-contract.json").read_text())
    if contract["parent_product_kernel_sha256"] != PREVIOUS_KERNEL:
        raise ValueError("source contract parent kernel pin mismatch")
    for name, expected in contract["files"].items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise ValueError("component source digest mismatch: " + name)
    if hashlib.sha256(PRODUCT_WRAPPER).hexdigest() != contract["product_wrapper_sha256"]:
        raise ValueError("product compatibility wrapper pin mismatch")
    return contract


def source_pin_report(parent, projected):
    """Portable component report, usable by combined-image projectors too."""
    contract = source_contract()
    parent_dispatch = body(parent, b"predicate_command")
    if hashlib.sha256(parent_dispatch).hexdigest() != contract["parent_product_dispatch_sha256"]:
        raise ValueError("expected the exact command130 wrapper as the parent dispatcher")
    if body(projected, b"opt_in_integral_prod_axis") != PRODUCT_WRAPPER:
        raise ValueError("projected product wrapper differs from the pinned component")
    if body(projected, b"predicate_command") != (HERE / "command.hepta").read_bytes():
        raise ValueError("projected command131 differs from the pinned component")
    previous_dispatch = parent_dispatch.replace(b"fn predicate_command(", b"fn integral_extrema_axis_previous_command(", 1)
    if body(projected, b"integral_extrema_axis_previous_command") != previous_dispatch:
        raise ValueError("projected command130 dispatcher was not retained exactly")
    functions = ["opt_in_integral_prod_axis", "integral_extrema_axis_previous_command", "predicate_command",
                 "opt_in_integral_reduce_axis", "opt_in_integral_axis_extrema_word"]
    shared = (HERE / "reduce_axis.hepta").read_bytes()
    for name in contract["shared_kernel"]["functions"]:
        if body(projected, name.encode()) != body(shared, name.encode()):
            raise ValueError("projected shared kernel body mismatch: " + name)
    return {"schema": "heptatorch.native-axis-reduction-source-pins.v1",
            "status": "SOURCE_PINS_VERIFIED_NATIVE_NOT_RUN", "native_executed": False,
            "canonical_credit": False,
            "contract_sha256": hashlib.sha256((HERE / "source-contract.json").read_bytes()).hexdigest(),
            "parent_source_sha256": hashlib.sha256(parent).hexdigest(),
            "projected_source_sha256": hashlib.sha256(projected).hexdigest(),
            "files": contract["files"], "commands": contract["commands"],
            "shared_kernel": contract["shared_kernel"],
            "projected_function_sha256": {name: hashlib.sha256(body(projected, name.encode())).hexdigest()
                                          for name in functions}}


def project(parent):
    source_contract()
    if re.search(rb"^fn opt_in_integral_reduce_axis\(", parent, re.M):
        raise ValueError("shared axis reduction was already installed")
    previous_kernel = body(parent, b"opt_in_integral_prod_axis")
    if hashlib.sha256(previous_kernel).hexdigest() != PREVIOUS_KERNEL:
        raise ValueError("unexpected previous integral product implementation")
    entry = body(parent, b"entry")
    opcode = re.search(rb'  integral_axis_selected:bool = compare.eq\((' + NAME + rb'),integral_axis_code\)\n', entry)
    if opcode is None:
        raise ValueError("explicit command130 entry selector is required")
    route = re.compile(rb'  (' + NAME + rb'):bool = bool.or\(integral_axis_prior,integral_axis_selected\)\n')
    if len(list(route.finditer(entry))) != 1:
        raise ValueError("unexpected command130 route structure")
    replacement = (b'  integral_extrema_prior:bool = bool.or(integral_axis_prior,integral_axis_selected)\n'
                   b'  integral_extrema_code:u64 = const() {"value":131}\n'
                   b'  integral_extrema_selected:bool = compare.eq(' + opcode[1] + b',integral_extrema_code)\n')
    entry_next = route.sub(lambda m: replacement + b'  ' + m[1] + b':bool = bool.or(integral_extrema_prior,integral_extrema_selected)\n', entry, count=1)
    predicate = body(parent, b"predicate_command")
    previous_predicate = predicate.replace(b"fn predicate_command(", b"fn integral_extrema_axis_previous_command(", 1)
    result = (parent.replace(entry, entry_next, 1)
              .replace(predicate, previous_predicate, 1)
              .replace(previous_kernel, PRODUCT_WRAPPER, 1)
              + (HERE / "reduce_axis.hepta").read_bytes()
              + (HERE / "command.hepta").read_bytes())
    source_pin_report(parent, result)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--parent-sha256", required=True)
    p.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    if hashlib.sha256(parent).hexdigest() != a.parent_sha256:
        raise ValueError("parent source digest mismatch")
    with tempfile.TemporaryDirectory(prefix="heptatorch-integral-extrema-axis-") as temp:
        source = Path(temp) / "runtime.hepta"
        projected = project(parent)
        source.write_bytes(projected)
        command = [sys.executable, "-I", "-B", str(a.runtime_tools / "partition.py"),
                   "--runtime", str(source), "--name", "native-integral-axis-reductions",
                   "--prefix", "integralaxisreduce", "--output", str(a.output)]
        if a.expected_build:
            command += ["--expected-build", str(a.expected_build)]
        subprocess.run(command, check=True)
    (a.output / "source-pins.json").write_text(json.dumps(source_pin_report(parent, projected), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
