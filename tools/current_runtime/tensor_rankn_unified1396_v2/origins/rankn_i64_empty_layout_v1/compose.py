#!/usr/bin/env python3
"""Add empty-result stride normalization to the exact native 1394 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90"
PARENT_COMPOSER = "391c8179827b41b7db60a9bb024494fe382d42a327ac8dc9d4c02ddaa798dfc0"
CHANGED = "rankn_i64_default_permuted_strides"
ADDED = ("rankn_i64_empty_permuted_strides", "rankn_i64_empty_normalize_strides")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode), "regular source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
    require(fields(before) == fields(after) and len(raw) == before.st_size,
            "source changed while read: " + str(path))
    require(expected is None or sha(raw) == expected, "source identity mismatch: " + str(path))
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in rows}
    require(len(result) == len(rows) == len(re.findall(rb"^fn ", raw, re.M)),
            "unique complete HIA function population")
    return result


def compose(parent_path=None):
    inputs = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        inputs[path] = raw
        return raw

    parent_builder = HERE.parent / "rankn_i64_dim_reduce_v1/compose.py"
    capture(parent_builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("empty_layout_parent1394", parent_builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    require(sha(parent) == PARENT_SOURCE and prior["functions"] == 1394,
            "complete exact 1394 parent")
    require(prior["complete_parent_inverse"], "parent has a complete source inverse")
    if parent_path is not None:
        require(capture(parent_path, PARENT_SOURCE) == parent, "supplied complete parent")
    old = functions(parent)
    before = capture(HERE / "before" / (CHANGED + ".hepta"))
    after = capture(HERE / "after" / (CHANGED + ".hepta"))
    require(before == old[CHANGED] and parent.count(before) == 1, "exact sole replaced body")
    require(list(functions(after)) == [CHANGED], "one complete replacement")
    original_entry = b'''block start(s:mutbuf,rank:u64,shape:u64,strides:u64,perm:u64)
  zero:u64 = const() {"value":0}
  jump reversed_scan(s,rank,shape,strides,perm,zero)
'''
    new_entry = b'''block start(s:mutbuf,rank:u64,shape:u64,strides:u64,perm:u64)
  encoded_count:u64 = call(s,rank,shape) {"function":"rankn_i64_binary_count"}
  count_one:u64 = const() {"value":1}
  is_empty:bool = compare.eq(encoded_count,count_one)
  branch is_empty empty(s,rank,shape,strides,perm) nonempty_start(s,rank,shape,strides,perm)
block empty(em_s:mutbuf,em_rank:u64,em_shape:u64,em_strides:u64,em_perm:u64)
  empty_result:u64 = call(em_s,em_rank,em_shape,em_strides,em_perm) {"function":"rankn_i64_empty_permuted_strides"}
  ret(empty_result)
block nonempty_start(ns_s:mutbuf,ns_rank:u64,ns_shape:u64,ns_strides:u64,ns_perm:u64)
  zero:u64 = const() {"value":0}
  jump reversed_scan(ns_s,ns_rank,ns_shape,ns_strides,ns_perm,zero)
'''
    require(before.count(original_entry) == 1 and after == before.replace(original_entry, new_entry, 1),
            "only new empty-count branch; all nonempty blocks/instructions unchanged")
    require({p.name for p in (HERE / "added").iterdir()} == {n + ".hepta" for n in ADDED},
            "complete added source directory")
    additions = {}
    for name in ADDED:
        raw = capture(HERE / "added" / (name + ".hepta"))
        require(name not in old and list(functions(raw)) == [name], "one distinct complete new function")
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        require(len(assigned) == len(set(assigned)), "unique instruction result names: " + name)
        additions[name] = raw
    tail = b"".join(additions[n] for n in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    new = functions(candidate)
    require(len(new) == 1396 and set(new) - set(old) == set(ADDED), "1396 complete functions")
    changed = [name for name in old if old[name] != new[name]]
    require(changed == [CHANGED], "1393 complete parent bodies unchanged")
    require(candidate[:-len(tail)].replace(after, before, 1) == parent, "whole parent byte inverse")
    inherited = dict(prior["parent_inputs"])
    inherited.update(prior["inputs"])
    for path, data in inputs.items():
        require(read(path, sha(data)) == data, "direct input stable")
    for path, meta in inherited.items():
        read(Path(path), meta["sha256"])
    report = dict(schema="heptatorch.rankn-i64-empty-layout.source-admission.v1",
                  status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate),
                  source_bytes=len(candidate), functions=len(new), parent_functions=1394,
                  parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=sha(inputs[parent_builder.resolve()]),
                  changed_parent_functions=changed, unchanged_parent_functions=1393,
                  added_functions=list(ADDED), complete_parent_inverse=True,
                  nonempty_stride_blocks_unchanged=True, constructor_147_unchanged=True,
                  opcode_151_bodies_unchanged=True, public_dispatcher_unchanged=True,
                  wrapping_scope="only numel=0 generic permuted output metadata; no element accesses",
                  negative_stride_repair="reverse dimension traversal; checked nonnegative signed-64 product",
                  original_contiguous_stride_checks_unchanged=True,
                  native_executed=False, full_upstream_contract_qualified=False,
                  parent_construction={k: prior[k] for k in
                    ("source_sha256", "functions", "parent_source_sha256", "complete_parent_inverse", "parent_construction")},
                  inputs={str(p): dict(bytes=len(v), sha256=sha(v)) for p, v in inputs.items()},
                  parent_inputs=inherited)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    if args.candidate:
        require(read(args.candidate, report["source_sha256"]) == candidate, "whole candidate identity")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
