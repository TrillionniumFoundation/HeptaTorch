#!/usr/bin/env python3
"""Project the explicit no-grad pooling route without changing any other HIA body."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

PARENT_SOURCE = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
POOL_BODY = "b9f1a485edf24dbd42e70d02340d8fc06d662e99241425396ae86386a11fed05"
FORWARD_BODY = "463554b1b4f0dc1b7a5bc630cf0541c8e774e625c5b25b684d31f86036ae0505"
NO_GRAD_BODY = "892f82d88db29540213b3f3288ad0d225d21b6842cffef6b74f2d00fae0fa8ab"
OLD_ROUTE = b'''  avg_mode:u64 = const() {"value":23}
  avg_only:bool = compare.eq(v634,avg_mode)
  avg_nograd:bool = bool.and(v758,avg_only)
  branch avg_nograd b45(v633,v646,v635,v634) b40(v633,v642,v646,v647,v656)
'''
NEW_ROUTE = b'''  branch v758 b45(v633,v646,v635,v634) b40(v633,v642,v646,v647,v656)
'''
MODE_GUARD = b'''  v29:u64 = const() {"value":23}
  v30:bool = compare.ne(v20,v29)
  v31:u64 = const() {"value":24}
  v32:bool = compare.ne(v20,v31)
  v33:bool = bool.and(v30,v32)
  branch v33 b3(v19) b4(v19,v20,v21,v22,v23,v24,v25,v27)
'''
INCLUDE_GUARD = b'''  v125:u64 = const() {"value":1}
  v126:bool = compare.gt(v111,v125)
'''
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", re.M)

def require(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular input required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    require(key(before) == key(after), "input changed: " + str(path))
    require(expected is None or sha(raw) == expected, "input SHA-256 differs: " + str(path))
    return raw

def functions(raw):
    markers = list(FUNCTION.finditer(raw))
    result = {}
    for index, marker in enumerate(markers):
        name = marker.group(1).decode("ascii")
        require(name not in result, "duplicate function")
        stop = markers[index + 1].start() if index + 1 < len(markers) else len(raw)
        body = raw[marker.start():stop]
        require(body.endswith(b"end\n"), "incomplete function " + name)
        result[name] = body
    require(result and raw[:markers[0].start()] == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n",
            "unexpected aggregate envelope")
    return result

def project(parent, expected_sha256=PARENT_SOURCE, expected_functions=933):
    require(sha(parent) == expected_sha256, "explicit parent aggregate SHA-256 differs")
    old = functions(parent)
    require(len(old) == expected_functions, "parent function census differs")
    body = old["pool2d"]
    require(sha(body) == POOL_BODY and body.count(OLD_ROUTE) == 1, "exact supported pool2d parent body required")
    require(sha(old["pool_point_forward"]) == FORWARD_BODY
            and sha(old["pool_no_grad_forward"]) == NO_GRAD_BODY, "existing forward helpers differ")
    require(body.count(MODE_GUARD) == body.count(INCLUDE_GUARD) == 1, "original mode/include guard differs")
    at = body.index(OLD_ROUTE)
    require(body.index(MODE_GUARD) < at and body.index(INCLUDE_GUARD) < at, "guards must precede route")
    require(b'v758:bool = compare.eq(v757,v656)\n' in body[:at], "original no-grad descriptor check differs")
    successor = body.replace(OLD_ROUTE, NEW_ROUTE, 1)
    require(successor.count(NEW_ROUTE) == 1, "ambiguous successor route")
    candidate = parent.replace(body, successor, 1)
    new = functions(candidate)
    changed = sorted(name for name in old if old[name] != new.get(name))
    require(set(old) == set(new) and changed == ["pool2d"], "undeclared function change")
    require(all(old[name].split(b"\n", 1)[0] == new[name].split(b"\n", 1)[0] for name in old),
            "function signature changed")
    restored_body = successor.replace(NEW_ROUTE, OLD_ROUTE, 1)
    restored = candidate.replace(successor, restored_body, 1)
    require(restored_body == body and restored == parent, "complete inverse did not recover exact parent bytes")
    require(new["pool2d"].count(MODE_GUARD) == new["pool2d"].count(INCLUDE_GUARD) == 1,
            "original accepted mode or include domain changed")
    proof = dict(schema="heptatorch.pool2d-no-grad-route.source-projection.v1",
                 parent_sha256=sha(parent), candidate_sha256=sha(candidate),
                 parent_bytes=len(parent), candidate_bytes=len(candidate),
                 functions=len(old), changed_functions=changed, added_functions=[],
                 all_function_signatures_unchanged=True, other_function_bodies_unchanged=len(old)-1,
                 whole_source_inverse_verified=True, inverse_sha256=sha(restored),
                 original_pool2d_sha256=sha(body), successor_pool2d_sha256=sha(successor),
                 unchanged_prefix_bytes=at, unchanged_prefix_sha256=sha(body[:at]),
                 unchanged_suffix_bytes=len(body)-at-len(OLD_ROUTE),
                 unchanged_suffix_sha256=sha(body[at+len(OLD_ROUTE):]),
                 original_mode_domain=[23,24], mode_domain_guard_unchanged=True,
                 include_zero_or_one_guard_unchanged=True,
                 all_other_input_geometry_allocation_and_record_code_unchanged=True,
                 original_requires_grad_branch_target_unchanged=True,
                 existing_forward_helpers_unchanged={
                     "pool_point_forward":sha(old["pool_point_forward"]),
                     "pool_no_grad_forward":sha(old["pool_no_grad_forward"])},
                 route_change="The existing output requires_grad==0 predicate selects the explicit-input forward helper for both supported pool modes.",
                 native_executed=False, compiler_executed=False, Torch_executed=False)
    return candidate, proof

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT_SOURCE)
    parser.add_argument("--expected-functions", type=int, default=933)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compare-source", type=Path)
    parser.add_argument("--compare-expected-sha256")
    args = parser.parse_args()
    require(not __debug__ is False, "assertions must remain enabled")
    parent = read(args.parent_source, args.expected_parent_sha256)
    candidate, proof = project(parent, args.expected_parent_sha256, args.expected_functions)
    proof["parent_path"] = str(args.parent_source.resolve())
    proof["projector"] = dict(path=str(Path(__file__).resolve()), sha256=sha(read(Path(__file__))))
    if args.compare_source is not None:
        require(args.compare_expected_sha256 is not None, "comparison requires its exact aggregate SHA-256")
        comparison = read(args.compare_source, args.compare_expected_sha256)
        comparison_functions = functions(comparison)
        comparison_body = comparison_functions["pool2d"]
        proof["comparison"] = dict(path=str(args.compare_source.resolve()), aggregate_sha256=sha(comparison),
                                  functions=len(comparison_functions), pool2d_sha256=sha(comparison_body),
                                  pool2d_exactly_matches_parent=comparison_body==functions(parent)["pool2d"])
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in (("parent.hepta", parent), ("candidate.hepta", candidate),
                      ("original-pool2d.hepta", functions(parent)["pool2d"]),
                      ("successor-pool2d.hepta", functions(candidate)["pool2d"])):
        (output/name).write_bytes(raw)
    (output/"projection.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
    require(read(args.parent_source,args.expected_parent_sha256)==parent, "parent changed during projection")
    print(json.dumps(proof,sort_keys=True))

if __name__ == "__main__":
    main()
