#!/usr/bin/env python3
"""Decode only the immutable 156fd transport; no network, candidate, or subprocess."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import zlib

BLOCK = 1024 * 1024
TRANSPORT_SHA = '866b9d6bc70c07b03ab8e7d7db720e5af6aaeaaf3a9ad7724bf45ac0cb68ed92'
REFERENCE_JOB = '1a271a19c16-10ced-153e9'
TRANSPORT_JOB = '1a271e94b41-10ced-156fd'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def pinned(data, expected, label):
    got = pin(data)
    for key in ('bytes', 'sha256', 'git_blob_sha1'):
        if key in expected:
            need(got[key] == expected[key], label + ': ' + key)
    return got


def sdk(value):
    need(type(value) is dict and value.get('isError') is False, 'positive original SDK')
    content = value['content']
    need(len(content) == 1 and content[0]['type'] == 'text', 'one full raw SDK text')
    result = json.loads(content[0]['text'])
    need(type(result) is dict and not result.get('error'), 'positive raw SDK payload')
    return result


def ordinary_info(value, row):
    info = sdk(value)
    need(info['path'] == row['path'], 'file_info original path')
    need(info['size'] == row['bytes'] and info['sha256'] == row['sha256'], 'file_info whole bytes')
    need(info['version'] == row['version'], 'file_info original exact version')
    need(info['mode'] == row['mode'] == 384, 'file_info original mode0600')
    need(info['metadata']['mode'] == 384 and info['metadata']['link_count'] == 1, 'file_info single link')
    version = tuple(int(x) for x in info['version'].split(':'))
    need(len(version) == 5 and version[2] == row['bytes'], 'lossless version fields')
    return info, version


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        need(path.is_file() and not path.is_symlink() and path.read_bytes() == data,
             'existing local output exactly equal: ' + str(path))
    else:
        with path.open('xb') as stream:
            stream.write(data)
    need(path.read_bytes() == data, 'full local output reread: ' + str(path))


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def main(base, output):
    manifest = json.loads((base / 'immutable-input-manifest.json').read_bytes())
    for row in manifest:
        pinned((base / row['name']).read_bytes(), row, 'local immutable input ' + row['name'])
    carrier_raw = (base / 'transport-actual.json').read_bytes()
    need(pin(carrier_raw)['sha256'] == TRANSPORT_SHA, 'fixed whole actual carrier')
    carrier = json.loads(carrier_raw)
    need(carrier['all34_parts_complete'] is True and carrier['original_files'] == 2,
         'fixed two-file transport')
    small_wrapper = carrier['original_small_actual']
    pinned(small_wrapper['text'], small_wrapper, 'small actual original bytes')
    small = json.loads(small_wrapper['text'])
    h_wrapper = small['original_H']
    pinned(h_wrapper['text'], h_wrapper, 'six-field original authority bytes')
    h = json.loads(h_wrapper['text'])
    need(set(h) == {'job_id', 'launch_raw', 'output_pages_raw', 'request', 'schema', 'terminal_raw'},
         'six original H fields')
    need(h['job_id'] == small['job_id'] == TRANSPORT_JOB, 'one original transport job')
    request_raw = json.dumps(h['request'], sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    need(hashlib.sha256(request_raw).hexdigest() ==
         '0a6d48770c14c4258c68f6fa89163c1800837320dff64acb713a5ccc8fa1cd62',
         'exact reviewed transport request')
    launch = json.loads(h['launch_raw'])
    need(launch['reused'] is False and launch['job']['job_id'] == TRANSPORT_JOB,
         'actual first nonreused launch')
    terminal = json.loads(h['terminal_raw'])
    need(terminal['job_id'] == TRANSPORT_JOB and terminal['state'] == 'succeeded'
         and terminal['exit_code'] == 0 and terminal['output_complete'] is True
         and terminal['output_durable'] is True and terminal['terminal_publication_confirmed'] is True,
         'actual successful durable terminal')
    streams = {'stdout': bytearray(), 'stderr': bytearray()}
    eof = {'stdout': False, 'stderr': False}
    for raw in h['output_pages_raw']:
        page = json.loads(raw)
        need(page['job_id'] == TRANSPORT_JOB, 'page original job')
        for name in streams:
            row = page[name]
            data = bytes.fromhex(row['bytes_hex'])
            need(row['offset'] == len(streams[name]) and row['size'] == len(data)
                 and row['next_offset'] == row['offset'] + len(data), 'contiguous whole original stream')
            need(row['text'].encode() == data, 'original stream UTF8/hex equality')
            streams[name].extend(data)
            eof[name] = row['eof']
    for name, data in streams.items():
        need(eof[name] is True and terminal['log_bytes'][name] == {'seen': len(data), 'stored': len(data)}
             and terminal['log_errors'][name] is None and terminal['log_truncated'][name] is False
             and terminal['log_synced'][name] is True, 'whole EOF terminal binding')
    need(len(streams['stdout']) == 1138 and len(streams['stderr']) == 0, 'original1138+0')
    emitted = json.loads(streams['stdout'])
    read = sdk(small['original_read_SDK'])
    read_by_path = {row['path']: row for row in read['files']}
    need(len(read_by_path) == 3 and small['original_read_request']['paths'] == [x['path'] for x in read['files']],
         'exact three original output read paths')
    outputs = {}
    for row in small['outputs']:
        body = row['text'].encode()
        pinned(body, row, 'complete physical transport output ' + row['name'])
        ordinary_info(row['original_file_info_SDK'], row)
        raw_row = read_by_path[row['path']]
        need(raw_row['text'] == row['text'] and raw_row['eof'] is True
             and raw_row['version'] == row['version'] and raw_row['size'] == len(body)
             and raw_row['sha256'] == row['sha256'], 'original full output SDK')
        outputs[row['name']] = json.loads(body)
        put(output / 'transport-outputs' / row['name'], body)
    need(set(outputs) == {'index.json', 'report.json', 'request-config.json'}, 'exact three transport outputs')
    need(outputs['report.json'] == emitted['result'], 'physical report losslessly equals stdout result')
    idx = outputs['index.json']
    need(idx['original_files'] == 2 and idx['original_bytes'] == 9912451
         and idx['original_reference_job'] == REFERENCE_JOB and idx['original_files_unchanged'] is True
         and idx['product_or_reference_reexecuted'] is False and idx['restoration_executed'] is False,
         'fixed original-reference boundary')
    index_pin = pin(next(x['text'] for x in small['outputs'] if x['name'] == 'index.json'))
    expected_parts = {row['path']: (obj, row) for obj, file in enumerate(idx['files']) for row in file['parts']}
    need(len(expected_parts) == 34 and all(len(f['parts']) == 17 for f in idx['files']), 'all34 fixed parts')
    parts = {}
    read_bindings = []
    need(len(carrier['original_read_batches']) == 9, 'all9 original batch SDK')
    for number, wrapped in enumerate(carrier['original_read_batches']):
        pinned(wrapped['text'], wrapped, 'whole raw batch wrapper')
        batch = json.loads(wrapped['text'])
        need(batch['batch'] == number and batch['transport_job'] == TRANSPORT_JOB
             and batch['source_index'] == index_pin, 'batch order/index authority')
        response = sdk(batch['original_SDK'])
        rows = response['files']
        need(batch['original_request']['paths'] == [row['path'] for row in rows], 'batch exact request paths')
        verified = {row['path']: row for row in batch['verified']}
        need(len(rows) == len(verified), 'complete raw/verified batch lengths')
        for row in rows:
            need(row['path'] in expected_parts and row['path'] not in parts, 'one fixed part exactly once')
            obj, expected = expected_parts[row['path']]
            body = row['text'].encode('ascii')
            identity = pinned(body, expected, 'encoded part whole identity')
            need(row['eof'] is True and row['size'] == len(body) and row['sha256'] == identity['sha256'],
                 'full raw part body with EOF')
            actual = verified[row['path']]
            need(actual['version'] == row['version'] and actual['object'] == obj,
                 'raw part exact version/object')
            for key in ('index', 'offset', 'raw_bytes', 'raw_sha256', 'bytes', 'sha256'):
                need(actual[key] == expected[key], 'part complete expected metadata ' + key)
            need(actual['git_blob_sha1'] == identity['git_blob_sha1'], 'encoded part Git identity')
            data = base64.b64decode(body, validate=True)
            need(base64.b64encode(data) == body, 'canonical exact base64')
            need(len(data) == expected['raw_bytes'] and hashlib.sha256(data).hexdigest() == expected['raw_sha256'],
                 'decoded compressed-part identity')
            parts[row['path']] = data
            read_bindings.append(dict(object=obj, index=expected['index'], path=row['path'], version=row['version'], **identity))
    need(set(parts) == set(expected_parts), 'all fixed compressed parts present')
    ref_small = json.loads((base / 'reference-small-custody.json').read_bytes())
    originals = {x['request']['path']: x for x in ref_small['large_installation_tables']}
    decoded = []
    for obj, file in enumerate(idx['files']):
        original = file['original']
        info, v = ordinary_info(originals[original['path']]['original_SDK'], original)
        ident = file['original_identity']
        need(ident == dict(bytes=original['bytes'], ctime_ns=v[4], device=v[0], inode=v[1], links=1,
                           mode=384, mtime_ns=v[3], type=32768), 'full original integer identity exact')
        need(file['codec'] == 'zlib-base64' and file['full_stream_roundtrip'] is True, 'original transport roundtrip')
        offset = 0
        compressed = bytearray()
        for index, part in enumerate(file['parts']):
            need(part['index'] == index and part['offset'] == offset, 'ordered compressed stream offsets')
            data = parts[part['path']]
            compressed.extend(data)
            offset += len(data)
        need(len(compressed) == file['compressed_bytes']
             and hashlib.sha256(compressed).hexdigest() == file['compressed_sha256'], 'complete compressed stream hash')
        decoder = zlib.decompressobj()
        data_parts = []
        total = 0
        for offset in range(0, len(compressed), 45000):
            pending = bytes(compressed[offset:offset + 45000])
            while pending:
                block = decoder.decompress(pending, BLOCK)
                pending = decoder.unconsumed_tail
                total += len(block)
                need(total <= original['bytes'], 'bounded exact decompressed extent')
                data_parts.append(block)
        tail = decoder.flush(BLOCK)
        total += len(tail)
        data_parts.append(tail)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
             'single complete zlib stream, no trailing bytes')
        data = b''.join(data_parts)
        identity = pinned(data, original, 'complete original table bytes')
        need(total == len(data) == original['bytes'], 'exact decompressed original extent')
        # Parsing here is lossless Python integer parsing. The original bytes are never rewritten.
        table = json.loads(data)
        need(type(table) is dict, 'complete original table object')
        name = Path(original['path']).name
        put(output / name, data)
        decoded.append(dict(name=name, original_path=original['path'], original_version=original['version'],
                            original_identity=ident, compressed_bytes=file['compressed_bytes'],
                            compressed_sha256=file['compressed_sha256'], **identity))
    result = dict(schema='heptatorch.where153e9.complete-two-table-local-receiver.v1',
                  status='PASS', original_reference_job=REFERENCE_JOB, transport_job=TRANSPORT_JOB,
                  actual_transport_H=pin(h_wrapper['text']), original_stdout=pin(bytes(streams['stdout'])),
                  original_stderr=pin(bytes(streams['stderr'])), all_raw_batches=9, all_parts=34,
                  compressed_bytes=sum(f['compressed_bytes'] for f in idx['files']),
                  original_bytes=sum(x['bytes'] for x in decoded), all_originals=decoded,
                  complete_version_bound_parts=read_bindings,
                  local_decode_only=True, new_remote_execution=False, new_Torch_or_candidate_execution=False,
                  numeric_qualification_transferred=False, official_member_semantics_pending=True)
    encoded = canonical(result)
    put(output / 'receiver-verification.json', encoded)
    print(encoded.decode(), end='')


if __name__ == '__main__':
    need(len(sys.argv) == 3, 'usage: receive_tables.py INPUT_ROOT LOCAL_OUTPUT_ROOT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
