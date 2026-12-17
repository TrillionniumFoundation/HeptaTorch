#!/usr/bin/env python3
"""Transplant exact typed direct-view support into the complete common2765 HIA.

The old typed-view component and all current parent bodies have complete byte
inverses. This composer establishes source admission only. Numerical and native
build qualification require execution of the resulting image.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PINS = {
    "parent2765": {"bytes": 9054234, "sha256": "500767f842d772ca4e4870e3ad63983d6c3a0ebba3259ab8abcb204df8fcee44"},
    "ancestor2732": {"bytes": 9043306, "sha256": "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"},
    "view2743": {"bytes": 9070666, "sha256": "f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6"},
}
CHECKER_PIN = {"bytes": 9493, "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"}
FUNCTIONS = 2776
PREFIX = "typedview2765_"
OLD_PREFIX = "typedview2732_"
TARGETS = {
    "typedclone2696_source_valid": "typedclone2711_source_valid",
    "typedclone2696_backward": "typedclone2711_backward",
    "u1542_rankn_adview_view_valid": "u1542_rankn_adview_view_valid",
    "rankn_descriptor_valid": "rankn_descriptor_valid",
    "u1542_rankn_adview_or_original_descriptor_valid": "u1542_rankn_adview_or_original_descriptor_valid",
    "private_tensor": "private_tensor",
    "clonelifetime2667_gc_tensor_row_release": "tensor_row_release",
    "stridedretain60025_target_valid": "stridedretain60025_target_valid",
}
HELPERS = ("view_valid", "view_selected", "view_structure")
# Full function tokens keep the common incoming-census name from matching a
# substring within its older alias. Every applied edit is counted and inverted.
RULES = (
    (b"typedclone2696_", b"typedclone2711_", "existing typed clone component namespace"),
    (b"typedview2732_", b"typedview2765_", "fresh direct-view component namespace"),
    (b"typedclone2711_previous_clonelifetime2667_gc_tensor_row_release",
     b"typedclone2711_previous_tensor_row_release", "complete current typed collector fallback"),
    (b"typedview2765_previous_clonelifetime2667_gc_tensor_row_release",
     b"typedview2765_previous_tensor_row_release", "complete current direct-view collector fallback"),
    (b'{"function":"clonemix2670_previous_stridedchain2414_incoming_valid"}',
     b'{"function":"stridedchain2414_incoming_valid"}', "byte-identical complete incoming census"),
    (b"fn clonelifetime2667_gc_tensor_row_release(", b"fn tensor_row_release(",
     "current complete destructor entry point"),
)
LOW_RANK = (
    "typedclone2711_header", "typedclone2711_clone_selected",
    "typed_autograd217_gradient_valid", "typed_autograd217_shape_equal",
    *("typedinline2757_" + suffix for suffix in (
        "previous_header", "header", "previous_clone_selected", "clone_selected",
        "previous_gradient_valid", "gradient_valid", "previous_shape_equal", "shape_equal")),
)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def rename(body, old, new):
    before, after = ("fn " + old + "(").encode(), ("fn " + new + "(").encode()
    need(body.startswith(before) and body.count(before) == 1 and after not in body,
         "one complete declaration rename: " + old)
    return body.replace(before, after, 1)


def adapt(body, label):
    result, edits = body, []
    for before, after, reason in RULES:
        count = result.count(before)
        if not count:
            continue
        need(after not in result, "unambiguous counted component edit: " + label)
        result = result.replace(before, after)
        edits.append({"before": before.decode(), "after": after.decode(),
                      "count": count, "reason": reason})
    recovered = reverse_adaptation(result, edits)
    need(recovered == body, "complete adapted donor function inverse: " + label)
    return result, edits


def reverse_adaptation(body, edits):
    for row in reversed(edits):
        before, after = row["before"].encode(), row["after"].encode()
        need(body.count(after) == row["count"], "exact component inverse occurrence count")
        body = body.replace(after, before)
    return body


def graph(checker, bodies):
    edges = {name: {m[1].decode() for m in checker.CALL.finditer(body)} & bodies.keys()
             for name, body in bodies.items()}
    colors = {}
    for start in edges:
        if colors.get(start) == 2:
            continue
        path, stack = [start], [(start, iter(sorted(edges[start])))]
        colors[start] = 1
        while stack:
            name, targets = stack[-1]
            target = next(targets, None)
            if target is None:
                colors[name] = 2
                stack.pop()
                path.pop()
            elif colors.get(target) == 1:
                raise ValueError(("native call cycle", path[path.index(target):] + [target]))
            elif colors.get(target) != 2:
                colors[target] = 1
                path.append(target)
                stack.append((target, iter(sorted(edges[target]))))
    need(len(colors) == len(bodies) and set(colors.values()) == {2}, "complete native DAG")
    return sum(len(row) for row in edges.values())


def validate_new_function(checker, name, body, signatures):
    checker.check_function(name, body)
    blocks = {}
    current = None
    for line in body.splitlines():
        if line.startswith(b"block "):
            current = line[6:line.index(b"(")]
            blocks[current] = []
        elif line.startswith((b"  jump ", b"  branch ")):
            need(current is not None, "branch inside a block")
            blocks[current].extend(re.findall(rb"([A-Za-z_][A-Za-z0-9_]*)\([^()]*\)", line))
        if b" = call(" in line:
            match = re.fullmatch(rb'  (.+) = call\(([^()]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', line)
            need(match is not None, "complete new direct-call syntax: " + name)
            target = match[3].decode()
            need(target in signatures, "new call resolves internally: " + name + " -> " + target)
            count = lambda row: len(row.split(b",")) if row else 0
            need((count(match[2]), count(match[1])) == signatures[target],
                 "complete direct-call argument/result arity: " + name + " -> " + target)
    entry = re.search(rb"entry\(([A-Za-z_][A-Za-z0-9_]*)\)", body)[1]
    seen, pending = set(), [entry]
    while pending:
        target = pending.pop()
        if target in seen:
            continue
        need(target in blocks, "all reachable block targets declared")
        seen.add(target)
        pending.extend(blocks[target])
    need(seen == set(blocks), "every modified or added block reachable: " + name)
    return len(blocks)


def compose(parent, ancestor, view):
    checker_path = HERE / "basis-source-checker.py"
    checker_raw = checker_path.read_bytes()
    need(identity(checker_raw) == CHECKER_PIN, "entire frozen original source checker")
    spec = importlib.util.spec_from_file_location("typedview2776_frozen_source_checker", checker_path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = checker.read(path)
        inputs[str(path)] = identity(raw)
        return raw

    raw_inputs = {"parent2765": capture(parent), "ancestor2732": capture(ancestor), "view2743": capture(view)}
    for name, raw in raw_inputs.items():
        need(identity(raw) == PINS[name], "complete fixed source input: " + name)
    capture(checker_path)
    capture(Path(__file__).resolve())
    parent_raw, ancestor_raw, view_raw = (raw_inputs[k] for k in ("parent2765", "ancestor2732", "view2743"))
    before, donor, donor_view = map(checker.functions, (parent_raw, ancestor_raw, view_raw))
    need((len(before), len(donor), len(donor_view)) == (2765, 2732, 2743), "complete input function censuses")
    need(PREFIX.encode() not in parent_raw and b"typedclone2696_" not in parent_raw,
         "fresh target namespace and existing common typed component")
    donor_added = {name: body for name, body in donor_view.items() if name not in donor}
    old_helpers = {OLD_PREFIX + suffix for suffix in HELPERS}
    old_aliases = {OLD_PREFIX + "previous_" + name for name in TARGETS}
    need(set(donor_added) == old_helpers | old_aliases and len(donor_added) == 11,
         "exact three original view helpers and eight full original aliases")
    need({name for name in donor if donor[name] != donor_view[name]} == set(TARGETS),
         "exact eight modified original view component bodies")
    suffix = b"".join(donor_added.values())
    need(view_raw.endswith(suffix), "exact complete appended donor component bytes")
    inverse_view = view_raw[:-len(suffix)]
    for name in reversed(TARGETS):
        alias = OLD_PREFIX + "previous_" + name
        need(rename(donor_view[alias], alias, name) == donor[name],
             "complete original donor alias inverse: " + name)
        inverse_view = checker.once(inverse_view, donor_view[name], donor[name])
    need(inverse_view == ancestor_raw, "entire 9043306-byte common component ancestor recovered")
    need(checker.external(donor) == checker.external(donor_view), "original view adds no external dependency")
    graph(checker, donor_view)

    incoming_old = "clonemix2670_previous_stridedchain2414_incoming_valid"
    incoming_current = "stridedchain2414_incoming_valid"
    need(incoming_old not in before, "old branch census alias absent in current parent")
    need(rename(donor[incoming_old], incoming_old, incoming_current) == before[incoming_current],
         "entire existing current incoming census equals the original donor census")
    census_proof = {"donor_name": incoming_old, "current_name": incoming_current,
                    "donor": identity(donor[incoming_old]), "current": identity(before[incoming_current]),
                    "complete_declaration_only_inverse": True}

    replacements, adaptations, matched_ancestors = {}, {}, {}
    for old, target in TARGETS.items():
        mapped_old, old_edits = adapt(donor[old], old)
        need(mapped_old == before[target], "entire common component ancestor body equals current parent: " + target)
        mapped, edits = adapt(donor_view[old], old)
        need(list(checker.functions(mapped)) == [target], "complete transplanted function declaration")
        replacements[target] = mapped
        adaptations[target] = {"from": old, "donor": identity(donor_view[old]),
                               "transplanted": identity(mapped), "edits": edits,
                               "complete_donor_body_inverse": True}
        matched_ancestors[target] = {"from": old, "donor_original": identity(donor[old]),
                                     "current_original": identity(before[target]),
                                     "edits": old_edits, "entire_mapped_old_body_equal": True}

    added, added_adaptations = {}, {}
    for name, body in donor_added.items():
        mapped, edits = adapt(body, name)
        mapped_functions = checker.functions(mapped)
        need(len(mapped_functions) == 1, "one complete additional native function")
        target = next(iter(mapped_functions))
        need(target not in before and target not in added, "fresh unique native function: " + target)
        added[target] = mapped
        added_adaptations[target] = {"from": name, "donor": identity(body),
                                     "transplanted": identity(mapped), "edits": edits,
                                     "complete_donor_body_inverse": True}
    need(len(replacements) == 8 and len(added) == 11, "exact eight replacements and eleven additions")
    for target in TARGETS.values():
        alias = PREFIX + "previous_" + target
        need(alias in added and rename(added[alias], alias, target) == before[target],
             "entire current parent body preserved under alias: " + target)

    changed = parent_raw
    for name, body in replacements.items():
        changed = checker.once(changed, before[name], body)
    added_suffix = b"".join(added.values())
    source = changed + added_suffix
    after = checker.functions(source)
    need(len(after) == FUNCTIONS and set(after) == set(before) | set(added), "complete exact2776 population")
    need({name for name in before if before[name] != after[name]} == set(replacements),
         "all2757 other parent functions remain byte-identical")
    inverse_parent = source[:-len(added_suffix)]
    for target, replacement in reversed(list(replacements.items())):
        alias = PREFIX + "previous_" + target
        restored = rename(after[alias], alias, target)
        inverse_parent = checker.once(inverse_parent, replacement, restored)
    need(inverse_parent == parent_raw, "entire9054234-byte parent2765 source inverse including nonfunction bytes")

    reconstructed_view = ancestor_raw
    for target, row in adaptations.items():
        recovered = reverse_adaptation(after[target], row["edits"])
        need(recovered == donor_view[row["from"]], "whole donor replacement recovered from actual successor")
        reconstructed_view = checker.once(reconstructed_view, donor[row["from"]], recovered)
    reconstructed_view += b"".join(reverse_adaptation(after[name], row["edits"])
                                  for name, row in added_adaptations.items())
    need(reconstructed_view == view_raw, "entire9070666-byte view2743 donor reconstructed from successor")
    need(checker.external(after) == checker.external(before), "unchanged external native dependencies")
    edge_count = graph(checker, after)
    signatures = {}
    for name, body in after.items():
        m = re.match(rb"^fn [^(]+\(([^)]*)\) -> \(([^)]*)\)", body)
        need(m is not None, "whole native function ABI: " + name)
        signatures[name] = tuple(len(row.split(b",")) if row else 0 for row in m.groups())
    blocks = {name: validate_new_function(checker, name, body, signatures)
              for name, body in {**replacements, **added}.items()}

    forbidden = {"terror", "putw", "put4", "so_uput", "memory_fill", "bump_version",
                 "tensor_row_release", "gradient_unbind", "graph_node_release", "hold_release"}
    pending = [PREFIX + "view_valid", PREFIX + "view_structure", "typedclone2711_source_valid"]
    readonly = set()
    while pending:
        name = pending.pop()
        if name in readonly:
            continue
        need(name not in forbidden, "view admission makes no mutating call: " + name)
        readonly.add(name)
        if name in after:
            body = after[name]
            need(not re.search(rb"= (?:memory|store)\.[A-Za-z0-9_.]*store", body),
                 "view admission has no raw store")
            pending.extend(m[1].decode() for m in checker.CALL.finditer(body))

    gcd = sorted(name for name in before if name.startswith("rankn_i64_gcd_lcm_"))
    need(len(gcd) == 8, "all eight complete native I64 gcd/lcm functions")
    protected = [*LOW_RANK, *gcd, "command", "f64ad_seed"]
    preserved = {}
    for name in protected:
        need(name not in replacements and after[name] == before[name], "protected current implementation unchanged: " + name)
        preserved[name] = identity(after[name])
    for path, wanted in inputs.items():
        need(identity(checker.read(path)) == wanted, "complete source input unchanged: " + path)
    report = {
        "schema": "heptatorch.typed-view-common2776.source.v1",
        "status": "PASS_COMPLETE_2765_AND_2743_SOURCE_INVERSES_ONLY",
        "parent": identity(parent_raw), "ancestor": identity(ancestor_raw), "donor": identity(view_raw),
        "source": identity(source), "source_sha256": identity(source)["sha256"], "source_bytes": len(source),
        "parent_functions": 2765, "component_ancestor_functions": 2732, "component_donor_functions": 2743,
        "functions": FUNCTIONS, "changed_parent_functions": list(replacements),
        "added_functions": list(added), "unchanged_parent_functions": 2757,
        "whole_parent_source_inverse": True, "whole_parent_source_inverse_bytes": len(inverse_parent),
        "whole_view_donor_source_inverse": True, "whole_view_donor_source_inverse_bytes": len(reconstructed_view),
        "whole_component_ancestor_source_inverse": True, "whole_component_ancestor_source_inverse_bytes": len(inverse_view),
        "complete_mapped_common_ancestor_bodies": matched_ancestors,
        "replacement_body_derivations": adaptations, "added_body_derivations": added_adaptations,
        "complete_existing_incoming_census_mapping": census_proof,
        "collector_mapping": {"donor": "clonelifetime2667_gc_tensor_row_release", "current": "tensor_row_release",
                              "complete_current_fallback_alias": PREFIX + "previous_tensor_row_release"},
        "protected_low_rank_GCD_F64_and_command_bodies": preserved,
        "all_four_low_rank_clone_fixes_and_eight_helpers_unchanged": True,
        "all_eight_I64_GCD_LCM_functions_and_dispatcher_unchanged": True,
        "F64_seed_function_unchanged": True, "all_new_blocks_reachable": True,
        "new_function_block_counts": blocks, "all_new_direct_call_arities_checked": True,
        "whole_native_callgraph_acyclic": True, "native_call_edges": edge_count,
        "readonly_view_admission_closure": sorted(readonly), "new_external_dependencies": False,
        "new_opcodes": False, "new_descriptor_fields": False,
        "new_view_scope": {"dtype_ids": [5, 6], "rank_min": 5, "rank_max": 64,
                           "leaf_element_limit": 256, "view_element_limit": 4096,
                           "direct_contiguous_leaf_to_view_to_clone": True, "clone_chain": True,
                           "retained_clone_gradient": True, "retained_view_gradient": False,
                           "view_of_clone": False, "low_rank_view_support": False},
        "native_compiled": False, "native_executed": False, "Torch_executed": False,
        "runtime_qualified": False, "numerical_qualifications_transferred": False,
        "full_pytorch_rewrite_complete": False, "inputs": inputs,
    }
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True, help="exact complete2765 source")
    parser.add_argument("--ancestor", type=Path, required=True, help="exact typed2732 component ancestor")
    parser.add_argument("--view", type=Path, required=True, help="exact typed direct-view2743 donor source")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "python -I -S -B required")
    source, report = compose(args.parent, args.ancestor, args.view)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source", "whole_parent_source_inverse",
                                                  "whole_view_donor_source_inverse", "whole_native_callgraph_acyclic")}))


if __name__ == "__main__":
    main()
