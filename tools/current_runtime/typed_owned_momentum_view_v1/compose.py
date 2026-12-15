#!/usr/bin/env python3
"""Add strict typed owned momentum no-AD views to the exact 2260 runtime."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA = "f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae"
PARENT_FUNCTIONS = 2260
RESULT_FUNCTIONS = 2262
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
CHANGED = {"tosgd_momentum_layout", "tosgd_momentum_valid",
           "rankn_views_base_private", "rankn_views_admit"}
ALIASES = {"rankn_views_base_private": "tmv_previous_views_base_private",
           "rankn_views_admit": "tmv_previous_views_admit"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, pin=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    metadata = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink,
                           s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(metadata(before) == metadata(after) and len(raw) == before.st_size,
         "stable complete input: " + str(path))
    need(pin is None or identity(raw)["sha256"] == pin, "fixed complete input: " + str(path))
    return raw


def functions(raw, header=False):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique function census")
    cursor = matches[0].start() if matches else 0
    need(raw[:cursor] == (HEADER if header else b""), "complete fixed HIA prefix")
    for match in matches:
        need(match.start() == cursor, "no unparsed HIA bytes")
        cursor = match.end()
    need(cursor == len(raw), "no unparsed HIA suffix")
    return result


def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "one exact source edit")
    return raw.replace(before, after, 1)


def neutral(raw, offset):
    pattern = (rb'  (?P<c>\w+):u64 = const\(\) \{"value":' + str(offset).encode() + rb'\}\n'
               rb'  (?P<a>\w+):u64 = int.add.wrap\(\w+,(?P=c)\)\n'
               rb'  (?P<w>\w+):u64 = call\(\w+,(?P=a)\) \{"function":"getw"\}\n'
               rb'(?P<fold>  (?P<r>\w+):u64 = bit.or\((?P<p>\w+),(?P=w)\)\n)')
    found = list(re.finditer(pattern, raw))
    need(len(found) == 1, "one complete zero-fold field " + str(offset))
    match = found[0]
    return match["fold"], b"  " + match["r"] + b":u64 = bit.or(" + match["p"] + b"," + match["p"] + b")\n"


def external(fs):
    return sorted({m[1].decode() for body in fs.values() for m in CALL.finditer(body)} - set(fs))


def check_ssa(name, raw):
    assigns = re.findall(rb"^  (\w+):\w+ =", raw, re.M)
    params = [p.split(b":", 1)[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$", raw, re.M)
              for p in row.split(b",") if p]
    need(len(assigns + params) == len(set(assigns + params)), "unique SSA: " + name)
    blocks = {m[1]: len(m[2].split(b",")) if m[2] else 0
              for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$", raw, re.M)}
    for line in raw.splitlines():
        if line.startswith((b"  branch ", b"  jump ")):
            for match in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                need(match[1] in blocks and (len(match[2].split(b",")) if match[2] else 0) == blocks[match[1]],
                     "complete block target arity: " + name)


def compose(parent):
    parent = Path(parent).absolute()
    raw = read(parent, PARENT_SHA)
    before = functions(raw, True)
    need(len(before) == PARENT_FUNCTIONS and not any(n.startswith("tmv_") for n in before),
         "exact disjoint 2260 parent")
    inputs = {str(parent): identity(raw)}
    for name in ("compose.py", "emit.py", "kernels.hepta"):
        inputs[str(HERE / name)] = identity(read(HERE / name))
    need({p.name for p in HERE.glob("*.hepta")} == {"kernels.hepta"}, "complete authored HIA census")
    emitter_raw = read(HERE / "emit.py")
    spec = importlib.util.spec_from_file_location("owned_momentum_view_emit", HERE / "emit.py")
    emitter = importlib.util.module_from_spec(spec)
    exec(compile(emitter_raw, str(HERE / "emit.py"), "exec", dont_inherit=True, optimize=0), emitter.__dict__)
    author = read(emitter.AUTHOR, emitter.AUTHOR_SHA)
    inputs[str(emitter.AUTHOR)] = identity(author)
    authored = emitter.build().encode()
    need(authored == read(HERE / "kernels.hepta"), "complete author-to-HIA equality")
    replacements = functions(authored)
    need(set(replacements) == set(ALIASES), "exact two authored gateways")

    edits = {}
    layout = before["tosgd_momentum_layout"]
    edits["tosgd_momentum_layout"] = [neutral(layout, 616)]
    valid = before["tosgd_momentum_valid"]
    old = b"  to_private_equal:bool = compare.eq(b28,to_private)\n  b35:bool = bool.and(to_private_equal,to_private_limits)\n"
    new = b"""  mv_held_offset:u64 = const() {"value":600}
  mv_held_at:u64 = int.add.wrap(b25,mv_held_offset)
  mv_held:u64 = call(b23,mv_held_at) {"function":"getw"}
  mv_total:u64 = int.add.wrap(to_private,mv_held)
  mv_total_bounded:bool = compare.le(mv_total,to_limit)
  mv_held_bounded:bool = compare.le(mv_held,to_limit)
  mv_scratch_offset:u64 = const() {"value":616}
  mv_scratch_at:u64 = int.add.wrap(b25,mv_scratch_offset)
  mv_scratch:u64 = call(b23,mv_scratch_at) {"function":"getw"}
  mv_scratch_bounded:bool = compare.le(mv_scratch,mv_held)
  mv_limits0:bool = bool.and(to_private_limits,mv_held_bounded)
  mv_limits1:bool = bool.and(mv_limits0,mv_total_bounded)
  mv_limits2:bool = bool.and(mv_limits1,mv_scratch_bounded)
  to_private_equal:bool = compare.eq(b28,mv_total)
  b35:bool = bool.and(to_private_equal,mv_limits2)
"""
    edits["tosgd_momentum_valid"] = [(old, new), neutral(valid, 600)]
    derivations = []
    for name, replacements_list in edits.items():
        body = before[name]
        for left, right in replacements_list:
            body = once(body, left, right)
        inverse = body
        for left, right in reversed(replacements_list):
            inverse = once(inverse, right, left)
        need(inverse == before[name], "complete changed-function inverse: " + name)
        replacements[name] = body
        derivations.append(dict(function=name, before=identity(before[name]), after=identity(body),
                                replacements=[dict(before=a.decode(), after=b.decode()) for a, b in replacements_list],
                                complete_inverse=True))
    additions = {}
    for old_name, alias in ALIASES.items():
        body = once(before[old_name], ("fn " + old_name + "(").encode(), ("fn " + alias + "(").encode())
        need(once(body, ("fn " + alias + "(").encode(), ("fn " + old_name + "(").encode()) == before[old_name],
             "complete unchanged old gateway alias")
        additions[alias] = body
    candidate = raw
    for name, body in replacements.items():
        candidate = once(candidate, before[name], body)
    tail = b"".join(additions.values())
    candidate += tail
    after = functions(candidate, True)
    need(len(after) == RESULT_FUNCTIONS and set(after) == set(before) | set(additions), "exact successor function census")
    need({n for n in before if before[n] != after[n]} == CHANGED, "exact four parent function changes")
    need(external(before) == external(after), "no new external runtime dependencies")
    for name, body in {**replacements, **additions}.items():
        check_ssa(name, body)
    inverse = candidate[:-len(tail)]
    for name, body in reversed(list(replacements.items())):
        inverse = once(inverse, body, before[name])
    need(inverse == raw, "entire byte-for-byte 2260 parent inverse")
    for name in ("to_view_root_retain", "to_view_base_node", "to_view_base_release", "to_view_audit",
                 "ua2019_scalar_previous_dtype_audit", "ua2077_scalar_previous_dtype_audit",
                 "tosgd_config", "tosgd_defaults", "tosgd_word_valid", "tosgd_occurrence",
                 "tosgd_momentum_update", "tosgd_momentum_value", "tosgd_private_tensor_retain",
                 "tosgd_private_tensor_release", "owned_optimizer_command", "ua_family",
                 "optimizer_create", "optimizer_step", "optimizer_drop", "optimizer_sgd_element"):
        need(before[name] == after[name], "unchanged complete ownership, arithmetic or old-kind body: " + name)
    for path, row in inputs.items():
        need(identity(read(path)) == row, "all complete producer inputs unchanged")
    report = dict(schema="heptatorch.typed-owned-momentum-view.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent=identity(raw), source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], parent_functions=PARENT_FUNCTIONS, functions=RESULT_FUNCTIONS,
        added_functions=list(additions), changed_parent_functions=sorted(CHANGED),
        unchanged_parent_functions=PARENT_FUNCTIONS-len(CHANGED),
        complete_parent_inverse=True, complete_changed_function_inverses=True,
        complete_original_gateway_aliases=True, derivations=derivations, input_files=inputs,
        existing_view_opcode=159, new_opcodes=[], old_public_146_147_contract_unchanged=True,
        exact_incoming_references="descriptor[208] = descriptor[312] + descriptor[600]",
        independent_audit_counters={"owned": "336 <= 312", "view": "616 <= 600"},
        full_existing_view_census_and_final_600_equals_616_preserved=True,
        native_executed=False, actual_torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh output directory")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "functions", "source_sha256", "complete_parent_inverse")}))


if __name__ == "__main__":
    main()
