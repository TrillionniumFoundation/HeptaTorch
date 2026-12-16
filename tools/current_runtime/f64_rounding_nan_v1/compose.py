#!/usr/bin/env python3
"""Repair the active legacy F64 trunc NaN route through a native HIA wrapper."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMBINED2035 = "f6e1717ea1c350e843e800a4283362e6fcb73a3d99375fad1894b7f673cbedc2"
ORIGINAL = "tools/current_runtime/opt_in_rounding_f64/rounding.hepta"
ORIGINAL_SHA256 = "d5221fd1ad45fd3ca42b0d78ce62f505792facb91ac6816f4f70d73d05161b7e"
NAME = "opt_in_round_f64_word"
ALIAS = "f64_rounding_nan_previous_word"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
WRAPPER = b'''fn opt_in_round_f64_word(word:u64,operation:u64) -> (u64) effects(read,write,trap) entry(start)
block start(word:u64,operation:u64)
  inherited:u64 = call(word,operation) {"function":"f64_rounding_nan_previous_word"}
  magnitude_mask:u64 = const() {"value":9223372036854775807}
  magnitude:u64 = bit.and(inherited,magnitude_mask)
  infinity:u64 = const() {"value":9218868437227405312}
  nan:bool = compare.gt(magnitude,infinity)
  trunc_operation:u64 = const() {"value":19}
  trunc:bool = compare.eq(operation,trunc_operation)
  quiet_trunc_nan:bool = bool.and(nan,trunc)
  quiet_mask:u64 = const() {"value":2251799813685248}
  quieted:u64 = bit.or(inherited,quiet_mask)
  result:u64 = select(quiet_trunc_nan,quieted,inherited)
  ret(result)
end
'''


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
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete stable source file: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed complete source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return result


def alias(body):
    old, new = ("fn " + NAME + "(").encode(), ("fn " + ALIAS + "(").encode()
    need(body.count(old) == 1 and new not in body, "one entire inherited symbol rename")
    return body.replace(old, new, 1)


def compose(parent_path, expected_parent_sha256=COMBINED2035):
    need(isinstance(expected_parent_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256),
         "explicit complete parent source SHA-256")
    parent = read(parent_path, expected_parent_sha256)
    original = read(ROOT / ORIGINAL, ORIGINAL_SHA256)
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    kernels = read(HERE / "kernels.hepta", lock["kernels_sha256"])
    before = functions(parent)
    historical = functions(original)[NAME]
    need(NAME in before and before[NAME] == historical, "exact historical scalar body in parent")
    need(ALIAS not in before, "repair not already composed")
    added = alias(historical)
    need(kernels == WRAPPER + added, "wrapper plus exact symbol-only original body")
    need(parent.count(historical) == 1, "one complete inherited scalar body")
    source = parent.replace(historical, WRAPPER, 1) + added
    after = functions(source)
    need(set(after) == set(before) | {ALIAS} and len(after) == len(before) + 1,
         "one exact added alias function")
    changes = [name for name in before if before[name] != after[name]]
    need(changes == [NAME], "only the named legacy scalar entry changes")
    need(after[ALIAS] == alias(before[NAME]), "inherited scalar body remains exact")
    inverse = source[:-len(added)].replace(WRAPPER, historical, 1)
    need(inverse == parent, "complete byte inverse to supplied parent")
    need(read(parent_path) == parent and read(ROOT / ORIGINAL) == original
         and read(HERE / "source-lock.json") == lock_raw
         and read(HERE / "kernels.hepta") == kernels, "all composition inputs unchanged")
    inputs = {}
    for path in (Path(parent_path).resolve(), ROOT / ORIGINAL, HERE / "kernels.hepta",
                 HERE / "source-lock.json", Path(__file__).resolve()):
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    report = dict(schema="heptatorch.f64-rounding-nan.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(source), source_bytes=len(source),
        parent_source_sha256=sha(parent), parent_functions=len(before), functions=len(after),
        changed_parent_functions=changes, unchanged_parent_functions=len(before) - 1,
        added_functions=[ALIAS], complete_parent_inverse=True, original_scalar_body_inverse=True,
        numerical_change="operation 19 F64 signaling NaN quiet bit; sign and payload retained",
        wire_opcode=3, checked_operations={"19": "trunc", "20": "floor", "21": "ceil", "22": "frac"},
        dispatch_geometry_allocation_ownership_unchanged=True, inputs=inputs,
        native_executed=False, torch_executed=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=COMBINED2035)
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
