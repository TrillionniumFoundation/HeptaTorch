#!/usr/bin/env python3
"""Compose the independently executed round layout and F32 reverse transitions."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "9385ff8bc9b62d11a5ffee6c27dd1f90b024cac53142fc5204a51384231096e6"
AD_SOURCE = "da47363c15cad1f4437fe4774cb09cbcc3882a48d49dcb877688b5e9f071bb9b"
STRIDED_SOURCE = "70ce1c1b46bc558da6027744d7398c67fc40bba9bfc0afc9f2a57bc254572c7c"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact nearest-even851 source is required")
    ad = load(HERE.parent / "opt_in_round_autograd/project.py", "round_pair_ad")
    layout = load(HERE.parent / "opt_in_round_strided/project.py", "round_pair_layout")
    differentiated = ad.project(parent)
    strided = layout.project(parent)
    if sha(differentiated) != AD_SOURCE or sha(strided) != STRIDED_SOURCE:
        raise ValueError("an independently executed component source changed")
    original = ad.body(parent, "opt_in_round_rne")
    reverse = ad.body(differentiated, "opt_in_round_rne")
    stride = ad.body(strided, "opt_in_round_rne")
    geometry = original[original.index(b"block geometry("):original.index(b"block unsupported(")]
    layout_block = stride[stride.index(b"block layout("):stride.index(b"block start(")]
    merged = ad.replace_once(reverse, geometry, b"")
    merged = ad.replace_once(merged, b"branch admitted_grad geometry(sd,xd,p,dd) no_ad(sd)",
                             b"branch admitted_grad allocate(sd,xd,p,dd) no_ad(sd)")
    merged = ad.replace_once(merged, b"branch failed failure() start(sa,xa,pa,y,da)",
                             b"branch failed failure() layout(sa,xa,pa,y,da)")
    merged = ad.replace_once(merged, b"block start(ss:mutbuf,xs:u64,ps:u64,ys:u64,ds:u64)",
                             layout_block + b"block start(ss:mutbuf,xs:u64,ps:u64,ys:u64,ds:u64)")
    result = ad.replace_once(differentiated, reverse, merged)
    if ad.replace_once(result, merged, reverse) != differentiated:
        raise ValueError("combined layout transition did not reverse to the exact AD source")
    if layout_block not in merged or b'call(sa,ranka,shape,output_grad,onea,da)' not in merged:
        raise ValueError("combined native layout or differentiable allocation is incomplete")
    for name in ("opt_in_round_rne_word", "opt_in_round_rne_binary"):
        if ad.body(result, name) != ad.body(parent, name):
            raise ValueError("round numerical word kernel changed")
    return result, differentiated, strided


def project(parent):
    return compose(parent)[0]


def verify(parent, candidate):
    expected, differentiated, strided = compose(parent)
    if expected != candidate:
        raise ValueError("candidate differs from the exact joint round source")
    return {"schema": "heptatorch.round-strided-autograd-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
            "source_sha256": sha(candidate), "parent_source_sha256": sha(parent),
            "autograd_component_sha256": sha(differentiated),
            "strided_component_sha256": sha(strided), "exact_inverse_to_autograd_verified": True,
            "unchanged_native_word_kernels": True, "unchanged_autograd_graph_helpers": True,
            "declared_combined_function": "opt_in_round_rne", "canonical_credit": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    assert not sys.flags.optimize
    parent = a.parent_source.read_bytes()
    candidate = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (a.output / "projection.json").write_text(json.dumps(verify(parent, candidate), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "round-strided-autograd",
               "--prefix", "roundpair", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
