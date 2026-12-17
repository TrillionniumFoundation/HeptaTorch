#!/usr/bin/env python3
"""Preserve every dense leaf gradient stride, including singleton and empty axes."""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT = dict(bytes=9487277, sha256="e7fe1fbab404ddd98d02d3d3e8571612665be896443d4c2f8ec3644438b2ae02")
TARGET = "halfclone2806_empty_like"
ALIAS = "halfleafstrides2909_previous_empty_like"
BEFORE = '''block dense(dense_s:mutbuf,dense_node:u64,dense_y:u64)
  v14:u64 = call(dense_s,dense_y,dense_node,dense_node) {"function":"integer_pointwise_layout"}
  v15:u64 = const() {"value":0}
  v16:bool = compare.ne(v14,v15)
  branch v16 done(dense_y) zero()
'''
AFTER = '''block dense(dense_s:mutbuf,dense_node:u64,dense_y:u64)
  dense_source:u64 = call(dense_s,dense_node) {"function":"dptr"}
  dense_target:u64 = call(dense_s,dense_y) {"function":"dptr"}
  dense_rank:u64 = call(dense_s,dense_source) {"function":"getw"}
  dense_zero:u64 = const() {"value":0}
  jump strides(dense_s,dense_source,dense_target,dense_rank,dense_zero,dense_y)
block strides(stride_s:mutbuf,stride_source:u64,stride_target:u64,stride_rank:u64,stride_axis:u64,stride_y:u64)
  stride_more:bool = compare.lt(stride_axis,stride_rank)
  branch stride_more copy_stride(stride_s,stride_source,stride_target,stride_rank,stride_axis,stride_y) done(stride_y)
block copy_stride(copy_s:mutbuf,copy_source:u64,copy_target:u64,copy_rank:u64,copy_axis:u64,copy_y:u64)
  copy_width:u64 = const() {"value":8}
  copy_base:u64 = const() {"value":128}
  copy_relative:u64 = int.mul.wrap(copy_axis,copy_width)
  copy_offset:u64 = int.add.wrap(copy_base,copy_relative)
  copy_from:u64 = int.add.wrap(copy_source,copy_offset)
  copy_to:u64 = int.add.wrap(copy_target,copy_offset)
  copy_value:u64 = call(copy_s,copy_from) {"function":"getw"}
  copy_written:u64 = call(copy_s,copy_to,copy_value) {"function":"putw"}
  copy_one:u64 = const() {"value":1}
  copy_next:u64 = int.add.wrap(copy_axis,copy_one)
  jump strides(copy_s,copy_source,copy_target,copy_rank,copy_next,copy_y)
'''


def pin(value):
    if isinstance(value, str):
        value = value.encode()
    return dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())


def functions(source):
    matches = list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    result = {match[1]: match[0] for match in matches}
    assert len(result) == len(matches)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.parent.read_bytes()
    assert pin(raw) == PARENT
    original = raw.decode()
    previous = functions(original)
    assert len(previous) == 2908 and ALIAS not in original
    before = previous[TARGET]
    assert before.count(BEFORE) == 1 and AFTER not in before
    after = before.replace(BEFORE, AFTER)
    alias = before.replace("fn " + TARGET + "(", "fn " + ALIAS + "(", 1)
    assert after.replace(AFTER, BEFORE) == before
    assert alias.replace("fn " + ALIAS + "(", "fn " + TARGET + "(", 1) == before
    assert original.count(before) == 1
    emitted = original.replace(before, after) + alias
    assert emitted[:-len(alias)].replace(after, before).encode() == raw
    current = functions(emitted)
    assert len(current) == 2909
    assert all(current[name] == body for name, body in previous.items() if name != TARGET)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(emitted.encode())
    (args.output / "complete-delta.hepta").write_text(after + alias)
    report = dict(schema="heptatorch.normal-half-leaf-strides2909.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=pin(raw), source=pin(emitted), functions=len(current), added_functions=1,
                  changed_functions=[TARGET], original_unchanged_functions=2907,
                  complete_parent_inverse=True, original_body=before, derived_body=after,
                  before=BEFORE, after=AFTER, original_alias=dict(name=ALIAS, pin=pin(alias)),
                  native_executed=False, full_pytorch_rewrite_complete=False,
                  scope="Normal Half/BFloat16 leaf gradient allocation preserves all strides for non-overlapping dense or empty leaves. Nonleaf retained allocation remains canonical; hole/overlap leaves remain canonical.")
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed_functions")}), flush=True)


if __name__ == "__main__":
    main()
