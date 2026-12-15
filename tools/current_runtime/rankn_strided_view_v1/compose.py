#!/usr/bin/env python3
"""Add the native arbitrary-stride true-view entry over the complete frozen common2322 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "rankn_triangle_indices_v1/compose.py"
HELPER_SHA256 = "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
PARENT_SHA256 = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
PARENT_BYTES = 7224098
PARENT_FUNCTIONS = 2322
OPCODE = 60014
NAMES = tuple("rankn_strided60014_" + part for part in
              ("make", "command", "emit_response"))
FALLBACK = "rankn_strided60014_previous_command"
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  triangle_opcode:u64 = const() {"value":60014}
  selected:bool = compare.eq(opcode,triangle_opcode)
  branch selected triangle(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block triangle(tr_r:readbuf,tr_o:mutbuf,tr_s:mutbuf,tr_rec:u64,tr_at:u64,tr_floor:u64)
  result:u64 = call(tr_r,tr_o,tr_s,tr_rec,tr_at,tr_floor) {"function":"rankn_strided60014_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  inherited:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_strided60014_previous_command"}
  ret(inherited)
end
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def helper():
    original = HELPER.read_bytes()
    need(sha(original) == HELPER_SHA256, "complete frozen source-checking helpers")
    spec = importlib.util.spec_from_file_location("strided_view_complete_source_helpers", HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(HELPER.read_bytes() == original, "source helpers unchanged through loading")
    return module


def compose(parent):
    h = helper()
    inputs = {}
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        identity = {"bytes": len(raw), "sha256": sha(raw)}
        if expected is not None:
            need(identity == expected, "complete fixed input: " + str(path))
        need(inputs.setdefault(str(path), identity) == identity, "consistent source binding")
        return raw
    original = bind(parent, {"bytes": PARENT_BYTES, "sha256": PARENT_SHA256})
    before = h.functions(original)
    need(len(before) == PARENT_FUNCTIONS, "complete common2322 function census")
    need(not re.search(rb'\b60014\b', original), "candidate opcode absent from every byte of fixed parent")
    need(not (set(NAMES) | {FALLBACK}) & set(before), "all added function names unassigned")
    kernels = bind(HERE / "kernels.hepta")
    authored = h.functions(kernels)
    need(tuple(authored) == NAMES and b"".join(authored.values()) == kernels,
         "exact whole authored function inventory")
    original_command = before["command"]
    previous = h.once(original_command, b"fn command(", ("fn " + FALLBACK + "(").encode())
    need(h.once(previous, ("fn " + FALLBACK + "(").encode(), b"fn command(") == original_command,
         "complete original router preserved")
    suffix = kernels + previous
    source = h.once(original, original_command, DISPATCH) + suffix
    after = h.functions(source)
    need(set(after) == set(before) | set(NAMES) | {FALLBACK} and len(after) == 2326,
         "exact complete successor function population")
    need([name for name in before if before[name] != after[name]] == ["command"],
         "every inherited non-router function byte-identical")
    need(source.endswith(suffix) and h.once(source[:-len(suffix)], DISPATCH, original_command) == original,
         "every original parent source byte recovered")
    need(h.external(after) == h.external(before), "no added external native dependency")
    for name, body in {"command": DISPATCH, **authored, FALLBACK: previous}.items():
        h.check_function(name, body)
        need(all(match[1].decode() in after for match in h.CALL.finditer(body)),
             "every authored and router call resolves: " + name)
    response = h.once(before["rankn_triangle60010_emit_response"], b"fn rankn_triangle60010_emit_response(",
                      b"fn rankn_strided60014_emit_response(")
    response = h.once(response, b'{"value":60010}', b'{"value":60014}')
    need(authored[NAMES[-1]] == response, "entire original response convention retained")
    dependencies = set()
    pending = list(NAMES)
    while pending:
        name = pending.pop()
        for match in h.CALL.finditer(after[name]):
            child = match[1].decode()
            need(child in after, "complete transitive dependency exists")
            if child not in dependencies:
                dependencies.add(child)
                pending.append(child)
    inherited = sorted(dependencies & set(before))
    need(all(before[name] == after[name] for name in inherited), "every inherited transitive helper byte-identical")
    dependency_inputs = {name: {"bytes": len(before[name]), "sha256": sha(before[name])} for name in inherited}
    bind(HELPER)
    bind(__file__)
    for path, identity in inputs.items():
        raw = h.read(path)
        need(identity == {"bytes": len(raw), "sha256": sha(raw)}, "complete source input unchanged")
    report = dict(schema="heptatorch.rankn-strided-view.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent={"bytes": len(original), "sha256": sha(original)},
        source={"bytes": len(source), "sha256": sha(source)},
        functions=len(after), parent_functions=len(before), complete_parent_inverse=True,
        changed_parent_functions=["command"], unchanged_parent_functions=len(before)-1,
        added_functions=[*NAMES, FALLBACK], opcode_absent_from_complete_parent=True,
        native_dependencies=inherited, complete_transitive_dependency_identities=dependency_inputs,
        new_external_dependencies=[], inputs=inputs, opcode=OPCODE, protocol_version=1,
        actions={"1":"as_strided_explicit_offset"}, dtype_ids=[0,1,2,4,5,6], ranks=[0,64],
        protocol_geometry=["dtype", "rank", "offset_elements", "storage_elements", "sizes...", "strides..."],
        same_dtype=True, shared_storage=True, shared_version=True, version_delta=0,
        root_retention="original flattened true-view root with native internal retain",
        geometry_admission="unchanged complete rankn_create_from_wire",
        storage_maximum_elements=16777216, offset_byte_limit=1073741824,
        negative_strides=False, zero_strides=True, overlapping_strides=True,
        autograd=False, resize=False, dtype_conversion=False, native_executed=False,
        torch_executed=False, runtime_qualified=False, parent_runtime_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "parent", "source", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
