#!/usr/bin/env python3
"""Actual972 parameter admission for unchanged original opcode125/127 controls."""
import hashlib,importlib.util,json,re
from pathlib import Path
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
ANCESTOR="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
READER="6a909d2fda8cdf557e5815636ffeb0321dbf17c3644899b4923c88c679a1e670"
POLICY="516a1d7ed6c6b07131206c30ec4fb31537d1de524b640d21af01366d4393fe3c"
ANCESTOR_PATH=Path("/home/qq/heptatorch-cbbf7222-20261208/native933-full32-preflight-v1/candidate/native/runtime.hepta")
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def verify_policy(source,repository,bind):
    repository=Path(repository).resolve(strict=True)
    need(sha(source)==SOURCE,"only the exact physically built972 source is admitted")
    here=repository/"tools/current_runtime/canonical927_integration"
    policy_raw=bind(here/"native-policy.json",POLICY)
    reader_raw=bind(here/"native_policy.py",READER)
    policy=json.loads(policy_raw)
    pattern=rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n"
    actual={m[1].decode():m[0] for m in re.finditer(pattern,source,re.M|re.S)}
    ancestor=bind(ANCESTOR_PATH,ANCESTOR)
    old={m[1].decode():m[0] for m in re.finditer(pattern,ancestor,re.M|re.S)}
    need(len(actual)==972 and len(old)==933,"both complete explicitly labelled function inventories")
    for name,pin in policy["required_functions"].items():
        need(name in actual and actual[name]==old[name]
            and sha(actual[name])==pin["sha256"] and len(actual[name])==pin["bytes"],
            "every original125/127 parameter predicate is unchanged in actual972: "+name)
    before=b'{"function":"native_parameterized_leaky_unary"}'
    after=b'{"function":"native_parameterized_threshold_unary"}'
    command=actual["command"]
    need(command.count(after)==1 and before not in command
         and command.replace(after,before,1)==old["command"]
         and sha(old["command"])==policy["command_dispatch_body_sha256_at_initial_fixed933"],
         "only the unary3 destination changes; entire125/127 input decoding and routing remain exact")
    spec=importlib.util.spec_from_file_location("canonical972_historical933_parameter_policy",here/"native_policy.py")
    original=importlib.util.module_from_spec(spec)
    exec(compile(reader_raw,str(here/"native_policy.py"),"exec",dont_inherit=True,optimize=0),original.__dict__)
    historical=original.verify_policy(ancestor)
    need(historical["source_sha256"]==ANCESTOR,"the old policy is explicitly checked on its historical933 source")
    return dict(schema="heptatorch.canonical972.parameter-admission-source-policy.v1",
        status="PASS_ACTUAL972_PARAMETER_SOURCE_POLICY_ONLY",source_sha256=SOURCE,functions=972,
        exact_actual_function_pins=policy["required_functions"],
        actual_command_sha256=sha(command),historical_command_sha256=sha(old["command"]),
        command_whole_body_inverse_exact=True,only_changed_command_opcode=3,
        original_parameter_admission_opcodes=[125,127],
        original_control_requests_unchanged=True,original_policy_sha256=POLICY,
        historical933_policy_subject="original933 source only; not actual972 execution",
        historical933_source_policy=historical,
        observed_status_used_to_select_expectations=False,
        native_execution_performed=False,numerical_qualification_transferred=False)
