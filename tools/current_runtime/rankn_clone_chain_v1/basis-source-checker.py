#!/usr/bin/env python3
"""Add native I64 triangular indices to the exact shared 2305 HIA source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"
PARENT_FUNCTIONS = 2305
OPCODE = 60012
NAMES = tuple("rankn_triidx60012_" + name for name in
              ("lower_count", "count", "span", "fill", "tensor", "command", "emit_response"))
FALLBACK = "rankn_triidx60012_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  triangle_opcode:u64 = const() {"value":60012}
  selected:bool = compare.eq(opcode,triangle_opcode)
  branch selected triangle(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block triangle(tr_r:readbuf,tr_o:mutbuf,tr_s:mutbuf,tr_rec:u64,tr_at:u64,tr_floor:u64)
  result:u64 = call(tr_r,tr_o,tr_s,tr_rec,tr_at,tr_floor) {"function":"rankn_triidx60012_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  inherited:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_triidx60012_previous_command"}
  ret(inherited)
end
'''


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "stable whole input: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "unique complete HIA functions")
    return result


def external(bodies):
    return {match[1].decode() for raw in bodies.values() for match in CALL.finditer(raw)} - set(bodies)


def once(raw, old, new):
    need(raw.count(old) == 1, "one whole source substitution")
    return raw.replace(old, new, 1)


def check_function(name, body):
    need(list(functions(body)) == [name], "one whole named function: " + name)
    definitions = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
    signatures = re.findall(rb"^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$", body, re.M)
    blocks = {block: (row.split(b",") if row else []) for block, row in signatures}
    need(len(blocks) == len(signatures), "unique block labels: " + name)
    parameters = [part.split(b":", 1)[0] for row in blocks.values() for part in row]
    need(len(definitions + parameters) == len(set(definitions + parameters)),
         "unique SSA definitions: " + name)
    need(all(len(row) <= 16 for row in blocks.values()), "native block argument limit: " + name)
    for line in body.splitlines():
        if line.startswith(b"  jump "):
            targets = re.findall(rb"([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)", line)
            need(len(targets) == 1, "whole jump syntax: " + name)
        elif line.startswith(b"  branch "):
            targets = re.findall(rb"([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)", line)
            need(len(targets) == 2, "whole branch syntax: " + name)
        else:
            continue
        for target, arguments in targets:
            count = len(arguments.split(b",")) if arguments else 0
            need(target in blocks and len(blocks[target]) == count,
                 "declared block target and arity: " + name)


def compose(parent):
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        inputs[str(path)] = {"bytes": len(raw), "sha256": sha(raw)}
        return raw

    raw = capture(parent)
    need(sha(raw) == PARENT_SHA256, "exact qualified 2305 parent source")
    before = functions(raw)
    need(len(before) == PARENT_FUNCTIONS, "complete 2305 parent function inventory")
    need(not (set(NAMES) | {FALLBACK}) & set(before), "new function names unassigned")
    need(not any(re.search(rb'"value"\s*:\s*60012\b', body)
                 for name, body in before.items() if "command" in name or "dispatch" in name),
         "opcode 60012 unassigned in the complete parent router set")
    kernels = capture(HERE / "kernels.hepta")
    authored = functions(kernels)
    need(tuple(authored) == NAMES and b"".join(authored.values()) == kernels,
         "exact authored native function inventory without hidden source")
    command = before["command"]
    previous = once(command, b"fn command(", ("fn " + FALLBACK + "(").encode())
    need(once(previous, ("fn " + FALLBACK + "(").encode(), b"fn command(") == command,
         "complete inherited dispatcher inverse")
    suffix = kernels + previous
    source = once(raw, command, DISPATCH) + suffix
    after = functions(source)
    need(set(after) == set(before) | set(NAMES) | {FALLBACK}, "exact successor function inventory")
    need(len(after) == PARENT_FUNCTIONS + len(NAMES) + 1, "exact additive function count")
    need([name for name in before if before[name] != after[name]] == ["command"],
         "all inherited non-router functions remain byte-identical")
    need(once(source[:-len(suffix)], DISPATCH, command) == raw,
         "whole parent source recovers byte for byte")
    need(external(after) == external(before), "no new external runtime dependency")
    dependencies = sorted(external(authored))
    need(set(dependencies) <= set(before), "all authored native dependencies exist in fixed parent")
    for name, body in {"command": DISPATCH, **authored, FALLBACK: previous}.items():
        check_function(name, body)
        need(all(match[1].decode() in after for match in CALL.finditer(body)),
             "all native direct calls resolve: " + name)
    response = once(before["rankn_views_emit_response"], b"fn rankn_views_emit_response(",
                    b"fn rankn_triidx60012_emit_response(")
    response = once(response, b'{"value":159}', b'{"value":60012}')
    need(authored["rankn_triidx60012_emit_response"] == response,
         "whole inherited response convention")
    for name in ("rankn_repeat226_lookup", "rankn_views_admit", "rankn_descriptor_valid",
                 "rankn_make_descriptor", "rankn_created_result", "rankn_flip_rawbool_store",
                 "rankn_i64_binary_count", "rankn_i64_binary_strides",
                 "rankn_checked_linear_offset", "rankn_checked_broadcast_shape"):
        need(after[name] == before[name], "unchanged admission, ownership and indexing helper: " + name)
    capture(Path(__file__).resolve())
    for path, entry in inputs.items():
        observed = read(path)
        need(entry == {"bytes": len(observed), "sha256": sha(observed)}, "complete source inputs unchanged")
    report = {
        "schema": "heptatorch.rankn-triangle-indices.source.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "parent": {"bytes": len(raw), "sha256": sha(raw)},
        "source": {"bytes": len(source), "sha256": sha(source)},
        "parent_source_sha256": sha(raw),
        "source_sha256": sha(source),
        "source_bytes": len(source),
        "parent_functions": len(before),
        "functions": len(after),
        "changed_parent_functions": ["command"],
        "unchanged_parent_functions": len(before) - 1,
        "added_functions": [*NAMES, FALLBACK],
        "complete_parent_inverse": True,
        "native_dependencies": dependencies,
        "opcode": OPCODE,
        "protocol_version": 1,
        "actions": {"1": "tril_indices", "2": "triu_indices"},
        "dtype_ids": [2],
        "output_rank": 2,
        "input_dimension_bounds": [0, 9223372036854775807],
        "output_pair_limit": 8388608,
        "closed_form_count_without_matrix_allocation": True,
        "coordinate_order": "row_then_column",
        "signed_diagonal_bits": 64,
        "independent_contiguous_output": True,
        "autograd": False,
        "parent_native_acceptance_inherited": False,
        "native_executed": False,
        "runtime_qualified": False,
        "default_runtime_changed": False,
        "full_pytorch_rewrite_complete": False,
        "inputs": inputs,
    }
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
    print(json.dumps({key: report[key] for key in
                     ("status", "functions", "source_sha256", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
