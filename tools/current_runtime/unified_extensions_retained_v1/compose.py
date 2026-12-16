#!/usr/bin/env python3
"""Source-only union of exact extensions2537 and retained/F64-AD2504.

Old profiles stay immutable. This version assigns60024 to retained-gradient
operations. Source proofs do not claim native or numerical qualification.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
CHECKER_SHA = "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
ANCESTOR_SHA = "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"
PARENT_SHA = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
DONOR_SHA = "f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b"
OLD_LAYOUT, NEW_LAYOUT = "stridedlayout60017_", "stridedlayout60021_"
OLD_RETAIN, NEW_RETAIN = "stridedretain60018_", "stridedretain60024_"
READONLY_OLD = (b'  av310:u64 = call(av265,av266) {"function":"tversion"}\n'
                b'  av311:bool = compare.le(av309,av310)\n')
READONLY_NEW = b'  av311:bool = call(av265,av266,av309) {"function":"rankn_readonly_version_at_least"}\n'
OLD_THREE = b'  ac_three:u64 = const() {"value":3}\n'
NEW_SIX = b'  ac_three:u64 = const() {"value":6}\n'
MATH_VALID = (b'  legacy_valid:bool = bool.and(above_floor,below_ceiling)\n'
              b'  math_first:u64 = const() {"value":12}\n'
              b'  math_last:u64 = const() {"value":15}\n'
              b'  math_above:bool = compare.ge(operation,math_first)\n'
              b'  math_below:bool = compare.le(operation,math_last)\n'
              b'  math_valid:bool = bool.and(math_above,math_below)\n'
              b'  operation_valid:bool = bool.or(legacy_valid,math_valid)\n')
LEGACY_VALID = b'  operation_valid:bool = bool.and(above_floor,below_ceiling)\n'
ROW_ERROR = (b'block b9(v56:mutbuf)\n'
             b'  v64:u64 = const() {"value":9}\n'
             b'  v65:u64 = call(v56,v64) {"function":"terror"}\n'
             b'  ret(v65)\n')
ROW_FALSE = (b'block b9(v56:mutbuf)\n'
             b'  v64:u64 = const() {"value":0}\n'
             b'  ret(v64)\n')
READONLY_HELPERS = {
    "retained_row": NEW_RETAIN + "readonly_row",
    OLD_RETAIN + "root_structure": NEW_RETAIN + "readonly_root_structure",
    OLD_RETAIN + "root_valid": NEW_RETAIN + "readonly_root_valid",
    OLD_RETAIN + "chain_depth": NEW_RETAIN + "readonly_chain_depth",
    OLD_RETAIN + "view_valid": NEW_RETAIN + "readonly_view_valid",
}
READONLY_WRAPPER_CALLS = {
    "strided60015_node_valid": (NEW_RETAIN + "view_valid", NEW_RETAIN + "readonly_view_valid"),
    "u1542_rankn_adview_or_original_descriptor_valid": (NEW_RETAIN + "chain_depth", NEW_RETAIN + "readonly_chain_depth"),
}
CONFLICTS = ("command", "dtype_original_graph_node_release", "rankn_f64_unary_command",
             "rankn_f64_unary_value", "strided60015_node_valid", "tensor_row_release",
             "u1542_rankn_adview_or_original_descriptor_valid")
RETAIN_WRAPPERS = {
    "command": "previous_command",
    "dtype_original_graph_node_release": "previous_graph_node_release",
    "strided60015_backward": "previous_legacy15_backward",
    "strided60015_drop": "previous_drop",
    "strided60015_node_valid": "previous_node_valid",
    "stridedchain2409_backward": "previous_legacy16_backward",
    "stridedlayout60017_backward": "previous_legacy17_backward",
    "tensor_row_release": "previous_tensor_row_release",
    "u1542_rankn_adview_or_original_descriptor_valid": "previous_descriptor_valid",
}
AD_WRAPPERS = ("backward_execute", "f64_dtype_audit", "gradient_assign", "leaf_requires_grad",
               "scalar_previous_dtype_audit", "scalar_previous_typed_from_wire",
               "tensor_row_release", "typed_descriptor", "unary")
WIRE_FUNCTIONS = {
    "stridedlayout60017_response": (60017, 60021),
    "stridedretain60018_previous_command": (60017, 60021),
    "stridedretain60018_response": (60018, 60024),
    "command": (60018, 60024),
}
STAGES = (
    ("rounding", "rankn_rounding_v1", "4077892d710464f311c507f24e632c1bb2eaec3c1c366529fb0a4322e60afe35"),
    ("join_promotion", "rankn_join_promotion_v1", "97ec40be9f1c4de94506a300e5ec20d54d8feb9951a9f078c4d1e0d083d7e332"),
    ("legacy_f64_rounding", "f64_rounding_nan_v1", "dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d"),
    ("readonly_validation", "rankn_readonly_validation_v1", "62c8903386813319231f6ac742eb2e07524c7203c253312d73d870b5eb1a9da9"),
    ("arg_reduce", "rankn_arg_reduce_v1", "5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09"),
    ("to_copy", "rankn_to_copy_v1", "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"),
    ("logical_reduce", "rankn_logical_reduce_v1", "c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69"),
    ("chained_layout", "rankn_layout_protocol_v2", "3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6"),
    ("clone_autograd", "rankn_clone_composed_v1", "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"),
    ("minmax", "rankn_minmax_v1", "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1"),
    ("mixed_compare", "rankn_mixed_compare_v1", PARENT_SHA),
)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def stable(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary source input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in keys),
         "complete stable source input: " + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def replace_once(raw, old, new, label):
    need(old != new and raw.count(old) == 1 and new not in raw, "one exact reversible replacement: " + label)
    result = raw.replace(old, new, 1)
    need(result.count(new) == 1 and result.replace(new, old, 1) == raw, "complete replacement inverse: " + label)
    return result


def rename(raw, old, new):
    if old == new:
        return raw
    return replace_once(raw, ("fn " + old + "(").encode(), ("fn " + new + "(").encode(), old + " header")


def mapped(name):
    return name.replace(OLD_LAYOUT, NEW_LAYOUT).replace(OLD_RETAIN, NEW_RETAIN)


def migrate(name, raw, reverse=False):
    pairs = ((OLD_LAYOUT, NEW_LAYOUT), (OLD_RETAIN, NEW_RETAIN))
    if reverse:
        pairs = tuple((b, a) for a, b in reversed(pairs))
    result = raw
    for old, new in pairs:
        result = result.replace(old.encode(), new.encode())
    if name in WIRE_FUNCTIONS:
        old, new = WIRE_FUNCTIONS[name]
        if reverse:
            old, new = new, old
        result = replace_once(result, ('{"value":%d}' % old).encode(),
                              ('{"value":%d}' % new).encode(), name + " explicit wire opcode")
    if not reverse:
        need(migrate(name, result, True) == raw, "complete name/wire migration inverse: " + name)
    return result


def normalized(body):
    return body[body.index(b"("):]


def call_literal(name):
    return ('{"function":"' + name + '"}').encode()


def readonly_edits(old_name):
    if old_name == "retained_row":
        return [(ROW_ERROR, ROW_FALSE)]
    if old_name == OLD_RETAIN + "root_structure":
        return [(READONLY_OLD, READONLY_NEW)]
    if old_name == OLD_RETAIN + "root_valid":
        return [(call_literal(NEW_RETAIN + "root_structure"), call_literal(READONLY_HELPERS[OLD_RETAIN + "root_structure"])),
                (call_literal("retained_row"), call_literal(READONLY_HELPERS["retained_row"]))]
    if old_name == OLD_RETAIN + "chain_depth":
        return [(line + call_literal(NEW_RETAIN + "root_valid") + b"\n",
                 line + call_literal(READONLY_HELPERS[OLD_RETAIN + "root_valid"]) + b"\n")
                for line in (b"  v1:u64 = call(start_s,start_view) ",
                             b"  v11:u64 = call(validate_s,validate_node) ")]
    if old_name == OLD_RETAIN + "view_valid":
        return [(call_literal(NEW_RETAIN + "chain_depth"), call_literal(READONLY_HELPERS[OLD_RETAIN + "chain_depth"]))]
    raise ValueError("unclassified readonly projection")


def router_census(bodies):
    result = {}
    for name, body in bodies.items():
        if "command" not in name and "dispatch" not in name:
            continue
        for value in sorted(set(int(x) for x in re.findall(rb'"value"\s*:\s*(600[0-9][0-9])\b', body))):
            result.setdefault(str(value), []).append(name)
    return {k: sorted(v) for k, v in sorted(result.items())}


def closure_records(bodies, root, allowed, h):
    pending, records = [root], {}
    while pending:
        name = pending.pop()
        if name in records:
            continue
        need(name in bodies, "complete descriptor closure callee: " + name)
        body = bodies[name]
        typed = {v.decode() for v in re.findall(rb"^\s+[A-Za-z_0-9]+:[A-Za-z_0-9]+ = ([A-Za-z_.0-9]+)\(", body, re.M)}
        complete = {v.decode() for v in re.findall(rb"^\s+[A-Za-z_0-9]+(?::[A-Za-z_0-9]+)? = ([A-Za-z_.0-9]+)\(", body, re.M)}
        calls = sorted({v.decode() for v in h.CALL.findall(body)})
        bad = complete != typed or not complete <= set(allowed) or any(w in op for op in complete for w in ("store", "alloc", "fill", "copy"))
        records[name] = dict(**identity(body), calls=calls, instructions=sorted(complete),
                             untyped_instructions=sorted(complete - typed), outside_readonly_contract=bad)
        pending.extend(calls)
    return records


def complete_ancestor_inverse(ancestor, variant, h):
    before, after = h.functions(ancestor), h.functions(variant)
    need(set(before) <= set(after), "complete ancestor function inclusion")
    changed = [name for name in before if before[name] != after[name]]
    prefix = ancestor
    for name in changed:
        prefix = prefix.replace(before[name], after[name], 1)
    need(variant.startswith(prefix), "whole inherited source prefix has only complete function replacements")
    tail = variant[len(prefix):]
    additions = h.functions(tail)
    need(set(additions) == set(after) - set(before), "all added functions occur in the complete appended source")
    need(not h.FUNCTION.sub(b"", tail).strip(), "no hidden non-function addition")
    inverse = variant[:-len(tail)] if tail else variant
    for name in reversed(changed):
        inverse = inverse.replace(after[name], before[name], 1)
    need(inverse == ancestor, "complete byte inverse to exact common2414")
    return dict(complete_inverse=True, ancestor=identity(ancestor), variant=identity(variant),
                changed_functions=changed, added_functions=sorted(additions), complete_tail=identity(tail))


def check_ssa_and_calls(name, body, bodies, h):
    h.check_function(name, body)
    signatures = {}
    for callee, content in bodies.items():
        args = re.match(rb"fn [^(]+\(([^\n]*)\) ->", content)[1]
        signatures[callee] = len(args.split(b",")) if args else 0
    scope = set()
    for line in body.splitlines()[1:]:
        if line.startswith(b"block "):
            args = line[line.index(b"(") + 1:-1]
            scope = {x.split(b":", 1)[0] for x in args.split(b",")} if args else set()
        elif line.startswith(b"  "):
            operands = []
            assignment = re.fullmatch(rb"  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z_0-9]+ = ([A-Za-z_0-9.]+)\(([^)]*)\)(?: .*)?", line)
            if assignment:
                operands = assignment[3].split(b",") if assignment[3] else []
                if assignment[2] == b"call":
                    matches = h.CALL.findall(line)
                    need(len(matches) == 1, "one resolved direct callee: " + name)
                    callee = matches[0].decode()
                    need(callee in signatures and signatures[callee] == len(operands), "complete direct-call arity: " + name + " -> " + callee)
                need(all(x in scope for x in operands), "all SSA instruction operands defined in their block: " + name)
                scope.add(assignment[1])
                continue
            if line.startswith(b"  branch "):
                operands.append(line.split()[1])
            for args in re.findall(rb"\(([^()]*)\)", line):
                operands.extend(args.split(b",") if args else [])
            need(all(x in scope for x in operands), "all SSA terminator operands defined in their block: " + name)


def projection(original, candidate, h, donor=False):
    """Recover every original function from candidate bytes, never copy its body."""
    bodies = h.functions(candidate)
    index = {}
    for name, body in bodies.items():
        index.setdefault(normalized(body), []).append(name)
    records, output, cursor = {}, [], 0
    for match in h.FUNCTION.finditer(original):
        old_name, old = match[1].decode(), match[0]
        expected = migrate(old_name, old) if donor else old
        desired_name = mapped(old_name) if donor else old_name
        choices = index.get(normalized(expected), [])
        selected = desired_name if desired_name in choices else min(choices) if choices else None
        transform = "whole_body_header_only"
        if selected is not None:
            recovered = rename(bodies[selected], selected, desired_name)
        elif donor and old_name == "rankn_f64_unary_command":
            selected = old_name
            recovered = replace_once(bodies[selected], NEW_SIX, OLD_THREE, "donor F64 union inverse")
            transform = "complete_action_union_inverse_6_to_3"
        elif donor and old_name == "rankn_f32_unary_command":
            selected = old_name
            recovered = replace_once(bodies[selected], NEW_SIX, OLD_THREE, "original F32 action extension inverse")
            transform = "complete_extensions_F32_range_inverse_6_to_3"
        elif donor and old_name in READONLY_WRAPPER_CALLS:
            selected = old_name
            before_call, after_call = READONLY_WRAPPER_CALLS[old_name]
            recovered = replace_once(bodies[selected], call_literal(after_call), call_literal(before_call), "whole validator call-binding inverse")
            transform = "complete_readonly_validator_call_binding_inverse"
        elif not donor and old_name == "rankn_f64_unary_command":
            selected = old_name
            recovered = replace_once(bodies[selected], MATH_VALID, LEGACY_VALID, "parent F64 union inverse")
            transform = "complete_action_union_inverse_remove_12_to_15"
        else:
            raise ValueError("no complete candidate-body projection for " + old_name)
        need(recovered == expected, "complete candidate function projection: " + old_name)
        if donor:
            recovered = migrate(old_name, recovered, True)
        need(recovered == old, "whole original function recovered: " + old_name)
        records[old_name] = dict(candidate_function=selected, transformation=transform,
                                candidate=identity(bodies[selected]), recovered=identity(recovered))
        output.extend((original[cursor:match.start()], recovered))
        cursor = match.end()
    output.append(original[cursor:])
    recovered_source = b"".join(output)
    need(recovered_source == original, "complete original source projection from candidate functions")
    return dict(complete_source_projection=True, source=identity(recovered_source),
                functions=len(records), whole_functions=records,
                inter_function_bytes_taken_from_fixed_original=True,
                every_function_recovered_from_candidate_bytes=True)


def compose(parent_path, donor_path, ancestor_path, source_repository, output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}
    report = dict(schema="heptatorch.unified-extensions-retained.source-admission.v1",
                  status="FAIL_INCOMPLETE_SOURCE_COMPOSITION", native_executed=False, torch_executed=False,
                  source_only=True, runtime_qualified=False, ancestor_qualification_transferred=False,
                  includes_f64_ad_rounding_fix=False, default_runtime_changed=False,
                  full_pytorch_rewrite_complete=False)

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = stable(path)
        need(expected is None or sha(raw) == expected, "exact complete fixed input: " + str(path))
        observed = identity(raw)
        need(str(path) not in inputs or inputs[str(path)] == observed, "one stable input identity: " + str(path))
        inputs[str(path)] = observed
        return raw

    try:
        for path in sorted(HERE.iterdir()):
            if path.is_file():
                capture(path)
        capture(HERE / "source-checker.py", CHECKER_SHA)
        h = module(HERE / "source-checker.py", "unified_extensions_exact_hia_checker")
        ancestor = capture(ancestor_path, ANCESTOR_SHA)
        parent = capture(parent_path, PARENT_SHA)
        donor = capture(donor_path, DONOR_SHA)
        a, p, d = h.functions(ancestor), h.functions(parent), h.functions(donor)
        need((len(a), len(p), len(d)) == (2414, 2537, 2504), "complete three exact source populations")
        locks = json.loads(capture(HERE / "reconstruction-lock.json"))
        protocol = json.loads(capture(HERE / "protocol-table.json"))
        mapping = json.loads(capture(HERE / "function-map.json"))
        need(len(locks["files"]) == 159 and locks["Git_commit"] == "1073b76c683575aaa49c7b6a595fcbfe2f782594",
             "complete frozen reconstruction source manifest")
        repo = Path(source_repository).resolve(strict=True)
        seen = set()
        for entry in locks["files"]:
            relative = entry["path"]
            path = repo / relative
            need(relative not in seen and path.resolve().is_relative_to(repo), "unique bounded reconstruction source")
            seen.add(relative)
            raw = capture(path, entry["sha256"])
            need(len(raw) == entry["bytes"] and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == entry["blob_sha"],
                 "complete immutable Git blob: " + relative)
            if path.suffix == ".py":
                ast.parse(raw)
                compile(raw, str(path), "exec")
        report["source_lock"] = dict(commit=locks["Git_commit"], files=len(seen), full_source_census=locks["files"])
        report["protocol_table"] = protocol
        report["function_map"] = mapping
        report["common_ancestor_inverses"] = {
            "extensions2537": complete_ancestor_inverse(ancestor, parent, h),
            "donor2504": complete_ancestor_inverse(ancestor, donor, h),
        }
        ac = {name for name in a if p[name] != a[name]}
        dc = {name for name in a if d[name] != a[name]}
        conflicts = sorted(name for name in ac & dc if p[name] != d[name])
        need(conflicts == list(CONFLICTS), "all seven complete-body conflicts are explicit")
        need(not (set(p) - set(a)) & (set(d) - set(a)), "no shared added name is silently selected")
        census = {"ancestor2414": router_census(a), "extensions2537": router_census(p), "donor2504": router_census(d)}
        need(all("60024" not in rows for rows in census.values()), "new opcode unassigned in all fixed complete routers")
        report["frozen_router_census"] = census

        # Re-execute all eleven original source composers and retain each output.
        stages, produced, previous = [], {}, Path(ancestor_path).resolve()
        current = repo / "tools/current_runtime"
        for label, package, expected_sha in STAGES:
            original = module(current / package / "compose.py", "unified_fixed_" + package)
            previous_sha = sha(capture(previous))
            if label == "chained_layout":
                raw, proof = original.compose(previous, Path(ancestor_path).resolve(), previous_sha)
            elif label == "clone_autograd":
                raw, proof = original.compose(previous, produced["to_copy"], produced["logical_reduce"], Path(ancestor_path).resolve())
            else:
                raw, proof = original.compose(previous, previous_sha)
            need(sha(raw) == expected_sha and proof["complete_parent_inverse"] is True,
                 "actual unchanged source reconstruction and complete parent inverse: " + label)
            directory = output / "reconstruction" / label
            directory.mkdir(parents=True)
            (directory / "aggregate.hepta").write_bytes(raw)
            (directory / "source-admission.json").write_bytes(json_bytes(proof))
            produced[label] = directory / "aggregate.hepta"
            capture(produced[label], expected_sha)
            capture(directory / "source-admission.json")
            for path, entry in proof.get("inputs", {}).items():
                captured = capture(path)
                need(len(captured) == entry["bytes"] and sha(captured) == entry["sha256"], "whole original composer input identity")
            stages.append(dict(stage=label, source=identity(raw), functions=len(h.functions(raw)), complete_parent_inverse=True))
            previous = produced[label]
        need(capture(previous) == parent, "entire exact2537 parent actually regenerated")
        report["actual_source_reconstruction"] = stages

        layout_names = {n for n in d if n.startswith(OLD_LAYOUT)}
        retain_names = {n for n in d if n.startswith(OLD_RETAIN)}
        ad_names = {n for n in d if n.startswith("f64ad_")}
        math_names = {n for n in d if n.startswith("trans64_2448_")} | {"rankn_trans64_2449_previous_value"}
        need((len(layout_names), len(retain_names), len(ad_names), len(math_names)) == (22, 30, 25, 13),
             "complete old layout, retained, AD and F64-math donor populations")
        need(layout_names | retain_names | ad_names | math_names == set(d) - set(a), "all donor additions classified")
        need(mapping["forward"] == {n: mapped(n) for n in sorted(layout_names | retain_names)}
             and mapping["reverse"] == {mapped(n): n for n in sorted(layout_names | retain_names)}, "full bidirectional52-name map")
        for opcode, expected_names in ((60017, {"stridedlayout60017_response", "stridedretain60018_previous_command"}),
                                       (60018, {"stridedretain60018_response", "command"})):
            actual = {name for name, body in d.items() if ('{"value":%d}' % opcode).encode() in body}
            need(actual == expected_names, "complete exact wire literal census: " + str(opcode))

        work = dict(p)
        changes, aliases = [], []

        def put(name, new, reason, donor_name=None):
            need(list(h.functions(new)) == [name], "whole installed function identity: " + name)
            old = work.get(name)
            need(old != new, "every declared installation changes one complete body: " + name)
            work[name] = new
            changes.append(dict(name=name, reason=reason, donor_function=donor_name,
                                before=None if old is None else identity(old), after=identity(new)))

        def previous(alias, target, donor_alias):
            body = rename(work[target], target, alias)
            old = d[donor_alias]
            transformed = migrate(donor_alias, old)
            aliases.append(dict(alias=alias, target=target, whole_selected_parent=identity(work[target]),
                                selected_alias=identity(body), donor_alias=identity(old),
                                donor_alias_rebound=(body != transformed), complete_header_inverse=True))
            need(rename(body, alias, target) == work[target], "complete selected-parent alias inverse")
            return body

        # Native scalar math and rank-N actions12..15; extension4..6 stay.
        for name in sorted(math_names):
            new = d[name]
            if name == "rankn_trans64_2449_previous_value":
                new = previous(name, "rankn_f64_unary_value", name)
            put(name, new, "complete F64 math donor addition with explicit prior-value alias", name)
        need(rename(d["trans64_2448_previous_unary"], "trans64_2448_previous_unary", "unary") == work["unary"],
             "scalar math complete previous unary is unchanged")
        put("unary", rename(d["f64ad_previous_unary"], "f64ad_previous_unary", "unary"), "whole math unary before AD wrapper", "f64ad_previous_unary")
        union = replace_once(d["rankn_f64_unary_command"], OLD_THREE, NEW_SIX, "F64 action1..6 plus12..15")
        need(replace_once(union, MATH_VALID, LEGACY_VALID, "complete extension command inverse") == p["rankn_f64_unary_command"],
             "all extension command refusal, reserved, lookup and ownership branches unchanged")
        put("rankn_f64_unary_command", union, "explicit union of original complete F64 action predicates", "rankn_f64_unary_command")
        put("rankn_f64_unary_value", d["rankn_f64_unary_value"], "whole math value dispatcher with rounding fallback", "rankn_f64_unary_value")

        # Retained kernels reuse the complete60021 layout implementation.
        retained_aliases = {OLD_RETAIN + suffix: (old_target, mapped(old_target)) for old_target, suffix in RETAIN_WRAPPERS.items()}
        for name in sorted(retain_names):
            target_name = mapped(name)
            new = migrate(name, d[name])
            if name in retained_aliases:
                _, target = retained_aliases[name]
                new = previous(target_name, target, name)
            put(target_name, new, "complete retained namespace/protocol migration or explicit alias inverse", name)

        # Keep every operational validator and retained_row unchanged. Only
        # independent validation copies lose the error-writing accessors.
        readonly_projections = {}
        need(p["retained_row"] == d["retained_row"], "complete shared operational Row accessor")
        for old_name, name in READONLY_HELPERS.items():
            body = rename(migrate(old_name, d[old_name]), mapped(old_name), name)
            edits = readonly_edits(old_name)
            for before_edit, after_edit in edits:
                body = replace_once(body, before_edit, after_edit, "readonly projection: " + name)
            inverse_body = body
            for before_edit, after_edit in reversed(edits):
                inverse_body = replace_once(inverse_body, after_edit, before_edit, "readonly projection inverse: " + name)
            inverse_body = migrate(old_name, rename(inverse_body, name, mapped(old_name)), True)
            need(inverse_body == d[old_name], "complete original readonly projection inverse: " + old_name)
            readonly_projections[name] = dict(original_function=old_name, original=identity(d[old_name]),
                derived=identity(body), complete_function_inverse=True,
                edits=[dict(before=a.decode(), after=b.decode()) for a, b in edits])
            put(name, body, "separate complete readonly validation projection; operational original preserved", old_name)
        for old_target in RETAIN_WRAPPERS:
            name = mapped(old_target)
            donor_name = "f64ad_previous_tensor_row_release" if old_target == "tensor_row_release" else old_target
            old_body = rename(d[donor_name], donor_name, old_target)
            new = migrate(old_target, old_body)
            if old_target in READONLY_WRAPPER_CALLS:
                before_call, after_call = READONLY_WRAPPER_CALLS[old_target]
                new = replace_once(new, call_literal(before_call), call_literal(after_call), "shared readonly validator binding: " + old_target)
            put(name, new, "whole retained wrapper with all original refusal and fallback branches", donor_name)

        # Release falls through AD -> retained60024 -> entire2537 chain.
        ad_aliases = {"f64ad_previous_" + name: name for name in AD_WRAPPERS}
        for name in sorted(ad_names):
            new = d[name]
            if name in ad_aliases:
                new = previous(name, ad_aliases[name], name)
            put(name, new, "whole original F64 AD donor with explicit selected-parent alias", name)
        for name in AD_WRAPPERS:
            put(name, d[name], "complete original F64 AD wrapper; numerical qualification pending", name)

        inherited_changes = [name for name in p if work[name] != p[name]]
        added_names = [name for name in work if name not in p]
        need(set(added_names) == {mapped(n) for n in retain_names} | math_names | ad_names | set(READONLY_HELPERS.values()),
             "complete68 donor additions and five readonly projections; layout22 is reused")
        source = parent
        for name in inherited_changes:
            need(source.count(p[name]) == 1, "one entire inherited function location")
            source = source.replace(p[name], work[name], 1)
        suffix = b"\n" + b"\n".join(work[name] for name in added_names)
        source += suffix
        after = h.functions(source)
        need(after == work, "no hidden or omitted complete functions")
        need(OLD_LAYOUT.encode() not in source and OLD_RETAIN.encode() not in source, "no stale protocol-name references")
        inverse = source[:-len(suffix)]
        for name in reversed(inherited_changes):
            inverse = inverse.replace(work[name], p[name], 1)
        need(inverse == parent, "entire2537 source recovers byte for byte")
        need(h.external(after) == h.external(p) == h.external(d) == h.external(a), "no new external dependency")
        for name in inherited_changes + added_names:
            check_ssa_and_calls(name, after[name], after, h)

        parent_projection = projection(parent, source, h)
        donor_projection = projection(donor, source, h, donor=True)
        readonly = module(current / "rankn_readonly_validation_v1/compose.py", "unified_original_readonly_checker")
        need(readonly.OLD == READONLY_OLD and readonly.NEW == READONLY_NEW, "original readonly patch bytes unchanged")
        contract = json.loads(capture(repo / "tests/common2019_original35_v1/source-contract.json"))
        original_closures = readonly.readonly_closures(after, contract, h)
        extra_roots = ("strided60015_node_valid", *READONLY_HELPERS.values())
        original_allowlist = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
        extra_contract = {"readonly_closures": {n: {"opcodes": original_allowlist} for n in extra_roots}}
        validator_closures = readonly.readonly_closures(after, extra_contract, h)
        # The whole historical descriptor dispatcher is NOT a readonly root in
        # the original contract. Its tb221_chain_leaf path intentionally reports
        # error state through tversion/terror. Keep that exact old writer path;
        # require every new validation branch to be readonly independently.
        descriptor = "u1542_rankn_adview_or_original_descriptor_valid"
        parent_descriptor = closure_records(p, descriptor, original_allowlist, h)
        final_descriptor = closure_records(after, descriptor, original_allowlist, h)
        old_writers = {n for n, row in parent_descriptor.items() if row["outside_readonly_contract"]}
        new_writers = {n for n, row in final_descriptor.items() if row["outside_readonly_contract"]}
        need(old_writers == new_writers == {"putw"}, "only the entire original descriptor error writer remains")
        for name in old_writers:
            need(after[name] == p[name] and final_descriptor[name] == parent_descriptor[name], "complete original descriptor writer unchanged")
        need(after[NEW_RETAIN + "previous_descriptor_valid"] == rename(p[descriptor], descriptor, NEW_RETAIN + "previous_descriptor_valid"),
             "whole parent descriptor dispatcher and its old error-reporting path retained")
        new_descriptor_names = set(final_descriptor) - set(parent_descriptor)
        need(all(not final_descriptor[n]["outside_readonly_contract"] for n in new_descriptor_names), "all newly reachable descriptor helpers meet original readonly allowlist")
        negative_controls = []
        for name, before_edit, after_edit in ((READONLY_HELPERS[OLD_RETAIN + "root_structure"], READONLY_OLD, READONLY_NEW),
                                               (READONLY_HELPERS["retained_row"], ROW_ERROR, ROW_FALSE)):
            unpatched = dict(after)
            unpatched[name] = replace_once(unpatched[name], after_edit, before_edit, "private unpatched readonly control")
            rejected = None
            try:
                readonly.readonly_closures(unpatched, extra_contract, h)
            except ValueError as error:
                rejected = str(error)
            need(rejected is not None, "complete unpatched validator closure independently rejected: " + name)
            negative_controls.append(dict(function=name, unchanged_allowlist_rejected=True, rejection=rejected))
        need(after["tversion"] == p["tversion"] == d["tversion"], "public version accessor unchanged")
        need(after["retained_row"] == p["retained_row"] == d["retained_row"], "operational Row accessor retains original terror9")
        need(after["rankn_readonly_version_at_least"] == p["rankn_readonly_version_at_least"], "complete existing readonly helper reused")
        operational_functions = {}
        for name in sorted(retain_names - set(retained_aliases)):
            need(after[mapped(name)] == migrate(name, d[name]), "entire retained operation including its error paths unchanged: " + name)
            operational_functions[mapped(name)] = dict(original_function=name, original=identity(d[name]),
                current=identity(after[mapped(name)]), complete_protocol_only_inverse=True,
                original_error_reporting_and_commit_calls_unchanged=True)
        report["readonly_validation"] = dict(original_contract_allowlists_unchanged=True,
            original_roots=original_closures, retained_and_shared_validator_roots=validator_closures,
            separate_readonly_projection_functions=readonly_projections,
            shared_wrapper_call_bindings=READONLY_WRAPPER_CALLS,
            unchanged_operational_functions=operational_functions,
            unpatched_private_source_controls=negative_controls,
            descriptor_dispatcher=dict(is_an_original_readonly_contract_root=False,
                complete_parent_closure=parent_descriptor, complete_candidate_closure=final_descriptor,
                original_writer_functions_unchanged=sorted(old_writers), new_helpers_all_readonly=sorted(new_descriptor_names),
                old_error_reporting_branch_preserved=True, whole_descriptor_purity_claimed=False),
            operational_Row_and_Version_error_reporting_accessors_unchanged=True,
            native_bad_Row_Version_handle_and_Owner_boundaries_executed=False)
        final_census = router_census(after)
        need(set(final_census) == {str(v) for v in range(60010, 60025)}, "all original routes and one explicit new route")
        need(final_census["60024"] == ["command"], "unique explicit60024 retained router")
        need(after[NEW_RETAIN + "response"] == migrate(OLD_RETAIN + "response", d[OLD_RETAIN + "response"]),
             "whole original retained response and all status fields except explicit wire opcode")
        report["router_census"] = final_census
        report["complete_parent_projection"] = parent_projection
        report["complete_donor_projection"] = donor_projection
        report["selected_parent_aliases"] = aliases
        report["composition_steps"] = changes
        report["conflicts"] = {name: dict(parent=identity(p[name]), donor=identity(d[name]), combined=identity(after[name]),
            parent_projection=parent_projection["whole_functions"][name],
            donor_projection=donor_projection["whole_functions"][name]) for name in CONFLICTS}
        report.update(status="PASS_SOURCE_ONLY_COMPLETE_PARENT_AND_DONOR_INVERSES",
            source=identity(source), source_sha256=sha(source), source_bytes=len(source), functions=len(after),
            parent=identity(parent), donor=identity(donor), ancestor=identity(ancestor),
            changed_parent_functions=inherited_changes, added_functions=added_names,
            unchanged_parent_functions=len(p) - len(inherited_changes), complete_parent_inverse=True,
            complete_donor_projection_inverse=True, all_seven_conflicts_resolved_explicitly=True,
            f64_actions=[1, 2, 3, 4, 5, 6, 12, 13, 14, 15],
            layout22_reused_with_complete_original_inverse=True,
            original_f64_ad_numerical_failures_remain_open=True,
            no_new_externals=True, all_new_and_changed_SSA_and_direct_calls_checked=True)
        (output / "aggregate.hepta").write_bytes(source)
        for path, expected in inputs.items():
            need(identity(stable(path)) == expected, "every original source input remains unchanged: " + path)
        report["all_complete_inputs_unchanged"] = True
    except BaseException as error:
        report.update(status="FAIL_SOURCE_ONLY_COMPOSITION", error=dict(type=type(error).__name__,
                     message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        report["inputs"] = inputs
        (output / "source-admission.json").write_bytes(json_bytes(report))
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--ancestor", type=Path, required=True)
    parser.add_argument("--source-repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    _, report = compose(args.parent, args.donor, args.ancestor, args.source_repository, args.output)
    print(json.dumps({k: report[k] for k in ("status", "functions", "source_sha256", "source_bytes",
                     "complete_parent_inverse", "complete_donor_projection_inverse", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
