import copy
import hashlib
import json
import sys
from pathlib import Path

OLD_JOB = '1a2ca9f61c9-13a23-1bda'
DIGEST = '699fd8da0201392ae73537ccfce1223d9ec9de538ab64e4c134fa3e78f9a2ded'
OLD_KEY = 'heptatorch-r56-current110-source147-full-source-v1'
NEW_KEY = 'heptatorch-r56-current110-source147-full-source-after-fence-v1'
ORIGINAL_SHA = '5dd7545008b2c5e41d1985d1b53433c16a4949dfbcc8640fa4b6abe441d0d104'
FENCE_SHA = '114dae91642f2513e51cf584d48eb5894bc05bb641248663b5df1cc64e2a1355'
H = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
SERVICES = ['hepta-runtime-job-' + OLD_JOB, 'heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service']
FILES = {
    'inner_report': H + '/r56-current110-source147-proposal-v1/REPORT.json',
    'inner_handoff': H + '/r56-current110-source147-proposal-v1/HANDOFF.json',
    'local_index': H + '/r56-current110-source147-proposal-v1/ACTUAL_LOCAL_SOURCE_INDEX.json',
    'outer_report': H + '/r56-current110-source147-actual-v1/FINAL_REPORT.json',
    'outer_handoff': H + '/r56-current110-source147-actual-v1/HANDOFF.json',
    'outer_artifacts': H + '/r56-current110-source147-actual-v1/ALL_ARTIFACTS.json',
    'receipt': H + '/r56-current110-source147-actual-v1/receipts/r56-current110-source147-ci-v1/RECEIPT.json',
}
HELPERS = {
    'qualified_legacy_start_helper_sha256': 'b4a01e3fb1f7f24b174948d804dab7857e339900d36f29436e1023750166c2ec',
    'qualified_current_start_helper_sha256': 'e7553bc03e50bef586c6d21e3a67640312b768f1cda9f6224decdf5ee64ca167',
    'qualified_current_start_closure_sha256': 'b0687ba1388094a5e90977dd5d189d7ce7f4acd765da25aa3effb8358f15b79c',
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def verify_values(retire, status, services, requests, absent, original):
    need(len(original) == 562 and hashlib.sha256(original).hexdigest() == ORIGINAL_SHA, 'complete original launch')
    for record in (retire, status):
        need(record['schema'] == 'hepta.process-retire-unobserved-result.v2', 'official v2 schema')
        need(record['job_id'] == OLD_JOB and record['request_digest'] == DIGEST, 'same original identity')
        need(record['state'] == 'retired_unobserved' and record['audit_recorded'] is True, 'actual retirement state')
        need(record['future_original_launch_fenced'] is True, 'future original launch fenced')
        need(record['original_request_must_not_be_replayed'] is True, 'old launch forbidden')
        need(record['historical_execution_outcome'] == 'unknown', 'history remains unknown')
        need(record['current_process_quiescence_verified'] is False, 'do not manufacture global quiescence')
        need(record['business_effects_reverted'] is False, 'do not manufacture reverted effects')
        need(record['fence_bytes'] == 1116 and record['fence_sha256'] == FENCE_SHA, 'exact immutable fence')
        need(record['retirement_profile'] == 'hepta.launch-retirement-qualified-helpers.v2', 'qualified profile')
        need(record['unit'] == SERVICES[0], 'original runtime unit')
        need(record['job_dir'] == '/home/qq/.local/state/hepta-runtime-mac-worker/jobs/' + OLD_JOB, 'original job directory')
        need(record['directory_identity'] == {'device': 66306, 'inode': 111041936, 'uid': 1000}, 'same directory identity')
        need(record['launch_lock_identity'] == {'device': 66306, 'inode': 111041938, 'uid': 1000}, 'same original launch lock')
        need({key: record[key] for key in HELPERS} == HELPERS, 'qualified helper identities')
    need(retire['retirement_publication_confirmed'] is True and retire['reused_retirement'] is False, 'actual original fence publication')
    need(status['status_authoritative'] is True and status['authority_scope'] == 'current_fence_only', 'authoritative fence-only status')
    need(status['historical_output_available'] is False and status['output_complete'] is False, 'no historical output claim')
    need(status['outcome'] == 'historical_unknown' and status['automatic_retry'] is False, 'unknown without retry')
    need(status['reused_retirement'] is True and status['retirement_publication_confirmed'] is False, 'status is readback, not a new publication')
    need(status['retirement_observed_unix_ms'] >= retire['retirement_observed_unix_ms'], 'post-publication status ordering')
    need(requests == {'host': 'ai395', 'files': FILES}, 'seven exact requested paths')
    need(set(absent) == set(FILES), 'all seven current outputs checked')
    for role, raw in absent.items():
        parent = 'r56-current110-source147-proposal-v1' if role in ('inner_report', 'inner_handoff', 'local_index') else 'r56-current110-source147-actual-v1'
        expected = "remote helper on ai395-lan failed with 1\nstdout:\n\nstderr:\nFileNotFoundError: [Errno 2] No such file or directory: '" + parent + "'"
        need(raw == expected, 'exact post-fence parent absence: ' + role)
    need(set(services) == {'services'} and len(services['services']) == 2, 'two exact scoped services')
    need([row['name'] for row in services['services']] == SERVICES, 'exact runtime and SOURCE unit names')
    for service in services['services']:
        need(service['resolution'] == 'not_found' and service['resolution_complete'] is True and service['exit_code'] == 0, 'complete not-found service observation')
        need(service['properties'] == {'LoadState': 'not-found'}, 'no loaded service')
        need([row['scope'] for row in service['observations']] == ['system', 'user'], 'both original service scopes')
        for observation in service['observations']:
            need(observation['exit_code'] == 0 and observation['observation_complete'] is True, 'complete scope observation')
            need(observation['properties_truncated'] == [] and observation['stderr_truncated'] is False and observation['stderr'] == '', 'untruncated scope observation')
            props = observation['properties']
            need(props['LoadState'] == 'not-found' and props['ActiveState'] == 'inactive' and props['SubState'] == 'dead', 'no current task service')
            need(props['MainPID'] == '0' and props['InvocationID'] == '', 'no current invocation identity')
    before = json.loads(original)
    need(before['host'] == 'ai395' and before['idempotency_key'] == OLD_KEY, 'original operation and host')
    need(before['executable'] == '/usr/bin/python3' and before['args'] == ['-I', '-S', '-B', H + '/r56-current110-source147-controls-v1/RUN_SOURCE_CURRENT.py'], 'original complete SOURCE executable')
    need(before['cwd'] == H + '/r56-current110-source147-controls-v1' and before['env'] == {'PYTHONHASHSEED': '0'}, 'original input root and environment')
    need(before['memory_max_bytes'] == 2147483648 and before['timeout_seconds'] == 420 and before['nice'] == 19, 'original outer resources')
    need(set(before) == {'args', 'cwd', 'env', 'executable', 'host', 'idempotency_key', 'memory_max_bytes', 'nice', 'timeout_seconds'}, 'no new launch fields')
    old_literal, new_literal = json.dumps(OLD_KEY).encode(), json.dumps(NEW_KEY).encode()
    need(original.count(old_literal) == 1, 'unique identity edit')
    after = original.replace(old_literal, new_literal)
    need(after.replace(new_literal, old_literal) == original, 'complete launch inverse')
    wanted = copy.deepcopy(before)
    wanted['idempotency_key'] = NEW_KEY
    need(json.loads(after) == wanted, 'single exact identity leaf change')
    return after


def verify(root):
    root = Path(root)
    manifest = json.loads((root / 'INPUTS.json').read_bytes())
    for row in manifest:
        need(pin((root / row['path']).read_bytes()) == row['pin'], 'whole original input: ' + row['path'])
    get = lambda name: json.loads((root / name).read_bytes())
    original = (root / 'SOURCE_EXECUTION_ARGS.original.json').read_bytes()
    after = verify_values(get('OFFICIAL_RETIRE.raw.json'), get('STATUS_AFTER_FENCE.raw.json'), get('SERVICES_AFTER_FENCE.raw.json'), get('FILE_INFO_REQUESTS.json'), {role: (root / 'after' / (role + '.raw.txt')).read_text() for role in FILES}, original)
    need((root / 'SOURCE_EXECUTION_ARGS.after-fence.json').read_bytes() == after, 'frozen new operation launch')
    inverse = get('SOURCE_EXECUTION_ARGS.whole-inverse.json')
    need(inverse['original'] == pin(original) and inverse['after'] == pin(after), 'full inverse endpoint pins')
    need(inverse['original_complete_utf8'].encode() == original and inverse['after_complete_utf8'].encode() == after, 'both complete launch bodies')
    return {'schema': 'heptatorch.current110.source147.after-official-fence-check.v1',
            'status': 'PASS_OFFICIAL_FENCE_AND_EXACT_TASK_ISOLATION_FOR_NEW_INDEPENDENT_OPERATION_ONLY',
            'original_job': OLD_JOB, 'original_request_digest': DIGEST,
            'historical_execution_outcome': 'unknown', 'current_process_quiescence_verified': False,
            'task_specific_current_service_observations': 'system and user units absent; no PID or invocation',
            'task_specific_current_output_parents': 'seven exact reads report proposal/actual parents absent',
            'source_result': None, 'original32_result': None,
            'new_launch': pin(after), 'only_changed_launch_field': 'idempotency_key',
            'inner_source_cpu_seconds': 180, 'outer_wall_seconds': 420,
            'memory_max_bytes': 2147483648, 'original_control_population': 147}


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1]), indent=2, sort_keys=True))
