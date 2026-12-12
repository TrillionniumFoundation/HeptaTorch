#!/usr/bin/env python3
"""Compose native rank-N I64 comparisons with Bool default-layout outputs."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c"
PARENT_COMPOSER = "4dc2d9f8ca5cbbf3316d3a66057786b8e183eae945b1d4c48a5881933ed93eae"
ADDED = ("rankn_i64_compare_previous_command", "rankn_i64_compare_emit_response",
         "rankn_i64_compare_command", "rankn_i64_compare_tensor", "rankn_i64_compare_fill",
         "rankn_i64_compare_combine", "rankn_i64_compare_available", "rankn_i64_compare_store",
         "rankn_i64_compare_layout", "rankn_i64_compare_reorder", "rankn_i64_compare_permuted_strides",
         "rankn_i64_compare_empty_strides")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete source read")
    need(expected is None or sha(raw) == expected, "source identity mismatch: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    found = {m[1].decode("ascii"):m[0] for m in matches}
    need(len(found) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete HIA functions")
    return found


def compose(parent_path=None):
    captured = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        captured[path] = raw
        return raw

    builder = HERE.parent/"rankn_i64_integrated1409_v1/compose.py"
    capture(builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("comparison_parent1409", builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    need(sha(parent) == PARENT_SOURCE and prior["functions"] == 1409, "complete exact integrated1409 source")
    need(all(prior[k] for k in ("complete_1407_inverse", "complete_1396_inverse", "complete_1394_inverse")),
         "all complete parent component inverses")
    if parent_path is not None:
        need(capture(parent_path, PARENT_SOURCE) == parent, "supplied whole parent source")
    old = functions(parent)
    before = capture(HERE/"before/command.hepta")
    after = capture(HERE/"after/command.hepta")
    need(before == old["command"] and parent.count(before) == 1, "exact sole replaced command")
    need(list(functions(after)) == ["command"], "complete replacement command")
    need(not any(b'{"value":153}' in body for name, body in old.items() if "command" in name), "unassigned opcode153")
    need({p.name for p in (HERE/"added").iterdir()} == {n+".hepta" for n in ADDED}, "all added source files declared")
    added = {}
    for name in ADDED:
        raw = capture(HERE/"added"/(name+".hepta"))
        need(name not in old and list(functions(raw)) == [name], "complete distinct added function")
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        need(len(assigned) == len(set(assigned)), "unique instruction results: "+name)
        added[name] = raw
    need(added[ADDED[0]] == before.replace(b"fn command(", b"fn rankn_i64_compare_previous_command(", 1), "whole old dispatcher preserved")
    need(after == before.replace(b'{"value":152}', b'{"value":153}', 1)
         .replace(b'"rankn_i64_multi_command"', b'"rankn_i64_compare_command"')
         .replace(b'"rankn_i64_multi_previous_command"', b'"rankn_i64_compare_previous_command"'), "only outer opcode and handlers change")

    def derived(new_name, old_name, replacements):
        expected = old[old_name].replace(("fn "+old_name+"(").encode(), ("fn "+new_name+"(").encode(), 1)
        for source, target in replacements:
            need(source in expected, "declared complete source replacement exists")
            expected = expected.replace(source, target)
        need(added[new_name] == expected, "exact inherited transformation: "+new_name)

    derived("rankn_i64_compare_emit_response", "rankn_i64_default_emit_response", [(b'{"value":150}', b'{"value":153}')])
    derived("rankn_i64_compare_command", "rankn_i64_default_command", [
        (b'"rankn_i64_default_tensor"', b'"rankn_i64_compare_tensor"'),
        (b'"rankn_i64_default_emit_response"', b'"rankn_i64_compare_emit_response"'),
        (b'ac_three:u64 = const() {"value":3}', b'ac_six:u64 = const() {"value":6}'),
        (b'compare.le(operation,ac_three)', b'compare.le(operation,ac_six)')])
    derived("rankn_i64_compare_tensor", "rankn_i64_default_tensor", [
        (b'"rankn_i64_default_layout"', b'"rankn_i64_compare_layout"'),
        (b'"rankn_i64_default_fill"', b'"rankn_i64_compare_fill"'),
        (b'dtype:u64 = const() {"value":2}', b'dtype:u64 = const() {"value":1}')])
    derived("rankn_i64_compare_fill", "rankn_i64_default_fill", [
        (b'"rankn_i64_binary_combine"', b'"rankn_i64_compare_combine"'),
        (b'"rankn_i64_default_store"', b'"rankn_i64_compare_store"')])
    derived("rankn_i64_compare_available", "rankn_i64_binary_available", [
        (b'width:u64 = const() {"value":8}', b'width:u64 = const() {"value":1}')])
    derived("rankn_i64_compare_store", "rankn_i64_default_store", [
        (b'"rankn_i64_binary_available"', b'"rankn_i64_compare_available"'),
        (b'width:u64 = const() {"value":8}', b'width:u64 = const() {"value":1}')])
    derived("rankn_i64_compare_layout", "rankn_i64_default_layout", [(b'"rankn_i64_default_reorder"', b'"rankn_i64_compare_reorder"')])
    derived("rankn_i64_compare_reorder", "rankn_i64_default_reorder", [(b'"rankn_i64_default_permuted_strides"', b'"rankn_i64_compare_permuted_strides"')])
    derived("rankn_i64_compare_empty_strides", "rankn_i64_empty_permuted_strides", [
        (b'byte_step:u64 = const() {"value":8}', b'byte_step:u64 = const() {"value":1}'),
        (b'  quotient:u64 = int.div.checked(magnitude,wr_eight)',
         b'  output_width:u64 = const() {"value":1}\n  quotient:u64 = int.div.checked(magnitude,output_width)')])
    tail = b"".join(added[n] for n in ADDED)
    candidate = parent.replace(before, after, 1)+tail
    bodies = functions(candidate)
    need(len(bodies) == 1421 and set(bodies)-set(old) == set(ADDED), "exact complete1421 population")
    changed = [n for n in old if old[n] != bodies[n]]
    need(changed == ["command"], "all1408 other complete parent bodies unchanged")
    need(candidate[:-len(tail)].replace(after, before, 1) == parent, "whole1421-to1409 byte inverse")
    inherited = dict(prior["parent_inputs"])
    inherited.update(prior["inputs"])
    for p, raw in captured.items():
        need(read(p, sha(raw)) == raw, "direct source unchanged")
    for p, meta in inherited.items():
        read(Path(p), meta["sha256"])
    report = dict(schema="heptatorch.rankn-i64-compare.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        source_sha256=sha(candidate), source_bytes=len(candidate), functions=1421, parent_functions=1409,
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        changed_parent_functions=changed, unchanged_parent_functions=1408, added_functions=list(ADDED),
        complete_parent_inverse=True, original147_through152_bodies_unchanged=True, opcode=153, protocol_version=1,
        actions={"1":"eq","2":"ne","3":"lt","4":"le","5":"gt","6":"ge"},
        input_dtype=2, output_dtype=1, maximum_rank=64, input_width=8, output_width=1,
        output_layout="default TensorIterator element strides; empty byte arithmetic uses Bool itemsize1",
        nonempty_stride_checks_unchanged=True, native_executed=False, full_pytorch_rewrite_complete=False,
        parent_construction={k:v for k,v in prior.items() if k not in ("inputs","parent_inputs")},
        inputs={str(p):dict(bytes=len(v),sha256=sha(v)) for p,v in captured.items()}, parent_inputs=inherited)
    return candidate, report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path)
    p.add_argument("--candidate", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    candidate, report = compose(a.parent)
    if a.candidate:
        need(read(a.candidate, report["source_sha256"]) == candidate, "complete supplied candidate")
    if a.output:
        a.output.mkdir(parents=True, exist_ok=False)
        (a.output/"aggregate.hepta").write_bytes(candidate)
        (a.output/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("inputs","parent_inputs","parent_construction")},sort_keys=True))


if __name__ == "__main__":
    main()
