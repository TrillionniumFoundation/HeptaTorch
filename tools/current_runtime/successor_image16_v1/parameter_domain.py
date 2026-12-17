"""Full actual2831 outer routing for the original125/127 parameter policy.

The original four complete policy bodies and complete retained command are
checked before both parameter opcodes traverse every actual outer dispatcher.
No Tensor calculation, old numerical result or altered request is used here.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
DISPATCH_SHA = "e5445dfd09559e2a451020e4032e52b3d0a8cbbdfa79fe79544d8edfa2604cd1"
POLICY_SHA = "516a1d7ed6c6b07131206c30ec4fb31537d1de524b640d21af01366d4393fe3c"
SELECTED = ("command_prefixes", "command_family_suffix", "frame_family_induction")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual2831 parameter source domain: " + message)


def load(path, raw, role):
    result = types.ModuleType(role)
    result.__file__ = str(path)
    sys.modules[role] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def source_paths():
    return [HERE / name for name in ("parameter_domain.py", "command_dispatch.py",
                                     "command_routes_basis.py", "bounded_guard.py")]


def interval_reader(original, opcode):
    """Change only the explicit input interval of three frozen proof functions."""
    need(sha(original) == DISPATCH_SHA and opcode in (125, 127),
         "complete frozen original-domain checker and one declared parameter opcode")
    text = original.decode()
    definitions = {node.name: ast.get_source_segment(text, node)
                   for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}
    changed = original
    edits = []
    for name in SELECTED:
        body = definitions[name]
        before = "minimum=0, maximum=119"
        after = "minimum=" + str(opcode) + ", maximum=" + str(opcode)
        need(body.count(before) == 1 and body.count("[0, 119]") == 1,
             "one exact full64 symbolic input interval and matching evidence interval: " + name)
        proposed = body.replace(before, after, 1).replace("[0, 119]", repr([opcode, opcode]), 1)
        restored = proposed.replace(after, before, 1).replace(repr([opcode, opcode]), "[0, 119]", 1)
        need(restored == body and changed.count(body.encode()) == 1,
             "every byte of the original proof function inverse: " + name)
        changed = changed.replace(body.encode(), proposed.encode(), 1)
        edits.append(dict(function=name, before=body, after=proposed, count=1))
    restored = changed
    for row in reversed(edits):
        need(restored.count(row["after"].encode()) == 1, "unique whole checker inverse")
        restored = restored.replace(row["after"].encode(), row["before"].encode(), 1)
    need(restored == original, "the entire source proof reader is recovered exactly")
    current = {node.name: ast.get_source_segment(changed.decode(), node)
               for node in ast.parse(changed).body if isinstance(node, ast.FunctionDef)}
    need(current.keys() == definitions.keys()
         and {name for name in definitions if definitions[name] != current[name]} == set(SELECTED),
         "no numerical, source pin, interpretation, call, loop or refusal predicate was changed")
    return load(HERE / "command_dispatch.py", changed, "actual_parameter_interval_" + str(opcode)), dict(
        original_sha256=sha(original), derived_sha256=sha(changed), opcode=opcode,
        changed_definitions=list(SELECTED), replacements=edits,
        whole_file_inverse_exact=True, HIA_source_modified=False,
        only_explicit_proof_input_interval_changed=True)


def prove(source, canonical, policy_raw):
    original = (HERE / "command_dispatch.py").read_bytes()
    need(sha(original) == DISPATCH_SHA and sha(policy_raw) == POLICY_SHA,
         "complete original source-domain checker and parameter policy")
    core = load(HERE / "command_dispatch.py", original, "actual_parameter_frozen_dispatch")
    need(core.sha(source) == core.SOURCE and core.sha(canonical) == core.CANONICAL,
         "the entire actual2831 and recovered original800 inputs")
    actual, historical = core.functions(source), core.functions(canonical)
    need(len(actual) == 2831 and len(historical) == 800, "complete source populations")
    policy = json.loads(policy_raw)
    need(set(policy["required_functions"]) == {"conv_bias_forward", "public_f32", "terror", "conv_cpu_route"},
         "all four complete original refusal predicates")
    for name, expected in policy["required_functions"].items():
        need(core.identity(actual[name]) == expected, "entire original policy body: " + name)
    command = core.rename(actual[core.LEGACY], core.LEGACY, "command")
    new = b'{"function":"native_parameterized_elu_unary"}'
    old = b'{"function":"native_parameterized_leaky_unary"}'
    need(command.count(new) == 1 and old not in command, "the sole original opcode3 target extension")
    restored = command.replace(new, old, 1)
    need(sha(restored) == policy["command_dispatch_body_sha256_at_initial_fixed933"]
         and restored.replace(old, new, 1) == command,
         "all original125/127 parameter decoding and routing bytes, with whole-body inverse")
    for name in ("getr", "getw", "frame_valid"):
        need(actual[name] == historical[name], "complete unchanged read primitive: " + name)
    basis = core.load(HERE / "command_routes_basis.py", core.BASIS, "actual_parameter_original_routes")
    guard = core.load(HERE / "bounded_guard.py", core.GUARD, "actual_parameter_bounded_guard")
    routes = []
    for opcode in (125, 127):
        interval, derivation = interval_reader(original, opcode)
        prefix = interval.command_prefixes(actual, guard)
        suffix = interval.command_family_suffix(actual, guard, basis)
        frame = interval.frame_family_induction(actual, historical, guard, basis)
        need(len(prefix) == 4 and suffix["complete_cells"] == 324
             and suffix["mutation_calls_reachable"] is False
             and frame["induction"]["arbitrary_record_opcode_interval"] == [opcode, opcode],
             "all actual prefixes, all complete family/literal partitions and every frame record")
        routes.append(dict(opcode=opcode, checker_derivation=derivation,
                           actual_prefixes=prefix, actual_family_tail=suffix,
                           complete_frame_induction=frame))
    need((HERE / "command_dispatch.py").read_bytes() == original, "shared checker remains frozen")
    return dict(schema="heptatorch.successor-image16.actual2831-parameter-source-domain.v1",
        status="PASS_COMPLETE_ACTUAL125_127_CONDITIONAL_SOURCE_DOMAIN_ONLY",
        source_sha256=core.SOURCE, canonical_source_sha256=core.CANONICAL,
        actual_functions=2831, original_policy_sha256=POLICY_SHA,
        exact_actual_function_pins=policy["required_functions"],
        actual_outer_command=core.identity(actual["command"]),
        actual_retained_command=core.identity(actual[core.LEGACY]),
        restored_original_command=core.identity(restored),
        entire_retained_body_inverse_exact=True, normalized_header_only=True,
        only_changed_retained_command_opcode=3, original_parameter_admission_opcodes=[125, 127],
        opcode125=policy["opcode125"], opcode127=policy["opcode127"], complete_actual_routes=routes,
        accepted_entry_family_domain=[0, 217, 220], opaque_original_arguments_and_returns=True,
        original_control_requests_modified=False, observed_status_used_to_select_expectations=False,
        native_execution_performed=False, numerical_qualification_transferred=False,
        original35_numerically_qualified=False,
        remaining_required=["actual caller/Owner and complete build binding", "original125/127 native controls",
                            "all33 source gates and all35 original numeric/resource/refusal readers"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--canonical", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "CPython3.12 isolated asserted complete source execution")
    need(not args.output.exists(), "independent result path")
    paths = [args.source, args.canonical, args.policy, *source_paths()]
    before = {str(p): p.read_bytes() for p in paths}
    result = prove(before[str(args.source)], before[str(args.canonical)], before[str(args.policy)])
    need(before == {str(p): p.read_bytes() for p in paths}, "all entire source and producer inputs unchanged")
    result["whole_inputs"] = {name:dict(bytes=len(raw), sha256=sha(raw)) for name, raw in before.items()}
    result["all_inputs_unchanged"] = True
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({name:result[name] for name in ("status", "source_sha256", "actual_functions",
                                                   "native_execution_performed")}, sort_keys=True))


if __name__ == "__main__":
    main()
