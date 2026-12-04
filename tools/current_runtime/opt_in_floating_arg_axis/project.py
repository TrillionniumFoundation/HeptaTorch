#!/usr/bin/env python3
"""Project command139 onto the exact qualified848 parent, preserving older profiles."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SCHEMA = "heptatorch.floating-arg-axis-source.v1"
SHARED = ("opt_in_integral_reduce_axis", "opt_in_integral_axis_extrema_word")
COMPARE = "opt_in_floating_arg_extrema_word"
PREVIOUS = "floating_arg_axis_previous_command"
HELPER_SHA256 = "634452f073713d288914c6c75cdc5cec441857a655ad68a833098b1733bc4771"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def utilities():
    path = HERE.parent / "integral_axis_extension.py"
    if sha(path.read_bytes()) != HELPER_SHA256:
        raise ValueError("axis projection utility digest mismatch")
    spec = importlib.util.spec_from_file_location("floating_arg_axis_utilities", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_contract():
    contract = json.loads((HERE / "source-contract.json").read_text())
    if contract["schema"] != SCHEMA or contract["opcode"] != 139 or contract["internal_modes"] != [7, 8]:
        raise ValueError("unexpected floating arg source contract")
    if set(contract["files"]) != {"project.py", "axis.hepta", "compare.hepta", "command.hepta", "kernel-transition.json"}:
        raise ValueError("unexpected floating arg component file set")
    for name, expected in contract["files"].items():
        if sha((HERE / name).read_bytes()) != expected:
            raise ValueError("floating arg source digest mismatch: " + name)
    if contract["utility_sha256"] != HELPER_SHA256:
        raise ValueError("unexpected projection utility pin")
    utilities()
    return contract


def changed_kernel(parent, contract, utility):
    delta = json.loads((HERE / "kernel-transition.json").read_text())
    if delta["schema"] != "heptatorch.floating-arg-shared-axis-transition.v1" or tuple(delta["functions"]) != SHARED:
        raise ValueError("unexpected shared kernel transition")
    before = b"".join(utility.body(parent, name) for name in SHARED)
    if sha(before) != contract["parent_shared_kernel_sha256"] or sha(before) != delta["old_sha256"]:
        raise ValueError("unexpected shared axis kernel predecessor")
    after = before
    for change in delta["replacements"]:
        old, new = change["before"].encode(), change["after"].encode()
        if not old or after.count(old) != 1:
            raise ValueError("kernel transition anchor mismatch: " + change["purpose"])
        after = after.replace(old, new, 1)
    if after != (HERE / "axis.hepta").read_bytes() or sha(after) != delta["new_sha256"]:
        raise ValueError("shared axis kernel transition result mismatch")
    inverse = after
    for change in reversed(delta["replacements"]):
        old, new = change["before"].encode(), change["after"].encode()
        if not new or inverse.count(new) != 1:
            raise ValueError("kernel inverse anchor mismatch: " + change["purpose"])
        inverse = inverse.replace(new, old, 1)
    if inverse != before:
        raise ValueError("kernel transition is not exactly reversible")
    return before, after


def entry_projection(entry):
    literal = b'  count_nonzero_code:u64 = const() {"value":138}\n'
    if entry.count(literal) != 1:
        raise ValueError("exact command138 parent selector required")
    selected = list(re.finditer(rb"  count_nonzero_selected:bool = compare.eq\(([A-Za-z_][A-Za-z_0-9]*),count_nonzero_code\)\n", entry))
    route = re.compile(rb"  ([A-Za-z_][A-Za-z_0-9]*):bool = bool.or\(count_nonzero_prior,count_nonzero_selected\)\n")
    if len(selected) != 1 or len(list(route.finditer(entry))) != 1:
        raise ValueError("unexpected command138 entry route structure")
    if b"floating_arg_" in entry:
        raise ValueError("floating arg entry selector already present")
    prefix = (b"  floating_arg_prior:bool = bool.or(count_nonzero_prior,count_nonzero_selected)\n"
              b'  floating_arg_code:u64 = const() {"value":139}\n'
              b"  floating_arg_selected:bool = compare.eq(" + selected[0][1] + b",floating_arg_code)\n")
    return route.sub(lambda match: prefix + b"  " + match[1] + b":bool = bool.or(floating_arg_prior,floating_arg_selected)\n", entry, count=1)


def compose(parent, contract, utility):
    if sha(parent) != contract["parent_source_sha256"]:
        raise ValueError("floating arg requires the exact qualified848 parent source")
    before, after = changed_kernel(parent, contract, utility)
    names = utility.names(parent)
    if PREVIOUS.encode() in names or COMPARE.encode() in names:
        raise ValueError("floating arg component already installed")
    dispatch = utility.body(parent, "predicate_command")
    if sha(dispatch) != contract["parent_dispatch_sha256"]:
        raise ValueError("exact command138 parent dispatcher required")
    previous = dispatch.replace(b"fn predicate_command(", ("fn " + PREVIOUS + "(").encode(), 1)
    entry = utility.body(parent, "entry")
    result = parent.replace(entry, entry_projection(entry), 1).replace(dispatch, previous, 1)
    for name in SHARED:
        result = result.replace(utility.body(before, name), utility.body(after, name), 1)
    result += (HERE / "compare.hepta").read_bytes() + (HERE / "command.hepta").read_bytes()
    return result, before, after


def source_pin_report(parent, projected):
    contract = source_contract()
    utility = utilities()
    expected, before, after = compose(parent, contract, utility)
    if projected != expected:
        raise ValueError("runtime is not the exact floating arg projection")
    old_names, new_names = utility.names(parent), utility.names(projected)
    if new_names != old_names | {PREVIOUS.encode(), COMPARE.encode()}:
        raise ValueError("unexpected native function additions or removals")
    changed = {b"entry", b"predicate_command"} | {name.encode() for name in SHARED}
    for name in old_names - changed:
        if utility.body(parent, name) != utility.body(projected, name):
            raise ValueError("unrelated native function changed: " + name.decode())
    command = (HERE / "command.hepta").read_bytes()
    if utility.body(projected, "predicate_command") != command:
        raise ValueError("public command139 wrapper mismatch")
    if command.count(b'  axis_command:u64 = const() {"value":139}\n') != 1 or command.count(b'  arg_mode_base:u64 = const() {"value":7}\n') != 1:
        raise ValueError("command139 routing or private mode mapping mismatch")
    callers = [name.decode() for name in sorted(new_names)
               if b'{"function":"opt_in_integral_reduce_axis"}' in utility.body(projected, name)]
    if len(callers) != 5:
        raise ValueError("unexpected shared axis reduction call sites")
    return {"schema": "heptatorch.floating-arg-axis-pins.v1",
            "status": "SOURCE_PINS_VERIFIED_NATIVE_NOT_RUN", "native_executed": False,
            "canonical_credit": False, "opcode": 139, "internal_modes": [7, 8],
            "parent_source_sha256": sha(parent), "parent_native_sha256": contract["parent_native_sha256"],
            "projected_source_sha256": sha(projected),
            "shared_kernel_before_sha256": sha(before), "shared_kernel_after_sha256": sha(after),
            "contract_sha256": sha((HERE / "source-contract.json").read_bytes()), "files": contract["files"],
            "parent_functions": len(old_names), "projected_functions": len(new_names),
            "exact_inverse_verified": True, "whole_projection_byte_identity": True,
            "all_unrelated_function_bodies_unchanged": True,
            "old132_and136_profiles_unchanged": True, "shared_kernel_callers": callers,
            "changed_function_sha256": {name: sha(utility.body(projected, name)) for name in
                                       ("entry", "predicate_command", PREVIOUS, COMPARE) + SHARED}}


def project(parent):
    contract = source_contract()
    result, _, _ = compose(parent, contract, utilities())
    source_pin_report(parent, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--runtime-source", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    parent = args.parent_source.read_bytes()
    projected = project(parent)
    for target in (args.runtime_source, args.report):
        if target.exists():
            raise FileExistsError(target)
        target.parent.mkdir(parents=True, exist_ok=True)
    args.runtime_source.write_bytes(projected)
    args.report.write_text(json.dumps(source_pin_report(parent, projected), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
