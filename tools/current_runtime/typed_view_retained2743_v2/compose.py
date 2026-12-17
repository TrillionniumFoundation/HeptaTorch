#!/usr/bin/env python3
"""Compose typed view-own retained gradients with whole parent2743 inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
EMITTER_PIN = dict(bytes=14416, sha256="e8d6b1ce79f67fd0a500b6e661aa332245f19a43aaf83a0b77700bb8b84e36ba")
CHECKER_PIN = dict(bytes=9493, sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7")

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:
        raise ValueError(message)

def module(name, path, pin):
    raw = path.read_bytes()
    need(identity(raw) == pin, "whole fixed source module " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(path.read_bytes() == raw, "module source unchanged")
    return result

def compose(parent):
    checker = module("typed_retained_view2748_original_complete_checker", HERE / "basis-source-checker.py", CHECKER_PIN)
    emitter = module("typed_retained_view2748_emitter", HERE / "emit.py", EMITTER_PIN)
    inputs = {}
    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = checker.read(path)
        inputs[str(path)] = identity(raw)
        return raw
    parent_raw = capture(parent)
    need(identity(parent_raw) == dict(bytes=emitter.PARENT_BYTES, sha256=emitter.PARENT_SHA256),
         "complete exact parent2743")
    for name in ("emit.py", "compose.py", "basis-hia-dsl.py",
                 "basis-current2743-functions39.hepta", "basis-current2743-functions39.json",
                 "basis-source-checker.py", *emitter.LAYOUT_BASES):
        capture(HERE / name)
    before = checker.functions(parent_raw)
    need(len(before) == 2743, "complete parent function census")
    kernels, emission = emitter.generate(parent_raw)
    emitted = checker.functions(kernels)
    need(len(emitted) == 5 and b"".join(emitted.values()) == kernels, "whole five-function emission")
    need(not set(before) & set(emitted), "fresh authored functions")
    replacements, aliases, edits = {}, {}, []
    for old_name, suffix in emitter.WRAPPERS.items():
        new_name = emitter.PREFIX + suffix
        old_body = before[old_name]
        alias_name = emitter.PREFIX + "previous_" + old_name
        need(alias_name not in before and alias_name not in emitted, "fresh whole inherited alias")
        alias = checker.once(old_body, ("fn " + old_name + "(").encode(),
                             ("fn " + alias_name + "(").encode())
        need(checker.once(alias, ("fn " + alias_name + "(").encode(),
                          ("fn " + old_name + "(").encode()) == old_body, "whole alias inverse")
        replacement = checker.once(emitted[new_name], ("fn " + new_name + "(").encode(),
                                   ("fn " + old_name + "(").encode())
        need(checker.once(replacement, ("fn " + old_name + "(").encode(),
                          ("fn " + new_name + "(").encode()) == emitted[new_name], "whole wrapper inverse")
        replacements[old_name] = replacement
        aliases[alias_name] = alias
        edits.append(dict(name=old_name, alias=alias_name,
                          original=identity(old_body), replacement=identity(replacement),
                          whole_original_body_preserved=True))
    changed = parent_raw
    for name, body in replacements.items():
        changed = checker.once(changed, before[name], body)
    implemented = {emitter.PREFIX + suffix for suffix in emitter.WRAPPERS.values()}
    helpers = {name: body for name, body in emitted.items() if name not in implemented}
    need(len(helpers) == 1 and len(aliases) == len(replacements) == 4, "exact4/4/1 scope")
    suffix = b"".join(helpers.values()) + b"".join(aliases.values())
    source = changed + suffix
    after = checker.functions(source)
    need(len(after) == 2748 and set(after) == set(before) | set(helpers) | set(aliases),
         "complete exact2748 function census")
    need([name for name in before if before[name] != after[name]] ==
         [name for name in before if name in replacements], "exact four modified original functions")
    need(sum(before[name] == after[name] for name in before) == 2739, "all2739 other whole functions identical")
    recovered = source[:-len(suffix)]
    for name, body in reversed(list(replacements.items())):
        recovered = checker.once(recovered, body, before[name])
    need(recovered == parent_raw, "whole9070666-byte parent recovered exactly")
    need(checker.external(after) == checker.external(before), "no new external function dependency")

    def reachable(name, body):
        checker.check_function(name, body)
        blocks = {}
        current = None
        for line in body.splitlines():
            if line.startswith(b"block "):
                current = line[6:line.index(b"(")]
                blocks[current] = []
            elif line.startswith((b"  jump ", b"  branch ")):
                need(current is not None, "control edge inside block")
                blocks[current].extend(re.findall(rb"([A-Za-z_][A-Za-z0-9_]*)\([^()]*\)", line))
        entry = re.search(rb"entry\(([A-Za-z_][A-Za-z0-9_]*)\)", body)[1]
        seen, pending = set(), [entry]
        while pending:
            block = pending.pop()
            if block in seen:
                continue
            need(block in blocks, "whole target block exists")
            seen.add(block)
            pending.extend(blocks[block])
        need(seen == set(blocks), ("every new native block reachable", name,
                                   sorted(set(blocks) - seen)))
        return len(blocks)

    checked = {**replacements, **helpers, **aliases}
    block_counts = {name: reachable(name, body) for name, body in checked.items()}
    graph = {name: tuple(sorted({m[1].decode() for m in checker.CALL.finditer(body)
                                if m[1].decode() in after})) for name, body in after.items()}
    for name, body in checked.items():
        need(all(m[1].decode() in after for m in checker.CALL.finditer(body)),
             "every new call resolves internally: " + name)
    colors = {}
    for start in graph:
        if colors.get(start) == 2:
            continue
        path, stack = [start], [(start, iter(graph[start]))]
        colors[start] = 1
        while stack:
            name, children = stack[-1]
            target = next(children, None)
            if target is None:
                colors[name] = 2
                stack.pop()
                path.pop()
            elif colors.get(target) == 1:
                raise ValueError(("native call cycle", path[path.index(target):] + [target]))
            elif colors.get(target) != 2:
                colors[target] = 1
                path.append(target)
                stack.append((target, iter(graph[target])))
    need(len(colors) == 2748 and set(colors.values()) == {2}, "whole2748 call graph acyclic")

    readonly_roots = ["typedview2732_view_valid", "typedview2732_view_structure",
                      "typedclone2696_source_valid", "typedview2732_view_selected"]
    forbidden = {"terror", "putw", "put4", "so_uput", "memory_fill", "bump_version",
                 "tensor_row_release", "gradient_unbind", "graph_node_release", "hold_release"}
    readonly = set()
    pending = list(readonly_roots)
    while pending:
        name = pending.pop()
        if name in readonly:
            continue
        need(name not in forbidden, "admission is read-only: " + name)
        readonly.add(name)
        if name in after:
            body = after[name]
            need(not re.search(rb"= (?:memory|store)\.[A-Za-z0-9_.]*store", body),
                 "admission contains no raw memory-store instruction")
            for match in checker.CALL.finditer(body):
                target = match[1].decode()
                need(target not in forbidden, "admission makes no mutating direct call")
                pending.append(target)
    # The existing F32 retain fallback reports error9 via retained_row.
    # It is preserved byte for byte, and was not read-only in exact parent2743.
    # Prove the new selected typed-view path read-only separately, while proving
    # the complete fallback's mutating call paths unchanged, not exempted.
    def mutating_paths(bodies, first):
        pending = [(first, [first])]
        seen, paths = set(), []
        while pending:
            name, path = pending.pop()
            if name in seen:
                continue
            seen.add(name)
            if name in forbidden:
                paths.append(dict(function=name, path=path))
                continue
            if name not in bodies:
                continue
            body = bodies[name]
            if re.search(rb"= (?:memory|store)\.[A-Za-z0-9_.]*store", body):
                paths.append(dict(function=name, path=path, raw_store=True))
            pending.extend((m[1].decode(), path + [m[1].decode()])
                           for m in checker.CALL.finditer(body))
        return paths

    legacy_fallback_paths = {}
    for name in ("stridedretain60025_target_valid", "cloneretain2611_nonleaf_target_valid"):
        inherited = emitter.PREFIX + "previous_" + name
        need([m[1].decode() for m in checker.CALL.finditer(after[name])] ==
             ["typedview2732_view_selected", "typedview2732_view_valid", inherited],
             "new retain dispatcher calls only fixed selector, readonly typed view, and whole old fallback")
        need(not re.search(rb"= (?:memory|store)\.[A-Za-z0-9_.]*store", after[name]),
             "new retain dispatcher contains no raw store")
        old_paths = mutating_paths(before, name)
        new_paths = mutating_paths(after, inherited)
        normalized = []
        for row in new_paths:
            copied = dict(row)
            copied["path"] = [name if value == inherited else value for value in row["path"]]
            normalized.append(copied)
        need(normalized == old_paths, "whole old fallback mutating call paths unchanged")
        legacy_fallback_paths[name] = dict(before=old_paths, after=new_paths,
                                          complete_old_function_inverse=True,
                                          normalized_paths_identical=True,
                                          new_selected_branch_readonly=True)
    unchanged = (
        "typed_autograd217_accumulate", "typed_autograd217_gradient_valid",
        "typed_autograd217_binding_valid", "tvjp216_tensor", "typed_vjp214_tensor",
        "tvjp213_tensor", "typed_vjp215_tensor", "rankn_half_arithmetic_fill",
        "typedclone2696_retained_capture", "typedclone2696_retained_fill",
        "typedclone2696_identity_gradient", "typedclone2696_copy_structure",
        "typedclone2696_core_structure", "typedclone2696_leaf_valid", "typedclone2696_leaf_census",
        "clonemix2670_previous_stridedchain2414_incoming_valid",
        "rankn_clone_ad_make", "rankn_clone_ad_allocate", "graph_collect_since", "graph_node_release",
        "graph_release_edge", "tensor_row_release", "dtype_original_graph_node_release",
        "tb221_graph_node_release_ordered", "rankn_previous_private_tensor",
        "rankn_adview_common_private_base", "to_view_base_release",
        "typedclone2696_backward", "typedclone2696_retained_grad_get",
        "typedclone2696_retained_allocate", "typedclone2696_retained_gradient_structure",
        "stridedretain60025_retain", "stridedretain60025_grad_get", "tb220_clear_grad",
        "retained_enabled", "retained_row", "gradient_unbind",
        "rankn_i64_default_dense", "rankn_to_copy_layout", "rankn_clone_common_layout",
        "rankn_clone_common_reorder", "rankn_clone_common_fill", "rankn_clone_common_store",
    )
    for name in unchanged:
        need(after[name] == before[name], "whole mathematical/lifetime helper unchanged: " + name)
    # Whole call-arity verification includes old aliases and every authored body.
    signatures = {}
    for name, body in after.items():
        row = re.match(rb"fn [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\) -> \(", body)
        need(row is not None, "complete native function signature: " + name)
        signatures[name] = len(row[1].split(b",")) if row[1] else 0
    direct_call_count = 0
    for name, body in checked.items():
        for line in body.splitlines():
            if b" = call(" not in line:
                continue
            call = re.search(rb' = call\(([^()]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}$', line)
            need(call is not None, "whole direct call syntax: " + name)
            target = call[2].decode()
            actual_arity = len(call[1].split(b",")) if call[1] else 0
            need(target in signatures and actual_arity == signatures[target],
                 ("complete direct-call arity", name, target, actual_arity, signatures.get(target)))
            direct_call_count += 1
    for path, pin in inputs.items():
        need(identity(checker.read(path)) == pin, "all complete source inputs unchanged")
    report = dict(
        schema="heptatorch.typed-retained-view2748.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent=identity(parent_raw), source=identity(source),
        parent_source_sha256=identity(parent_raw)["sha256"], source_sha256=identity(source)["sha256"],
        source_bytes=len(source), parent_functions=2743, functions=2748,
        changed_parent_functions=list(replacements), unchanged_parent_functions=2739,
        complete_old_aliases=list(aliases), new_helper_functions=list(helpers),
        complete_parent_inverse=True, whole_original_inverse_bytes=len(recovered),
        original_function_inverses=edits, emission=emission, kernels=identity(kernels),
        new_function_block_counts=block_counts, all_new_blocks_reachable=True,
        whole_native_callgraph_acyclic=True, readonly_closure=sorted(readonly),
        all_new_direct_call_arities_verified=True, new_direct_call_count=direct_call_count,
        selected_typed_admission_readonly=True, legacy_fallback_paths=legacy_fallback_paths,
        legacy_dispatchers_all_paths_readonly=False, inherited_fallback_mutations_unchanged=True,
        retained_view_gradient_source_candidate=True, numerical_qualification_pending=True,
        existing2743_normal144_qualifications_transferred=False,
        preserve_format_math_unchanged=True, public_view_weak_lifetime_pending_actual_reference=True,
        unchanged_mathematical_and_lifetime_functions=list(unchanged),
        new_external_dependencies=False, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, numerical_qualifications_transferred=False,
        old_failed_v1_v2_qualification_transferred=False, inputs=inputs,
    )
    return source, report, kernels, emission

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "python3 -I -S -B required")
    source, report, kernels, emission = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "kernels.hepta").write_bytes(kernels)
    (args.output / "emission.json").write_text(json.dumps(emission, sort_keys=True, indent=2) + "\n")
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key:report[key] for key in (
        "status", "functions", "source_sha256", "complete_parent_inverse",
        "whole_native_callgraph_acyclic", "all_new_blocks_reachable")}, sort_keys=True))

if __name__ == "__main__":
    main()
