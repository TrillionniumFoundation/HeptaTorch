import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('gate', ROOT / 'VERIFY_AFTER_OFFICIAL_FENCE.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
get = lambda n: json.loads((ROOT / n).read_bytes())
base = [get('OFFICIAL_RETIRE.raw.json'), get('STATUS_AFTER_FENCE.raw.json'), get('SERVICES_AFTER_FENCE.raw.json'), get('FILE_INFO_REQUESTS.json'), {r: (ROOT / 'after' / (r + '.raw.txt')).read_text() for r in gate.FILES}, (ROOT / 'SOURCE_EXECUTION_ARGS.original.json').read_bytes()]
results = [{'name': 'actual_complete_raw_inputs_and_single_launch_inverse', 'pass': gate.verify(ROOT)['source_result'] is None}]


def refuse(name, mutate):
    args = copy.deepcopy(base)
    mutate(args)
    try:
        gate.verify_values(*args)
    except (ValueError, KeyError) as exc:
        results.append({'name': name, 'pass': True, 'refusal': str(exc)})
    else:
        raise AssertionError(name)


for field, bad in [('future_original_launch_fenced', False), ('retirement_publication_confirmed', False), ('historical_execution_outcome', 'success'), ('current_process_quiescence_verified', True), ('business_effects_reverted', True), ('request_digest', '0' * 64), ('job_id', 'different'), ('fence_sha256', '0' * 64), ('original_request_must_not_be_replayed', False), ('state', 'running')]:
    refuse('retire_' + field, lambda a, f=field, v=bad: a[0].__setitem__(f, v))
for field, bad in [('status_authoritative', False), ('authority_scope', 'historical_execution'), ('automatic_retry', True), ('historical_output_available', True), ('output_complete', True), ('reused_retirement', False), ('retirement_publication_confirmed', True)]:
    refuse('readback_' + field, lambda a, f=field, v=bad: a[1].__setitem__(f, v))
refuse('different_original_lock', lambda a: a[1]['launch_lock_identity'].__setitem__('inode', 1))
refuse('different_qualified_helper', lambda a: a[0].__setitem__('qualified_current_start_helper_sha256', '0' * 64))
for role in gate.FILES:
    refuse('missing_absence_' + role, lambda a, r=role: a[4].pop(r))
refuse('file_exists_instead_of_missing', lambda a: a[4].__setitem__('inner_report', '{}'))
refuse('wrong_requested_path', lambda a: a[3]['files'].__setitem__('inner_report', '/wrong/REPORT.json'))
refuse('missing_user_scope', lambda a: a[2]['services'][1]['observations'].pop())
refuse('active_source_unit', lambda a: a[2]['services'][1]['observations'][1]['properties'].__setitem__('ActiveState', 'active'))
refuse('live_source_pid', lambda a: a[2]['services'][1]['observations'][0]['properties'].__setitem__('MainPID', '42'))
refuse('incomplete_unit_observation', lambda a: a[2]['services'][1]['observations'][0].__setitem__('observation_complete', False))
refuse('different_original_launch', lambda a: a.__setitem__(5, a[5].replace(b'420', b'421')))
assert all(row['pass'] for row in results)
print(json.dumps({'schema': 'heptatorch.current110.source147.fence-check-tests.v1', 'scope': 'actual fence/isolated output observations and pure mutation refusals only; no SOURCE execution', 'checks': results, 'check_count': len(results), 'source_result': None, 'original32_result': None}, indent=2, sort_keys=True))
