#!/usr/bin/env python3
"""Add rank-N F32/F64 trunc/floor/ceil while preserving every inherited body.

The generated HIA executes all numerical work. This program performs source
composition and complete inverses only; it is not a tensor implementation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON2019 = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary source file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields),
         "source changed during read: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed complete source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {item[1].decode("ascii"): item[0] for item in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete, unique HIA function population")
    return result


def rename(raw, previous, current):
    before, after = ("fn " + previous + "(").encode(), ("fn " + current + "(").encode()
    need(raw.count(before) == 1 and after not in raw, "one complete function symbol rename")
    return raw.replace(before, after, 1)


def wrapper(dtype):
    raw = f'''fn rankn_{dtype}_unary_value(action:u64,word:u64) -> (u64) effects(read,write,trap) entry(start)
block start(action:u64,word:u64)
  three:u64 = const() {{"value":3}}
  inherited:bool = compare.le(action,three)
  branch inherited previous(action,word) rounding(action,word)
block previous(pa:u64,pw:u64)
  old:u64 = call(pa,pw) {{"function":"rankn_rounding_previous_{dtype}_value"}}
  ret(old)
block rounding(ra:u64,rw:u64)
  operation_bias:u64 = const() {{"value":15}}
  operation:u64 = int.add.wrap(ra,operation_bias)
  result:u64 = call(rw,operation) {{"function":"rankn_rounding_{dtype}_word"}}
  ret(result)
end
'''.encode()
    if dtype == "f64":
        # The exact current CPU wheel routes trunc through VML/MKL. Its actual
        # 0-D, vector, strided and broadcast observations quiet signaling NaNs.
        # Preserve the historical scalar helper verbatim and specialize only
        # the new rank-N call site; inherited neg/abs/sign keep raw payloads.
        raw = raw.replace(b"  ret(result)\n", b'''  rounding_magnitude_mask:u64 = const() {"value":9223372036854775807}
  rounding_magnitude:u64 = bit.and(result,rounding_magnitude_mask)
  rounding_infinity:u64 = const() {"value":9218868437227405312}
  rounding_nan:bool = compare.gt(rounding_magnitude,rounding_infinity)
  rounding_quiet_mask:u64 = const() {"value":2251799813685248}
  rounding_quiet:u64 = bit.or(result,rounding_quiet_mask)
  rounding_result:u64 = select(rounding_nan,rounding_quiet,result)
  ret(rounding_result)
''', 1)
    return raw


def expected_kernels(original):
    pieces = []
    for dtype in ("f32", "f64"):
        scalar_name = "opt_in_round_" + dtype + "_word"
        scalar = functions(original["tools/current_runtime/opt_in_rounding_" + dtype + "/rounding.hepta"])[scalar_name]
        value_name = "rankn_" + dtype + "_unary_value"
        value = original["tools/current_runtime/rankn_float_unary_v1/added/" + value_name + ".hepta"]
        pieces.extend((wrapper(dtype),
                       rename(value, value_name, "rankn_rounding_previous_" + dtype + "_value"),
                       rename(scalar, scalar_name, "rankn_rounding_" + dtype + "_word")))
    return b"".join(pieces)


def compose(parent_path, expected_parent_sha256=COMMON2019):
    need(isinstance(expected_parent_sha256, str)
         and re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256), "explicit complete parent SHA-256")
    parent = read(parent_path, expected_parent_sha256)
    before = functions(parent)
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    inputs = {}
    original = {}
    for relative, expected in lock["original_sources"].items():
        raw = read(ROOT / relative, expected)
        original[relative] = raw
        inputs[str(ROOT / relative)] = dict(bytes=len(raw), sha256=sha(raw))
    kernels = read(HERE / "kernels.hepta", lock["kernels_sha256"])
    need(kernels == expected_kernels(original),
         "all scalar HIA and inherited value bodies retain symbol-only original inverses")
    additions = functions(kernels)
    source = parent
    changed, new_names = [], []
    replacement_bodies = {}
    for dtype in ("f32", "f64"):
        command_name = "rankn_" + dtype + "_unary_command"
        value_name = "rankn_" + dtype + "_unary_value"
        for name in (command_name, value_name):
            original_path = "tools/current_runtime/rankn_float_unary_v1/added/" + name + ".hepta"
            need(name in before and before[name] == original[original_path],
                 "complete unchanged inherited body: " + name)
        command = before[command_name]
        old_limit = b'ac_three:u64 = const() {"value":3}'
        new_limit = b'ac_three:u64 = const() {"value":6}'
        need(command.count(old_limit) == 1 and new_limit not in command,
             "one exact action ceiling; all original validation order retained")
        replacement_bodies[command_name] = command.replace(old_limit, new_limit, 1)
        replacement_bodies[value_name] = additions[value_name]
        for name in (command_name, value_name):
            need(source.count(before[name]) == 1, "one entire inherited function: " + name)
            source = source.replace(before[name], replacement_bodies[name], 1)
            changed.append(name)
        for name in ("rankn_rounding_previous_" + dtype + "_value", "rankn_rounding_" + dtype + "_word"):
            need(name not in before, "new function symbol: " + name)
            new_names.append(name)
    tail = b"".join(additions[name] for name in new_names)
    source += tail
    after = functions(source)
    need(set(after) == set(before) | set(new_names), "complete inherited and added functions")
    need(len(after) == len(before) + 4, "exact four-function extension")
    actual_changes = {name for name in before if after[name] != before[name]}
    need(actual_changes == set(changed), "only four declared inherited functions change")
    inverse = source[:-len(tail)]
    for name in changed:
        need(inverse.count(replacement_bodies[name]) == 1, "one complete inverse replacement")
        inverse = inverse.replace(replacement_bodies[name], before[name], 1)
    need(inverse == parent, "complete byte inverse to supplied parent")
    callees = set(re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', kernels))
    need(callees.issubset({name.encode() for name in after}), "all added native dependencies resolve")
    need(read(parent_path) == parent and read(HERE / "source-lock.json") == lock_raw
         and read(HERE / "kernels.hepta") == kernels, "all composition inputs unchanged")
    for filename, expected in inputs.items():
        read(filename, expected["sha256"])
    for path in (Path(__file__).resolve(), HERE / "source-lock.json", HERE / "kernels.hepta", Path(parent_path).resolve()):
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    report = dict(schema="heptatorch.rankn-rounding.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=sha(parent), source_sha256=sha(source), source_bytes=len(source),
        functions=len(after), parent_functions=len(before), added_functions=new_names,
        changed_parent_functions=changed, unchanged_parent_functions=len(before) - len(changed),
        complete_parent_inverse=True, exact_scalar_body_inverses=True,
        inherited_actions_unchanged=[1, 2, 3], added_actions={"4": "trunc", "5": "floor", "6": "ceil"},
        opcodes=[169, 170], dtypes=[0, 4], maximum_rank=64,
        iterator_allocation_owner_bodies_unchanged=True, inputs=inputs,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=COMMON2019)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose(args.parent.resolve(strict=True), args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
