#!/usr/bin/env python3
"""Recover complete diagnostic originals and replay stored-byte observations.

This reader never runs Torch, a compiler, or the native image. Restored files
receive new physical identities; they do not inherit original76 qualification.
"""
import argparse
import ast
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
            s.st_mtime_ns, s.st_ctime_ns]


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def relative(name):
    need(isinstance(name, str) and name, 'nonempty member name')
    p = PurePosixPath(name)
    need(not p.is_absolute() and '..' not in p.parts and '.' not in p.parts
         and p.as_posix() == name, 'closed relative member')
    return p


def read(path, expected=None):
    path = Path(path)
    need(path.resolve(strict=True) == path, 'canonical file')
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, 'ordinary single-link file')
    raw = path.read_bytes()
    need(physical(a) == physical(path.lstat()), 'stable whole read')
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, 'whole file pin')
    return raw


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    need(read(path) == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         'complete saved bytes and mode')


def decode_xz(raw):
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    result = decoder.decompress(raw)
    need(decoder.eof and not decoder.unused_data
         and decoder.check == lzma.CHECK_CRC64, 'single complete CRC64 XZ stream')
    return result


def split_frames(raw, magic):
    result = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'complete owner frame header')
        got, size = struct.unpack_from('<8sQ', raw, at)
        need(got == magic and 32 <= size <= 1 << 20, 'owner frame header')
        at += 16
        need(at + size <= len(raw), 'complete owner frame body')
        result.append(raw[at:at + size])
        at += size
    need(at == len(raw), 'full owner stream consumed')
    return result


def transport_check(get, base, result):
    transport = json.loads(get(base + '/raw/transport.json'))
    requests = split_frames(get(base + '/raw/requests.frames.bin'), b'HTOWNR01')
    responses = split_frames(get(base + '/raw/responses.frames.bin'), b'HTOWNS01')
    count = result['frames']
    need(len(requests) == len(responses) == len(transport['rows']) == count
         == transport['frames'], 'every raw request and response frame')
    need(transport['exit_code'] == result['exit_code'] == 0
         and transport['responses_before_stdin_eof'] is True,
         'original native terminal and pre-EOF responses')
    need(transport['executable_sha256'] ==
         '866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac',
         'same actual image')
    records = []
    for i, (request, response, row) in enumerate(zip(requests, responses, transport['rows']), 1):
        need(row == dict(frame=i, pid=transport['pid'], response_bytes=len(response),
                         stdin_open=True), 'complete transport row')
        magic, commands, size, flags = struct.unpack_from('<8s3Q', request)
        need(magic == b'HTORCH03' and commands == 1 and size == len(request)
             and flags == 0 and len(request) >= 96, 'single original command')
        command = list(struct.unpack_from('<8Q', request, 32))
        magic, version, amount, status = struct.unpack_from('<8s3Q', response)
        need(magic == b'HTORSP03' and version == 3 and amount == 1 and status == 0
             and len(response) >= 64, 'complete original response')
        opcode, error, value, length = struct.unpack_from('<4Q', response, 32)
        need(opcode == command[0] and error == 0 and len(response) == 64 + length,
             'matching original response record')
        records.append(dict(command=command, value=value,
                            payload_hex=response[64:].hex()))
    if result['status'] == 'OBSERVED':
        need(records[-1]['command'][0] == 53 and records[-1]['value'] == 1,
             'actual final native audit')
        getters = [r for r in records if r['command'][0] == 13]
        need(getters and all(r['command'][2] == result['metadata_mode'] for r in getters),
             'explicit mode in every actual metadata request')
        backward = [r for r in records if r['command'][0] == 58]
        if 'backward_status' in result:
            need(len(backward) == 1 and backward[0]['value'] == result['backward_status']
                 and backward[0]['payload_hex'] == result['backward_payload_hex'],
                 'actual backward status and payload')
        else:
            need(not backward, 'no undeclared backward')
    return count


def replay(get, entries, index):
    observer_raw = get(index['diagnostic_sources'] + '/original_bool700_observer.py')
    need(pin(observer_raw) == dict(bytes=5811, sha256=
         '519007114e258d7d64432d308233242767a5f0984fc9a78df0d14ca183e2ea63'),
         'exact frozen bool700 observer')
    tree = ast.parse(observer_raw)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Memory']
    need(len(classes) == 1, 'one complete unchanged Memory class')
    scope = dict(struct=struct, BASE=139264, TAG=1 << 63)
    exec(compile(ast.Module(body=classes, type_ignores=[]), '<restored-original-Memory>', 'exec'), scope)
    Memory = scope['Memory']
    report = json.loads(get(index['successful_probe'] + '/report.json'))
    need(report['status'] == 'COMPLETE_NATIVE_DIAGNOSTICS' and report['sessions'] == 8
         and len(report['results']) == 8 and report['Torch_executed'] is False
         and report['original76_qualification'] is False
         and report['shared_candidate_modified'] is False, 'original diagnostic scope')
    for item in report['inputs']:
        record = entries[item['path']]
        need(all(item[k] == record[k] for k in ('bytes', 'sha256', 'mode', 'physical')),
             'original diagnostic input identity unchanged at sealing')
    expected = {(scenario, mode) for scenario in
                ('chain', 'saved_version', 'derived_requires', 'own_requires') for mode in (0, 1)}
    results = {(r['scenario'], r['metadata_mode']): r for r in report['results']}
    need(set(results) == expected, 'complete eight-session population')
    owners = nodes = frames = 0
    owner_rows = []
    for key in sorted(results):
        result = results[key]
        need(result['status'] == 'OBSERVED' and result['audit'] == 1, 'original observed session')
        base = index['successful_probe'] + '/' + key[0] + '-mode' + str(key[1])
        need(json.loads(get(base + '/report.json')) == result, 'entire per-session report')
        frames += transport_check(get, base, result)
        labels = ['before-mutation', 'after-mutation-before-getter', 'after-metadata-getters']
        if key[0] in ('chain', 'saved_version'):
            labels.append('after-backward')
        need([s['label'] for s in result['states']] == labels, 'complete owner snapshot sequence')
        for state in result['states']:
            compressed = get(base + '/' + str(relative(state['path'])))
            need(pin(compressed) == state['compressed'], 'whole compressed owner')
            raw = decode_xz(compressed)
            need(pin(raw) == state['owner'], 'whole uncompressed owner')
            memory = Memory(raw)
            for name, expected_node in state['nodes'].items():
                token = expected_node['token']
                node_index = memory.public_node(token)
                words = memory.node(node_index)
                observed = dict(token=token, index=node_index, words=list(words),
                    requires=words[4], operation=words[5], parents=list(words[6:8]),
                    edges=list(words[9:11]), own_view_flags=words[83], attribute_version=words[82],
                    version=memory.row(3, words[28])[2], base=words[80], history_epoch=words[79],
                    history_binding=words[76], gradient_present=bool(words[45]), gradient_node=words[48])
                need(len(words) == 84 and observed == expected_node,
                     'all 84 native descriptor words and derived observations: ' + name)
                nodes += 1
            owners += 1
            owner_rows.append(dict(session=list(key), label=state['label'],
                                   owner=pin(raw), descriptors=len(state['nodes'])))
    need(owners == 28, 'all complete native owners')
    def state(scenario, mode, label='after-metadata-getters'):
        return next(s['nodes'] for s in results[(scenario, mode)]['states'] if s['label'] == label)
    for mode in (0, 1):
        chain = state('chain', mode)
        need(chain['view2']['parents'][0] == chain['base' if mode else 'view1']['index'],
             'observed current view edge')
        need((chain['old_copy']['parents'][0] == chain['view2']['index']) == (mode == 0),
             'observed captured history separation')
        after = state('chain', mode, 'after-backward')
        need(all(after[n]['gradient_present'] == (mode == 0) for n in ('view1', 'view2')),
             'observed retained gradient distinction')
        saved = state('saved_version', mode)
        need(all((p == saved['view']['index']) == (mode == 0) for p in saved['root']['parents'])
             and results[('saved_version', mode)]['backward_status'] == 6,
             'saved root separation and unchanged version failure')
    own = state('own_requires', 1)
    need(own['base']['requires'] == 0 and own['input']['requires'] == 1
         and own['input']['operation'] == 0 and own['result']['operation'] == 44
         and own['result']['edges'] == [0, 0], 'withdrawn own-leaf hypothesis')
    derived = state('derived_requires', 1)
    need(all(derived[n]['operation'] == 44 and derived[n]['attribute_version'] == 1
             for n in ('input', 'result')), 'derived requires refreshed history')
    failed = json.loads(get(index['failed_probe'] + '/report.json'))
    need(failed['sessions'] == 8 and len(failed['results']) == 8, 'full failed predecessor population')
    failed_frames = 0
    for result in failed['results']:
        need(result['status'] == 'DIAGNOSTIC_FAILED' and result['states'] == [],
             'predecessor failure remains explicit; no owner materialization claimed')
        base = index['failed_probe'] + '/' + result['scenario'] + '-mode' + str(result['metadata_mode'])
        need(json.loads(get(base + '/report.json')) == result, 'full predecessor report')
        failed_frames += transport_check(get, base, result)
    cause = json.loads(get(index['diagnostic_sources'] + '/root-cause.json'))
    aggregate = get(report['inputs'][0]['path'])
    need(pin(aggregate) == cause['full_aggregate'], 'full HIA source identity')
    for row in cause['functions']:
        matches = re.findall(rb'^fn ' + re.escape(row['function'].encode()) + rb'\(.*?^end\n',
                             aggregate, re.M | re.S)
        need(len(matches) == 1 and pin(matches[0]) == {k: row[k] for k in ('bytes', 'sha256')},
             'complete exact HIA function')
        need(get(index['diagnostic_sources'] + '/HIA-excerpts/' + row['function'] + '.hepta')
             == matches[0], 'complete unchanged excerpt')
    return dict(status='PASS_COMPLETE_STORED_BYTE_DIAGNOSTICS', sessions=8,
                native_frames=frames, complete_owner_snapshots=owners, complete_descriptors=nodes,
                descriptor_words=nodes * 84, owners=owner_rows,
                failed_predecessor_sessions=8, failed_predecessor_frames=failed_frames,
                failed_predecessor_unmaterialized_owner_bytes_claimed=False,
                exact_HIA_functions=len(cause['functions']), native_executed=False,
                Torch_executed=False, original76_qualified=False, source33_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    index_path = Path(args.index).resolve(strict=True)
    index_raw = read(index_path)
    index = json.loads(index_raw)
    need(index['schema'] == 'heptatorch.original76.NG.diagnostic-transport.v1', 'transport schema')
    output = Path(args.output).absolute()
    need(output.resolve() == output and not output.exists(), 'fresh canonical recovery directory')
    output.mkdir(parents=True)
    raw_parts = []
    at = 0
    seen = set()
    for item in index['parts']:
        name = str(relative(item['path']))
        need(name not in seen, 'unique transport part')
        seen.add(name)
        raw = read(index_path.parent / name, item)
        value = json.loads(raw)
        need(value['schema'] == 'heptatorch.original76.NG.archive-part.v1'
             and value['offset'] == at == item['offset'], 'contiguous archive transport')
        decoded = base64.b64decode(value['data_base64'], validate=True)
        need(pin(decoded) == value['decoded'] == item['decoded'], 'complete decoded archive part')
        raw_parts.append(decoded)
        at += len(decoded)
    archive = b''.join(raw_parts)
    need(pin(archive) == index['archive'], 'complete archive identity')
    raw_tar = decode_xz(archive)
    need(pin(raw_tar) == index['raw_tar'], 'complete decompressed tar identity')
    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode='r:') as tar:
        members = tar.getmembers()
        names = [m.name for m in members]
        need(len(set(names)) == len(names) and all(m.isfile() and m.mode == 0o644
             and m.uid == 0 and m.gid == 0 for m in members), 'ordinary unique CAS members')
        manifest_raw = tar.extractfile('manifest.json').read()
        need(pin(manifest_raw) == index['manifest'], 'entire archive manifest')
        manifest = json.loads(manifest_raw)
        rows = manifest['files']
        need(len(rows) == manifest['logical_files'] == index['logical_files']
             and sum(r['bytes'] for r in rows) == manifest['logical_bytes'], 'full original population')
        cas = {r['sha256'] for r in rows}
        need(set(names) == {'manifest.json'} | {'blobs/' + d for d in cas}
             and len(cas) == manifest['unique_blobs'], 'closed full CAS inventory')
        blobs = {d: tar.extractfile('blobs/' + d).read() for d in cas}
    ledger = []
    entries = {}
    restored = {}
    for row in rows:
        name = str(relative(row['path']))
        need(name not in restored and row['original_path'] not in entries
             and PurePosixPath(row['original_path']).is_absolute(), 'unique original file names')
        data = blobs[row['sha256']]
        need(pin(data) == {k: row[k] for k in ('bytes', 'sha256')}, 'entire original bytes')
        need(isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o777, 'retained ordinary mode')
        target = output / 'originals' / name
        save(target, data, row['mode'])
        now = physical(target.lstat())
        need(now != row['physical'], 'new recovered physical identity')
        entries[row['original_path']] = row
        restored[name] = target
        ledger.append(dict(path=name, original_path=row['original_path'], **pin(data),
                           mode=row['mode'], old_physical=row['physical'], new_physical=now))
    def get(original_path):
        row = entries[original_path]
        return read(restored[row['path']], row)
    replay_report = replay(get, entries, index)
    save(output / 'physical-ledger.json', enc(ledger))
    save(output / 'stored-byte-replay.json', enc(replay_report))
    report = dict(schema='heptatorch.original76.NG.diagnostic-recovery.v1',
        status='PASS_COMPLETE_RECOVERY_AND_STORED_BYTE_REPLAY', index=pin(index_raw),
        archive=pin(archive), raw_tar=pin(raw_tar), manifest=pin(manifest_raw),
        logical_files=len(rows), logical_bytes=manifest['logical_bytes'], unique_blobs=len(cas),
        physical_ledger=pin(enc(ledger)), stored_byte_replay=pin(enc(replay_report)),
        all_original_bytes_and_modes_restored=True, every_physical_identity_new=True,
        native_executed=False, Torch_executed=False, original76_qualified=False,
        source33_complete=False, full_rewrite_complete=False, python_version=sys.version)
    save(output / 'report.json', enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
