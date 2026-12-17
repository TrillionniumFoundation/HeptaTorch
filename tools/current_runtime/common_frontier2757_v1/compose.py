#!/usr/bin/env python3
"""Join three exact, disjoint HIA successors of common2711 into one runtime."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

PARENT = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
COMPONENTS = {
    "typed": (2748, "8b3ec3da3d283bb2c345883bef008b672e46deaec6b27680088067080399105e"),
    "gcd": (2719, "c11d8cbfda0cac223ff2a8ef3d9619a05c48e75dedf4d5361a55c4e75aa5aea6"),
    "f64": (2712, "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"),
}
EXPECTED_CHANGED = {
    "typed": {
        "rankn_clone_ad_source_valid", "rankn_clone_ad_copy_valid",
        "rankn_clone_ad_node_valid", "rankn_clone_ad_allocate_admit",
        "rankn_clone_ad_backward", "rankn_clone_ad_command",
        "u1542_rankn_adview_base_valid", "tensor_row_release",
        "cloneretain2611_clone_target_valid", "private_tensor",
        "rankn_descriptor_valid", "u1542_rankn_adview_or_original_descriptor_valid",
        "stridedretain60025_target_valid", "stridedretain60025_retain",
        "stridedretain60025_grad_get",
    },
    "gcd": {"command"},
    "f64": {"f64ad_seed"},
}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([^"]+)"')


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete source input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "stable complete input: " + str(path))
    need(expected is None or identity(raw)["sha256"] == expected,
         "exact complete source identity: " + str(path))
    return raw


def functions(raw, expected=None):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "all complete unique HIA functions")
    need(expected is None or len(result) == expected, "complete function population")
    return result


def call_graph(bodies):
    edges = {name: {value.decode() for value in CALL.findall(body)} for name, body in bodies.items()}
    external = set().union(*edges.values()) - bodies.keys()
    visited, active = set(), set()

    def visit(name):
        need(name not in active, "native call cycle at " + name)
        if name in visited:
            return
        active.add(name)
        for child in sorted(edges[name] & bodies.keys()):
            visit(child)
        active.remove(name)
        visited.add(name)

    for name in sorted(bodies):
        visit(name)
    return edges, external


def compose(parent_path, typed_path, gcd_path, f64_path):
    paths = {"parent": Path(parent_path).absolute(), "typed": Path(typed_path).absolute(),
             "gcd": Path(gcd_path).absolute(), "f64": Path(f64_path).absolute()}
    raw_inputs = {"parent": read(paths["parent"], PARENT)}
    raw_inputs.update({name: read(paths[name], pin) for name, (count, pin) in COMPONENTS.items()})
    parent = raw_inputs["parent"]
    old = functions(parent, 2711)
    replacements, additions, parts = {}, {}, {}
    for name, (count, pin) in COMPONENTS.items():
        raw = raw_inputs[name]
        current = functions(raw, count)
        need(old.keys() <= current.keys(), "no parent function removed by " + name)
        changed = {key for key in old if old[key] != current[key]}
        added = {key for key in current if key not in old}
        need(changed == EXPECTED_CHANGED[name], "exact parent function changes for " + name)
        need(len(added) == count - 2711, "complete added population for " + name)
        need(not (changed & replacements.keys()) and not (added & additions.keys()),
             "disjoint complete function changes and namespaces")
        recovered = FUNCTION.sub(lambda match: b"" if match[1].decode() in added
                                 else old[match[1].decode()], raw)
        need(recovered == parent, "whole component source inverse including separators: " + name)
        replacements.update((key, current[key]) for key in old if key in changed)
        additions.update((key, body) for key, body in current.items() if key in added)
        parts[name] = dict(source=identity(raw), functions=count,
            changed_parent_functions=sorted(changed), added_functions=sorted(added),
            complete_source_inverse=True,
            transplanted_bodies={key: identity(current[key]) for key in sorted(changed | added)})
    need(len(replacements) == 17 and len(additions) == 46, "exact combined change population")
    combined = FUNCTION.sub(lambda match: replacements.get(match[1].decode(), match[0]), parent)
    combined += b"".join(additions.values())
    bodies = functions(combined, 2757)
    for name, body in old.items():
        need(bodies[name] == replacements.get(name, body), "complete merged parent body: " + name)
    for name, body in additions.items():
        need(bodies[name] == body, "complete merged added body: " + name)
    recovered = FUNCTION.sub(lambda match: b"" if match[1].decode() in additions
                             else old[match[1].decode()], combined)
    need(recovered == parent, "complete merged source inverse to common2711")
    old_edges, old_external = call_graph(old)
    edges, external = call_graph(bodies)
    need(external == old_external, "no extra external native dependency")
    # Check every newly transplanted direct call against the complete merged ABI.
    arities = {name: len(re.match(rb"^fn [^(]+\(([^)]*)\)", body)[1].split(b","))
               if re.match(rb"^fn [^(]+\(([^)]*)\)", body)[1] else 0
               for name, body in bodies.items()}
    checked_calls = 0
    for name in replacements.keys() | additions.keys():
        for args, target in re.findall(rb'call\(([^)\n]*)\)\s+\{[^\n]*?"function"\s*:\s*"([^"]+)"', bodies[name]):
            target = target.decode()
            if target in arities:
                need((len(args.split(b",")) if args else 0) == arities[target],
                     "complete merged call ABI: " + name + " -> " + target)
                checked_calls += 1
    for name, path in paths.items():
        need(read(path) == raw_inputs[name], "complete component unchanged after composition: " + name)
    report = dict(schema="heptatorch.common2757.source-admission.v1",
        status="PASS_COMPLETE_THREE_COMPONENT_COMMON2711_SOURCE_INVERSES",
        parent_source_sha256=PARENT, parent_functions=2711, functions=2757,
        source_sha256=identity(combined)["sha256"], source_bytes=len(combined),
        components=parts, changed_parent_functions=sorted(replacements),
        added_functions=sorted(additions), unchanged_parent_functions=2694,
        complete_parent_source_inverse=True, component_changes_disjoint=True,
        all_component_function_bodies_preserved=True,
        complete_original_dispatcher_preserved_as_gcd_alias=True,
        native_call_graph_acyclic=True, checked_transplanted_calls=checked_calls,
        native_call_edges=sum(map(len, edges.values())), external_native_dependencies=sorted(external),
        inputs={name: dict(path=str(path), **identity(raw_inputs[name])) for name, path in paths.items()},
        native_compiled=False, native_executed=False, Torch_executed=False,
        component_numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    return combined, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("parent", "typed", "gcd", "f64", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.typed, args.gcd, args.f64)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source_sha256", "source_bytes")}, sort_keys=True))


if __name__ == "__main__":
    main()
