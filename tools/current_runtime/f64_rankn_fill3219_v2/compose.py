#!/usr/bin/env python3
"""Reconstruct the exact 3219 HIA bridge with full source gates after executor loss."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = dict(bytes=10468464, sha256="52007bfd0ee887a35a318e7d7fc94d39e0ce7d6249466c78e9ef27415344ab0f")
EXPECTED = dict(bytes=10481855, sha256="0ebdc0d312a11defea9518d44ee8c125554580c735ed0909b4647dd289e5e3c6")
PREFIX = "f64ranknfill3219_"
WRAPPED = ("u1524_rankn_fill_lookup", "u1524_rankn_fill_admit")
READONLY = ("rankn_previous_valid", "ranknmmad3128_input", "ranknmmad3128_selected", "ranknmmad3128_node", "ranknmmad3128_any")
spec = importlib.util.spec_from_file_location("whole_original_fill3132_source_utilities", HERE / "basis-compose3132.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
need, read, pin, functions, module = B.need, B.read, B.pin, B.functions, B.module


def readonly(name, raw):
    current, edits = raw, []

    def replace(old, new, count):
        nonlocal current
        need(current.count(old) == count, "exact complete readonly source substitution")
        if count:
            edits.append(dict(before=old.decode(), after=new.decode(), count=count))
            current = current.replace(old, new)

    replace(("fn " + name + "(").encode(), ("fn " + PREFIX + "readonly_" + name + "(").encode(), 1)
    for callee in READONLY:
        old = ('"function":"' + callee + '"').encode()
        new = ('"function":"' + PREFIX + "readonly_" + callee + '"').encode()
        replace(old, new, current.count(old))
    if name == "rankn_previous_valid":
        replace(b'v26:u64 = call(v21,v25) {"function":"terror"}', b'v26:u64 = const() {"value":0}', 1)
        replace(b'v38:u64 = call(v33,v37) {"function":"terror"}', b'v38:u64 = const() {"value":0}', 1)
    restored = current
    for edit in reversed(edits):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(restored.count(new) == edit["count"], "complete readonly inverse multiplicity")
        restored = restored.replace(new, old)
    need(restored == raw, "whole original predicate body inverse")
    return current, dict(original=pin(raw), derived=pin(current), edits=edits, whole_original_inverse=True)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original source gate with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = read(args.parent)
    need(pin(parent) == PARENT, "whole exact original unified3211 parent")
    before = functions(parent)
    need(len(before) == 3211 and not any(name.startswith(PREFIX) for name in before), "whole original census and new namespace")
    lock_raw = read(HERE / "inputs-lock.json")
    lock = json.loads(lock_raw)
    inputs = {str(HERE / "inputs-lock.json"): pin(lock_raw), str(args.parent): PARENT}
    for name, expected in lock["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts, "contained original source dependency")
        path = ROOT / name
        need(pin(read(path)) == expected, "whole fixed dependency " + name)
        inputs[str(path)] = expected
    originals = json.loads(read(HERE / "original-functions.json"))
    need(set(originals) == set(WRAPPED) | set(READONLY)
         and all(before[name].decode() == body for name, body in originals.items()), "seven complete original bodies")
    authored = functions(read(HERE / "kernels.hepta"))
    need(set(authored) == set(WRAPPED) | {PREFIX + "candidate"}, "two wrappers and dtype4-only candidate")
    added = {PREFIX + "candidate": authored[PREFIX + "candidate"]}
    inverses, readonly_inverses = {}, {}
    for name in WRAPPED:
        alias = PREFIX + "previous_" + name
        old, new = ("fn " + name + "(").encode(), ("fn " + alias + "(").encode()
        need(before[name].count(old) == 1, "one complete fallback declaration")
        added[alias] = before[name].replace(old, new, 1)
        need(added[alias].replace(new, old, 1) == before[name], "entire original fallback inverse")
        inverses[name] = dict(original=pin(before[name]), alias=alias, alias_pin=pin(added[alias]),
                              replacement=pin(authored[name]), complete_original_inverse=True)
    for name in READONLY:
        added[PREFIX + "readonly_" + name], readonly_inverses[name] = readonly(name, before[name])
    source = parent
    for name in WRAPPED:
        need(source.count(before[name]) == 1, "one complete body replacement")
        source = source.replace(before[name], authored[name], 1)
    suffix = b"".join(added[name] for name in sorted(added))
    source += suffix
    restored = source[:-len(suffix)]
    for name in reversed(WRAPPED):
        need(restored.count(authored[name]) == 1, "one whole inverse body")
        restored = restored.replace(authored[name], before[name], 1)
    need(restored == parent and pin(source) == EXPECTED, "whole3211 inverse and exact historical3219 HIA bytes")
    after = functions(source)
    need(len(after) == 3219 and set(after) == set(before) | set(added), "complete3219 function census")
    need(all(after[name] == body for name, body in before.items() if name not in WRAPPED),
         "all3209 other full bodies unchanged including GC/audit/backward and fill writes")
    S = module(ROOT / "tools/current_runtime/common2764_bool_bitwise_v1/compose.py", "ranknfill3219_complete_structure")
    structure = S.structural(parent, source)
    checker = module(ROOT / S.CHECKER, "ranknfill3219_complete_SSA")
    for name, body in after.items():
        checker.check_function(name, body)
    parser_module = module(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py", "ranknfill3219_complete_envelopes")
    parsed = parser_module.parse_source(source)
    need(parsed["definitions"] == after and not parsed["imports"] and not parsed["exports"], "all exact production envelopes")
    C = module(ROOT / "tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py", "ranknfill3219_complete_calls")
    external = C.check_calls({name: body.decode() for name, body in before.items()},
                             {name: body.decode() for name, body in after.items()})
    closure, closure_external = S.closure(after, sorted(set(WRAPPED) | set(added)), checker.external(before))
    pure, pure_external = S.closure(after, [PREFIX + "candidate"], set())
    forbidden = (b'"function":"putw"', b'"function":"terror"', b'"function":"typed_store"',
                 b'"function":"so_put"', b"buffer.store(", b"buffer.store_bytes(", b"buffer.try_new(", b"owner.drop(")
    need(not pure_external and all(not any(token in after[name] for token in forbidden) for name in pure),
         "complete candidate closure has no writes, allocations, error publication or external calls")
    need(all(pin(read(path)) == expected for path, expected in inputs.items()), "all full source inputs unchanged")
    report = dict(schema="heptatorch.f64-rankn-fill3219.complete-source.v2", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT, source=pin(source), functions=3219, changed_functions=list(WRAPPED), added_functions=sorted(added),
        unchanged_parent_functions=3209, complete_parent_inverse=True, whole_function_inverses=inverses,
        complete_readonly_derivations=readonly_inverses, readonly_admission_closure=pure,
        complete_dependency_closure=closure, complete_external_dependency_closure=closure_external,
        exact_external_calls=external, all3219_function_SSA_checked=True, structure=structure,
        strict_source_parser={key: parsed[key] for key in ("functions", "blocks", "instructions")},
        inputs=inputs, all_complete_inputs_unchanged=True, dtype4_only=True,
        private_gradient_binding_candidate_excluded=True, full3132_fallback_preserved=True,
        all_rankn_GC_audit_and_backward_functions_unchanged=True,
        existing_fill_address_store_no_grad_Version_and_rollback_unchanged=True,
        historical_HIA_bytes_reconstructed_exactly=True, historical_lost_raw_qualification_transferred=False,
        native_executed=False, Torch_executed=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed_functions", "added_functions")}), flush=True)


if __name__ == "__main__":
    main()
