#!/usr/bin/env python3
"""Compose genuine noAD rank-N transpose/permute views over frozen kernels1466."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
PARENT_COMPOSER = "b9c5f07d669a08a235337ec1b7b2db3910fcff35658058a11c5f12ea844d7221"
CHANGED = ("command", "rankn_descriptor_valid", "to_view_base_node",
           "to_view_base_release", "rankn_write_query")
ADDED = ("rankn_views_previous_command", "rankn_views_emit_response",
         "rankn_views_geometry_valid", "rankn_views_base_private",
         "rankn_views_metadata_valid", "rankn_views_base_handle", "rankn_views_admit",
         "rankn_views_command", "rankn_views_axes", "rankn_views_fill", "rankn_views_tensor")
GEOMETRY_SUBSTITUTIONS = ((178, 174, 177), (234, 230, 233), (330, 326, 329), (342, 338, 341),
                          (346, 342, 345), (350, 346, 349), (354, 350, 353))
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
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "stable complete source read: " + str(path))
    need(expected is None or sha(raw) == expected, "source identity mismatch: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    found = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(found) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return found


def compose(parent_path=None):
    captured = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        captured[path] = raw
        return raw

    builder = HERE.parent / "rankn_kernels_v1/compose.py"
    capture(builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("views_parent1466", builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    need(sha(parent) == PARENT_SOURCE and prior["functions"] == 1466
         and prior["complete_parent_inverse"], "complete exact kernels1466 parent and inverse")
    if parent_path is not None:
        need(capture(parent_path, PARENT_SOURCE) == parent, "complete supplied parent source")
    old = functions(parent)
    need(not any(b'{"value":159}' in body for name, body in old.items() if "command" in name),
         "opcode159 is unassigned in the complete parent")
    before, after, added = {}, {}, {}
    for folder, names in (("before", CHANGED), ("after", CHANGED), ("added", ADDED)):
        need({path.name for path in (HERE / folder).iterdir()} == {name + ".hepta" for name in names},
             "every HIA source is declared: " + folder)
        for name in names:
            raw = capture(HERE / folder / (name + ".hepta"))
            need(list(functions(raw)) == [name], "one complete named HIA function")
            results = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
            need(len(results) == len(set(results)), "unique SSA definitions: " + folder + "/" + name)
            {"before": before, "after": after, "added": added}[folder][name] = raw
    need(all(before[name] == old[name] and parent.count(before[name]) == 1 for name in CHANGED),
         "every complete replaced body equals the sole frozen parent body")
    need(not set(ADDED).intersection(old), "added names are distinct from all 1466 parent functions")
    need(added["rankn_views_previous_command"] == before["command"].replace(
        b"fn command(", b"fn rankn_views_previous_command(", 1), "complete old dispatcher preserved")
    need(after["command"] == before["command"].replace(b'{"value":158}', b'{"value":159}', 1)
         .replace(b'"rankn_i64_bitwise_command"', b'"rankn_views_command"')
         .replace(b'"rankn_i64_bitwise_previous_command"', b'"rankn_views_previous_command"'),
         "only outer opcode and dispatch targets changed")
    for name in ("to_view_base_node", "to_view_base_release"):
        needle = b'"function":"private_tensor"'
        need(before[name].count(needle) == 1 and after[name] == before[name].replace(
            needle, b'"function":"rankn_views_base_private"'),
            "sole scoped private-base lookup change: " + name)
    query_old = b'  v37:u64 = call(s,v36) {"function":"getw"}\n'
    query_new = b'  v37:u64 = call(s,node) {"function":"rankn_views_base_handle"}\n'
    need(before["rankn_write_query"].count(query_old) == 1
         and after["rankn_write_query"] == before["rankn_write_query"].replace(query_old, query_new, 1),
         "only query word11 source changes from held flag to non-owning actual root handle")
    response = old["rankn_i64_bitwise_emit_response"].replace(
        b"fn rankn_i64_bitwise_emit_response(", b"fn rankn_views_emit_response(", 1)
    need(added["rankn_views_emit_response"] == response.replace(b'{"value":158}', b'{"value":159}'),
         "complete original response semantics")
    geometry = before["rankn_descriptor_valid"].replace(
        b"fn rankn_descriptor_valid(", b"fn rankn_views_geometry_valid(", 1)
    for result, previous, value in GEOMETRY_SUBSTITUTIONS:
        original = f"  v{result}:u64 = bit.or(v{previous},v{value})\n".encode()
        replacement = f"  v{result}:u64 = bit.or(v{previous},v150)\n".encode()
        need(geometry.count(original) == 1, "one declared metadata accumulator term")
        geometry = geometry.replace(original, replacement, 1)
    need(geometry == added["rankn_views_geometry_valid"],
         "all original geometry, ownership, bounds and noAD checks retained; seven metadata fields checked separately")
    candidate = parent
    for name in CHANGED:
        candidate = candidate.replace(before[name], after[name], 1)
    tail = b"".join(added[name] for name in ADDED)
    candidate += tail
    current = functions(candidate)
    need(len(current) == 1466 + len(ADDED) and set(current) - set(old) == set(ADDED),
         "complete exact candidate function population")
    changed = [name for name in old if old[name] != current[name]]
    need(set(changed) == set(CHANGED), "all other 1461 complete parent bodies are unchanged")
    inverse = candidate[:-len(tail)]
    for name in reversed(CHANGED):
        need(inverse.count(after[name]) == 1, "one complete inverse body")
        inverse = inverse.replace(after[name], before[name], 1)
    need(inverse == parent, "complete byte-for-byte inverse to frozen kernels1466 source")
    inherited = dict(prior["parent_inputs"])
    inherited.update(prior["inputs"])
    for path, raw in captured.items():
        need(read(path, sha(raw)) == raw, "direct source stable after composition")
    for path, identity in inherited.items():
        read(Path(path), identity["sha256"])
    report = dict(schema="heptatorch.rankn-views.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate), source_bytes=len(candidate),
        functions=len(current), parent_functions=1466, parent_source_sha256=PARENT_SOURCE,
        parent_composer_sha256=PARENT_COMPOSER, complete_parent_inverse=True,
        changed_parent_functions=changed, unchanged_parent_functions=1461,
        added_functions=list(ADDED), opcode=159, protocol_version=1,
        actions={"1": "transpose", "2": "permute"}, input_dtypes=[0, 1, 2, 4, 5, 6],
        maximum_rank=64, gradients_supported=False, result_is_view=True,
        base_semantics="retained original root with incarnation; chained views flatten to root",
        query_base_handle="non-owning diagnostic Tensor handle; never grants or renews a public reference",
        legacy_private_tensor_gateway_unchanged=True,
        reserved_unimplemented_opcodes=[155], native_executed=False,
        full_pytorch_rewrite_complete=False,
        parent_construction={key: value for key, value in prior.items() if key not in ("inputs", "parent_inputs")},
        inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
        parent_inputs=inherited)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    need(__debug__, "run without Python optimization")
    candidate, report = compose(args.parent)
    if args.candidate:
        need(read(args.candidate, report["source_sha256"]) == candidate, "complete supplied candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("inputs", "parent_inputs", "parent_construction")}, sort_keys=True))


if __name__ == "__main__":
    main()
