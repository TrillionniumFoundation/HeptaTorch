"""Unchanged original270 physical report predicates on the new exact image."""
import gzip
import hashlib
import json
from pathlib import Path
import struct
from admission2044 import SOURCE, IMAGE

def require(condition, rule):
    if not condition:
        raise ValueError(rule)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def complete_exit(receipt, expected_exit=0):
    require(receipt['started'] is True and receipt['exit_code'] == expected_exit
            and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
            and not receipt.get('forced_cleanup')
            and not receipt.get('timed_out') and not receipt.get('cleanup_errors')
            and not receipt.get('execution_error') and not receipt.get('error'),
            'complete actual runner exit and both stream EOFs')


def complete_runner(receipt, expected_exit=0):
    complete_exit(receipt, expected_exit)
    require(receipt['stderr_bytes'] == 0, 'actual runner stderr must be empty')


def qualify_current270(report, build_sha, directory, inputs):
    require(report['schema'] == 'heptatorch.current701-original270.v1'
            and report['status'] == 'PASS_CURRENT701_ORIGINAL270' and report['error'] is None,
            'all original270 comparisons must actually pass')
    require(report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE
            and report['build_sha256'] == build_sha
            and report['cold_build_admission']['build_sha256'] == build_sha,
            'same selected source, image and complete actual cold build')
    require(report['native_executed'] is True and report['Torch_executed'] is True
            and report['all_inputs_unchanged'] is True and report['inputs_unchanged']
            and all(ok is True for ok in report['inputs_unchanged'].values()),
            'actual270 native/live-Torch execution and complete unchanged inputs')
    require(report['expected_cases'] == report['cases'] == 270 and report['expected_frames'] == report['frames'] == 284,
            'all original270 cases and fourteen actual prefix/refusal pairs')
    require(report['historical_runtime_executed'] is False and report['synthetic_reference_values'] is False
            and report['synthetic_native_response_records'] is False
            and report['full_private_allocation_transition_ledger_claimed'] is False
            and report['full_pytorch_rewrite_complete'] is False,
            'original270 scope and actual-data requirements unchanged')
    original_raw = inputs.bind(directory / 'original-report.json', report['original_report']['sha256'])
    require(len(original_raw) == report['original_report']['bytes'], 'complete original270 report bytes')
    original = json.loads(original_raw)
    require(original['status'] == 'PASS' and original['setup_error'] is None and original['failed_cases'] == 0
            and original['expected_cases'] == original['cases'] == len(original['rows']) == 270
            and all(row['status'] == 'PASS' for row in original['rows']), 'all original270 numeric rows')
    require(original['native_executable_sha256'] == IMAGE and original['native_unchanged_during_run'] is True
            and original['seed'] == 1729, 'original270 image/seed binding')
    checks = {'python_matches', 'platform_matches', 'version_backend_matches', 'git_matches_oracle_build_pin',
              'distribution_version_matches', 'direct_url_matches', 'direct_url_archive_sha256_matches',
              'pip_report_url_matches', 'pip_report_archive_sha256_matches', 'pip_report_version_matches',
              'pip_report_requested'}
    provenance = original['oracle_provenance']
    require(provenance == report['oracle_provenance'] and provenance['status'] == 'PASS'
            and set(provenance['checks']) == checks and all(value is True for value in provenance['checks'].values())
            and provenance['lock_sha256'] == 'ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944',
            'all eleven original live-Torch provenance assertions')
    groups = [('operators', 51), ('spatial_modules', 16), ('optimizers', 8), ('training', 1),
              ('extensions', 77), ('training_sessions', 6), ('concatenation', 27),
              ('concatenation_layouts', 8), ('scatter_index_extensions', 74), ('combined_indexed_training', 2)]
    require([(row['function'], row['cases']) for row in report['groups']] == groups
            and all(row['cases'] == row['expected_cases'] == len(row['case_names']) for row in report['groups']),
            'complete original ten-group census and order')
    transports = report['native_cases']
    require(len(transports) == 270 and len({row['case'] for row in transports}) == 270
            and [row['case'] for row in transports] == [row['case'] for row in original['rows']],
            'each original numeric case has its own new actual native execution')
    require(sum(bool(row['expected_status']) for row in transports) == 14
            and sum(len(row['requests']) for row in transports) == 284, 'all actual native frames and refusal pairs')
    for index, row in enumerate(transports):
        require(row['status'] == 'PASS_ACTUAL_TRANSPORT' and row['error'] is None
                and row['native_started'] is True and row['executed_image_sha256'] == IMAGE
                and row['native_exit'] == 0 and row['stdout_EOF'] is True and row['stderr_EOF'] is True
                and row['stderr_bytes'] == row['unexpected_stdout_bytes'] == 0,
                'each original270 actual child image, exit and complete streams')
        case = directory / 'native' / (str(index).zfill(3) + '-' + sha(row['case'].encode())[:16])
        require(json.loads(inputs.bind(case / 'transport.json')) == row, 'original actual transport receipt')
        expected_status = row['expected_status']
        require(expected_status in (0, 2, 5, 7)
                and len(row['requests']) == (2 if expected_status else 1)
                and row['same_process_success_prefix_and_refusal'] is bool(expected_status)
                and row['synthetic_native_response_records'] is False,
                'actual same-process success prefix and terminal refusal')
        sent, received = [], []
        for number, frame in enumerate(row['requests']):
            request = inputs.bind(case / ('%02d-request.bin' % number), frame['request_sha256'])
            response = inputs.bind(case / ('%02d-response.bin' % number), frame['response_sha256'])
            require(struct.unpack_from('<8sQ', request) == (b'HTOWNR01', len(request) - 16)
                    and struct.unpack_from('<8sQ', response) == (b'HTOWNS01', len(response) - 16),
                    'complete raw current270 request/response envelope')
            magic, version, count, status = struct.unpack_from('<8s3Q', response, 16)
            wanted = expected_status if expected_status and number == 1 else 0
            require(magic == b'HTORSP03' and version == 3 and status == wanted == frame['actual_status']
                    and count == frame['actual_records'] and len(response) - 16 == frame['response_body_bytes']
                    and frame['response_before_stdin_EOF'] is True,
                    'raw original270 frame status, records and live response boundary')
            if wanted:
                require(count == 0 and frame['complete_owner_rollback'] is True, 'atomic real terminal refusal')
            sent.append(request); received.append(response)
        require(inputs.bind(case / 'actual.stdin') == b''.join(sent)
                and inputs.bind(case / 'actual.stdout') == b''.join(received)
                and inputs.bind(case / 'native.stderr') == inputs.bind(case / 'unexpected.stdout') == b'',
                'entire recorded native streams equal all actual frames and empty tails')
        snapshots = row['owner_snapshots']
        labels = [('%02d-%s' % (number, side)) for number in range(len(row['requests'])) for side in ('before', 'after')]
        require([snapshot['label'] for snapshot in snapshots] == labels, 'all original270 full owner boundaries')
        for snapshot in snapshots:
            require(snapshot['file'] == snapshot['label'] + '.json.gz', 'exact owner snapshot filename')
            raw = gzip.decompress(inputs.bind(case / snapshot['file']))
            require(sha(raw) == snapshot['snapshot_sha256'], 'complete original270 owner snapshot bytes')
            decoded = json.loads(raw)
            require(decoded['full_sha256'] == snapshot['full_owner_sha256']
                    and decoded['length'] == snapshot['owner_bytes'], 'actual full owner boundary identity')
    return dict(cases=270, frames=284, native_sessions=270, refusal_pairs=14,
                compared_values=original['compared_values'], oracle_provenance_checks=11,
                actual_Torch_reference=True)
