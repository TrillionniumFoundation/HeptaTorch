#!/usr/bin/env python3
"""Compose native F16/BF16 trunc, floor, ceil and frac with a checked HIA parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DEPENDENCIES = (
    "half_mul_to_f32", "half_mul_cast", "half_mul_inner_extent",
    "half_mul_nan_word", "opt_in_round_or_frac_f32_word", "opt_in_round_f32_word",
    "integer_pointwise_layout", "typed_descriptor", "tensor_dtype", "tget",
    "taddr", "typed_store", "dptr", "getw", "terror",
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bodies(raw):
    result = {}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M):
        end = raw.index(b"\nend\n", match.start()) + 5
        name = match[1].decode()
        if name in result:
            raise ValueError("duplicate native function: " + name)
        result[name] = raw[match.start():end]
    return result


def apply_extension(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    before = bodies(parent)
    kernel = (HERE / "rounding.hepta").read_bytes()
    additions = bodies(kernel)
    if additions.keys() & before.keys():
        raise ValueError("Half rounding is already present")
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    if sha(kernel) != contract["kernel_sha256"]:
        raise ValueError("Half rounding kernel digest differs")
    if set(contract["dependencies_sha256"]) != set(DEPENDENCIES):
        raise ValueError("Half rounding dependency inventory differs")
    for name in DEPENDENCIES:
        if sha(before[name]) != contract["dependencies_sha256"][name]:
            raise ValueError("Half rounding dependency differs: " + name)
    old = before["unary"]
    route = re.compile(rb"  branch failed failure\(\) ([A-Za-z_][A-Za-z_0-9]*)\(s,operation,input\)\n")
    sites = list(route.finditer(old))
    if len(sites) != 1:
        raise ValueError("expected one checked unary entry route")
    previous = sites[0][1]
    addition = b'''  branch failed failure() hr_select(s,operation,input)
block hr_select(hr_s:mutbuf,hr_o:u64,hr_x:u64)
  hr_dtype:u64 = call(hr_s,hr_x) {"function":"tensor_dtype"}
  hr_f16:u64 = const() {"value":5}
  hr_bf16:u64 = const() {"value":6}
  hr_first:u64 = const() {"value":19}
  hr_last:u64 = const() {"value":22}
  hr_type_lo:bool = compare.ge(hr_dtype,hr_f16)
  hr_type_hi:bool = compare.le(hr_dtype,hr_bf16)
  hr_type:bool = bool.and(hr_type_lo,hr_type_hi)
  hr_op_lo:bool = compare.ge(hr_o,hr_first)
  hr_op_hi:bool = compare.le(hr_o,hr_last)
  hr_op:bool = bool.and(hr_op_lo,hr_op_hi)
  hr_selected:bool = bool.and(hr_type,hr_op)
  branch hr_selected hr_execute(hr_s,hr_o,hr_x) ''' + previous + b'''(hr_s,hr_o,hr_x)
block hr_execute(hr_es:mutbuf,hr_eo:u64,hr_ex:u64)
  hr_result:u64 = call(hr_es,hr_ex,hr_eo) {"function":"opt_in_half_round"}
  ret(hr_result)
'''
    site = sites[0]
    new = old[:site.start()] + addition + old[site.end():]
    candidate = parent.replace(old, new, 1) + kernel
    inverse = candidate[:-len(kernel)].replace(new, old, 1)
    after = bodies(candidate)
    if inverse != parent or after.keys() - before.keys() != additions.keys():
        raise ValueError("Half rounding whole-source inverse differs")
    if {name for name in before if before[name] != after[name]} != {"unary"}:
        raise ValueError("unrelated function changed")
    return candidate


project = apply_extension


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    candidate = apply_extension(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    subprocess.run([sys.executable,"-I","-S","-B",str(HERE.parent/"partition.py"),
                    "--runtime",str(aggregate),"--name","native-half-rounding",
                    "--prefix","halfround","--output",str(a.output/"source")],check=True)
    report = {"schema":"heptatorch.half-rounding-projection.v1",
              "status":"SOURCE_CHECKED_NATIVE_NOT_RUN","source_sha256":sha(candidate),
              "parent_source_sha256":sha(parent),"kernel_sha256":sha((HERE/"rounding.hepta").read_bytes()),
              "whole_source_inverse_verified":True,"added_functions":["opt_in_half_round"],
              "changed_functions":["unary"],"wire_operations":{"19":"trunc","20":"floor","21":"ceil","22":"frac"},
              "canonical_credit":False,"full_pytorch_rewrite_complete":False}
    (a.output/"projection.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")


if __name__ == "__main__":
    main()
