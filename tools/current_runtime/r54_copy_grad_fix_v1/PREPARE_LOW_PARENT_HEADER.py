"""Prepare an isolated full-validator fallback for a low-rank AD leaf parent."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def main():
    before = (ROOT / "source/r45_leaf_view_route.hepta").read_text()
    old = "  branch v22 yes() plain_root(header_s,header_node)\n"
    new = "  branch v22 yes() copy54_low_header(header_s,header_node)\n"
    addition = '''block copy54_low_header(c54s:mutbuf,c54n:u64)
  c54p:u64 = call(c54s,c54n) {"function":"dptr"}
  c54rank:u64 = call(c54s,c54p) {"function":"r45_leaf_view_getw"}
  c54four:u64 = const() {"value":4}
  c54low:bool = compare.le(c54rank,c54four)
  branch c54low copy54_low_kind(c54s,c54n,c54p) plain_root(c54s,c54n)
block copy54_low_kind(c54ks:mutbuf,c54kn:u64,c54kp:u64)
  c54ko:u64 = const() {"value":40}
  c54ka:u64 = int.add.wrap(c54kp,c54ko)
  c54kind:u64 = call(c54ks,c54ka) {"function":"r45_leaf_view_getw"}
  c54zero:u64 = const() {"value":0}
  c54leaf:bool = compare.eq(c54kind,c54zero)
  branch c54leaf copy54_low_dtype(c54ks,c54kn,c54kp) plain_root(c54ks,c54kn)
block copy54_low_dtype(c54ds:mutbuf,c54dn:u64,c54dp:u64)
  c54do:u64 = const() {"value":576}
  c54da:u64 = int.add.wrap(c54dp,c54do)
  c54dtype:u64 = call(c54ds,c54da) {"function":"r45_leaf_view_getw"}
  c54d0:u64 = const() {"value":0}
  c54d4:u64 = const() {"value":4}
  c54f32:bool = compare.eq(c54dtype,c54d0)
  c54f64:bool = compare.eq(c54dtype,c54d4)
  c54real:bool = bool.or(c54f32,c54f64)
  branch c54real copy54_low_full(c54ds,c54dn) plain_root(c54ds,c54dn)
block copy54_low_full(c54fs:mutbuf,c54fn:u64)
  c54valid:u64 = call(c54fs,c54fn) {"function":"r45_ad_leaf_valid"}
  c54one:u64 = const() {"value":1}
  c54accepted:bool = compare.eq(c54valid,c54one)
  branch c54accepted yes() plain_root(c54fs,c54fn)
'''
    current = before
    steps = []
    for a, b in [(old, new), ("end\n", addition + "end\n")]:
        assert current.count(a) == 1
        after = current.replace(a, b)
        assert after.count(b) == 1 and after.replace(b, a) == current
        steps.append({"input": pin(current.encode()), "before": a, "after": b, "output": pin(after.encode())})
        current = after
    out = ROOT / "low-parent-header-candidate-v1"
    out.mkdir(exist_ok=False)
    (out / "r45_leaf_view_route.hepta").write_text(current)
    record = {"schema": "r54.copy112.low-parent-header-source-candidate.v1",
              "before": {**pin(before.encode()), "whole_utf8": before},
              "after": {**pin(current.encode()), "whole_utf8": current}, "steps": steps,
              "scope": {"only_route": 4, "maximum_rank": 4, "kind": 0, "dtype": [0, 4],
                        "acceptance": "complete original r45_ad_leaf_valid returns exactly 1"},
              "delta": {"assignments": len(re.findall(r"^  .* = ", current, re.M)) - len(re.findall(r"^  .* = ", before, re.M)),
                        "blocks": len(re.findall(r"^block ", current, re.M)) - len(re.findall(r"^block ", before, re.M))},
              "new_imports": [], "native_executed": False, "full_copy112_executed": False}
    (out / "COMPLETE_FUNCTION_INVERSE.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"scope": record["scope"], "delta": record["delta"]}, sort_keys=True))


if __name__ == "__main__":
    main()
