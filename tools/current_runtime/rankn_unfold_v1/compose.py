#!/usr/bin/env python3
"""Compose unfold227 with an explicitly pinned complete layout parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENTS = {
    "35bbfce96fc2472860289fc44b91a77fc07b5161bc7757ff8927c57a3b627927": 2038,
    "b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54": 2096,
    "3eb8a7b254aa07e941f01c839e4f96fcc45907ef968fb69bd4b68b2d5b8227c0": 2185,
}
NAMES = tuple("rankn_unfold227_" + name for name in ("fill", "make", "tensor", "command", "emit_response"))
FALLBACK = "rankn_unfold227_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  unfold_opcode:u64 = const() {"value":227}
  selected:bool = compare.eq(opcode,unfold_opcode)
  branch selected unfold(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block unfold(un_r:readbuf,un_o:mutbuf,un_s:mutbuf,un_rec:u64,un_at:u64,un_floor:u64)
  result:u64 = call(un_r,un_o,un_s,un_rec,un_at,un_floor) {"function":"rankn_unfold227_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  inherited:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_unfold227_previous_command"}
  ret(inherited)
end
'''


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {match[1].decode(): match[0] for match in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA population")
    return bodies


def external(bodies):
    return {match[1].decode() for raw in bodies.values() for match in CALL.finditer(raw)} - set(bodies)


def compose(parent):
    parent = Path(parent).resolve(strict=True)
    raw = parent.read_bytes()
    parent_sha = sha(raw)
    need(parent_sha in PARENTS, "explicitly pinned complete corrected layout source")
    parent_count = PARENTS[parent_sha]
    before = functions(raw)
    need(len(before) == parent_count, "complete pinned parent function population")
    need(not any(re.search(rb'\{"value"\s*:\s*227\}', body)
                 for name, body in before.items() if "command" in name), "opcode227 unassigned in complete router set")
    kernel = HERE / "kernels.hepta"
    kernels = kernel.read_bytes()
    authored = functions(kernels)
    need(tuple(authored) == NAMES and b"".join(authored.values()) == kernels,
         "exact five native functions and no hidden source")
    need(not (set(NAMES) | {FALLBACK}) & set(before), "new names unassigned")
    command = before["command"]
    inherited = command.replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1)
    need(inherited.replace(("fn " + FALLBACK + "(").encode(), b"fn command(", 1) == command,
         "complete old command inverse")
    tail = kernels + inherited
    need(raw.count(command) == 1, "single whole dispatcher")
    source = raw.replace(command, DISPATCH, 1) + tail
    after = functions(source)
    need(set(after) == set(before) | set(NAMES) | {FALLBACK}, "exact complete successor function inventory")
    need(len(after) == parent_count + len(NAMES) + 1, "complete additive candidate")
    need([name for name in before if after[name] != before[name]] == ["command"],
         "all inherited non-router bodies unchanged")
    need(source[:-len(tail)].replace(DISPATCH, command, 1) == raw, "complete byte-for-byte parent inverse")
    need(external(after) == external(before), "no new external runtime dependency")
    for name, body in {"command": DISPATCH, **authored, FALLBACK: inherited}.items():
        definitions = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [part.split(b":", 1)[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
                      for part in row.split(b",") if part]
        need(len(definitions + parameters) == len(set(definitions + parameters)), "unique SSA: " + name)
    basis = before["rankn_views_emit_response"].replace(
        b"fn rankn_views_emit_response(", b"fn rankn_unfold227_emit_response(", 1).replace(
        b'{"value":159}', b'{"value":227}', 1)
    need(authored["rankn_unfold227_emit_response"] == basis, "unchanged inherited response convention")
    dependencies = sorted(external(authored))
    need(set(dependencies) <= set(before), "complete inherited native helpers")
    for name in ("rankn_expand225_lookup", "rankn_expand225_store", "rankn_shape_views_descriptor",
                 "rankn_index_views_finish", "rankn_make_descriptor", "to_view_root_retain",
                 "rankn_descriptor_valid", "rankn_views_admit", "graph_collect"):
        need(after[name] == before[name], "unchanged inherited admission/ownership: " + name)
    upstream = HERE / "upstream/TensorShape.cpp"
    cpp = upstream.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(cpp)).encode() + b"\0" + cpp).hexdigest()
    need(blob == "99e06c707bca016f1989af21f5cec0a4b380c9a2", "exact pinned official TensorShape.cpp blob")
    inputs = {str(path): dict(bytes=path.stat().st_size, sha256=sha(path.read_bytes()))
              for path in (parent, kernel, Path(__file__).resolve(), upstream, HERE / "upstream/LICENSE")}
    need(parent.read_bytes() == raw and kernel.read_bytes() == kernels, "complete source inputs unchanged")
    report = dict(schema="heptatorch.rankn-unfold.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        source_sha256=sha(source), source_bytes=len(source), functions=len(after),
        parent_source_sha256=parent_sha, parent_functions=parent_count,
        changed_parent_functions=["command"], unchanged_parent_functions=parent_count - 1,
        added_functions=[*NAMES, FALLBACK], complete_parent_inverse=True, opcode=227,
        protocol_version=1, actions={"1": "unfold"}, dtypes=[0, 1, 2, 4, 5, 6],
        input_rank_bounds=[0, 63], output_rank_bounds=[1, 64], maximum_dimension=262144,
        maximum_numel=16777216, true_view=True, shape_validation_before_allocation=True,
        gradients_supported=False, native_executed=False, runtime_qualified=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False,
        native_dependencies=dependencies, upstream_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
        upstream_blob=blob, input_files=inputs)
    return source, report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "functions", "source_sha256", "complete_parent_inverse")}))


if __name__ == "__main__":
    main()
