"""Verify a new local copy of the existing 633f ZIP from exact read responses.

This does not rerun either the failed pair or any archive/transport process.
The pure ZIP member verifier is taken, unmodified, from the pinned v1 reader.
"""
import argparse
import ast
import base64
import hashlib
import io
import json
import pathlib
import re
import stat
import struct
import types
import zipfile
import zlib

SIZE = 39624671
SHA = '892619a3c8200f3b829bab113d8add9f06890ac470aca75563e91ce62c69bd3f'
VERSION = '2050:44318068:39624671:1797627321049417543:1797627321049417543'
REMOTE = '/tmp/heptatorch-pair633f-complete-originals-c10d-v2/complete-originals.zip'
READER = (10402, 'b4a90773aff8f7a765fb3ede1043db034b1b7af29dc31a3334d5322400cc6ef6')
MANIFEST = (90787, '257cbf7c0d471e977c72bff74031425e022b181d14fe7cf68c79f4a263e09a86')
COUNTS = (104, 99, 866373443)
FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')


def require(ok, message):
    if not ok:
        raise ValueError('existing pair633f pinned-read join: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())


def identity(path):
    s = path.lstat()
    require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not path.is_symlink(), 'regular independent local input')
    return {key: getattr(s, key) for key in FIELDS}


def read(path, records):
    before = identity(path)
    raw = path.read_bytes()
    require(identity(path) == before and len(raw) == before['st_size'], 'stable complete local read')
    record = dict(path=str(path), **pin(raw), physical_identity=before)
    if str(path) in records:
        require(records[str(path)] == record, 'same local physical input on every read')
    records[str(path)] = record
    return raw


def put(path, raw):
    with path.open('xb') as f:
        f.write(raw)
    path.chmod(0o644)
    require(path.read_bytes() == raw, 'complete newly written bytes')


def verifier(reader, records):
    raw = read(reader, records)
    require((len(raw), hashlib.sha256(raw).hexdigest()) == READER, 'whole fixed original transport reader')
    tree = ast.parse(raw)
    selected = []
    definitions = {}
    lines = raw.splitlines(keepends=True)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in {'need', 'sha', 'verify_zip'}:
            require(node.name not in definitions, 'unique pure verifier definitions')
            selected.append(node)
            body = b''.join(lines[node.lineno-1:node.end_lineno])
            definitions[node.name] = dict(**pin(body), complete_original_definition=body.decode())
    require(set(definitions) == {'need', 'sha', 'verify_zip'}, 'all three original pure verifier functions')
    module = ast.Module(body=selected, type_ignores=[])
    namespace = dict(hashlib=hashlib, io=io, json=json, stat=stat, struct=struct,
                     zipfile=zipfile, zlib=zlib, Path=pathlib.Path)
    exec(compile(module, str(reader), 'exec'), namespace)
    return namespace['verify_zip'], definitions


def run(chunks, reader, output):
    records = {}
    verify_zip, definitions = verifier(reader, records)
    rows = {}
    errors = []
    responses = sorted(chunks.glob('chunk-*-attempt*.json'))
    require(responses, 'at least one original read response')
    for path in responses:
        raw = read(path, records)
        name = re.fullmatch(r'chunk-(\d{8})-attempt(\d+)\.json', path.name)
        require(name is not None, 'explicit offset/attempt response name')
        try:
            value = json.loads(raw)
        except (ValueError, UnicodeError):
            errors.append(dict(path=str(path), **pin(raw)))
            continue
        require(type(value) is dict and value.get('path') == REMOTE and value.get('version') == VERSION
                and value.get('size') == SIZE, 'same complete remote version and file')
        offset = value['offset']
        require(type(offset) is int and offset == int(name[1]) and offset % 65536 == 0
                and 0 <= offset < SIZE, 'exact aligned requested offset')
        data = base64.b64decode(value['data_base64'], validate=True)
        length = min(65536, SIZE-offset)
        require(len(data) == length and value['next_offset'] == offset+length
                and value['eof'] is (offset+length == SIZE), 'complete bounded slice and true final EOF')
        require(hashlib.sha256(data).hexdigest() == value['chunk_sha256'], 'independent original chunk SHA256')
        binary = path.with_suffix('.bin')
        if not binary.exists():
            binary = chunks / ('chunk-%08d.bin' % offset)
        require(read(binary, records) == data, 'every local binary byte equals the original response')
        row = dict(offset=offset, bytes=length, sha256=value['chunk_sha256'],
                   response=str(path), binary=str(binary))
        if offset in rows:
            require(rows[offset]['sha256'] == row['sha256'] and read(pathlib.Path(rows[offset]['binary']), records) == data,
                    'all repeated successful reads agree on every byte')
        else:
            rows[offset] = row
    expected = list(range(0, SIZE, 65536))
    require(sorted(rows) == expected, 'all %d slices required; observed %d; no partial qualification' % (len(expected), len(rows)))
    require(not output.exists() and output.is_absolute() and output.parent.resolve(strict=True) == output.parent,
            'fresh ordinary output only after full input admission')
    output.mkdir(mode=0o755)
    archive = output / 'complete-originals.zip'
    hasher = hashlib.sha256()
    written = 0
    with archive.open('xb') as f:
        for offset in expected:
            data = read(pathlib.Path(rows[offset]['binary']), records)
            f.write(data)
            hasher.update(data)
            written += len(data)
    archive.chmod(0o644)
    require(written == SIZE and hasher.hexdigest() == SHA, 'whole original compressed ZIP SHA256 and length')
    local_copy_records = {}
    complete = read(archive, local_copy_records)
    require((len(complete), hashlib.sha256(complete).hexdigest()) == (SIZE, SHA), 'whole new local copy reread')
    checked = verify_zip(complete, MANIFEST, COUNTS)
    require(checked == dict(members=104, files=99, uncompressed_bytes=866373443,
                            complete_crc_eof=True, every_member_sha_mode=True, plain_copy_written=False),
            'full unchanged member verifier result')
    part_dir = output / 'zip-parts'
    part_dir.mkdir()
    parts = []
    for number, start in enumerate(range(0, SIZE, 512*1024)):
        data = complete[start:start+512*1024]
        name = 'part-%03d.bin' % number
        put(part_dir / name, data)
        parts.append(dict(name=name, offset=start, **pin(data)))
    require(len(parts) == 76 and sum(row['bytes'] for row in parts) == SIZE, 'complete bounded part population')
    for path, record in tuple(records.items()):
        data = read(pathlib.Path(path), records)
        require(pin(data)['sha256'] == record['sha256'], 'every original read response and binary remains unchanged')
    require(read(archive, local_copy_records) == complete, 'complete verified copy remains unchanged')
    result = dict(schema='heptatorch.pair633f.complete-new-copy-from-version-pinned-reads.v1',
                  status='PASS_COMPLETE_LOCAL_ORIGINAL_ZIP_BYTES_MEMBERS_CRC_EOF',
                  original_archive_job='1a28aefd470-774e-6561', original_binding_job='1a28aa46262-774e-633f',
                  unresolved_transport_job='1a28b0e49fb-774e-660d', transport660d_terminal_observed=False,
                  original_remote_path=REMOTE, original_remote_version=VERSION,
                  local_copy=local_copy_records[str(archive)], original_inputs=records,
                  successful_slices=[rows[offset] for offset in expected], preserved_tool_errors=errors,
                  original_zip_verifier_functions=definitions, entire_zip_verification=checked, parts=parts,
                  whole_remote_git_part_readback_performed=False,
                  old_physical_identity_transferred_to_new_copy=False,
                  original_pair_qualified=False, native_or_Torch_or_binding_executed=False,
                  archive_or_transport_process_restarted=False)
    report = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
    put(output / 'report.json', report)
    print(json.dumps(dict(status=result['status'], report=pin(report),
                          archive=pin(complete), members=104, files=99,
                          uncompressed_bytes=866373443, parts=76), sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--chunks', type=pathlib.Path, required=True)
    parser.add_argument('--reader', type=pathlib.Path, required=True)
    parser.add_argument('--output', type=pathlib.Path, required=True)
    args = parser.parse_args()
    run(args.chunks.resolve(strict=True), args.reader.resolve(strict=True), args.output)
