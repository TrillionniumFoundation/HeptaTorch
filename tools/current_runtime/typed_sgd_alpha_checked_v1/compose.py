#!/usr/bin/env python3
"""Add exact checked-alpha bounds to the fixed 2275 owned-training source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT_SHA = "f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0"
SUPPORT = HERE.parent / "typed_owned_momentum_view_v1" / "compose.py"
SUPPORT_SHA = "e0c251a2d943e44f3ba5c1cd4437fa33bbca6987665502ca4862ae9e96fd385f"
PARENT_FUNCTIONS = 2275
RESULT_FUNCTIONS = 2278
ALIASES = {
    "tsgd229_update": "alpha_previous_tsgd229_update",
    "tosgd_wd_gradient": "alpha_previous_tosgd_wd_gradient",
}
FUNCTION_PINS = {
    "tsgd229_update": "32ad3613b1b5e8ed26d6424a9d984fc670e415b461cf94db24093c792ac20465",
    "tosgd_wd_gradient": "46ac1f9556d6e533ea6e72583bbe10692fbbf67ae89c24cf5359293300f5a438",
}


def load(path, name, pin=None):
    raw = Path(path).read_bytes()
    if pin is not None and hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("complete source identity: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


support = load(SUPPORT, "checked_alpha_source_support", SUPPORT_SHA)
need, read, identity = support.need, support.read, support.identity
functions, once = support.functions, support.once


def compose(parent):
    parent = Path(parent).absolute()
    raw = read(parent, PARENT_SHA)
    before = functions(raw, True)
    need(len(before) == PARENT_FUNCTIONS, "complete fixed 2275 parent")
    need("tosgd_checked_alpha" not in before and not any(n in before for n in ALIASES.values()),
         "disjoint helper and complete original aliases")
    inputs = {str(parent): identity(raw)}
    for path in (HERE / "compose.py", HERE / "emit.py", HERE / "kernels.hepta", SUPPORT):
        inputs[str(path)] = identity(read(path))
    emitter = load(HERE / "emit.py", "checked_alpha_emitter")
    inputs[str(emitter.AUTHOR)] = identity(read(emitter.AUTHOR, emitter.AUTHOR_SHA))
    authored = emitter.build().encode("ascii")
    need(authored == read(HERE / "kernels.hepta"), "whole checked-in author-to-HIA equality")
    additions = functions(authored)
    need(set(additions) == {"tosgd_checked_alpha"}, "one authored range helper")

    branch = {
        "tsgd229_update": b"  branch b24 ok25(b0,b1,b8,b11,b14,b17,b21) error7(b0)\n",
        "tosgd_wd_gradient": b"  branch b24 ok25(b0,b2,b9,b12,b15,b18,b4,b21) error7(b0)\n",
    }
    dtypes = {"tsgd229_update": "b11", "tosgd_wd_gradient": "b12"}
    replacements = {}
    derivations = []
    for name, alias in ALIASES.items():
        original = before[name]
        need(identity(original)["sha256"] == FUNCTION_PINS[name], "fixed whole old alpha function: " + name)
        guard = (
            '  alpha_range_valid:u64 = call(b3,' + dtypes[name] +
            ') {"function":"tosgd_checked_alpha"}\n'
            '  alpha_range_ok:bool = compare.eq(alpha_range_valid,b23)\n'
            '  alpha_finite_and_range:bool = bool.and(b24,alpha_range_ok)\n'
        ).encode("ascii")
        old = branch[name]
        new = guard + old.replace(b"branch b24 ", b"branch alpha_finite_and_range ", 1)
        body = once(original, old, new)
        need(once(body, new, old) == original, "entire changed-body inverse: " + name)
        replacements[name] = body
        alias_body = once(original, ("fn " + name + "(").encode(), ("fn " + alias + "(").encode())
        need(once(alias_body, ("fn " + alias + "(").encode(), ("fn " + name + "(").encode()) == original,
             "complete unchanged old body retained: " + name)
        additions[alias] = alias_body
        derivations.append(dict(function=name, parent=identity(original), successor=identity(body),
            alias=alias, before=old.decode(), after=new.decode(), complete_function_inverse=True))

    candidate = raw
    for name, body in replacements.items():
        candidate = once(candidate, before[name], body)
    suffix = b"".join(additions.values())
    candidate += suffix
    after = functions(candidate, True)
    need(len(after) == RESULT_FUNCTIONS and set(after) == set(before) | set(additions),
         "whole exact 2278 function census")
    need({n for n in before if before[n] != after[n]} == set(ALIASES),
         "only parameter-update and weight-decay alpha checks changed")
    need(support.external(before) == support.external(after), "no new external runtime functions")
    for name, body in {**replacements, **additions}.items():
        support.check_ssa(name, body)
    inverse = candidate[:-len(suffix)]
    for name, body in reversed(list(replacements.items())):
        inverse = once(inverse, body, before[name])
    need(inverse == raw, "whole byte-for-byte 2275 parent inverse")
    for name in ("tosgd_momentum_value", "tosgd_momentum_update", "tosgd_new_momentum",
                 "tosgd_occurrence", "tosgd_wd_occurrence", "tosgd_config", "tosgd_word_valid",
                 "tsgd229_step", "tsgd229_command", "ua_family", "owned_optimizer_command",
                 "rankn_views_admit", "tosgd_momentum_valid", "tosgd_private_tensor_retain",
                 "tosgd_private_tensor_release", "optimizer_sgd_element"):
        need(before[name] == after[name], "complete unrelated arithmetic/ownership/wire body unchanged: " + name)
    for path, pin in inputs.items():
        need(identity(read(path)) == pin, "whole producer inputs unchanged")
    report = dict(schema="heptatorch.typed-sgd-checked-alpha.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent=identity(raw), source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], parent_functions=PARENT_FUNCTIONS,
        functions=RESULT_FUNCTIONS, changed_parent_functions=list(ALIASES),
        unchanged_parent_functions=PARENT_FUNCTIONS-len(ALIASES), added_functions=list(additions),
        complete_parent_inverse=True, complete_changed_function_inverses=True,
        complete_original_alpha_function_aliases=True, derivations=derivations, input_files=inputs,
        whole_f32_magnitude_limits={"Half": "0x477fe000", "BFloat16": "0x7f7f0000"},
        old_cast_finite_predicate_preserved=True, check_applies_to_defined_empty_gradient=True,
        none_gradient_skip_body_unchanged=True, momentum_f32_scalar_path_unchanged=True,
        allocation_ownership_versions_and_wire_contract_unchanged=True,
        new_opcodes=[], native_executed=False, actual_torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh output directory")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source_sha256")}))


if __name__ == "__main__":
    main()

