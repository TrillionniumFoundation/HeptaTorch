#!/usr/bin/env python3
"""Lossless local full-domain check of the two original153e9 installed tables."""
import base64
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = '/home/qq/heptatorch-work/20261210-96be4b2d'
REF = ROOT + '/where1512-conversion-layout-fixed12-reference-v1'
DIST = ROOT + '/parallel-v3/oracle/lib/python3.12/site-packages'
JOB = '1a271a19c16-10ced-153e9'
ANCHOR_SHA = '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0'
WHEEL_SHA = '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
INPUT_PINS = {
    'transport-actual.json': (2121545, '866b9d6bc70c07b03ab8e7d7db720e5af6aaeaaf3a9ad7724bf45ac0cb68ed92'),
    'official-anchor.json': (2227036, ANCHOR_SHA),
    'reference-small-custody.json': (287732, 'dd51acede10524a6e1a50f18aa6bf43274c478fe8cc13a26ed9822cedfc4a031'),
    'reference-original-H.json': (48100, '2d3bf66d93aaed50072677459c7b6b1c3e457b8684b80756afe95277b68bbe58'),
    'reference-semantic-root.json': (87174, '534ccccab9b3ed08022ce2446903aab23f2f5cfd91ee37157748f3a05f3dc3b8'),
    'basis/report.json': (15765, '3a617b377eba1134a42c1c59c4fcfbe507aab1732e0a7aba554db17808efefd0'),
    'basis/original-inputs.json': (24784, '8da243269f55ec159887db094d9cd7f3a55eb311571c05d9eb996dfdaff1c928'),
    'basis/frozen-recipes.py': (4019, '91b0f1e5c5ce065dfebc98b19bb3b11fcd215d4d1f6ff1ca70c0da3c2754f519'),
}
TABLES = (
    ('installed-before.json', 4956226, 'b76ad43186e9d9034df15d527e3253eedf23eba2cb585d6ec8cacf8d9e6cfdd4',
     '66306:95684318:4956226:1797202758732576509:1797202758732576509'),
    ('installed-after.json', 4956225, '6be93782854aa747de128e4ea47d1f136567abfc44b0c1b982fcbe61a87de64a',
     '66306:95684321:4956225:1797202760493877766:1797202760493877766'),
)


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(data):
    if type(data) is str:
        data = data.encode()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def sdk(value):
    need(value.get('isError') is False, 'positive original SDK')
    need(len(value['content']) == 1 and value['content'][0]['type'] == 'text', 'complete original SDK text')
    result = json.loads(value['content'][0]['text'])
    need(type(result) is dict and not result.get('error'), 'positive raw SDK payload')
    return result


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def main(base, decoded, output):
    inputs = {}
    for name, (size, sha) in INPUT_PINS.items():
        data = (base / name).read_bytes()
        need(len(data) == size and hashlib.sha256(data).hexdigest() == sha, 'whole fixed input ' + name)
        inputs[name] = pin(data)
    reference = json.loads((base / 'reference-small-custody.json').read_bytes())
    need(reference['original_job_id'] == JOB, 'original reference small custody job')
    complete = {}
    physical = []
    for row in reference['files']:
        data = row['text'].encode()
        need(pin(data) == row['pin'], 'complete original small file ' + row['name'])
        info = sdk(row['file_info']['original_SDK'])
        read = sdk(row['binary_read']['original_SDK'])
        request = row['binary_read']['request']
        raw = base64.b64decode(read['data_base64'], validate=True)
        need(raw == data and read['chunk_sha256'] == row['pin']['sha256'], 'original raw small binary bytes')
        need(row['path'] == REF + '/' + row['name'] == info['path'] == read['path'] == request['path'],
             'original small file exact path')
        need(row['version'] == info['version'] == read['version'] == request['expected_version'],
             'original small file exact version')
        need(info['size'] == len(data) == read['size'] == read['next_offset']
             and read['offset'] == request['offset'] == 0 and read['eof'] is True,
             'original small file full version-locked stream')
        need(info['sha256'] == row['pin']['sha256'] and info['mode'] == row['mode'] == 384
             and info['metadata']['mode'] == 384 and info['metadata']['link_count'] == 1,
             'original small file whole file_info')
        need(row['name'] not in complete, 'unique original small file')
        complete[row['name']] = data
        physical.append(dict(name=row['name'], version=row['version'], **row['pin']))
    need(len(complete) == 6, 'complete six original small files')
    expected_small_names = {'oracle-provenance.json', 'source-input-manifest.json',
                            'reference-capsule/reference-inputs.json', 'process-progress.jsonl',
                            'reference-capsule/installed-before.maps', 'reference-capsule/installed-after.maps'}
    need(set(complete) == expected_small_names, 'exact original small-file domain')
    provenance = json.loads(complete['oracle-provenance.json'])
    ref_inputs = json.loads(complete['reference-capsule/reference-inputs.json'])
    source_inputs = json.loads(complete['source-input-manifest.json'])
    original_h = json.loads((base / 'reference-original-H.json').read_bytes())
    need(set(original_h) == {'job_id', 'launch_raw', 'output_pages_raw', 'request', 'schema', 'terminal_raw'},
         'six-field original reference authority')
    need(original_h['job_id'] == JOB, 'reference original job identity')
    terminal = json.loads(original_h['terminal_raw'])
    need(terminal['state'] == 'succeeded' and terminal['exit_code'] == 0
         and terminal['job_id'] == JOB and terminal['output_complete'] is True
         and terminal['output_durable'] is True, 'original reference terminal complete')
    streams = {'stdout': bytearray(), 'stderr': bytearray()}
    endings = {}
    for raw in original_h['output_pages_raw']:
        page = json.loads(raw)
        need(page['job_id'] == JOB, 'reference raw page job')
        for name, stream in streams.items():
            row = page[name]
            data = bytes.fromhex(row['bytes_hex'])
            need(row['offset'] == len(stream) and row['size'] == len(data)
                 and row['next_offset'] == len(stream) + len(data) and row['text'].encode() == data,
                 'reference contiguous full raw stream')
            stream.extend(data)
            endings[name] = row['eof']
    need(len(streams['stdout']) == 13106 and not streams['stderr'], 'original reference13106+0')
    for name, stream in streams.items():
        need(endings[name] is True and terminal['log_bytes'][name] == {'seen': len(stream), 'stored': len(stream)}
             and terminal['log_truncated'][name] is False and terminal['log_errors'][name] is None,
             'reference complete original EOF')
    report = json.loads((base / 'basis/report.json').read_bytes())
    request = original_h['request']
    process = ref_inputs['actual_process']
    need(process['argv'] == [request['executable']] + request['args'] and process['cwd'] == request['cwd'],
         'actual process whole argv/cwd equals original reviewed H')
    need(process['environment']['HEPTA_RUNTIME_JOB_ID'] == JOB, 'actual process original reference job')
    for key, value in request['env'].items():
        need(process['environment'][key] == value, 'actual process exact requested environment ' + key)
    need(process['python'] == ref_inputs['inputs']['python.bin'] and process['python']['mode'] == 493
         and process['python']['bytes'] == 31062600
         and process['python']['sha256'] == '4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d',
         'exact original fixed interpreter')
    need(process['script']['path'] == request['args'][2] and process['script']['bytes'] == 17887
         and process['script']['mode'] == 384
         and process['script']['sha256'] == '0d89169d6d35622859b6d7f73ad1aecace5e8b46a4204d4d693ff0316ab11c12',
         'exact original reference observer')
    need(provenance['status'] == 'PASS' and provenance['metadata_error'] is None
         and ref_inputs['metadata_error'] is None, 'original custody metadata complete')
    checks = provenance['checks']
    need(len(checks) == 11 and all(value is True for value in checks.values()), 'all11 original checks')
    need(checks == ref_inputs['checks'] == ref_inputs['original_provenance']['checks']
         == report['custody']['original_eleven_checks'], 'full original check object binding')
    need(ref_inputs['original_provenance'] == provenance and ref_inputs['observed'] == provenance['observed'],
         'complete original provenance equality')
    need(ref_inputs['full_installation_provenance_verified'] is True
         and ref_inputs['original_eleven_checks_recomputed'] is True,
         'original full installation check recorded')
    need(len(source_inputs) == 42 and len({row['snapshot'] for row in source_inputs.values()}) == 34,
         '42 original source bindings and34 snapshot identities')
    for path, row in source_inputs.items():
        need(set(row) == {'bytes', 'mode', 'sha256', 'snapshot'} and path.startswith(ROOT + '/')
             and type(row['bytes']) is int and row['bytes'] >= 0
             and row['snapshot'] == 'source-inputs/' + row['sha256'] + '.bin', 'complete source identity row')
    script_source = source_inputs[process['script']['path']]
    need(all(script_source[k] == process['script'][k] for k in ('bytes', 'mode', 'sha256')),
         'observer source-manifest binding')
    need(report['diagnostic_inputs_sha256'] == INPUT_PINS['basis/original-inputs.json'][1]
         and report['diagnostic_script_sha256'] == process['script']['sha256'], 'fixed recipe/input report identity')
    anchor = json.loads((base / 'official-anchor.json').read_bytes())
    need(anchor['schema'] == 'heptatorch.pinned-pytorch-wheel-members.v1'
         and anchor['wheel']['sha256'] == WHEEL_SHA and anchor['wheel']['bytes'] == 209530490,
         'exact official fixed wheel anchor')
    need(len(anchor['members']) == anchor['member_count'] == 13337
         and anchor['file_count'] == 12568, 'complete official anchor domain')
    record_name = anchor['dist_info'] + '/RECORD'
    official = {name: row for name, row in anchor['members'].items()
                if row['kind'] == 'file' and name != record_name}
    need(record_name in anchor['members'] and len(official) == 12567
         and sum(row['bytes'] for row in official.values()) == 751277549,
         'only original installed-RECORD exclusion')
    large = {row['name'].split('/')[-1]: row for row in reference['large_installation_tables']}
    tables = []
    table_bindings = []
    maps_results = []
    for name, size, sha, version in TABLES:
        data = (decoded / name).read_bytes()
        need(len(data) == size and hashlib.sha256(data).hexdigest() == sha, 'full original table ' + name)
        original_info = sdk(large[name]['original_SDK'])
        need(original_info['path'] == REF + '/reference-capsule/' + name and original_info['size'] == size
             and original_info['sha256'] == sha and original_info['version'] == version
             and original_info['mode'] == 384 and original_info['metadata']['link_count'] == 1,
             'own153e9 version/inode, never old151e2 identity')
        table = json.loads(data)
        need(set(table) == {'actual_process', 'dist_info', 'distribution_root', 'maps', 'members',
                            'official_member_anchor_sha256', 'official_wheel_sha256', 'schema', 'snapshot_role'},
             'complete installed-table schema')
        need(table['schema'] == 'heptatorch.pinned-reference.installed-wheel-entities.v1'
             and table['snapshot_role'] == 'build/pytorch-reference-installed'
             and table['official_member_anchor_sha256'] == ANCHOR_SHA
             and table['official_wheel_sha256'] == WHEEL_SHA and table['distribution_root'] == DIST
             and table['dist_info'] == DIST + '/' + anchor['dist_info']
             and table['actual_process'] == process, 'complete table actual process and official basis')
        members = table['members']
        need(set(members) == set(official), 'full12567 installed-name set equality')
        for relative, expected in official.items():
            row = members[relative]
            need(set(row) == {'bytes', 'device', 'inode', 'mode', 'path', 'sha256'},
                 'full six-field installed member schema')
            need(row['bytes'] == expected['bytes'] and row['sha256'] == expected['sha256']
                 and row['mode'] == (expected['mode'] & ~0o022)
                 and row['path'] == DIST + '/' + relative, 'full official byte/mode/path equality ' + relative)
            need(all(type(row[k]) is int for k in ('bytes', 'mode', 'device', 'inode'))
                 and row['device'] > 0 and row['inode'] > 0, 'lossless actual member identities ' + relative)
        map_name = name.replace('.json', '.maps')
        maps = complete['reference-capsule/' + map_name]
        need(table['maps'] == dict(path=map_name, bytes=len(maps), sha256=hashlib.sha256(maps).hexdigest()),
             'complete own map file identity')
        mapped = []
        all_lines = maps.decode().splitlines()
        for line in all_lines:
            fields = line.split(None, 5)
            need(len(fields) in (5, 6), 'complete map line shape')
            if len(fields) == 6 and fields[5].startswith(DIST + '/'):
                relative = fields[5][len(DIST) + 1:]
                if relative in members:
                    major, minor = (int(v, 16) for v in fields[3].split(':'))
                    need(os.makedev(major, minor) == members[relative]['device']
                         and int(fields[4]) == members[relative]['inode'], 'own mapped official member device/inode')
                    mapped.append(relative)
        need('torch/_C.cpython-312-x86_64-linux-gnu.so' in mapped
             and 'torch/lib/libtorch_cpu.so' in mapped, 'actual official Torch extension and CPU library maps')
        maps_results.append(dict(name=map_name, **pin(maps), full_lines=len(all_lines),
                                 mapped_official_lines=len(mapped), mapped_official_members=sorted(set(mapped))))
        tables.append(table)
        table_bindings.append(dict(name=name, original_version=version,
                                   original_identity_fields=[int(v) for v in version.split(':')], **pin(data)))
    need(tables[0]['members'] == tables[1]['members'], 'all six fields of all12567 members unchanged')
    need([key for key in tables[0] if tables[0][key] != tables[1][key]] == ['maps'],
         'entire before/after tables differ only in original map filename/body identity')
    need(report['custody']['installed_before_members'] == report['custody']['installed_after_members'] == 12567,
         'full-table result binds original reference report')
    result = dict(schema='heptatorch.where153e9.complete-installed-custody-local-verification.v1',
                  status='PASS', original_reference_job=JOB, transport_job='1a271e94b41-10ced-156fd',
                  fixed_inputs=inputs, tables=table_bindings, installed_members=12567,
                  installed_member_bytes=751277549, all_six_fields_unchanged=True,
                  official_anchor_member_count=13337, official_anchor_file_count=12568,
                  only_excluded_member=record_name, eleven_checks=checks,
                  whole_process_argv_environment_script_bound=True,
                  original_source_bindings=42, original_source_snapshot_identities=34,
                  source_snapshot_bodies_newly_read=False,
                  small_original_physical_files=physical, maps=maps_results,
                  original_reference_stdout=pin(bytes(streams['stdout'])),
                  original_reference_stderr=pin(bytes(streams['stderr'])),
                  new_remote_execution=False, Torch_executed=False, HIA_executed=False,
                  numeric_observations_recomputed=False, previous_reference_inode_reused=False,
                  scope='Full original153e9 installation custody only; the independent numeric closure remains separately identified.')
    encoded = canonical(result)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as stream:
        stream.write(encoded)
    need(output.read_bytes() == encoded, 'complete local report reread')
    print(encoded.decode(), end='')


if __name__ == '__main__':
    need(len(sys.argv) == 4, 'usage: verify_custody.py INPUT_ROOT DECODED_ROOT NEW_REPORT')
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
