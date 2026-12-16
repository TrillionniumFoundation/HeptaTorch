#!/usr/bin/env python3
"""Compose chained-layout AD at opcode60021 beside the published arg60017 ABI."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "rankn_strided_chained_layout_v1"
HELPER = HERE.parent / "rankn_triangle_indices_v1/compose.py"
PARENT = "c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69"
OLD_PREFIX = b"stridedlayout60017_"
NEW_PREFIX = b"stridedlayout60021_"
OLD_OPCODE = b'{"value":60017}'
NEW_OPCODE = b'{"value":60021}'


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def compose(parent_path, original_parent_path, expected_parent_sha256=PARENT):
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    if hashlib.sha256(HELPER.read_bytes()).hexdigest() != lock["original_inputs"][str(HELPER.relative_to(ROOT))]:
        raise ValueError("complete frozen source checker")
    h = load(HELPER, "layout_protocol_v2_source_checker")
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        pin = identity(raw)
        h.need(expected is None or pin["sha256"] == expected, "complete input identity: " + str(path))
        h.need(inputs.setdefault(str(path), pin) == pin, "stable complete input: " + str(path))
        return raw

    for name, expected in lock["original_inputs"].items():
        capture(ROOT / name, expected)
    capture(HERE / "source-lock.json")
    capture(Path(__file__))
    h.need(re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256) is not None,
           "explicit complete selected parent identity")
    parent = capture(parent_path, expected_parent_sha256)
    historical = capture(original_parent_path, lock["original_parent_sha256"])
    before, original_functions = h.functions(parent), h.functions(historical)
    h.need(len(original_functions) == 2414, "whole original2414 function census")
    h.need(NEW_PREFIX not in parent and OLD_PREFIX not in parent,
           "neither conflicting chained-layout namespace is already composed")
    h.need(not any(re.search(rb'"value"\s*:\s*60021\b', body)
                   for name, body in before.items() if "command" in name or "dispatch" in name),
           "opcode60021 unassigned throughout the complete parent routers")
    original_composer = load(ORIGINAL / "compose.py", "layout_protocol_v2_original_composer")
    original_source, original_admission = original_composer.compose(original_parent_path)
    h.need(original_admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
           and original_admission["complete_parent_inverse"] and original_admission["functions"] == 2436,
           "original full2414-to2436 composition and native source predicates")
    for path, pin in original_admission["inputs"].items():
        h.need(identity(capture(path)) == pin, "all original composition inputs rebound")
    original_emitter = load(ORIGINAL / "emit.py", "layout_protocol_v2_original_emitter")
    kernels = capture(ORIGINAL / "kernels.hepta")
    authored = h.functions(kernels)
    h.need(len(authored) == 22 and kernels == b"".join(authored.values()),
           "complete original22 native functions and no hidden bytes")
    opcode_functions = {name for name, body in authored.items() if OLD_OPCODE in body}
    h.need(opcode_functions == {"stridedlayout60017_response", "stridedlayout60017_dispatch"}
           and kernels.count(OLD_OPCODE) == 2 and NEW_PREFIX not in kernels and NEW_OPCODE not in kernels,
           "only the response tag and outer route select the original wire opcode")
    migrated = kernels.replace(OLD_PREFIX, NEW_PREFIX).replace(OLD_OPCODE, NEW_OPCODE)
    h.need(migrated.replace(NEW_OPCODE, OLD_OPCODE).replace(NEW_PREFIX, OLD_PREFIX) == kernels,
           "every original kernel byte restored after namespace and two wire constants")
    renamed = h.functions(migrated)
    h.need(len(renamed) == 22 and not set(renamed) & set(before), "all new native symbols are disjoint")
    replacements, aliases, wrapper_names = {}, {}, set()
    source = parent
    for name, old_wrapper in original_emitter.WRAPPERS.items():
        wrapper = old_wrapper.replace(OLD_PREFIX.decode(), NEW_PREFIX.decode())
        alias = original_emitter.ALIASES[name].replace(OLD_PREFIX.decode(), NEW_PREFIX.decode())
        h.need(name in before and alias not in before and alias not in renamed,
               "existing wrapped function and unused exact fallback")
        wrapper_names.add(wrapper)
        replacements[name] = h.once(renamed[wrapper], ("fn " + wrapper + "(").encode(),
                                    ("fn " + name + "(").encode())
        aliases[alias] = h.once(before[name], ("fn " + name + "(").encode(), ("fn " + alias + "(").encode())
        h.need(h.once(aliases[alias], ("fn " + alias + "(").encode(), ("fn " + name + "(").encode())
               == before[name], "whole selected-parent fallback inverse")
        source = h.once(source, before[name], replacements[name])
    additions = {name: body for name, body in renamed.items() if name not in wrapper_names}
    additions.update(aliases)
    tail = b"".join(additions.values())
    source += tail
    after = h.functions(source)
    h.need(len(after) == len(before) + 22 and set(after) == set(before) | set(additions),
           "complete additive22 function population")
    changed = {name for name in before if before[name] != after[name]}
    h.need(changed == set(original_emitter.WRAPPERS), "only the five original wrapper targets change")
    inverse = source[:-len(tail)]
    for name in reversed(original_emitter.WRAPPERS):
        inverse = h.once(inverse, replacements[name], before[name])
    h.need(inverse == parent, "every selected parent source byte recovered")
    h.need(h.external(after) == h.external(before), "no new external native dependency")
    for name, body in {**additions, **replacements}.items():
        h.check_function(name, body)
        h.need(all(match[1].decode() in after for match in h.CALL.finditer(body)),
               "every direct native callee resolves: " + name)
    for name in before:
        if name.startswith(("rankn_arg_reduce_", "rankn_to_copy_", "rankn_logical_reduce_")):
            h.need(after[name] == before[name], "published60017/60018/60019 function unchanged: " + name)
    dependencies, pending = set(), list(additions) + list(replacements)
    while pending:
        name = pending.pop()
        if name in dependencies:
            continue
        dependencies.add(name)
        pending.extend(match[1].decode() for match in h.CALL.finditer(after[name]) if match[1].decode() in after)
    changed_historical_dependencies = {
        name: {"original2414": identity(original_functions[name]), "selected_parent": identity(before[name])}
        for name in sorted(dependencies & original_functions.keys() & before.keys())
        if original_functions[name] != before[name]
    }
    for path, pin in inputs.items():
        h.need(identity(h.read(path)) == pin, "every complete bound input unchanged")
    report = {
        "schema": "heptatorch.rankn-layout-protocol.source.v2", "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "parent_source_sha256": h.sha(parent), "source_sha256": h.sha(source), "source_bytes": len(source),
        "parent_functions": len(before), "functions": len(after), "added_functions": list(additions),
        "changed_parent_functions": sorted(changed), "unchanged_parent_functions": len(before) - len(changed),
        "complete_parent_inverse": True, "complete_original_kernel_inverse": True,
        "complete_fallback_inverses": True, "original_kernels": identity(kernels), "migrated_kernels": identity(migrated),
        "original_standalone_source": identity(original_source), "original_standalone_opcode": 60017,
        "opcode": 60021, "protocol_version": 1, "wire_constant_replacements": 2,
        "symbol_prefix_before": OLD_PREFIX.decode(), "symbol_prefix_after": NEW_PREFIX.decode(),
        "mathematical_kernel_edits": False, "published_argmin_argmax_60017_preserved": True,
        "copied_original_source_admission": original_admission,
        "changed_historical_dependencies": changed_historical_dependencies,
        "complete_transitive_dependencies": {name: identity(after[name]) for name in sorted(dependencies)},
        "inputs": inputs, "native_executed": False, "torch_executed": False,
        "runtime_qualified": False, "ancestor_qualification_transferred": False,
        "default_runtime_changed": False, "full_pytorch_rewrite_complete": False,
    }
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--original-parent", type=Path, required=True, help="entire exact2414 source")
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        parser.error("assertions must remain enabled")
    source, report = compose(args.parent, args.original_parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions", "opcode")}, sort_keys=True))


if __name__ == "__main__":
    main()
