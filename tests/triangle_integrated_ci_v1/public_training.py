"""Bind actual public None returns, unchanged Tensor gates and their raw-response control."""
import json
from pathlib import Path

def read(reader, need, fields, counts):
    root = reader.evidence / 'public-owned-native'
    replay_root = reader.evidence / 'public-owned-replay'
    actual = reader.read(root / 'report.json')
    replay = reader.read(replay_root / 'report.json')
    reference = reader.read(reader.evidence / 'owned-reference-read.json')
    common = dict(cases=48, counts=counts, frames=7494, owner_observations=4560, rollback_frames=480,
        gradient_injected_by_test=False, actual_torch_tensor_state_comparison=True,
        native_mode0_python_none_return_qualified=False)
    fields(actual, dict(status='PASS_NATIVE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL',
        native_executed=True, **common), 'unchanged complete primary public-run native gate')
    fields(replay, dict(status='PASS_COMPLETE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL_READBACK',
        complete_owner_bytes_read=3187549440, native_executed_by_reader=False,
        torch_executed_by_reader=False, original_evidence_modified=False, **common),
        'unchanged complete primary public-run raw replay')
    need(actual['reference'] == replay['reference'] == reference, 'same complete actual48 numerical reference')
    reader.image(actual['build'], reader.read(reader.evidence / 'build-after.json'))
    need(actual['build'] == actual['post_execution_build'] == replay['build'],
         'same complete common image throughout actual public calls and replay')
    reader.sources(actual, root)
    reader.bind(root / 'report.json', replay['original_report'])
    inventory = reader.exact_inventory(root, replay['original_inventory'])
    need(inventory == dict(files=replay['complete_original_files'], bytes=replay['complete_original_bytes']),
         'every complete original public-run native byte was replayed')
    publics = []
    for mode, directory, primary in (('native', root, actual), ('replay', replay_root, replay)):
        public = reader.read(directory / 'public-entry-report.json')
        status = 'PASS_NATIVE_PUBLIC_F32_OWNED_STEP48' if mode == 'native' else 'PASS_COMPLETE_PUBLIC_F32_OWNED_STEP48_REPLAY'
        fields(public, dict(status=status, mode=mode, cases=48, public_successful_steps=432,
            public_none_results=432, actual_torch_none_results=432, native_stale_optimizer_errors=48,
            python_none_return_qualified=True, numerical_arithmetic_in_frontend=False,
            actual_torch_executed_here=False, native_executed_here=(mode == 'native'),
            public_reference_comparison_complete=True, all_original_inputs_unchanged=True,
            complete_original_native_execute_unchanged=True,
            complete_original_tensor_optimizer_owner_predicates_unchanged=True,
            all_native_requests_and_recorded_frames_unchanged=True,
            original_native_mode0_return_flag_modified=False,
            transport_error_is_not_claimed_as_torch_optimizer_exception=True,
            native_tensor_state_counts=counts, primary_status=primary['status']),
            'complete actual public-call and response-byte replay contract')
        need(public['reference'] == reference, 'public None observations use the exact complete fresh actual reference')
        reader.bind(directory / 'report.json', public['primary_report'])
        reader.bind(directory / 'public-events.jsonl', public['public_events'])
        for path, expected in public['source_inputs'].items():
            reader.bind(path, expected)
        publics.append(public)
    need(publics[0]['source_inputs'] == publics[1]['source_inputs']
         and publics[0]['public_events'] == publics[1]['public_events'],
         'all complete frontend and original gate inputs and all actual events are unchanged')
    events = [json.loads(line) for line in (root / 'public-events.jsonl').read_bytes().splitlines()]
    need(len(events) == len({row['label'] for row in events}) == 480,
         'complete unique actual public-call and stale-control census')
    success = [row for row in events if row['returned_none'] is True]
    failed = [row for row in events if row['returned_none'] is False]
    need(len(success) == 432 and all(row['transport_status'] == 0 and row['error'] is None for row in success)
         and len(failed) == 48 and all(row['transport_status'] == row['error']['status'] == 1
             and row['label'].endswith(':stale-optimizer') for row in failed),
         'all 432 actual public None returns and 48 explicitly separate native errors')
    need((root / 'public-events.jsonl').read_bytes() == (replay_root / 'public-events.jsonl').read_bytes(),
         'every public request/response hash and observed return replays byte for byte')
    control_root = reader.evidence / 'public-owned-integrity-control'
    control = reader.read(control_root / 'report.json')
    fields(control, dict(status='PASS_CHANGED_PUBLIC_RETURN_CLAIM_REJECTED', reader_exit_code=1,
        changed_event_index=0, changed_field='returned_none', original_value=True, changed_value=False,
        changed_event_file_identity_explicitly_rebound=True, complete_owner_bytes_replayed=3187549440,
        original_evidence_unchanged=True, all_other_private_files_unchanged=True,
        native_executed=False, torch_executed=False), 'actual full-response public-return corruption control')
    need(control['original_inventory'] == replay['original_inventory']
         and control['complete_original_files'] == inventory['files']
         and control['complete_original_bytes'] == inventory['bytes']
         and control['unchanged_private_files'] == inventory['files'] - 2,
         'complete original public evidence and exact two changed claim/identity files')
    changed = control['changed_inventory']; original = control['original_inventory']
    need(set(changed) == set(original) and {name for name in original if original[name] != changed[name]}
         == {'public-events.jsonl', 'public-entry-report.json'}, 'only one public claim and its explicit identity binding changed')
    reader.exact_inventory(control_root / 'changed-native', changed)
    reader.bind(root / 'public-entry-report.json', control['original_public_report'])
    reader.bind(control_root / 'changed-native/public-entry-report.json', control['changed_public_report'])
    reader.bind(reader.repository / 'tests/triangle_owned_training_public_v1/run.py', control['reader'])
    reader.bind(reader.repository / 'tests/triangle_owned_training_public_v1/negative.py', control['controller'])
    for name in ('stdout', 'stderr'):
        reader.bind(control_root / (name + '.bin'), control[name])
    reason = 'all actual public calls replay from complete original response bytes'
    need(control['expected_stderr_fragment'] == reason
         and reason.encode() in (control_root / 'stderr.bin').read_bytes(), 'the public event comparison caused the refusal')
    reader.bind(control_root / 'reader/report.json', control['primary_raw_replay'])
    primary = reader.read(control_root / 'reader/report.json')
    fields(primary, dict(status='PASS_COMPLETE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL_READBACK',
        complete_owner_bytes_read=3187549440, **common), 'all original Tensor predicates passed before public claim refusal')
    need(primary['original_inventory'] == changed and primary['build'] == actual['build'],
         'complete changed-copy raw replay used the same image and every retained original byte')
    reader.bind(control_root / 'reader/public-entry-report.json', control['refused_public_report'])
    fields(reader.read(control_root / 'reader/public-entry-report.json'),
           dict(status='FAIL_PUBLIC_F32_OWNED_STEP48', message=reason), 'specific public return claim rejected')
    command = control['command']
    need(command[1:4] == ['-I', '-S', '-B']
         and Path(command[4]).resolve() == reader.repository / 'tests/triangle_owned_training_public_v1/run.py'
         and command[command.index('--mode') + 1] == 'replay', 'actual original pure public reader executed')
    for option, path in (('--native', control_root / 'changed-native'),
        ('--runtime', reader.application / 'native-first/heptatorch'),
        ('--build-report', reader.application / 'report.json'), ('--reference', reader.evidence / 'owned-reference')):
        need(command.count(option) == 1 and Path(command[command.index(option) + 1]).resolve() == path.resolve(),
             'exact original public control input: ' + option)
    return dict(cases=48, public_successful_steps=432, public_none_results=432,
        actual_torch_none_results=432, native_stale_optimizer_errors=48,
        complete_owner_bytes_read=3187549440, complete_original_files=inventory['files'],
        native_status=publics[0]['status'], replay_status=publics[1]['status'],
        negative_status=control['status'], python_none_return_qualified=True,
        native_mode0_python_none_return_qualified=False, numerical_arithmetic_in_frontend=False)
