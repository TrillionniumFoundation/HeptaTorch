#!/usr/bin/env python3
"""Compose native chain ownership repair with every parent2409 source byte recoverable."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "rankn_triangle_indices_v1/compose.py"
HELPER_SHA256 = "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
PREFIX = "stridedchain2414_"
WRAPPERS = {"stridedchain2409_chain_depth": PREFIX + "chain_depth", "tensor_row_release": PREFIX + "tensor_row_release", "dtype_original_graph_node_release": PREFIX + "graph_node_release", "u1542_rankn_adview_or_original_descriptor_valid": PREFIX + "descriptor_valid"}
ALIASES = {"stridedchain2409_chain_depth": PREFIX + "previous_chain_depth", "tensor_row_release": PREFIX + "previous_tensor_row_release", "dtype_original_graph_node_release": PREFIX + "previous_graph_node_release", "u1542_rankn_adview_or_original_descriptor_valid": PREFIX + "previous_descriptor_valid"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent):
    helper_raw = HELPER.read_bytes()
    if hashlib.sha256(helper_raw).hexdigest() != HELPER_SHA256:
        raise ValueError("whole fixed source verifier")
    h = load(HELPER, "chain2414_complete_source_verifier")
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        value = dict(bytes=len(raw), sha256=h.sha(raw))
        h.need(inputs.setdefault(str(path), value) == value, "whole stable source input")
        return raw

    original = capture(parent)
    capture(HELPER)
    capture(__file__)
    capture(HERE / "emit.py")
    emitter = load(HERE / "emit.py", "chain2414_native_emitter")
    capture(emitter.DSL)
    generated, emission = emitter.generate(original)
    kernels, emission_raw = capture(HERE / "kernels.hepta"), capture(HERE / "emission.json")
    h.need(generated.encode() == kernels and json.loads(emission_raw) == emission,
           "all actual HIA source equals fresh emission and full inherited derivations")
    h.need(emission["parent"] == dict(bytes=len(original), sha256=h.sha(original)),
           "emission parent identity binds every original parent source byte")
    before, authored = h.functions(original), h.functions(kernels)
    h.need(len(before) == emitter.PARENT_FUNCTIONS == 2409 and len(authored) == 5,
           "complete parent2409 and exact five function ownership repair")
    h.need(not set(before) & set(authored) and PREFIX.encode() not in original,
           "all native successor names absent from complete parent")
    h.need(kernels == b"".join(authored.values()), "whole native additions without hidden source")
    source, replacements, aliases = original, {}, {}
    for name, wrapper in WRAPPERS.items():
        fallback = ALIASES[name]
        aliases[fallback] = h.once(before[name], ("fn " + name + "(").encode(), ("fn " + fallback + "(").encode())
        replacements[name] = h.once(authored[wrapper], ("fn " + wrapper + "(").encode(), ("fn " + name + "(").encode())
        h.need(h.once(aliases[fallback], ("fn " + fallback + "(").encode(), ("fn " + name + "(").encode()) == before[name],
               "entire inherited function preserved under an exact alias")
        source = h.once(source, before[name], replacements[name])
    additions = {name:body for name,body in authored.items() if name not in WRAPPERS.values()}
    additions.update(aliases)
    suffix = b"".join(additions.values())
    source += suffix
    after = h.functions(source)
    h.need(len(after) == 2414 and set(after) == set(before) | set(additions), "whole additive2414 function inventory")
    h.need({name for name in before if before[name] != after[name]} == set(WRAPPERS),
           "all2405 other inherited native functions are byte-identical")
    inverse = source[:-len(suffix)]
    for name in reversed(WRAPPERS):
        inverse = h.once(inverse, replacements[name], before[name])
    h.need(inverse == original, "every original parent2409 source byte recovered")
    h.need(h.external(after) == h.external(before), "no new external code or native dependency")
    for name, body in {**additions, **replacements}.items():
        h.check_function(name, body)
        h.need(all(match[1].decode() in after for match in h.CALL.finditer(body)), "every direct native callee bound")
        blocks = re.split(rb"(?=^block )", body, flags=re.M)[1:]
        edges = {}
        for block in blocks:
            label = re.match(rb"block (\w+)\(", block)[1]
            edges[label] = {target for line in block.splitlines() if line.startswith((b"  jump ", b"  branch "))
                            for target in re.findall(rb"(\w+)\([^()]*\)", line)}
        start = re.search(rb"entry\((\w+)\)", body)[1]
        visited, pending = set(), [start]
        while pending:
            label = pending.pop()
            if label not in visited:
                visited.add(label)
                pending.extend(edges[label])
        h.need(visited == set(edges), "every native block reachable")
    dependencies, pending, external = set(), list(additions) + list(replacements), set()
    while pending:
        name = pending.pop()
        for match in h.CALL.finditer(after[name]):
            target = match[1].decode()
            if target not in after:
                h.need(target in h.external(before), "only exact inherited external dependencies")
                external.add(target)
            elif target not in dependencies:
                dependencies.add(target)
                pending.append(target)
    guard_dependencies, guard_pending = set(), ["stridedchain2409_chain_depth"]
    forbidden_guard_calls = set(WRAPPERS) - {"stridedchain2409_chain_depth"}
    forbidden_guard_calls |= {"graph_node_release", "retained_row_release_original"}
    while guard_pending:
        name = guard_pending.pop()
        if name in guard_dependencies:
            continue
        guard_dependencies.add(name)
        h.need(name not in forbidden_guard_calls, "chain validation never calls its destruction wrappers")
        guard_pending.extend(match[1].decode() for match in h.CALL.finditer(after[name])
                             if match[1].decode() in after)
    h.need(after["tb221_graph_node_release_ordered"] == before["tb221_graph_node_release_ordered"],
           "complete existing ordered release body unchanged")
    for path, expected in inputs.items():
        raw = h.read(path)
        h.need(expected == dict(bytes=len(raw), sha256=h.sha(raw)), "all complete source inputs unchanged")
    report = dict(schema="heptatorch.rankn-strided-chained-autograd-fix.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=dict(bytes=len(original), sha256=h.sha(original)), source=dict(bytes=len(source), sha256=h.sha(source)),
        parent_functions=2409, functions=2414, complete_parent_inverse=True,
        changed_parent_functions=list(WRAPPERS), unchanged_parent_functions=2405,
        added_functions=list(additions), complete_alias_inverses=True, emission=emission, inputs=inputs,
        complete_transitive_dependency_identities={name:dict(bytes=len(after[name]), sha256=h.sha(after[name])) for name in sorted(dependencies)},
        unchanged_external_dependencies=sorted(external), new_external_dependencies=[],
        existing_opcodes_preserved=[60015,60016], new_opcodes=[], complete_incoming_graph_edge_census=True,
        no_destruction_recursion_in_chain_validation=True, chain_validation_dependency_names=sorted(guard_dependencies),
        ordered_release_body_unchanged=True, dtype_ids=[0], ranks=[5,64],
        direct_contiguous_leaf_only=False, root_contiguous_leaf=True,
        intermediate_contiguous=True, intermediate_elements_limit=256,
        maximum_view_depth=8, leaf_elements_limit=256, view_elements_limit=4096,
        first_leaf_gradient_obeys_native_layout_contract=True,
        pure_geometry_backward_accepts_shared_version_value_mutation=True,
        chained_ad_views=True, retained_nonleaf_gradient=False,
        overlapping_intermediate_inputs=False, create_graph=False, native_executed=False, torch_executed=False,
        runtime_qualified=False, parent_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status", "functions", "source", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
