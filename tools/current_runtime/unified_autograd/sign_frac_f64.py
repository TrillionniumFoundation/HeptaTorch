#!/usr/bin/env python3
"""Compose frozen F32 sign/frac AD with F64 rounding/abs traversal over fixed858."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
SOURCE = "4ef92cf67f9046ec700f8b486c680aa864311f36b12ba3f0156128f2cfa74ece"
STAGE_SHA256 = {
    "combined": "4ef92cf67f9046ec700f8b486c680aa864311f36b12ba3f0156128f2cfa74ece",
    "f64_abs": "fe5337f15dd0b7690566f2855d04505f2d52abf25beaed9ebf45d7f39daa9f12",
    "f64_rounding": "a8b01c23f92b90bfb736cad4fdcbc4298918cdd760e9c73b56517ea3aba6aeda",
    "fixed858": "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd",
    "sign_frac": "5fa0a4b40b0a3ea75c30c1b6bfb4e86e687286f95b494324e4fd9ee32e8ae268",
    "sign_frac_f64_rounding": "1eac968c3ba88ae41a67dcbb41e753079b6522552fef1cc716d0bcd3a6070443"
}
COMPONENT_SHA256 = {
    "build.py": "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",
    "opt_in_f64_abs_strided/abs.hepta": "62605625d022f98e2411bd0486be3b9494ed33a0e2f109e992856a2b1638906e",
    "opt_in_f64_abs_strided/project.py": "1b20a1034d7c7f6d5bd548bddbe6c418fd1fafed900717191689da05fb555256",
    "opt_in_f64_abs_strided/source-contract.json": "52498b34aa775025b9cbe9a1871ad06b9786be171860c8407fd79fc263577099",
    "opt_in_f64_rounding_strided/project.py": "3446e6824d160efcb5dc8cfc0c66cf3322ab485d4520c85c0d3856def6158cad",
    "opt_in_f64_rounding_strided/rounding.hepta": "cbbbbf8119b96683be1c5a23296437359fd6b6dbc6ea00197573ccfd7ceb780b",
    "opt_in_f64_rounding_strided/source-contract.json": "66bb37ccb42624b74a6cb2d80b1b2fec3e3bed25527f9ac20d457bcce31d35e9",
    "opt_in_sign_frac_autograd/frac_backward.hepta": "65b0f23e397ff5e88205567c2af4c71b171e43133c5554eecdc7ffefa6745ad4",
    "opt_in_sign_frac_autograd/project.py": "ef7ca3eb0b0dd5631a8cf7351003562be1f2772bda7310bfb41fd15627045de5",
    "opt_in_sign_frac_autograd/sign_backward.hepta": "487b7baf5090471fa60fb028f2419a08141019622aee173424d5f1cdc509180a",
    "opt_in_sign_frac_autograd/source-contract.json": "aebf2565a609f9c66a1ff6ec938885f92b1e7f00316b884621d19c4348fa3d14",
    "partition.py": "72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
}

SIGN_CHANGED = {"partial_apply_node", "gradient_direct", "to_original_incoming_describe",
                "opt_in_sign_f32", "opt_in_round_f32"}
F64_FUNCTION = "opt_in_round_f64"
ADDED = ("opt_in_sign_f32_backward", "opt_in_frac_f32_backward")
CHANGED = SIGN_CHANGED | {F64_FUNCTION}
CONTRACT = HERE / "sign_frac_f64-source.json"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def replace_once(source, before, after):
    need(source.count(before) == 1, "ambiguous full-function replacement")
    return source.replace(before, after, 1)


def unchanged(snapshot):
    need(all(path.read_bytes() == raw for path, raw in snapshot.items()),
         "a frozen composition input changed")


def derive(parent):
    need(not sys.flags.optimize, "assertions must remain enabled in component verifiers")
    need(sha(parent) == PARENT, "the exact fixed858 parent source is required")
    snapshot = {RUNTIME / name: (RUNTIME / name).read_bytes() for name in COMPONENT_SHA256}
    snapshot[CONTRACT] = CONTRACT.read_bytes()
    snapshot[Path(__file__).resolve()] = Path(__file__).read_bytes()
    for name, digest in COMPONENT_SHA256.items():
        need(sha(snapshot[RUNTIME / name]) == digest, "frozen component differs: " + name)
    contract = json.loads(snapshot[CONTRACT])
    need(contract["schema"] == "heptatorch.sign-frac-f64-source.v1", "unexpected source contract")
    need(contract["stage_sha256"] == STAGE_SHA256 and contract["component_sha256"] == COMPONENT_SHA256,
         "source or component contract differs")
    need(contract["changed_functions"] == sorted(CHANGED) and contract["added_functions"] == list(ADDED),
         "native function contract differs")
    builder = module(RUNTIME / "build.py", "sf64_bound_source_parser")
    sign = module(RUNTIME / "opt_in_sign_frac_autograd/project.py", "sf64_bound_sign_frac")
    rounding = module(RUNTIME / "opt_in_f64_rounding_strided/project.py", "sf64_bound_rounding")
    absolute = module(RUNTIME / "opt_in_f64_abs_strided/project.py", "sf64_bound_abs")
    need(sign.CHANGED == SIGN_CHANGED and sign.ADDED == set(ADDED), "sign/frac component inventory differs")
    stages = {"fixed858": parent, "sign_frac": sign.project(parent),
              "f64_rounding": rounding.transform(parent)}
    stages["f64_abs"] = absolute.transform(stages["f64_rounding"])
    stages["sign_frac_f64_rounding"] = rounding.transform(stages["sign_frac"])
    stages["combined"] = absolute.transform(stages["sign_frac_f64_rounding"])
    parsed = {name: builder.parse_source(raw) for name, raw in stages.items()}
    inventory = {name: {"sha256": sha(raw), "bytes": len(raw),
                       **{key: parsed[name][key] for key in ("functions", "blocks", "instructions")}}
                 for name, raw in stages.items()}
    need({name: row["sha256"] for name, row in inventory.items()} == STAGE_SHA256,
         "one of the complete component sources differs")
    need(inventory == contract["source_inventory"], "actual parser inventory differs from the frozen contract")
    definitions = {name: item["definitions"] for name, item in parsed.items()}
    original = definitions["fixed858"]
    original_order = list(original)
    expected_changes = {
        "fixed858": set(), "sign_frac": SIGN_CHANGED, "f64_rounding": {F64_FUNCTION},
        "f64_abs": {F64_FUNCTION}, "sign_frac_f64_rounding": CHANGED, "combined": CHANGED}
    differences = {}
    for name, current in definitions.items():
        added = list(ADDED) if name in ("sign_frac", "sign_frac_f64_rounding", "combined") else []
        need(list(current) == original_order + added, "function order or inventory changed: " + name)
        need(parsed[name]["functions"] == len(current), "parser function count is inconsistent")
        changed = {key for key, raw in original.items() if current[key] != raw}
        need(changed == expected_changes[name], "unexpected changed function: " + name)
        differences[name] = {"changed_functions": sorted(changed), "added_functions": added,
                             "unchanged_parent_functions": len(original) - len(changed)}
    sign_defs = definitions["sign_frac"]
    kernels = (RUNTIME / "opt_in_sign_frac_autograd/sign_backward.hepta").read_bytes()
    kernels += (RUNTIME / "opt_in_sign_frac_autograd/frac_backward.hepta").read_bytes()
    need(kernels == b"".join(sign_defs[name] for name in ADDED), "helper bytes or order differs")
    for name in ("sign_frac", "sign_frac_f64_rounding", "combined"):
        need(stages[name].endswith(kernels), "helper suffix changed: " + name)
        need(all(definitions[name][key] == sign_defs[key] for key in SIGN_CHANGED | set(ADDED)),
             "F64 composition modified a sign/frac function")
    need(definitions["f64_rounding"][F64_FUNCTION] ==
         definitions["sign_frac_f64_rounding"][F64_FUNCTION] ==
         snapshot[RUNTIME / "opt_in_f64_rounding_strided/rounding.hepta"],
         "F64 rounding body is not the frozen executed component")
    need(definitions["f64_abs"][F64_FUNCTION] == definitions["combined"][F64_FUNCTION] ==
         snapshot[RUNTIME / "opt_in_f64_abs_strided/abs.hepta"],
         "F64 abs body is not the frozen executed component")

    def apply_sign(source):
        for name in original_order:
            if name in SIGN_CHANGED:
                source = replace_once(source, original[name], sign_defs[name])
        need(all((b"fn " + name.encode() + b"(") not in source for name in ADDED),
             "the sign/frac helper names already exist")
        return source + kernels

    def undo_sign(source):
        need(source.endswith(kernels), "the exact helper suffix is required")
        source = source[:-len(kernels)]
        for name in original_order:
            if name in SIGN_CHANGED:
                source = replace_once(source, sign_defs[name], original[name])
        return source

    base_f64 = original[F64_FUNCTION]
    round_f64 = definitions["f64_rounding"][F64_FUNCTION]
    abs_f64 = definitions["f64_abs"][F64_FUNCTION]
    inverses = {
        "sign_frac_to_fixed858": undo_sign(stages["sign_frac"]) == parent,
        "sign_frac_f64_rounding_to_f64_rounding":
            undo_sign(stages["sign_frac_f64_rounding"]) == stages["f64_rounding"],
        "combined_to_f64_abs": undo_sign(stages["combined"]) == stages["f64_abs"],
        "f64_rounding_to_fixed858":
            replace_once(stages["f64_rounding"], round_f64, base_f64) == parent,
        "f64_abs_to_f64_rounding":
            replace_once(stages["f64_abs"], abs_f64, round_f64) == stages["f64_rounding"],
        "sign_frac_f64_rounding_to_sign_frac":
            replace_once(stages["sign_frac_f64_rounding"], round_f64, base_f64) == stages["sign_frac"],
        "combined_to_sign_frac_f64_rounding":
            replace_once(stages["combined"], abs_f64, round_f64) == stages["sign_frac_f64_rounding"],
        "combined_to_sign_frac":
            replace_once(stages["combined"], abs_f64, base_f64) == stages["sign_frac"],
        "f64_abs_to_fixed858":
            replace_once(stages["f64_abs"], abs_f64, base_f64) == parent,
    }
    need(all(inverses.values()), "a complete-source inverse failed")
    commute = {
        "sign_then_rounding_equals_rounding_then_sign":
            apply_sign(stages["f64_rounding"]) == stages["sign_frac_f64_rounding"],
        "sign_then_rounding_abs_equals_rounding_abs_then_sign":
            apply_sign(stages["f64_abs"]) == stages["combined"],
        "standalone_sign_delta_equals_original_projector": apply_sign(parent) == stages["sign_frac"],
    }
    need(all(commute.values()), "component projections did not commute")
    component_reports = {
        "sign_frac": sign.verify(parent, stages["sign_frac"]),
        "f64_rounding": rounding.source_report(parent, stages["f64_rounding"], True),
        "f64_abs": absolute.source_report(stages["f64_rounding"], stages["f64_abs"], True),
        "f64_rounding_after_sign_frac":
            rounding.source_report(stages["sign_frac"], stages["sign_frac_f64_rounding"], True),
        "f64_abs_after_sign_frac":
            absolute.source_report(stages["sign_frac_f64_rounding"], stages["combined"], True),
    }
    untouched = {name: sha(raw) for name, raw in original.items() if name not in CHANGED}
    report = {
        "schema": "heptatorch.sign-frac-f64-composition-review.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "parent_source_sha256": PARENT, "source_sha256": SOURCE,
        "functions": parsed["combined"]["functions"], "parent_functions": parsed["fixed858"]["functions"],
        "changed_functions": sorted(CHANGED), "added_functions": list(ADDED),
        "unchanged_parent_functions": len(untouched), "unchanged_function_sha256": untouched,
        "changed_function_sha256": {
            name: {"parent": sha(original[name]), "combined": sha(definitions["combined"][name])}
            for name in sorted(CHANGED)},
        "added_function_sha256": {name: sha(definitions["combined"][name]) for name in ADDED},
        "all_unrelated_functions_byte_identical": True, "original_function_order_preserved": True,
        "helpers_appended_in_original_sign_frac_order": True,
        "exact_whole_source_inverses": inverses, "component_commutation": commute,
        "source_inventory": inventory, "source_differences": differences,
        "component_source_reviews": component_reports,
        "component_sha256": COMPONENT_SHA256,
        "source_contract_sha256": sha(snapshot[CONTRACT]),
        "composer_sha256": sha(snapshot[Path(__file__).resolve()]),
        "preserved_two_existing_nan_corrections": {
            name: sha(original[name]) for name in ("scalar_binary", "incoming_merge_edge")},
        "native_executed": False, "pytorch_executed": False, "canonical_credit": False,
        "full_pytorch_rewrite_complete": False,
    }
    need(all(definitions["combined"][name] == original[name]
             for name in ("scalar_binary", "incoming_merge_edge", "incoming_gadd", "addf", "record_body")),
         "an inherited gradient/value function changed")
    unchanged(snapshot)
    return stages, report, snapshot


def compose(parent):
    """Return all exact intermediate sources and the final common candidate."""
    return derive(parent)[0]


def transform(parent):
    return derive(parent)[0]["combined"]


def source_report(parent, candidate):
    stages, report, _ = derive(parent)
    need(candidate == stages["combined"], "candidate differs from the exact common source")
    return report


def verify(parent, candidate):
    return source_report(parent, candidate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    a = parser.parse_args()
    parent = a.parent_source.read_bytes()
    stages, report, snapshot = derive(parent)
    snapshot[a.parent_source] = parent
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "stages").mkdir()
    for name, raw in stages.items():
        (a.output / "stages" / (name + ".hepta")).write_bytes(raw)
    (a.output / "aggregate.hepta").write_bytes(stages["combined"])
    save(a.output / "source-review.json", report)
    save(a.output / "input-pins.json", {str(path): sha(raw) for path, raw in snapshot.items()})
    arguments = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
                 "--runtime", str(a.output / "aggregate.hepta"),
                 "--name", "native-common-sign-frac-f64", "--prefix", "sf64combined",
                 "--output", str(a.output / "source")]
    if a.expected_build:
        arguments += ["--expected-build", str(a.expected_build)]
    subprocess.run(arguments, check=True)
    unchanged(snapshot)
    print(json.dumps({key: report[key] for key in
          ("status", "parent_source_sha256", "source_sha256", "functions", "parent_functions",
           "changed_functions", "added_functions", "unchanged_parent_functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
