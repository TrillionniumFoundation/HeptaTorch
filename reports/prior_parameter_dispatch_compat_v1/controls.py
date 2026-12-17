"""Explicit source refusals; no Tensor or native qualification is performed."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HERE = ROOT / 'repository/tools/current_runtime/successor_image16_v1'
path = HERE / 'parameter_dispatch_compat.py'
spec = importlib.util.spec_from_file_location('parameter_compat_controls', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
dispatch = (HERE / 'command_dispatch.py').read_bytes()
parameter = (HERE / 'parameter_domain.py').read_bytes()
original_pin = module.ACTUAL_DISPATCH
records = []


def rejected(label, action, bypass_actual_outer_pin=False):
    try:
        action()
    except (ValueError, KeyError, SyntaxError) as exc:
        records.append(dict(label=label, rejected=True, bypass_actual_outer_pin=bypass_actual_outer_pin,
                            error_type=type(exc).__name__, error=str(exc)))
    else:
        raise AssertionError('accepted deliberate source mutation: ' + label)
    finally:
        module.ACTUAL_DISPATCH = original_pin


def altered(before, after):
    assert len(before) == len(after) and dispatch.count(before) >= 1
    return dispatch.replace(before, after, 1)


def semantic(label, changed):
    def run():
        module.ACTUAL_DISPATCH = hashlib.sha256(changed).hexdigest()
        module.dispatch_inverse(changed)
    rejected(label, run, True)


_, representation = module.dispatch_inverse(dispatch)
derived, repeated, reader = module.derive_parameter(parameter, dispatch)
assert representation == repeated and reader['changed_definitions'] == []
assert module.definitions(derived) == module.definitions(parameter)
rejected('actual dispatcher omitted final newline', lambda: module.dispatch_inverse(dispatch[:-1]))
rejected('historical dispatcher falsely supplied as actual',
         lambda: module.dispatch_inverse(dispatch.replace(b'uses=[list(use) for use in uses]', b'uses=uses', 1)))
semantic('source opcode upper endpoint changed after refreshed actual pin',
         altered(b'minimum=0, maximum=119', b'minimum=0, maximum=118'))
semantic('source opcode lower endpoint changed after refreshed actual pin',
         altered(b'minimum=0, maximum=119', b'minimum=1, maximum=119'))
semantic('literal comparison inventory equality inverted after refreshed actual pin',
         altered(b'set(comparisons) == set(expected_literals)', b'set(comparisons) != set(expected_literals)'))
semantic('one original argument-return predicate inverted after refreshed actual pin',
         altered(b'value == result', b'value != result'))
semantic('complete fixed source pin changed after refreshed actual pin',
         altered(b'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963',
                 b'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a962'))
rejected('parameter physical reread predicate weakened',
         lambda: module.derive_parameter(parameter.replace(b'== original, "shared checker remains frozen"',
                                                          b'!= original, "shared checker remains frozen"', 1), dispatch))
rejected('parameter opcode127 replaced by126',
         lambda: module.derive_parameter(parameter.replace(b'for opcode in (125, 127):',
                                                          b'for opcode in (125, 126):', 1), dispatch))
rejected('parameter exact-body policy check inverted',
         lambda: module.derive_parameter(parameter.replace(b'core.identity(actual[name]) == expected',
                                                          b'core.identity(actual[name]) != expected', 1), dispatch))
assert module.ACTUAL_DISPATCH == original_pin
assert (HERE/'parameter_domain.py').read_bytes() == parameter
assert (HERE/'command_dispatch.py').read_bytes() == dispatch
result = dict(schema='heptatorch.parameter-dispatch-compat.source-controls.v1',
    status='PASS_COMPLETE_INVERSES_AND_ALL_TEN_SOURCE_REFUSALS', positive_controls=2,
    rejected_controls=len(records), semantic_controls_bypassing_actual_outer_pin=5,
    controls=records, complete_original_dispatch_inverse=representation,
    complete_original_parameter_inverse=reader, original_inputs_unchanged=True,
    native_executed=False, Torch_executed=False, source33_qualified=False)
target = ROOT/'controls-result.json'
assert not target.exists()
target.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('status','positive_controls','rejected_controls',
    'semantic_controls_bypassing_actual_outer_pin')},sort_keys=True))
