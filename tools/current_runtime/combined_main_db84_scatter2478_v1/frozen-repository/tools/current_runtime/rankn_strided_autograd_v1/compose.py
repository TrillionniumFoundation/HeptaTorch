#!/usr/bin/env python3
"""Compose F32 direct-leaf rank-N AsStrided AD over every byte of fixed 2350."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "rankn_triangle_indices_v1/compose.py"
HELPER_SHA256 = "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
PREFIX = "strided60015_"
WRAPPERS = {"private_tensor": PREFIX + "private_tensor",
            "rankn_descriptor_valid": PREFIX + "rankn_descriptor_valid",
            "rankn_adview_common_private_base": PREFIX + "rankn_adview_common_private_base",
            "command": PREFIX + "dispatch"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent):
    helper_raw = HELPER.read_bytes()
    if hashlib.sha256(helper_raw).hexdigest() != HELPER_SHA256:
        raise ValueError("complete fixed source-checking helpers")
    h = load(HELPER, "strided60015_source_helpers")
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        current = dict(bytes=len(raw), sha256=h.sha(raw))
        h.need(inputs.setdefault(str(path), current) == current, "stable complete bound source")
        return raw

    original = capture(parent)
    capture(HELPER)
    capture(__file__)
    capture(HERE / "emit.py")
    emitter = load(HERE / "emit.py", "strided60015_native_emitter")
    generated, emission = emitter.generate(original)
    kernels = capture(HERE / "kernels.hepta")
    emission_raw = capture(HERE / "emission.json")
    h.need(generated.encode() == kernels and json.loads(emission_raw) == emission,
           "whole authored native source equals fresh emission with every inverse")
    before, authored = h.functions(original), h.functions(kernels)
    h.need(len(before) == emitter.PARENT_FUNCTIONS == 2350, "all exact parent functions")
    h.need(not re.search(rb'"value"\s*:\s*60015\b', original), "opcode absent from entire parent")
    h.need(not set(before) & set(authored), "every emitted name is new")
    h.need(kernels == b"".join(authored.values()), "exact whole emitted source inventory")
    aliases, replacements = {}, {}
    source = original
    for name, wrapper in WRAPPERS.items():
        fallback = PREFIX + "previous_" + name
        aliases[fallback] = h.once(before[name], ("fn " + name + "(").encode(), ("fn " + fallback + "(").encode())
        replacements[name] = h.once(authored[wrapper], ("fn " + wrapper + "(").encode(), ("fn " + name + "(").encode())
        h.need(h.once(aliases[fallback], ("fn " + fallback + "(").encode(), ("fn " + name + "(").encode()) == before[name],
               "entire original function alias inverse: " + name)
        source = h.once(source, before[name], replacements[name])
    additions = {name: body for name, body in authored.items() if name not in WRAPPERS.values()}
    additions.update(aliases)
    suffix = b"".join(additions.values())
    source += suffix
    after = h.functions(source)
    h.need(len(after) == len(before) + len(authored) and set(after) == set(before) | set(additions),
           "complete additive successor function census")
    h.need([name for name in before if before[name] != after[name]] == [name for name in before if name in WRAPPERS],
           "all inherited functions outside the four explicit routes are byte-identical")
    inverse = source[:-len(suffix)]
    for name in reversed(WRAPPERS):
        inverse = h.once(inverse, replacements[name], before[name])
    h.need(inverse == original, "all complete 2350 parent source bytes recover")
    h.need(h.external(after) == h.external(before), "no new external native dependency")
    for name, body in {**additions, **replacements}.items():
        h.check_function(name, body)
        h.need(all(match[1].decode() in after for match in h.CALL.finditer(body)), "every native dependency resolves: " + name)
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
        h.need(visited == set(edges), "every emitted/aliased native block reachable: " + name)
    dependencies, pending, external_dependencies = set(), list(additions) + list(replacements), set()
    while pending:
        name = pending.pop()
        for match in h.CALL.finditer(after[name]):
            target = match[1].decode()
            if target not in after:
                h.need(target in h.external(before), "only complete parent external dependencies")
                external_dependencies.add(target)
                continue
            if target not in dependencies:
                dependencies.add(target)
                pending.append(target)
    for path, expected in inputs.items():
        raw = h.read(path)
        h.need(expected == dict(bytes=len(raw), sha256=h.sha(raw)), "complete source input unchanged")
    report = dict(schema="heptatorch.rankn-strided-autograd.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=dict(bytes=len(original), sha256=h.sha(original)), source=dict(bytes=len(source), sha256=h.sha(source)),
        parent_functions=len(before), functions=len(after), complete_parent_inverse=True,
        changed_parent_functions=list(WRAPPERS), unchanged_parent_functions=len(before)-len(WRAPPERS),
        added_functions=list(additions), complete_alias_inverses=True, emission=emission,
        complete_transitive_dependency_identities={name: dict(bytes=len(after[name]), sha256=h.sha(after[name])) for name in sorted(dependencies)},
        inputs=inputs, opcode=60015, opcode_absent_from_complete_parent=True, new_external_dependencies=[],
        unchanged_external_dependencies=sorted(external_dependencies),
        dtype_ids=[0], ranks=[5,64], direct_contiguous_leaf_only=True, leaf_elements_limit=256, view_elements_limit=4096,
        seed="explicit finite contiguous F32 with the complete view shape", actual_graph_edge=True,
        graph_operation=44, gradient_bound_to_native_leaf=True, shared_storage=True, shared_version=True,
        zero_strides=True, positive_overlap=True, empty=True, nonleaf_gradient_retention=False,
        chained_ad_views=False, create_graph=False, native_executed=False, torch_executed=False,
        runtime_qualified=False, parent_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    source, report = compose(options.parent)
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "aggregate.hepta").write_bytes(source)
    (options.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source", "complete_parent_inverse")}))


if __name__ == "__main__":
    main()
