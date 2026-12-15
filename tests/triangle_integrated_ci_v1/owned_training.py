"""Bind all original genuine-backward training48 records without changing their gates."""
from pathlib import Path

POPULATION = 'b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543'
COUNTS = dict(cases=48, backward_calls=192, parameter_updates=192, none_gradient_steps=240,
    optimizer_calls=432, zero_grad_calls=192, step_prefix_rollbacks=192,
    zero_grad_prefix_rollbacks=192, stale_optimizer_refusals=48, stale_parameter_refusals=48)

def read(reader, need, fields):
    root = reader.evidence / 'owned-native'
    native = reader.read(root / 'report.json')
    replay = reader.read(reader.evidence / 'owned-replay/report.json')
    reference = reader.read(reader.evidence / 'owned-reference-read.json')
    common = dict(cases=48, counts=COUNTS, frames=7494, owner_observations=4560,
                  rollback_frames=480, gradient_injected_by_test=False,
                  actual_torch_tensor_state_comparison=True, native_mode0_python_none_return_qualified=False)
    fields(native, dict(status='PASS_NATIVE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL',
        native_executed=True, torch_executed_by_this_process=False,
        native_optimizer_abi='kind0 mode0 u64 acknowledgment one', planned_cases=48,
        population_sha256=POPULATION, **common), 'all original genuine backward-to-SGD native trajectories')
    fields(replay, dict(status='PASS_COMPLETE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL_READBACK',
        complete_owner_bytes_read=3187549440, native_executed_by_reader=False,
        torch_executed_by_reader=False, original_evidence_modified=False, **common),
        'all original training gradients, state, rollback and raw Owner replay')
    fields(reference, dict(status='PASS_COMPLETE_ACTUAL_TORCH_TRIANGLE_OWNED_TRAINING_REFERENCE_READBACK',
        cases=48, population_sha256=POPULATION,
        counts=dict(success=48, error=0, backward_success=192, backward_error=0)),
        'complete independent actual training population')
    need(native['reference'] == replay['reference'] == reference,
         'the exact fresh actual reference was used for every original native and replay trajectory')
    reader.bind(reader.evidence / 'owned-reference/report.json', reference['reference_report'])
    reader.bind(reader.evidence / 'owned-reference/cases.jsonl.gz', reference['observations'])
    reader.image(native['build'], reader.read(reader.evidence / 'build-after.json'))
    need(native['build'] == native['post_execution_build'] == replay['build'],
         'all original source, cold products and complete build proofs are unchanged')
    reader.sources(native, root)
    reader.bind(root / 'report.json', replay['original_report'])
    inventory = reader.exact_inventory(root, replay['original_inventory'])
    need(inventory == dict(files=replay['complete_original_files'], bytes=replay['complete_original_bytes']),
         'every original training file and byte is bound to the complete pure reader')
    controls_root = reader.evidence / 'owned-integrity-control'
    controls = reader.read(controls_root / 'report.json')
    fields(controls, dict(status='PASS_CHANGED_TRAINING_GRADIENT_AND_COUNT_REJECTED',
        original_evidence_unchanged=True, other_private_files_unchanged=True,
        native_executed=False, torch_executed=False), 'original gradient and count corruption controls')
    reader.bind(reader.repository / 'tests/triangle_owned_training_v1/negative.py', controls['control_source'])
    need(controls['original_inventory'] == replay['original_inventory']
         and controls['complete_original_files'] == inventory['files']
         and [row['kind'] for row in controls['controls']] == ['gradient', 'counter'],
         'both original negative controls cover this entire retained native run')
    expected = {
        'gradient': ('cases.jsonl', 'every genuine gradient, optimizer state, raw Owner and numerical observation replays exactly'),
        'counter': ('report.json', 'all actual original training counters recomputed'),
    }
    for row in controls['controls']:
        filename, reason = expected[row['kind']]
        directory = controls_root / row['kind']
        fields(row, dict(changed_file=filename, reader_exit_code=1,
            unchanged_private_files=inventory['files'] - 1, expected_stderr_fragment=reason),
            'the intended single-claim change was refused: ' + row['kind'])
        reader.bind(root / filename, row['changed_file_before'])
        changed = dict(controls['original_inventory']); changed[filename] = row['changed_file_after']
        need(changed[filename] != row['changed_file_before'], 'one actual private file changed')
        reader.exact_inventory(directory / 'changed-evidence', changed)
        for label in ('stdout', 'stderr'):
            reader.bind(directory / ('reader.' + label + '.bin'), row[label])
        need(reason.encode() in (directory / 'reader.stderr.bin').read_bytes(),
             'the original pure reader refused the intended comparison')
        argv = row['reader_argv']
        need(argv[1:4] == ['-I', '-S', '-B']
             and Path(argv[4]).resolve() == reader.repository / 'tests/triangle_owned_training_v1/replay.py',
             'the unchanged original training reader executed both controls')
        for option, path in (('--native', directory / 'changed-evidence'),
            ('--runtime', reader.application / 'native-first/heptatorch'),
            ('--build-report', reader.application / 'report.json'),
            ('--reference', reader.evidence / 'owned-reference')):
            need(argv.count(option) == 1 and Path(argv[argv.index(option) + 1]).resolve() == path.resolve(),
                 'exact original control input: ' + option)
    return dict(cases=48, population_sha256=POPULATION, counts=COUNTS,
        frames=7494, owner_observations=4560, rollback_frames=480,
        complete_owner_bytes_read=3187549440, complete_original_files=inventory['files'],
        native_status=native['status'], replay_status=replay['status'],
        negative_control_status=controls['status'], gradient_injected_by_test=False,
        native_mode0_python_none_return_qualified=False)
