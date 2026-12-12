#!/usr/bin/env python3
"""Compose native rank-N variadic cat and stack over complete index_select1434."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
PARENT_COMPOSER = "c0c4d0e5c437a8e673665073e0a9c42cba67b5467013b24baf13b70e6fc8b89f"
ADDED = ('rankn_join_previous_command', 'rankn_join_emit_response', 'rankn_join_all_channels', 'rankn_join_append', 'rankn_join_base', 'rankn_join_bool_mode', 'rankn_join_channel_strides', 'rankn_join_command', 'rankn_join_contiguous', 'rankn_join_copy', 'rankn_join_extent', 'rankn_join_fill', 'rankn_join_get', 'rankn_join_layout', 'rankn_join_match', 'rankn_join_piece', 'rankn_join_shape', 'rankn_join_skipped', 'rankn_join_suggest', 'rankn_join_tensor')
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

    builder = HERE.parent/"rankn_index_select_v1/compose.py"
    capture(builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("join_parent1434", builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    need(sha(parent) == PARENT_SOURCE and prior["functions"] == 1434, "complete exact index_select1434 source")
    need(prior["complete_parent_inverse"] and prior["original147_through153_bodies_unchanged"],
         "complete index_select1434 parent inverse")
    if parent_path is not None:
        need(capture(parent_path, PARENT_SOURCE) == parent, "supplied whole parent source")
    old = functions(parent)
    before = capture(HERE/"before/command.hepta")
    after = capture(HERE/"after/command.hepta")
    need(before == old["command"] and parent.count(before) == 1, "exact sole replaced command")
    need(list(functions(after)) == ["command"], "complete replacement command")
    need(not any(b'{"value":156}' in body for name, body in old.items() if "command" in name), "unassigned opcode156")
    need({p.name for p in (HERE/"added").iterdir()} == {n+".hepta" for n in ADDED}, "all added source files declared")
    added = {}
    for name in ADDED:
        raw = capture(HERE/"added"/(name+".hepta"))
        need(name not in old and list(functions(raw)) == [name], "complete distinct added function")
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        need(len(assigned) == len(set(assigned)), "unique instruction results: "+name)
        added[name] = raw
    need(added[ADDED[0]] == before.replace(b"fn command(", b"fn rankn_join_previous_command(", 1), "whole old dispatcher preserved")
    need(after == before.replace(b'{"value":154}', b'{"value":156}', 1)
         .replace(b'"rankn_index_select_command"', b'"rankn_join_command"')
         .replace(b'"rankn_index_select_previous_command"', b'"rankn_join_previous_command"'), "only outer opcode and handlers change")

    response = old["rankn_index_select_emit_response"].replace(b"fn rankn_index_select_emit_response(", b"fn rankn_join_emit_response(", 1)
    need(added[ADDED[1]] == response.replace(b'{"value":154}', b'{"value":156}'), "complete prior response semantics")
    tail = b"".join(added[n] for n in ADDED)
    candidate = parent.replace(before, after, 1)+tail
    bodies = functions(candidate)
    need(len(bodies) == 1434 + len(ADDED) and set(bodies)-set(old) == set(ADDED), "exact complete join population")
    changed = [n for n in old if old[n] != bodies[n]]
    need(changed == ["command"], "all1433 other complete parent bodies unchanged")
    need(candidate[:-len(tail)].replace(after, before, 1) == parent, "whole join-to1434 byte inverse")
    inherited = dict(prior["parent_inputs"])
    inherited.update(prior["inputs"])
    for p, raw in captured.items():
        need(read(p, sha(raw)) == raw, "direct source unchanged")
    for p, meta in inherited.items():
        read(Path(p), meta["sha256"])
    report = dict(schema="heptatorch.rankn-join.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        source_sha256=sha(candidate), source_bytes=len(candidate), functions=len(bodies), parent_functions=1434,
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        changed_parent_functions=changed, unchanged_parent_functions=1433, added_functions=list(ADDED),
        complete_parent_inverse=True, original147_through154_bodies_unchanged=True, opcode=156, protocol_version=1,
        actions={"1":"cat","2":"stack"}, input_dtypes=[0,1,2,4,5,6],
        maximum_rank=64, maximum_inputs=65536, same_dtype_only=True, gradients_supported=False,
        output_layout="fresh default CPU layout; non-Bool raw bytes; fixed CPU Bool copy routes",
        native_executed=False, full_pytorch_rewrite_complete=False,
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
