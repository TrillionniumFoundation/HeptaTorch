"""Independently reconstruct immutable original33 v2 results; run no observers."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
GZIP = {'bytes': 4610303, 'sha256': '7ac7c6858303c79bb9230211f8a151e317f8c8b6098f270b5cf6343adefed983'}
PACKAGE = {'bytes': 6472425, 'sha256': 'ae281a930a7931b168efcfeeb552e74d5bdc94c5a317d7c978ca4b9b87f3e85c'}
EXECUTION = {'bytes': 12272, 'sha256': '0333181922b576ddaa7a062237306567ac5481eafb4d55c824e924b7790d7082'}
PRODUCER = {'bytes': 14433, 'sha256': '1df2926423a8e13bfa418ed2cbb627a75a98947d9596d9ce7350c9e1ca4f9732'}
SOURCE = 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
NATIVE = '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'
VERSION = '2067:21816839:4610303:1797586182448772714:1797586182448772714'


def require(condition, label):
    if not condition:
        raise ValueError(label)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def duplicate_free(items):
    value = {}
    for key, item in items:
        require(key not in value, 'duplicate JSON key: ' + key)
        value[key] = item
    return value


def reject_constant(value):
    raise ValueError('nonfinite JSON value: ' + value)


def parse(raw):
    return json.loads(raw, object_pairs_hook=duplicate_free, parse_constant=reject_constant)


def checked_read(path, expected):
    raw = path.read_bytes()
    require(pin(raw) == expected, 'whole input identity: ' + str(path))
    return raw


def raw_base64(value):
    raw = base64.b64decode(value, validate=True)
    require(base64.b64encode(raw).decode() == value, 'canonical complete base64')
    return raw


def checked_gzip(raw, expected, capture=False):
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    digest = hashlib.sha256()
    total = 0
    cursor = 0
    tail = b''
    captured = [] if capture else None
    while not decoder.eof:
        if tail:
            block = tail
        else:
            block = raw[cursor:cursor + 65536]
            cursor += len(block)
        plain = decoder.decompress(block, 262144)
        require(block or plain or decoder.eof, 'finite progress to complete gzip EOF')
        tail = decoder.unconsumed_tail
        total += len(plain)
        require(total <= expected['bytes'], 'decompressed output exceeds fixed complete identity')
        digest.update(plain)
        if capture:
            captured.append(plain)
        if decoder.eof:
            require(not decoder.unused_data and not tail and cursor == len(raw),
                    'one complete gzip member without trailing data')
            break
    require(decoder.eof and not decoder.flush(), 'complete gzip trailer and CRC')
    require({'bytes': total, 'sha256': digest.hexdigest()} == expected, 'whole decompressed identity')
    return b''.join(captured) if capture else None


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
            'original isolated Python execution policy')
    request_raw = (HERE / 'request.json').read_bytes()
    request = parse(request_raw)
    require(request['schema'] == 'heptatorch.source33-v2-archive-complete-readback-request.r152.v1',
            'fixed reader request')
    require(request['gzip'] == GZIP and request['package'] == PACKAGE and
            request['immutable_execution'] == EXECUTION, 'immutable archive identities')
    require(pin(Path(__file__).read_bytes()) == request['reader'], 'complete reader source')
    manifest_raw = checked_read(HERE / 'recovery-index.json', request['recovery_index'])
    manifest = parse(manifest_raw)
    rows = sorted(manifest['rows'], key=lambda row: row['index'])
    require(manifest['completed'] is True and manifest['expected_parts'] == 71 and
            manifest['whole_archive_sha256'] == GZIP['sha256'] and
            manifest['compressed_bytes'] == GZIP['bytes'], 'complete frozen transport index')
    require([row['index'] for row in rows] == list(range(71)), 'all 71 distinct consecutive parts')
    chunks = []
    part_checks = []
    input_pins_before = {'request.json': pin(request_raw), 'recovery-index.json': pin(manifest_raw),
                         'verify.py': request['reader']}
    for row in rows:
        expected_path = 'parts/part-%02d.base64' % row['index']
        require(row['path'] == expected_path and row['version'] == VERSION and
                row['whole_git_readback'] is True, 'fixed archive part identity')
        raw = (HERE / expected_path).read_bytes()
        require(len(raw) == row['base64_bytes'] and raw.endswith(b'\n') and raw.count(b'\n') == 1,
                'one whole newline-terminated base64 part')
        decoded = raw_base64(raw[:-1].decode('ascii'))
        offset, end = row['index'] * 65536, min((row['index'] + 1) * 65536, GZIP['bytes'])
        require(row['offset'] == offset and row['next_offset'] == end and
                row['eof'] is (row['index'] == 70), 'consecutive pinned EOF transport')
        require(pin(decoded) == {'bytes': end - offset, 'sha256': row['chunk_sha256']},
                'independent SHA256 of every original H binary chunk')
        git_blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        require(git_blob == row['git_blob'], 'independent whole Git object identity')
        input_pins_before[expected_path] = pin(raw)
        part_checks.append(dict(index=row['index'], path=expected_path, encoded=pin(raw),
                                decoded=pin(decoded), git_blob=git_blob))
        chunks.append(decoded)
    compressed = b''.join(chunks)
    require(pin(compressed) == GZIP, 'entire reconstructed gzip identity')
    package_raw = checked_gzip(compressed, PACKAGE, capture=True)
    package = parse(package_raw)
    require(package['schema'] == 'heptatorch.original3397.source33-second-result-archive.r151.v2',
            'original second execution archive schema')
    require(package['immutable_execution'] == EXECUTION and package['original_stage_count'] == 33 and
            package['original_exit_code'] == 1 and package['native_executed'] is False and
            package['Torch_executed'] is False and package['proof_or_reference_reexecuted'] is False,
            'preserve failed source-only execution and nonexecution bounds')
    execution_raw = checked_read(HERE / 'execution-report.json', EXECUTION)
    execution = parse(execution_raw)
    input_pins_before['execution-report.json'] = pin(execution_raw)
    require(execution['stage_count'] == 33 and execution['source_sha256'] == SOURCE and
            execution['native_sha256'] == NATIVE and execution['status'] == 'FAIL_OR_INCOMPLETE_ACTUAL_SOURCE33',
            'original execution identity and status')
    failures = ['actual-resource-domain', 'coordinator-resource7-actual-and-historical-source-paths']
    require(execution['failures'] == failures and package['original_failures'] == failures,
            'both actual original failures retained')
    require(execution['native_executed'] is False and execution['Torch_executed'] is False and
            execution['original35_qualified'] is False and execution['numerical_qualification_transferred'] is False,
            'no qualification transfer')
    output_rows = package['compressed_original_outputs']
    require(len(output_rows) == 30 and len(execution['outputs']) == 60, 'all original output population')
    observed = {}
    output_checks = []
    source_report_raw = None
    for row in output_rows:
        name, raw_name = row['path'], row['uncompressed_path']
        require(name.startswith('source33/') and '/' not in name[len('source33/'):] and
                name.endswith('.json.gz') and raw_name == name[:-3], 'original output relative names')
        key, raw_key = name.split('/', 1)[1], raw_name.split('/', 1)[1]
        require(key not in observed and raw_key not in observed, 'no duplicate outputs')
        require(execution['outputs'][key] == row['identity'] and
                execution['outputs'][raw_key] == row['uncompressed'], 'original full output pins')
        gz = raw_base64(row['base64'])
        require(pin(gz) == row['identity'], 'complete compressed original output')
        is_report = raw_key == 'report.json'
        restored = checked_gzip(gz, row['uncompressed'], capture=is_report)
        if is_report:
            require(source_report_raw is None, 'one original aggregate report')
            source_report_raw = restored
        observed[key], observed[raw_key] = row['identity'], row['uncompressed']
        output_checks.append({k: value for k, value in row.items() if k != 'base64'})
    require(observed == execution['outputs'], 'exact all 60 raw/gzip output census')
    require(source_report_raw is not None and pin(source_report_raw) == execution['source33_report'],
            'complete original aggregate bytes')
    source_report = parse(source_report_raw)
    stage_summary = [{'name': row['name'], 'status': row['status']} for row in source_report['stages']]
    require(stage_summary == request['original_ordered_stages'] and len(stage_summary) == 33,
            'all original 33 stage names, order and statuses')
    require(sum(row['status'] == 'PASS_SOURCE_ADMISSION_ONLY' for row in stage_summary) == 31 and
            [row['name'] for row in stage_summary if row['status'] == 'FAIL'] == failures,
            'actual 31 PASS and 2 FAIL, without reclassification')
    require(source_report['original35_qualified'] is False and source_report['full_pytorch_rewrite_complete'] is False,
            'original qualification and completion false')
    terminal_rows = package['complete_terminal_files']
    require(len(terminal_rows) == 4, 'all three P files plus complete execution report')
    terminal = {}
    terminal_checks = []
    for row in terminal_rows:
        name = row['path']
        require(name not in terminal, 'unique terminal files')
        raw = raw_base64(row['base64'])
        require(pin(raw) == row['identity'], 'complete original terminal file')
        terminal[name] = raw
        terminal_checks.append({k: value for k, value in row.items() if k != 'base64'})
    require(set(terminal) == {'terminal/runner.json', 'terminal/runner.stdout', 'terminal/runner.stderr',
                             'execution-report.json'}, 'exact complete terminal census')
    require(terminal['execution-report.json'] == execution_raw, 'whole original execution JSON byte equality')
    for name, expected in execution['terminal_files'].items():
        require(pin(terminal['terminal/' + name]) == expected, 'original P file binding')
    runner = parse(terminal['terminal/runner.json'])
    require(runner == execution['terminal'], 'whole original P terminal metadata equality')
    require(runner['exit_code'] == 1 and runner['started'] is True and runner['stdout_EOF'] is True and
            runner['stderr_EOF'] is True and runner['forced_cleanup'] is False and
            runner['cleanup_errors'] == [] and runner['running_descendants_after_cleanup'] == [],
            'actual complete failed original P exit')
    for stream in ('stdout', 'stderr'):
        require(pin(terminal['terminal/runner.' + stream]) ==
                {'bytes': runner[stream + '_bytes'], 'sha256': runner[stream + '_sha256']},
                'full original P stream EOF identity')
    require(terminal['terminal/runner.stderr'] == b'', 'actual original stderr empty')
    producer_raw = checked_read(HERE / 'producer-index.json', PRODUCER)
    input_pins_before['producer-index.json'] = pin(producer_raw)
    producer = parse(producer_raw)
    require(producer['schema'] == package['schema'] and producer['gzip'] == GZIP and
            producer['package'] == PACKAGE and producer['archive_rows'] == 30 and
            producer['complete_raw_outputs'] == 60 and producer['terminal_rows'] == 4 and
            producer['entries'] == output_checks + terminal_checks, 'whole original producer census equality')
    input_pins_after = {name: pin((HERE / name).read_bytes()) for name in input_pins_before}
    require(input_pins_after == input_pins_before, 'all immutable inputs unchanged after complete reconstruction')
    report = dict(schema='heptatorch.source33-v2-archive-complete-readback.r152.v1',
                  status='PASS_COMPLETE_ARCHIVE_BYTES_AND_ORIGINAL_FAILED_EXECUTION',
                  gzip=GZIP, package=PACKAGE, immutable_execution=EXECUTION, producer_index=PRODUCER,
                  parts=part_checks, complete_original_outputs=output_checks, complete_terminal_files=terminal_checks,
                  original_stage_count=33, original_ordered_stages=stage_summary, original_pass_count=31,
                  original_failures=failures, original_exit_code=1, all_inputs_unchanged=True,
                  immutable_inputs=input_pins_before, native_executed=False, Torch_executed=False,
                  proof_or_reference_reexecuted=False, original35_qualified=False,
                  full_pytorch_rewrite_complete=False)
    out = HERE / 'readback'
    out.mkdir(exist_ok=False)
    (out / 'complete-results.json.gz').write_bytes(compressed)
    report_raw = encoded(report)
    (out / 'complete-readback.json').write_bytes(report_raw)
    print(json.dumps(dict(status=report['status'], parts=71, original_outputs=60,
                          original_pass_count=31, original_failures=2, original_exit_code=1,
                          report=pin(report_raw)), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
