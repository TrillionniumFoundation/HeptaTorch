#!/usr/bin/env python3
"""Read back the exact Int64 abs route and the complete unchanged predecessor."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PREVIOUS = "ee4dbbab2ff3c4008ad61e52516fb47235cfbe3bb4907c7bad6d7304001fb08c"
CURRENT = "b903aa20b3f484d1f30cec101b103c0ec14d34d42f12dda9c7f341e36b7711f1"
IMAGE = "61b04b7a21d30b65634725674fc83f53775236037c7d5ba99888fb71d3cde9ba"
OLD_EDGE = b"  branch absc_is64 abs_common_f64(absc_sc,absc_oc,absc_xc) abs_common_refuse(absc_sc)\n"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("previous", "candidate", "native", "output"):
        p.add_argument(field, type=Path)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    previous, candidate, image = (getattr(a, n).read_bytes() for n in ("previous", "candidate", "native"))
    assert (sha(previous), sha(candidate), sha(image)) == (PREVIOUS, CURRENT, IMAGE)
    common = re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", previous)
    assert len(common) == len(set(common)) == 860
    assert common == re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", candidate)
    blocks = (HERE / "i64_abs_unary.hepta").read_bytes()
    assert previous.count(OLD_EDGE) == candidate.count(blocks) == 1
    assert candidate.replace(blocks, OLD_EDGE, 1) == previous
    assert b"compare.eq(ias_dtype,ias_code)" in blocks and b'ias_code:u64 = const() {"value":2}' in blocks
    assert b"int.sub.wrap(iav_zero,iav_v)" in blocks and b"select(iav_neg,iav_negated,iav_v)" in blocks
    assert b'compare.ge(iav_v,iav_hi)' in blocks and b'9223372036854775808' in blocks
    assert b'call(iap_s,iap_y,iap_x,iapm_one) {"function":"dist_dense_layout"}' in blocks
    result = {"schema": "heptatorch.i64-abs-source-review.v1", "status": "PASS_SOURCE_REVIEW",
              "source_sha256": CURRENT, "parent_source_sha256": PARENT, "predecessor_source_sha256": PREVIOUS,
              "expected_native_sha256": IMAGE, "function_count": len(common),
              "predecessor_byte_inverse_verified": True, "native_execution_performed_here": False,
              "predecessor_review_sha256": sha((HERE / "i64-sign-source-review.json").read_bytes()),
              "blocks_sha256": sha(blocks), "project_sha256": sha((HERE / "project.py").read_bytes()),
              "qualifier_sha256": sha((HERE / "qualify.py").read_bytes()), "canonical_credit": False}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
