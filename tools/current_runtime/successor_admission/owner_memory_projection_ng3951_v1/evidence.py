#!/usr/bin/env python3
"""Check complete preserved records; this does not execute a native runtime."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import stat

REPORTS = {
    'projection': 'actual-v2/report.json',
    'projection_controls': 'actual-v2/negative-controls.json',
    'buffer': 'buffer-v3/report.json',
    'buffer_controls': 'buffer-v3/negative-controls.json',
    'slot': 'slot-ranges-v2/report.json',
}
SCRIPTS = ['project_write_addresses_v2.py', 'check_projection_soundness_v2.py',
           'prove_buffer_separation_v3.py', 'check_buffer_soundness_v2.py',
           'prove_slot_metadata_ranges_v2.py']
H_ROOT = '/var/tmp/HeptaTorch-root-owner-proof-replay-v1/'


def need(value, message):
    if not value:
        raise ValueError('owner evidence: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def raw(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'ordinary canonical evidence file')
    value = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, k) == getattr(after, k) for k in fields),
         'evidence file unchanged while reading')
    return value


def obj(path):
    return json.loads(raw(path))


def same_pin(value, expected):
    return pin(value) == {k: expected[k] for k in ('bytes', 'sha256')}


def receipts(record):
    need(record['atomic_snapshot'] is False and record['truncated'] is False
         and record['encoding'] == 'utf-8', 'preserved non-atomic whole-file observations')
    result = {}
    for row in record['files']:
        value = row['text'].encode('utf-8')
        need(row['eof'] is True and len(value) == row['size']
             and hashlib.sha256(value).hexdigest() == row['sha256']
             and row['path'] not in result and row['version'], 'complete observed file/version')
        result[row['path']] = value
    return result


def terminal(status, streams):
    need(status['state'] == 'succeeded' and status['exit_code'] == 0
         and status['timed_out'] is False and status['cancelled'] is False
         and status['output_complete'] is True and status['output_durable'] is True
         and status['terminal_publication_confirmed'] is True
         and streams['job_id'] == status['job_id'], 'authoritative preserved H terminal')
    values = {}
    for name in ('stdout', 'stderr'):
        row = streams[name]
        value = row['text'].encode('utf-8')
        need(value == bytes.fromhex(row['bytes_hex']) and row['offset'] == 0
             and row['eof'] is True and row['size'] == row['next_offset'] == len(value)
             and status['log_bytes'][name] == dict(seen=len(value), stored=len(value))
             and status['log_synced'][name] is True
             and status['log_truncated'][name] is False
             and status['log_errors'][name] is None, 'complete preserved H stream')
        values[name] = value
    need(not values['stderr'], 'no preserved H stderr')
    return json.loads(values['stdout'])


def validate(inputs, actual, controller):
    inputs, actual, controller = map(lambda p: Path(p).resolve(strict=True),
                                      (inputs, actual, controller))
    originals = inputs / 'originals'
    expected = obj(inputs / 'expected-H-proof-results.json')
    need(set(expected) == set(REPORTS), 'all five expected outputs')
    observed_raw = raw(originals / 'H-observed/complete-host-observations.json')
    h = json.loads(observed_raw)
    need(h['native_executed'] is False and h['full_source33_admission'] == 'HOLD',
         'original H qualification limits')
    constructor_summary = terminal(h['constructor_status'], h['constructor_streams'])
    owner_summary = terminal(h['owner_pipeline_status'], h['owner_pipeline_streams'])
    cr = receipts(h['constructor_receipts'])
    hr = receipts(h['owner_pipeline_receipts'])
    need(len(cr) == 5 and len(hr) == 2, 'all seven complete observed H small files')
    bootstrap = json.loads(cr[H_ROOT + 'bootstrap-report.json'])
    constructor_raw = cr[H_ROOT + 'constructor-root-review-v1/report.json']
    constructor = json.loads(constructor_raw)
    ce = json.loads(cr[H_ROOT + 'constructor-root-review-v1/execution.json'])
    need(constructor['status'] == 'PASS_INDEPENDENT_ORIGINAL_FIVE_SOURCE_PROOFS_ON_AI395'
         and constructor['all146_bootstrap_inputs_unchanged'] is True
         and constructor['execution'] == ce and ce['exit_code'] == 0
         and ce['timeout_seconds'] == 300
         and constructor['bootstrap_report'] == pin(cr[H_ROOT + 'bootstrap-report.json'])
         and constructor_summary['report'] == pin(constructor_raw), 'complete constructor linkage')
    for name in ('stdout', 'stderr'):
        need(ce[name] == pin(cr[H_ROOT + 'constructor-root-review-v1/' + name]),
             'constructor complete observed child streams')
    need(not cr[H_ROOT + 'constructor-root-review-v1/stderr']
         and len(constructor['compared_complete_proof_objects']) == 5
         and all(x['full_original_proof_identity_equal'] is True
                 for x in constructor['compared_complete_proof_objects']), 'five original H proof comparisons')
    linked = raw(originals / 'inputs/linked-proof.json')
    need([x['identity'] for x in constructor['compared_complete_proof_objects']
          if x['file'] == 'linked-proof.json'] == [pin(linked)], 'entire actual linked proof input')
    need(bootstrap['status'] == 'PASS_COMPLETE_IMMUTABLE_INPUT_COPY'
         and len(bootstrap['files']) == 146 and len(bootstrap['originals']) == 34
         and all(x['unchanged'] is True for x in bootstrap['originals']), 'recorded H bootstrap population')
    artifact = originals / 'inputs/artifact'
    manifest = obj(artifact / 'manifest.json')
    need(len(manifest['units']) == 31 and len({x['path'] for x in manifest['units']}) == 31,
         'complete 31-unit manifest')
    for relative in ['manifest.json'] + [x['path'] for x in manifest['units']]:
        path = artifact / relative
        need(pin(raw(path)) | dict(mode=stat.S_IMODE(path.stat().st_mode))
             == bootstrap['files']['constructor/inputs/artifact/' + relative],
             'complete owner unit matches H bootstrap bytes and mode')
    for unit in manifest['units']:
        need(pin(raw(artifact / unit['path']))['sha256'] == unit['sha256'], 'unit manifest hash')
    bundle = obj(inputs / 'H-source-bundle.json')
    need(len(bundle['files']) == 14 and len({x['path'] for x in bundle['files']}) == 14,
         'complete fourteen-file source/retained transport')
    for row in bundle['files']:
        value = gzip.decompress(base64.b64decode(row['gzip_base64'], validate=True))
        need(same_pin(value, row) and value == raw(originals / row['path']),
             'whole decoded H source and retained evidence')
    request, start = h['owner_pipeline_request'], h['owner_pipeline_start']
    need(request['args'] == ['-I', '-S', '-B', '-c', h['owner_pipeline_source']]
         and request['timeout_seconds'] == 1800 and request['memory_max_bytes'] == 4294967296
         and start['job']['id'] == h['owner_pipeline_status']['job_id']
         and start['launch']['ok'] is True, 'recorded full H pipeline invocation')
    for key in ('args', 'executable', 'cwd', 'host', 'idempotency_key'):
        need(start['job'][key] == request[key], 'H requested and launched pipeline match')
    owner_raw = hr[H_ROOT + 'owner-proof-final-v1/report.json']
    owner = json.loads(owner_raw)
    execution = json.loads(hr[H_ROOT + 'owner-proof-final-v1/execution.json'])
    need(owner['status'] == 'PASS_COMPLETE_CONDITIONAL_OWNER_SOURCE_PROOFS_AND_REPLAY'
         and owner_summary['report'] == pin(owner_raw) and owner['execution'] == execution
         and len(execution) == 6 and owner['linked_proof'] == pin(linked), 'complete six-stage H record')
    hnames = ['projection', 'projection-controls', 'buffer', 'buffer-independent',
              'buffer-controls', 'slot-ranges']
    hscripts = [SCRIPTS[0], SCRIPTS[1], SCRIPTS[2], SCRIPTS[2], SCRIPTS[3], SCRIPTS[4]]
    for row, name, script in zip(execution, hnames, hscripts):
        need(row['name'] == name and row['exit_code'] == 0 and row['stderr'] == pin(b'')
             and row['argv'][:5] == [request['executable'], '-I', '-S', '-B',
                                      H_ROOT + 'source/' + script], 'six actual H source commands')
    for flag in ('all146_bootstrap_inputs_unchanged', 'prior_v2_buffer_semantics_unchanged',
                 'independent_buffer_v3_whole_bytes_identical',
                 'root_address_projection_matches_prior_whole_bytes', 'slot_ranges_matches_prior_whole_bytes'):
        need(owner[flag] is True, 'preserved complete H check: ' + flag)
    need(owner['full_source33_admission'] == 'HOLD' and owner['native_executed'] is False
         and owner['descriptor_kind_invariant_proved'] is False, 'H proof remains conditional')
    result = obj(actual / 'report.json')
    need(result['status'] == 'PASS_FIVE_CONDITIONAL_OWNER_PROOFS_AND_EXACT_RECORDED_H_OUTPUTS'
         and result['input_files'] == 70 and result['source_copies'] == 10
         and result['linked_input'] == pin(linked) and len(result['stages']) == 5,
         'complete actual Primary five-stage population')
    for flag in ('all_input_bytes_modes_and_physical_identities_unchanged',
                 'all_executed_source_copies_unchanged', 'retained_v2_buffer_whole_inverse_exact',
                 'all_five_outputs_match_recorded_H_complete_byte_hashes'):
        need(result[flag] is True, 'actual Primary preserved check: ' + flag)
    for flag in ('native_executed', 'Torch_executed', 'descriptor_kind_invariant_proved',
                 'whole_original35_qualified', 'default_runtime_promoted', 'full_rewrite_complete',
                 'H_large_report_bytes_physically_downloaded_by_this_replay'):
        need(result[flag] is False, 'Primary proof qualification boundary: ' + flag)
    need(result['full_source33_admission'] == 'HOLD', 'Primary source33 remains HOLD')
    request_p = obj(actual / 'control/request.json')
    need(len(request_p['commands']) == 5 and request_p['source_induction_or_native_qualification_requested'] is False,
         'five original conditional commands')
    source_copies = obj(actual / 'control/source-copies.json')
    need(len(source_copies) == 10 and len(obj(actual / 'control/inputs-before.json')) == 70,
         'complete original input and source custody')
    for row in source_copies:
        name = Path(row['copied']['path']).name
        value = raw(actual / 'source' / name)
        need(value == raw(originals / 'source' / name)
             and same_pin(value, row['input']) and same_pin(value, row['copied']), 'actual executed source bytes')
    for i, (name, relative) in enumerate(REPORTS.items()):
        value = raw(actual / relative)
        need(pin(value) == expected[name] == result['reports'][name] == owner['reports'][relative],
             'complete Primary/H output identity: ' + name)
        terminal_p = obj(actual / 'control' / (name + '.terminal.json'))
        stage = result['stages'][i]
        need({k: v for k, v in stage.items() if k != 'report'} == terminal_p
             and stage['name'] == name and stage['exit_code'] == 0 and stage['timed_out'] is False
             and stage['timeout_seconds'] == 300 and stage['stdout_EOF'] is True
             and stage['stderr_EOF'] is True and stage['argv'] == request_p['commands'][i]['argv']
             and Path(stage['argv'][4]).name == SCRIPTS[i] and same_pin(value, stage['report']),
             'actual original stage terminal and command')
        for stream in ('stdout', 'stderr'):
            need(pin(raw(actual / 'control' / (name + '.' + stream))) == stage[stream], 'whole stage streams')
        need(stage['stderr'] == pin(b''), 'no stage stderr')
    need(owner['reports']['buffer-v3-independent/report.json'] == expected['buffer'], 'whole repeated H buffer')
    buffer_raw = raw(actual / REPORTS['buffer'])
    old_raw = raw(originals / 'retained-root-v2/buffer-v2/report.json')
    old_schema = b'"schema": "heptatorch.ng3951.complete-buffer-identity-flow.v2"'
    new_schema = old_schema.replace(b'.v2"', b'.v3"')
    need(buffer_raw.count(new_schema) == 1 and buffer_raw.replace(new_schema, old_schema, 1) == old_raw,
         'exact complete retained v2 inverse')
    buffer = json.loads(buffer_raw)
    semantic = dict(buffer)
    semantic.pop('schema')
    semantic.pop('fixed_point_steps')
    need(pin(json.dumps(semantic, sort_keys=True, separators=(',', ':')).encode())
         == request['stdin']['buffer_semantics'], 'complete H requested buffer semantics')
    need(buffer['fixed_point_steps'] == 38211 and buffer['queue_exhausted'] is True
         and len(buffer['write_sites']) == 3212 and len(buffer['outside_whole_step']) == 4
         and buffer['definitely_other_than_current_tensor_owner_sites'] == 806
         and buffer['possible_owner_sites'] == 2406, 'complete conditional owner partition')
    controls = obj(actual / REPORTS['buffer_controls'])
    slot = obj(actual / REPORTS['slot'])
    need(len(obj(actual / REPORTS['projection_controls'])['cases']) == 3
         and controls['negative_control_count'] == 7
         and controls['actual_writer_call_regression_count'] == 15
         and len(controls['removed_actual_read_only_source_false_positives']) == 1
         and len(slot['semantic_negative_controls']) == 8, 'all seventeen source controls plus one census control')
    need(slot['capacity_stability_across_arbitrary_calls_proved'] is False
         and slot['all_allocator_slots_or_extents_validated'] is False
         and slot['descriptor_kind_invariant_proved'] is False and slot['source33_admitted'] is False,
         'slot range premises remain explicit and unproved globally')
    invalid_projection = obj(originals / 'retained-root-v2/actual-v1/INVALIDATED.json')
    invalid_buffer = obj(originals / 'retained-root-v2/buffer-v1/INVALIDATED.json')
    failure = obj(originals / 'retained-root-v2/buffer-v2/control-attempt1-failure.json')
    need(invalid_projection['status'] == 'INVALIDATED_SOURCE_ANALYZER_SOUNDNESS'
         and invalid_buffer['status'] == 'INVALIDATED_GENERIC_WRITER_DESTINATION_CLASSIFICATION'
         and failure['status'] == 'FAILED_CONTROL_HARNESS_ASSUMPTION' and failure['exit_code'] == 1
         and failure['actual_proof_invalidated'] is False, 'all old failures and invalidations retained')
    outer = obj(controller / 'terminal.json')
    need(outer['exit_code'] == 0 and outer['stdout_EOF'] is True and outer['stderr_EOF'] is True
         and outer['forced_cleanup'] is False and outer['argv'] == obj(controller / 'request.json')['argv'],
         'complete outer actual terminal')
    for name in ('stdout', 'stderr'):
        need(pin(raw(controller / name)) == outer[name], 'whole outer actual stream')
    need(outer['stderr'] == pin(b'') and obj(controller / 'request.json')['wall_timeout_added'] is False,
         'no extra total wall limit or stderr')
    lines = [json.loads(x) for x in raw(controller / 'stdout').splitlines()]
    need(len(lines) == 6 and [x['stage'] for x in lines[:-1]] == list(REPORTS)
         and lines[-1]['report'] == pin(raw(actual / 'report.json'))
         and lines[-1]['status'] == result['status'], 'complete outer observed five-stage summaries')
    return dict(schema='heptatorch.ng3951.owner-memory.preserved-evidence-verification.v1',
        status='PASS_COMPLETE_H_OBSERVATIONS_PRIMARY_REPLAY_AND_CONDITIONAL_LIMITS',
        H_observations=pin(observed_raw), H_observed_small_files=7, H_recorded_bootstrap_files=146,
        H_physical_large_reports_downloaded=False, whole_Primary_reports_match_H_recorded_pins=5,
        whole_source_units=31, complete_source_and_retained_transport_files=14,
        Primary_complete_stage_terminals=5, all_old_invalidations_and_control_failure_retained=True,
        original_source_counterexamples=17, additional_duplicate_caller_control=1,
        actual_writer_call_repairs=15, source_write_sites=3216, whole_step_write_sites=3212,
        definitely_other_than_current_tensor_owner_sites=806, possible_owner_sites=2406,
        native_executed=False, descriptor_kind_invariant_proved=False, full_source33_admission='HOLD',
        whole_original35_qualified=False, default_runtime_promoted=False, full_rewrite_complete=False)
