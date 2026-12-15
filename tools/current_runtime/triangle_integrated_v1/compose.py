#!/usr/bin/env python3
"""Join the frozen triangular AD and coordinate entries over exact common2305."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
PARENT_SHA = "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"
AD_SOURCE_SHA = "5b06e2ed1aaee991b194fd4c8ae0556ecd73105956cee06545ce96c27698c52b"
INDICES_SOURCE_SHA = "42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450"
PACKAGES = {
    "autograd": ("rankn_triangle_autograd_v1", "8bd814701321017246e6c0d220c694d74b88ad4534bc3069ebf5ff91af466dde"),
    "indices": ("rankn_triangle_indices_v1", "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load(label):
    directory, expected = PACKAGES[label]
    path = CURRENT / directory / "compose.py"
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete frozen " + label + " composer")
    spec = importlib.util.spec_from_file_location("integrated_triangle_" + label, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "composer remains unchanged through import")
    return module


def compose(parent):
    index = load("indices")
    autograd = load("autograd")
    inputs = {}

    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = index.read(path)
        identity = {"bytes": len(raw), "sha256": sha(raw)}
        if expected is not None:
            need(identity == {k: expected[k] for k in identity}, "complete original source input: " + str(path))
        need(inputs.setdefault(str(path), identity) == identity, "consistent complete bound input")
        return raw

    original = bind(parent)
    need(sha(original) == PARENT_SHA, "exact whole common2305 source")
    base = index.functions(original)
    need(len(base) == 2305, "complete common2305 function census")
    ad_source, ad_report = autograd.compose(parent)
    index_source, index_report = index.compose(parent)
    need(sha(ad_source) == AD_SOURCE_SHA and sha(index_source) == INDICES_SOURCE_SHA,
         "both independently fixed whole feature sources")
    need(ad_report["complete_parent_inverse"] and index_report["complete_parent_inverse"],
         "both original whole source inverses")
    for report in (ad_report, index_report):
        for path, expected in report["inputs"].items():
            bind(path, expected)
    ad = index.functions(ad_source)
    indices = index.functions(index_source)
    need(len(ad) == 2314 and len(indices) == 2313, "complete two source populations")
    need(not (set(indices) - set(base)) & set(ad), "disjoint native additions")
    kernels = bind(CURRENT / "rankn_triangle_indices_v1/kernels.hepta")
    need(kernels == b"".join(indices[name] for name in index.NAMES), "every original index kernel unchanged")
    previous = index.once(ad["command"], b"fn command(", ("fn " + index.FALLBACK + "(").encode())
    need(index.once(previous, ("fn " + index.FALLBACK + "(").encode(), b"fn command(") == ad["command"],
         "whole AD router retained as the index fallback")
    suffix = kernels + previous
    source = index.once(ad_source, ad["command"], index.DISPATCH) + suffix
    after = index.functions(source)
    need(set(after) == set(ad) | set(index.NAMES) | {index.FALLBACK} and len(after) == 2322,
         "exact complete combined 2322-function population")
    need([name for name in ad if ad[name] != after[name]] == ["command"],
         "every non-router AD parent function remains byte-identical")
    need(all(after[name] == indices[name] for name in index.NAMES),
         "every complete index numerical and response function unchanged")
    need(after["command"] == indices["command"], "unchanged original index outer router")
    recovered_ad = index.once(source[:-len(suffix)], index.DISPATCH, ad["command"])
    need(recovered_ad == ad_source, "complete intermediate AD source inverse")

    # Independently reconstruct the complete common2305 parent from the retained
    # AD source, including its original bytes outside all function bodies.
    ad_added = [name for name in ad if name not in base]
    ad_suffix = b"".join(ad[name] for name in ad_added)
    need(ad_suffix and recovered_ad.endswith(ad_suffix), "complete AD append region")
    recovered_base = recovered_ad[:-len(ad_suffix)]
    changed = [name for name in base if base[name] != ad[name]]
    need(changed == [name for name in base if name in ad_report["modified_functions"]],
         "exact original AD integration change inventory")
    for name in reversed(changed):
        recovered_base = index.once(recovered_base, ad[name], base[name])
    need(recovered_base == original, "complete combined-to-common2305 source inverse")
    need(index.external(after) == index.external(base), "no new external native dependency")

    # Report the complete dependency intersection instead of silently assuming
    # the AD changes cannot affect an inherited index helper.
    dependencies = set()
    pending = list(index.NAMES)
    while pending:
        name = pending.pop()
        for match in index.CALL.finditer(indices[name]):
            child = match[1].decode()
            need(child in indices, "all original index calls resolve")
            if child not in dependencies:
                dependencies.add(child)
                pending.append(child)
    intersections = sorted(name for name in dependencies if name in base and after[name] != base[name])
    need(not intersections, "all transitive index dependencies remain byte-identical to common2305")
    for name, body in {"command": index.DISPATCH, index.FALLBACK: previous}.items():
        index.check_function(name, body)
        need(all(match[1].decode() in after for match in index.CALL.finditer(body)),
             "all added router calls resolve")
    bind(__file__)
    for path, expected in inputs.items():
        observed = index.read(path)
        need({"bytes": len(observed), "sha256": sha(observed)} == expected,
             "every complete source input unchanged after composition")
    report = {
        "schema": "heptatorch.triangle-integrated.source.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "parent": {"bytes": len(original), "sha256": sha(original)},
        "source": {"bytes": len(source), "sha256": sha(source)},
        "functions": len(after), "parent_functions": len(base),
        "complete_parent_inverse": True, "complete_autograd_source_inverse": True,
        "autograd_source": {"bytes": len(ad_source), "sha256": sha(ad_source)},
        "indices_source": {"bytes": len(index_source), "sha256": sha(index_source)},
        "autograd_functions_unchanged_except_outer_router": len(ad) - 1,
        "indices_complete_kernels_unchanged": list(index.NAMES),
        "indices_transitive_dependencies_unchanged": sorted(dependencies),
        "indices_dependencies_intersecting_autograd_changes": intersections,
        "common_parent_changed_functions": changed,
        "new_external_dependencies": [], "inputs": inputs,
        "entry_opcodes": {"60010": "rank2-through64-six-dtype-forward", "60011": "rank2-through4-f32-autograd", "60012": "cpu-int64-triangular-indices"},
        "native_executed": False, "torch_executed": False,
        "parent_runtime_qualification_transferred": False,
        "full_pytorch_rewrite_complete": False,
    }
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "parent", "source", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
