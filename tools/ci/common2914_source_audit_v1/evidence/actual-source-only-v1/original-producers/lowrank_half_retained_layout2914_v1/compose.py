#!/usr/bin/env python3
"""Preserve incoming clone-gradient layout until each actual retention/leaf copy."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=9490088, sha256="950051d1ef70821d56a4707aed7b13bfa17e0291189f69321ffb1cdc0063c031")
HELPER = '''fn halfretained2914_incoming(start_s:mutbuf,start_node:u64,start_seed:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64,start_seed:u64)
  p:u64 = call(start_s,start_node) {"function":"dptr"}
  offset:u64 = const() {"value":40}
  address:u64 = int.add.wrap(p,offset)
  op:u64 = call(start_s,address) {"function":"getw"}
  zero:u64 = const() {"value":0}
  leaf:bool = compare.eq(op,zero)
  implicit:bool = compare.eq(start_seed,zero)
  copy:bool = bool.or(leaf,implicit)
  branch copy allocate(start_s,start_node,start_seed) borrow(start_seed)
block allocate(allocate_s:mutbuf,allocate_node:u64,allocate_seed:u64)
  gradient:u64 = call(allocate_s,allocate_node,allocate_seed) {"function":"halfclone2806_seed"}
  ret(gradient)
block borrow(borrow_seed:u64)
  ret(borrow_seed)
end
'''
ACCUMULATE_BEFORE = '''  branch first_copy_bump first_leaf_check(first_s,first_node,first_contribution) first_assign(first_s,first_node,first_contribution)
'''
ACCUMULATE_AFTER = '''  branch first_leaf first_leaf_layout(first_s,first_node,first_contribution,first_copy_bump) first_retained_copy(first_s,first_node,first_contribution)
block first_leaf_layout(layout_s:mutbuf,layout_node:u64,layout_gradient:u64,layout_bump:bool)
  branch layout_bump first_leaf_check(layout_s,layout_node,layout_gradient) first_assign(layout_s,layout_node,layout_gradient)
block first_retained_copy(retain_s:mutbuf,retain_node:u64,retain_incoming:u64)
  retain_copy:u64 = call(retain_s,retain_node,retain_incoming) {"function":"halfclone2806_seed"}
  retain_zero:u64 = const() {"value":0}
  retain_made:bool = compare.ne(retain_copy,retain_zero)
  branch retain_made first_assign(retain_s,retain_node,retain_copy) zero()
'''
SUM_BEFORE = '''  branch v3 sum(start_s,v1,start_left,start_right) zero()
'''
SUM_AFTER = '''  branch v3 layout(start_s,v1,start_left,start_right) zero()
block layout(layout_s:mutbuf,layout_y:u64,layout_left:u64,layout_right:u64)
  layout_result:u64 = call(layout_s,layout_y,layout_left,layout_right) {"function":"integer_pointwise_layout"}
  layout_zero:u64 = const() {"value":0}
  layout_valid:bool = compare.ne(layout_result,layout_zero)
  branch layout_valid sum(layout_s,layout_y,layout_left,layout_right) zero()
'''


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    common_path = HERE.parent / "lowrank_half_clone_layout2835_v1/compose.py"
    common_raw = common_path.read_bytes()
    assert hashlib.sha256(common_raw).hexdigest() == "7de18bba9ae56c0ec6d12be2c53c3d44006159ac45b84f5fc260e6aac01a0207"
    spec = importlib.util.spec_from_file_location("halfretained2914_source_validation", common_path)
    common = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    raw = args.parent.read_bytes()
    assert common.pin(raw) == PARENT
    original = raw.decode()
    previous = common.functions(original)
    assert len(previous) == 2909 and "halfretained2914_" not in original
    changes = [
        ("halfclone2806_backward", '"function":"halfclone2806_seed"', '"function":"halfretained2914_incoming"'),
        ("halfclone2806_step", '"function":"halfclone2806_seed"', '"function":"halfretained2914_incoming"'),
        ("halfclone2806_accumulate", ACCUMULATE_BEFORE, ACCUMULATE_AFTER),
        ("halfclone2806_retained_sum", SUM_BEFORE, SUM_AFTER),
    ]
    emitted, aliases, proofs = original, [], []
    for name, before, after in changes:
        body = previous[name]
        assert body.count(before) == 1 and after not in body
        derived = body.replace(before, after)
        alias_name = "halfretained2914_previous_" + name.removeprefix("halfclone2806_")
        alias = body.replace("fn " + name + "(", "fn " + alias_name + "(", 1)
        assert derived.replace(after, before) == body
        assert alias.replace("fn " + alias_name + "(", "fn " + name + "(", 1) == body
        assert emitted.count(body) == 1
        emitted = emitted.replace(body, derived)
        aliases.append(alias)
        proofs.append(dict(function=name, before=before, after=after, original_body=body, derived_body=derived,
                           alias=alias_name, original=common.pin(body), derived=common.pin(derived)))
    inverse = emitted
    for proof in reversed(proofs):
        inverse = inverse.replace(proof["derived_body"], proof["original_body"])
    assert inverse.encode() == raw
    emitted += HELPER + "".join(aliases)
    current = common.functions(emitted)
    changed_names = {row[0] for row in changes}
    assert len(current) == 2914
    assert all(current[name] == body for name, body in previous.items() if name not in changed_names)
    assert common.calls(current) == common.calls(previous)
    assert common_path.read_bytes() == common_raw
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(emitted.encode())
    (args.output / "complete-delta.hepta").write_text("".join(row["derived_body"] for row in proofs) + HELPER + "".join(aliases))
    report = dict(schema="heptatorch.normal-half-retained-layout2914.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=common.pin(raw), source=common.pin(emitted), functions=len(current), added_functions=5,
                  changed_functions=sorted(changed_names), original_unchanged_functions=2905,
                  complete_parent_inverse=True, changes=proofs, validation_source=common.pin(common_raw),
                  all_native_call_arities_and_DAG_checked=True, native_executed=False,
                  full_pytorch_rewrite_complete=False,
                  scope="Identity clone edges preserve incoming layout until the leaf or first retained copy. Later retained sums use the original two-operand native iterator layout and fresh Version0 storage.")
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed_functions")}), flush=True)


if __name__ == "__main__":
    main()
