#!/usr/bin/env python3
"""Attach the complete frozen CloneBackward module to the exact layout2484 image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
PARENT = "3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6"
ORIGINAL = "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"
LOGICAL = "c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69"
LAYOUT_ORIGINAL = "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"
CLONE = "38245df6605b374125758681bf2b4280a500fd7b1de347e8dad80028b2296427"
FALLBACKS = {
    "command": "rankn_logical_reduce_previous_command",
    "tensor_row_release": "stridedlayout60021_previous_tensor_row_release",
    "dtype_original_graph_node_release": "stridedlayout60021_previous_graph_node_release",
    "u1542_rankn_adview_or_original_descriptor_valid": "stridedlayout60021_previous_descriptor_valid",
    "strided60015_node_valid": "stridedlayout60021_previous_node_valid",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "entire stable input: " + str(path))
    return raw


def load(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(read(path) == raw, "complete source unchanged during import")
    return module


def compose(parent_path, original_parent_path, logical_parent_path, layout_original_parent_path,
            expected_parent_sha256=PARENT):
    need(expected_parent_sha256 == PARENT, "exact admitted layout2484 parent")
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        pin = identity(raw)
        need(expected is None or pin["sha256"] == expected, "complete input identity: " + str(path))
        need(inputs.setdefault(str(path), pin) == pin, "same complete input throughout admission")
        return raw

    lock = json.loads(capture(HERE / "source-lock.json"))
    for name, expected in lock["frozen_inputs"].items():
        capture(ROOT / name, expected)
    capture(Path(__file__))
    parent = capture(parent_path, PARENT)
    historical = capture(original_parent_path, ORIGINAL)
    logical = capture(logical_parent_path, LOGICAL)
    capture(layout_original_parent_path, LAYOUT_ORIGINAL)
    h = load(CURRENT / "rankn_clone_autograd_v1/compose.py", "composed_clone_original_source_gate")
    standalone, clone_admission = h.compose(original_parent_path, ORIGINAL)
    need(sha(standalone) == CLONE and clone_admission["functions"] == 2477
         and clone_admission["complete_parent_inverse"]
         and h.inverse(standalone, ORIGINAL) == historical,
         "entire unchanged2455-to2477 source derivation and inverse")
    logical_composer = load(CURRENT / "rankn_logical_reduce_v1/compose.py", "composed_clone_logical_source_gate")
    logical_rebuilt, logical_admission = logical_composer.compose(original_parent_path, ORIGINAL)
    need(logical_rebuilt == logical and logical_admission["functions"] == 2462
         and logical_admission["complete_parent_inverse"], "entire unchanged2455-to2462 reconstruction")
    layout_composer = load(CURRENT / "rankn_layout_protocol_v2/compose.py", "composed_clone_layout_source_gate")
    layout_rebuilt, layout_admission = layout_composer.compose(logical_parent_path, layout_original_parent_path, LOGICAL)
    need(layout_rebuilt == parent and layout_admission["functions"] == 2484
         and layout_admission["complete_parent_inverse"]
         and layout_admission["complete_original_kernel_inverse"]
         and layout_admission["complete_fallback_inverses"],
         "entire unchanged historical layout derivation and exact2484 reconstruction")
    for admission in (clone_admission, logical_admission, layout_admission):
        for path, pin in admission["inputs"].items():
            need(identity(capture(path)) == pin, "every original admission input rebound")
    before, original = h.functions(parent), h.functions(historical)
    need(len(before) == 2484 and len(original) == 2455 and set(original) <= set(before),
         "whole selected and historical function inventories")
    changed = {name for name in original if original[name] != before[name]}
    need(changed == set(FALLBACKS), "all five historical parent changes explicitly enumerated")
    changes = {}
    for name, alias in FALLBACKS.items():
        need(alias in before and h.renamed(before[alias], alias, name) == original[name],
             "every changed historical body retained completely: " + name)
        changes[name] = dict(original=identity(original[name]), current=identity(before[name]),
                             retained_original_alias=alias, complete_original_inverse=True)
    kernels, emission, additions, wrappers = h.components()
    need(h.PREFIX.encode() not in parent and not set(additions) & set(before),
         "all clone native symbols remain unused")
    need(not any(re.search(rb'"value"\s*:\s*60020\b', body)
                 for name, body in before.items() if "command" in name or "dispatch" in name),
         "opcode60020 unused in every current parent router")
    dependency_changes = {}
    for name, expected in emission["dependencies"].items():
        need(name in original and sha(original[name]) == expected,
             "every complete original clone dependency still locked")
        if before[name] != original[name]:
            need(name in changes, "changed clone dependency has complete admitted history")
            dependency_changes[name] = changes[name]
    need(set(dependency_changes) == {"command", "dtype_original_graph_node_release",
         "u1542_rankn_adview_or_original_descriptor_valid", "strided60015_node_valid"},
         "exact four changed historical clone dependencies")
    source, previous = parent, []
    for name, body in wrappers.items():
        need(source.count(before[name]) == 1, "one whole selected wrapper body")
        source = source.replace(before[name], body, 1)
        alias = h.PREFIX + "previous_" + name
        retained = h.renamed(before[name], name, alias)
        need(h.renamed(retained, alias, name) == before[name], "entire current-parent fallback inverse")
        previous.append(retained)
    source += b"".join(previous) + b"".join(additions.values())
    after = h.functions(source)
    need(len(after) == 2506 and set(after) == set(before) | set(additions)
         | {h.PREFIX + "previous_" + name for name in wrappers}, "whole additive22 native function inventory")
    need({name for name in before if before[name] != after[name]} == set(wrappers),
         "only the six complete frozen clone wrappers change")
    need(h.inverse(source, PARENT) == parent, "unchanged original inverse restores every2484 byte")
    need(all(after[name] == body for name, body in additions.items()), "all16 new clone functions byte-identical")
    need(all(after[name] == body for name, body in wrappers.items()), "all6 clone wrappers byte-identical")
    external = lambda funcs: set(re.findall(rb'"function":"(\w+)"', b"".join(funcs.values()))) - {n.encode() for n in funcs}
    need(external(after) == external(before), "every added callee resolves without new external dependencies")
    for path, pin in inputs.items():
        need(identity(read(path)) == pin, "all original and composed source inputs remain unchanged")
    report = dict(schema="heptatorch.rankn-clone-composed.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=PARENT, parent_functions=len(before), source_sha256=sha(source), source_bytes=len(source),
        functions=len(after), added_functions=[h.PREFIX + "previous_" + n for n in wrappers] + list(additions),
        changed_parent_functions=list(wrappers), unchanged_parent_functions=len(before)-len(wrappers),
        complete_parent_inverse=True, all_previous_bodies_retained=True, mathematical_kernel_edits=False,
        complete_original_clone_source=identity(standalone), complete_original_clone_source_inverse=True,
        original_dependency_lock_unchanged=True, complete_parent_reconstruction=True,
        historical_parent_source_sha256=ORIGINAL, logical_parent_source_sha256=LOGICAL,
        original_layout_parent_source_sha256=LAYOUT_ORIGINAL, parent_changes_from2455=changes,
        parent_additions_from2455={name:identity(before[name]) for name in sorted(set(before)-set(original))},
        changed_historical_clone_dependencies=dependency_changes, kernels=identity(kernels),
        opcode=60020, graph_operation=17, source_view_validator="stridedchain2409_view_valid",
        source_view_vjp="stridedchain2409_contribution", copy_to_copy=False, copy_as_view_base=False,
        generalized_layout_source_admission=False, original_files_modified=False, inputs=inputs,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        ancestor_qualification_transferred=False, default_runtime_changed=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--original-parent", type=Path, required=True, help="entire exact2455 clone parent")
    parser.add_argument("--logical-parent", type=Path, required=True, help="entire exact2462 logical source")
    parser.add_argument("--layout-original-parent", type=Path, required=True, help="entire original2414 layout parent")
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "original assertions remain enabled")
    source, report = compose(args.parent, args.original_parent, args.logical_parent,
                             args.layout_original_parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key:report[key] for key in ("status", "source_sha256", "functions", "opcode")}))


if __name__ == "__main__":
    main()
