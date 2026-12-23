"""Actual successor125/127 policy with the entire command-body inverse."""
import hashlib
import json
from pathlib import Path
import re
import sys
import types

POLICY = "516a1d7ed6c6b07131206c30ec4fb31537d1de524b640d21af01366d4393fe3c"
ORIGINAL_READER = "6a909d2fda8cdf557e5815636ffeb0321dbf17c3644899b4923c88c679a1e670"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("successor parameter policy: " + message)


def verify_policy(source, repository, bind):
    need(not sys.flags.optimize and __debug__, "all source predicates enabled")
    repository = Path(repository)
    need(repository.is_absolute() and repository.resolve(strict=True) == repository,
         "physical actual observer repository")
    here = repository / "tools/current_runtime/successor_admission"
    bind(Path(__file__).resolve())
    path = here / "runtime.py"
    runtime = types.ModuleType("successor_policy_actual_runtime")
    runtime.__file__ = str(path)
    exec(compile(bind(path), str(path), "exec", dont_inherit=True, optimize=0), runtime.__dict__)
    profile = runtime.profile(bind)
    need(type(source) is bytes and sha(source) == profile["source_sha256"],
         "complete source of the admitted actual successor")
    original = repository / "tools/current_runtime/canonical927_integration"
    raw = bind(original / "native-policy.json", POLICY)
    bind(original / "native_policy.py", ORIGINAL_READER)
    policy = json.loads(raw)
    functions = {m[1].decode():m[0] for m in re.finditer(
        rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", source, re.M | re.S)}
    need(len(functions) == profile["functions"], "complete source-derived function denominator")
    for name, pin in policy["required_functions"].items():
        need(name in functions and sha(functions[name]) == pin["sha256"]
             and len(functions[name]) == pin["bytes"], "entire original parameter predicate: " + name)
    command, actual_parameter_domain = _complete_actual_parameter_command(source, repository, bind, runtime)
    pattern = rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
    destinations = re.findall(pattern, command)
    need(len(destinations) == 1 and destinations[0].decode() in functions,
         "one source-admitted unary3 delegation destination")
    current = b'{"function":"' + destinations[0] + b'"}'
    previous = b'{"function":"native_parameterized_leaky_unary"}'
    need(command.count(current) == 1, "one exact entire unary destination literal")
    restored = command.replace(current, previous, 1)
    need(sha(restored) == policy["command_dispatch_body_sha256_at_initial_fixed933"],
         "every other original command byte, including125/127 decoding and routing")
    return dict(schema="heptatorch.successor.parameter-admission-source-policy.v1",
        status="PASS_ACTUAL_SUCCESSOR_PARAMETER_SOURCE_POLICY_ONLY",
        source_sha256=sha(source), functions=profile["functions"], units=profile["units"],
        exact_actual_function_pins=policy["required_functions"], original_policy_sha256=POLICY,
        actual_command_sha256=sha(functions["command"]), original_command_sha256=sha(restored),
        normalized_source_only_inner_sha256=sha(command), actual_parameter_source_domain=actual_parameter_domain,
        only_changed_command_opcode_scope="explicitly normalized retained inner command",
        actual_unary3_destination=destinations[0].decode(), command_whole_body_inverse_exact=True,
        only_changed_command_opcode=3, original_parameter_admission_opcodes=[125, 127],
        original_control_requests_unchanged=True, observed_status_used_to_select_expectations=False,
        native_execution_performed=False, numerical_qualification_transferred=False)

def _complete_actual_parameter_command(source, repository, bind, runtime):
    path = repository / "tools/current_runtime/successor_admission/remaining33_domains_v1/parameter_domain.py"
    raw = bind(path)
    helper = types.ModuleType("remaining33_actual_parameter_domain")
    helper.__file__ = str(path)
    sys.modules[helper.__name__] = helper
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    canonical, inverse = runtime.restore_canonical(source, bind)
    command, proof = helper.prove(source, canonical, bind)
    proof["complete_actual_source_inverse"] = inverse
    need(proof["source_sha256"] == sha(source) and inverse["source_sha256"] == sha(source)
         and inverse["whole_source_inverse_exact"] is True and inverse["whole_round_trip_exact"] is True,
         "entire current source and separately proved original parameterized domain")
    return command, proof
