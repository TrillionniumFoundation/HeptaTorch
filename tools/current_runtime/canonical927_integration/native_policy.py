"""Pin actual HIA parameter admission behind the explicit old-wire successors."""
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def verify_policy(source):
    raw=(HERE/'native-policy.json').read_bytes();policy=json.loads(raw)
    functions={m[1].decode():m[0] for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',source,re.M|re.S)}
    assert len(functions)==933,'actual final 933-function integrated source required'
    for name,pin in policy['required_functions'].items():
        assert name in functions and sha(functions[name])==pin['sha256'] and len(functions[name])==pin['bytes'],name
    assert sha(functions['command'])==policy['command_dispatch_body_sha256_at_initial_fixed933'],'complete opcode125/127 input decoding and routing unchanged'
    return dict(status='SOURCE_POLICY_ONLY_NATIVE_NOT_RUN',source_sha256=sha(source),
        policy_sha256=sha(raw),complete_dispatch_sha256=sha(functions['command']),
        exact_function_pins=policy['required_functions'],opcode125=policy['opcode125'],opcode127=policy['opcode127'],
        observed_status_used_to_select_expectations=False,native_execution_performed=False)
