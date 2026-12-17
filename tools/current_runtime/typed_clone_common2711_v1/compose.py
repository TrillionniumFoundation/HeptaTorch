#!/usr/bin/env python3
"""Combine exact common2711 with genuine typed CloneBackward HIA kernels.

The complete common2711 functions remain available under exact inverse aliases.
Half/BFloat16 contiguous rank 5..64 clone chains reuse the independent typed2732
kernels. F32 overlap and existing command routing retain their complete bodies.
This composer checks source identity and call structure; native tests are required.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT_SHA256 = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
DONOR_SHA256 = "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"
PARENT_FUNCTIONS = 2711
DONOR_FUNCTIONS = 2732
SUCCESSOR_FUNCTIONS = 2748
OLD = "typedclone2696_"
PREFIX = "typedclone2711_"
FUNCTION = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(r'"function":"([^"]+)"')
WRAPPERS = dict((name, PREFIX + suffix) for name, suffix in (
    ("rankn_clone_ad_source_valid", "source_dispatch"),
    ("rankn_clone_ad_copy_valid", "copy_dispatch"),
    ("rankn_clone_ad_node_valid", "node_dispatch"),
    ("rankn_clone_ad_allocate_admit", "allocate_dispatch"),
    ("rankn_clone_ad_backward", "backward_dispatch"),
    ("rankn_clone_ad_command", "command_dispatch"),
    ("u1542_rankn_adview_base_valid", "base_dispatch"),
    ("tensor_row_release", "collector_dispatch"),
    ("cloneretain2611_clone_target_valid", "f32_retained_dispatch"),
    ("private_tensor", "private_dispatch"),
    ("rankn_descriptor_valid", "descriptor_dispatch"),
    ("u1542_rankn_adview_or_original_descriptor_valid", "release_descriptor_dispatch"),
    ("stridedretain60025_target_valid", "retained_target_dispatch"),
    ("stridedretain60025_retain", "retained_enable_dispatch"),
    ("stridedretain60025_grad_get", "retained_get_dispatch"),
))
ALIASES = {name: PREFIX + "previous_" + name for name in WRAPPERS}


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(source, count):
    matches = list(FUNCTION.finditer(source))
    result = {m[1]: m[0] for m in matches}
    need(len(matches) == len(result) == count, ("complete function census", len(matches), count))
    return result


def rename(body, before, after):
    old = "fn " + before + "("
    new = "fn " + after + "("
    need(body.count(old) == 1 and new not in body, ("exact declaration", before, after))
    return body.replace(old, new)


def replace(body, before, after, count=1):
    need(before != after and body.count(before) == count and after not in body,
         ("exact source edit", before, body.count(before), count))
    return body.replace(before, after)


def call(before, after):
    return ('"function":"' + before + '"', '"function":"' + after + '"')


def acyclic(all_functions):
    edges = {name: set(CALL.findall(body)) & all_functions.keys()
             for name, body in all_functions.items()}
    state, stack = {}, []
    def visit(name):
        mark = state.get(name, 0)
        need(mark != 1, ("native call cycle", stack + [name]))
        if mark == 2:
            return
        state[name] = 1
        stack.append(name)
        for child in sorted(edges[name]):
            visit(child)
        stack.pop()
        state[name] = 2
    for name in sorted(edges):
        visit(name)
    return sum(map(len, edges.values()))


def compose(parent_raw, donor_raw):
    need(identity(parent_raw)["sha256"] == PARENT_SHA256, "entire exact common2711 parent")
    need(identity(donor_raw)["sha256"] == DONOR_SHA256, "entire exact typed2732 donor")
    parent, donor = parent_raw.decode(), donor_raw.decode()
    original = functions(parent, PARENT_FUNCTIONS)
    donor_functions = functions(donor, DONOR_FUNCTIONS)
    need(PREFIX not in parent and OLD not in parent, "fresh typed clone namespace")
    authored = {name: body for name, body in donor_functions.items()
                if name.startswith(OLD) and not name.startswith(OLD + "previous_")}
    need(len(authored) == 21, "all 21 separately named typed donor helpers")
    # The donor composer places its 15 authored dispatcher bodies under the
    # original function names, and appends exact old-body aliases. Recover the
    # dispatcher declarations as well as the 21 separately named helpers.
    for target, helper in WRAPPERS.items():
        donor_target = ("clonelifetime2667_gc_tensor_row_release"
                        if target == "tensor_row_release" else target)
        donor_helper = helper.replace(PREFIX, OLD)
        need(donor_helper not in authored, "unique recovered typed dispatcher")
        authored[donor_helper] = rename(donor_functions[donor_target], donor_target, donor_helper)
    need(len(authored) == 36, "complete 36 independent typed donor functions")
    bodies = {name.replace(OLD, PREFIX): body.replace(OLD, PREFIX)
              for name, body in authored.items()}
    edits = []

    def edit(name, before, after, count=1):
        bodies[name] = replace(bodies[name], before, after, count)
        edits.append({"function": name, "before": before, "after": after, "count": count})

    # common2711 collects through tensor_row_release itself. Preserve that
    # complete implementation after the narrow typed private-clone admission.
    edit(PREFIX + "collector_dispatch",
         *call(PREFIX + "previous_clonelifetime2667_gc_tensor_row_release",
               ALIASES["tensor_row_release"]))

    # Keep common2711 overlap-aware leaf lookup and gradient publication.
    command_name = PREFIX + "command_dispatch"
    bodies[command_name] = rename(original["rankn_clone_ad_command"],
                                  "rankn_clone_ad_command", command_name)
    edit(command_name, *call("cloneoverlap_leaf_actions_valid", PREFIX + "command_leaf_valid"))
    edit(command_name, *call("cloneoverlap_grad_get", PREFIX + "command_grad_get"))
    edit(PREFIX + "command_leaf_valid",
         *call("strided60015_leaf_valid", "cloneoverlap_leaf_actions_valid"))
    edit(PREFIX + "command_grad_get",
         *call("strided60015_grad_get", "cloneoverlap_grad_get"))

    # The F32 retained target keeps its exact common2711 scope and validation.
    edit(PREFIX + "f32_retained_dispatch",
         *call(PREFIX + "previous_rankn_clone_ad_copy_valid",
               ALIASES["cloneretain2611_clone_target_valid"]))

    # Retain enabling has a narrower original F32 predicate than general clone
    # commands. Add typed leaves while preserving that original F32 predicate.
    retained_leaf = PREFIX + "retained_leaf_valid"
    bodies[retained_leaf] = rename(bodies[PREFIX + "command_leaf_valid"],
                                  PREFIX + "command_leaf_valid", retained_leaf)
    edit(retained_leaf, *call("cloneoverlap_leaf_actions_valid", "retainedlayout_leaf_valid"))
    retained_name = PREFIX + "retained_enable_dispatch"
    bodies[retained_name] = rename(original["stridedretain60025_retain"],
                                   "stridedretain60025_retain", retained_name)
    edit(retained_name, *call("retainedlayout_leaf_valid", retained_leaf))
    need(len(bodies) == 37 and set(WRAPPERS.values()) <= bodies.keys(),
         "complete 37 authored and adapted typed functions")

    aliases = {ALIASES[name]: rename(original[name], name, ALIASES[name])
               for name in WRAPPERS}
    replacements = {name: rename(bodies[helper], helper, name)
                    for name, helper in WRAPPERS.items()}
    wrapper_helpers = set(WRAPPERS.values())
    additional = {name: body for name, body in bodies.items() if name not in wrapper_helpers}
    need(len(additional) == 22 and len(aliases) == 15, "complete added helper and alias census")
    output = FUNCTION.sub(lambda match: replacements.get(match[1], match[0]), parent)
    output += "".join(additional.values()) + "".join(aliases.values())
    final = functions(output, SUCCESSOR_FUNCTIONS)

    # Every replaced parent body is fully recoverable, and all other bodies are
    # byte-for-byte identical. Do not use selected-line checks as equivalence.
    for name in original:
        if name in replacements:
            need(rename(final[ALIASES[name]], ALIASES[name], name) == original[name],
                 ("entire inverse parent function", name))
        else:
            need(final[name] == original[name], ("entire unchanged parent function", name))
    inverse = FUNCTION.sub(
        lambda match: original[match[1]] if match[1] in replacements else match[0],
        output[:len(parent) + sum(len(replacements[n]) - len(original[n]) for n in replacements)])
    need(inverse == parent, "entire common2711 source inverse")

    parent_external = set(CALL.findall(parent)) - original.keys()
    successor_external = set(CALL.findall(output)) - final.keys()
    need(successor_external == parent_external,
         ("exact external native dependencies", sorted(successor_external - parent_external),
          sorted(parent_external - successor_external)))
    edge_count = acyclic(final)
    need(OLD not in output, "no old typed clone namespace or donor fallback leaked")
    report = {
        "status": "PASS_COMPLETE_COMMON2711_TYPED_CLONE_SOURCE",
        "parent": identity(parent_raw), "donor": identity(donor_raw),
        "source": identity(output),
        "parent_functions": PARENT_FUNCTIONS, "donor_functions": DONOR_FUNCTIONS,
        "functions": SUCCESSOR_FUNCTIONS, "typed_donor_functions": 36,
        "typed_adapted_functions": 37, "wrapper_functions": len(replacements),
        "added_functions": len(additional) + len(aliases),
        "unchanged_parent_functions": PARENT_FUNCTIONS - len(replacements),
        "complete_parent_source_inverse": True,
        "complete_parent_function_inverses": {
            name: {"original": identity(original[name]), "alias": identity(final[ALIASES[name]])}
            for name in WRAPPERS
        },
        "adaptation_edits": edits,
        "native_call_edges": edge_count, "native_call_graph_acyclic": True,
        "external_native_dependencies": sorted(parent_external),
        "preserves_parent_router": True,
        "preserves_f32_overlap_command_bodies": True,
        "preserves_f32_retained_target_body": True,
        "typed_dtype_ids": [5, 6], "typed_rank_min": 5, "typed_rank_max": 64,
        "typed_maximum_leaf_elements": 256,
        "typed_clone_chains": True, "typed_intermediate_retained_gradients": True,
        "typed_clone_of_view": False,
        "native_compiled": False, "native_executed": False, "torch_executed": False,
        "parent_runtime_qualification_transferred": False,
        "full_pytorch_rewrite_complete": False,
    }
    return output, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--typed-candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output, report = compose(args.parent.read_bytes(), args.typed_candidate.read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_text(output)
    (args.output / "composition.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({name: report[name] for name in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
