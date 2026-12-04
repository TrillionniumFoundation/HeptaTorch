#!/usr/bin/env python3
"""Publish a separate opt-in keepdim route from exact #112 source."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PARENT = "21658b96dee7189db22d1ad9a5e453a1b0a553ee702d510f6c6d9f2358764826"

OLD = b"""  branch last_e_lp last_product_dtype(se_lp,ope_lp,xe_lp) extrema_route(se_lp,ope_lp,xe_lp)
"""
NEW = b"""  keep_prod_lp:u64 = const() {"value":26}
  keep_e_lp:bool = compare.eq(ope_lp,keep_prod_lp)
  supported_lp:bool = bool.or(last_e_lp,keep_e_lp)
  branch supported_lp last_product_dtype(se_lp,ope_lp,xe_lp) extrema_route(se_lp,ope_lp,xe_lp)
"""
OLD_CALL = b"""  branch ok_e_lp last_product_native(sed_lp,xed_lp) extrema_route(sed_lp,oped_lp,xed_lp)
block last_product_native(sen_lp:mutbuf,xen_lp:u64)
  ye_lp:u64 = call(sen_lp,xen_lp) {"function":"opt_in_integral_prod_last"}
"""
NEW_CALL = b"""  branch ok_e_lp last_product_native(sed_lp,oped_lp,xed_lp) extrema_route(sed_lp,oped_lp,xed_lp)
block last_product_native(sen_lp:mutbuf,open_lp:u64,xen_lp:u64)
  keepop_lp:u64 = const() {"value":26}
  keep_lp:bool = compare.eq(open_lp,keepop_lp)
  keep_zero_lp:u64 = const() {"value":0}
  keep_one_lp:u64 = const() {"value":1}
  keep_flag_lp:u64 = select(keep_lp,keep_one_lp,keep_zero_lp)
  ye_lp:u64 = call(sen_lp,xen_lp,keep_flag_lp) {"function":"opt_in_integral_prod_last"}
"""


def project(parent):
    if hashlib.sha256(parent).hexdigest() != PARENT:
        raise ValueError("unexpected #112 aggregate")
    p = HERE.parent / "opt_in_integral_prod_last/prod_last.hepta"
    old_helper = p.read_bytes()
    new_helper = (HERE / "prod_last_mode.hepta").read_bytes()
    if not new_helper.startswith(b"fn opt_in_integral_prod_last(") or not new_helper.endswith(b"end\n"):
        raise ValueError("invalid product helper")
    start = parent.index(b"\nfn unary(")
    end = parent.index(b"\nend\n", start)
    body = parent[start:end]
    if body.count(OLD) != 1 or body.count(OLD_CALL) != 1 or not parent.endswith(old_helper):
        raise ValueError("unexpected #112 projection")
    return (parent[:start] + body.replace(OLD, NEW).replace(OLD_CALL, NEW_CALL)
            + parent[end:-len(old_helper)] + new_helper)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    ap.add_argument("--parent-source", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--expected-build", type=Path)
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="heptatorch-integral-prod-keepdim-") as tmp:
        runtime = Path(tmp) / "runtime.hepta"
        runtime.write_bytes(project(a.parent_source.read_bytes()))
        cmd = [sys.executable, "-I", "-B", str(a.runtime_tools.resolve() / "partition.py"),
               "--runtime", str(runtime), "--name", "typed-relu775-opt-in-integral-prod-keepdim",
               "--prefix", "integralprodkeep778", "--output", str(a.output)]
        if a.expected_build:
            cmd += ["--expected-build", str(a.expected_build)]
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
