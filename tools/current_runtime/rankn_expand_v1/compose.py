#!/usr/bin/env python3
"""Add native expand/expand_as225 to the exact complete HIA2019 source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
PARENT_FUNCTIONS = 2019
OPCODE = 225
FALLBACK = "rankn_expand225_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
NAMES = tuple("rankn_expand225_" + name for name in (
    "lookup", "target", "extent", "stride", "store", "fill", "make", "tensor",
    "command", "emit_response"))
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  expand_opcode:u64 = const() {"value":225}
  selected:bool = compare.eq(opcode,expand_opcode)
  branch selected expand(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block expand(ex_r:readbuf,ex_o:mutbuf,ex_s:mutbuf,ex_rec:u64,ex_at:u64,ex_floor:u64)
  result:u64 = call(ex_r,ex_o,ex_s,ex_rec,ex_at,ex_floor) {"function":"rankn_expand225_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  inherited:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_expand225_previous_command"}
  ret(inherited)
end
'''


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    key = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                         value.st_mtime_ns, value.st_ctime_ns)
    need(key(before) == key(path.lstat()) and len(raw) == before.st_size,
         "source unchanged while read: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {match[1].decode(): match[0] for match in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return bodies


def ssa(name, raw):
    assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
    parameters = [part.split(b":", 1)[0] for row in
                  re.findall(rb"^block \w+\(([^\n]*)\)$", raw, re.M)
                  for part in row.split(b",") if part]
    need(len(assignments + parameters) == len(set(assignments + parameters)),
         "unique complete SSA names: " + name)


def external(bodies):
    return {match[1].decode() for raw in bodies.values() for match in CALL.finditer(raw)} - set(bodies)


def compose(parent):
    parent = Path(parent).resolve(strict=True)
    before_raw = read(parent)
    need(identity(before_raw)["sha256"] == PARENT_SHA, "exact complete2019 parent source")
    before = functions(before_raw)
    need(len(before) == PARENT_FUNCTIONS, "all2019 original functions")
    need(not any(re.search(rb'\{"value"\s*:\s*225\}', body)
                 for name, body in before.items() if "command" in name),
         "opcode225 is unassigned in the complete inherited command set")
    kernel_path = HERE / "kernels.hepta"
    kernels = read(kernel_path)
    authored = functions(kernels)
    need(tuple(authored) == NAMES and b"".join(authored.values()) == kernels,
         "ten declared complete native functions and no hidden source")
    need(not (set(NAMES) | {FALLBACK}) & set(before), "new symbols are disjoint")
    original_command = before["command"]
    inherited = original_command.replace(b"fn command(",
        ("fn " + FALLBACK + "(").encode(), 1)
    need(inherited.replace(("fn " + FALLBACK + "(").encode(), b"fn command(", 1)
         == original_command, "entire inherited dispatcher inverse")
    tail = kernels + inherited
    need(before_raw.count(original_command) == 1, "single whole original dispatcher")
    source = before_raw.replace(original_command, DISPATCH, 1) + tail
    current = functions(source)
    need(len(current) == PARENT_FUNCTIONS + len(NAMES) + 1, "complete2030-function candidate")
    need([name for name in before if current[name] != before[name]] == ["command"],
         "all2018 non-dispatch parent functions unchanged")
    need(source[:-len(tail)].replace(DISPATCH, original_command, 1) == before_raw,
         "complete byte-for-byte2019 source inverse")
    need(external(current) == external(before), "no new external runtime dependency")
    for name, body in {"command": DISPATCH, **authored, FALLBACK: inherited}.items():
        ssa(name, body)
    basis = before["rankn_views_emit_response"].replace(
        b"fn rankn_views_emit_response(", b"fn rankn_expand225_emit_response(", 1)
    need(authored["rankn_expand225_emit_response"] == basis.replace(b'{"value":159}', b'{"value":225}', 1),
         "exact inherited response emitter with only namespace and opcode changed")
    dependencies = sorted(external(authored))
    need(set(dependencies) <= set(before), "every native helper has a complete inherited definition")
    for name in ("rankn_make_descriptor", "rankn_shape_views_descriptor", "rankn_index_views_finish",
                 "to_view_root_retain", "rankn_descriptor_valid", "rankn_views_admit", "graph_collect"):
        need(current[name] == before[name], "existing ownership and collection semantics: " + name)
    need(read(parent) == before_raw and read(kernel_path) == kernels, "whole inputs unchanged")
    report = dict(schema="heptatorch.rankn-expand.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        source_sha256=identity(source)["sha256"], source_bytes=len(source), functions=len(current),
        parent_source_sha256=PARENT_SHA, parent_functions=PARENT_FUNCTIONS,
        added_functions=[*NAMES, FALLBACK], changed_parent_functions=["command"],
        unchanged_parent_functions=PARENT_FUNCTIONS - 1, complete_parent_inverse=True,
        opcode=OPCODE, protocol_version=1, actions={"1": "expand", "2": "expand_as"},
        dtypes=[0, 1, 2, 4, 5, 6], rank_bounds=[0, 64], maximum_dimension=262144,
        maximum_numel=16777216, true_view=True, fresh_geometry=True,
        shape_validation_before_allocation=True, retained_root_flattened=True,
        gradients_supported=False, native_executed=False, runtime_qualified=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False,
        native_dependencies=dependencies,
        input_files={str(parent): identity(before_raw), str(kernel_path): identity(kernels),
                     str(HERE / "compose.py"): identity(read(HERE / "compose.py"))})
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
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions",
          "complete_parent_inverse", "native_executed", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
