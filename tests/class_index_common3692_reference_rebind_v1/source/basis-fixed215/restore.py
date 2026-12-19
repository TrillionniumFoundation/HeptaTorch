#!/usr/bin/env python3
"""Restore the complete fixed official-CI private prefix at a new physical root."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('fixed215_restore_common', HERE / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need
PINS = common.load_pins(HERE)
PART_BYTES = PINS['part_bytes']

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, file_pointer, code, message, headers, new_url):
        return None

def api(suffix, token):
    request = urllib.request.Request(
        'https://api.github.com/repos/' + PINS['repository'] + suffix,
        headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'HeptaTorch-fixed215-CI-v2'})
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read(8 << 20)
        need(not response.read(1), 'complete bounded official metadata response')
    return json.loads(raw), raw

def download(row, path, token):
    request = urllib.request.Request(
        'https://api.github.com/repos/' + PINS['repository'] + '/actions/artifacts/' + str(row['id']) + '/zip',
        headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'HeptaTorch-fixed215-CI-v2'})
    transport = 'official-direct'
    try:
        response = urllib.request.build_opener(NoRedirect()).open(request, timeout=60)
    except urllib.error.HTTPError as redirect:
        need(redirect.code in (301, 302, 303, 307, 308), 'official artifact download redirect')
        location = redirect.headers.get('Location')
        parsed = urllib.parse.urlsplit(location or '')
        need(parsed.scheme == 'https' and parsed.hostname, 'HTTPS artifact storage location')
        # The repository credential never goes to the redirected object host.
        response = urllib.request.urlopen(urllib.request.Request(location), timeout=60)
        transport = 'official-redirect-without-credential-forwarding'
    h = hashlib.sha256()
    size = 0
    with response, path.open('xb') as target:
        while block := response.read(common.CHUNK):
            size += len(block)
            need(size <= row['bytes'], 'fixed complete artifact byte bound')
            h.update(block)
            target.write(block)
    need(dict(bytes=size, sha256=h.hexdigest()) == common.simple(row), 'entire fixed official artifact ZIP')
    return dict(artifact_id=row['id'], transport=transport, **common.simple(common.identity(path)))

def unzip_complete(archive_path, destination):
    destination.mkdir(parents=True, exist_ok=False)
    rows = []
    with zipfile.ZipFile(archive_path) as archive:
        members = archive.infolist()
        need(len({m.filename for m in members}) == len(members), 'unique complete artifact ZIP members')
        for member in members:
            relative = common.safe(member.filename.rstrip('/'))
            mode = (member.external_attr >> 16) & 0xffff
            need(not member.flag_bits & 1 and stat.S_IFMT(mode) in (0, stat.S_IFREG, stat.S_IFDIR),
                 'unencrypted ordinary official archive members')
            path = destination / relative
            if member.is_dir():
                path.mkdir(parents=True, exist_ok=True)
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            h = hashlib.sha256()
            size = crc = 0
            with archive.open(member) as source, path.open('xb') as target:
                while block := source.read(common.CHUNK):
                    size += len(block)
                    h.update(block)
                    crc = zlib.crc32(block, crc)
                    target.write(block)
            need(size == member.file_size and crc & 0xffffffff == member.CRC, 'complete official ZIP member and CRC')
            path.chmod(mode & 0o7777 or 0o644)
            rows.append(dict(name=member.filename, path=str(path), bytes=size, sha256=h.hexdigest(),
                             crc32='%08x' % member.CRC, mode=stat.S_IMODE(path.stat().st_mode)))
    return rows

class OriginalRanges:
    def __init__(self, parts):
        self.parts = parts
    def chunks(self, offset, count):
        while count:
            index, within = divmod(offset, PART_BYTES)
            need(index in self.parts, 'every required original byte belongs to the three fixed downloaded parts')
            amount = min(count, PART_BYTES - within, common.CHUNK)
            with self.parts[index].open('rb') as source:
                source.seek(within)
                block = source.read(amount)
            need(len(block) == amount, 'complete original raw-part range')
            yield block
            offset += amount
            count -= amount
    def read(self, offset, count):
        need(0 <= count <= common.CHUNK, 'small original header or descriptor read')
        return b''.join(self.chunks(offset, count))

def location(ranges, row):
    header = ranges.read(row['header_offset'], 30)
    fields = struct.unpack('<4s5H3I2H', header)
    signature, version, flags, method, _, _, crc, compressed, size, name_bytes, extra_bytes = fields
    need(signature == b'PK\x03\x04' and flags == row['flag_bits'] and method == row['compression']
         and not flags & 1 and method in (0, 8), 'complete exact original local ZIP header')
    name = ranges.read(row['header_offset'] + 30, name_bytes)
    need(name.decode('utf-8') == row['name'], 'exact complete original local member name')
    extra = ranges.read(row['header_offset'] + 30 + name_bytes, extra_bytes)
    zip64 = size == 0xffffffff or compressed == 0xffffffff
    extras = {}
    at = 0
    while at < len(extra):
        need(at + 4 <= len(extra), 'whole original ZIP extra header')
        kind, count = struct.unpack_from('<HH', extra, at)
        at += 4
        need(at + count <= len(extra) and kind not in extras, 'whole unique original ZIP extra field')
        extras[kind] = extra[at:at + count]
        at += count
    if zip64:
        data = extras.get(1, b'')
        cursor = 0
        if size == 0xffffffff:
            need(cursor + 8 <= len(data), 'whole original ZIP64 uncompressed size')
            size = struct.unpack_from('<Q', data, cursor)[0]
            cursor += 8
        if compressed == 0xffffffff:
            need(cursor + 8 <= len(data), 'whole original ZIP64 compressed size')
            compressed = struct.unpack_from('<Q', data, cursor)[0]
    actual_crc = int(row['crc32'], 16)
    if flags & 8:
        need(crc in (0, actual_crc) and size in (0, row['bytes'])
             and compressed in (0, row['compressed_bytes']), 'original streaming-header values')
    else:
        need((crc, size, compressed) == (actual_crc, row['bytes'], row['compressed_bytes']),
             'exact original non-streaming ZIP size and CRC')
    start = row['header_offset'] + 30 + name_bytes + extra_bytes
    end = start + row['compressed_bytes']
    descriptor = None
    if flags & 8:
        first = ranges.read(end, 4)
        signed = first == b'PK\x07\x08'
        offset = end + (4 if signed else 0)
        data = ranges.read(offset, 20 if zip64 else 12)
        observed = struct.unpack('<IQQ' if zip64 else '<III', data)
        need(observed == (actual_crc, row['compressed_bytes'], row['bytes']),
             'complete original data descriptor with exact sizes and CRC')
        descriptor = dict(offset=offset, signature=signed, zip64=zip64, bytes=len(data))
    # Range availability is checked before any member data is materialized.
    for index in range(start // PART_BYTES, (max(start, end - 1) // PART_BYTES) + 1):
        need(index in ranges.parts, 'complete original compressed payload is available')
    return dict(data_offset=start, compressed_bytes=row['compressed_bytes'],
                compression=method, descriptor=descriptor, complete_local_header_verified=True)

def extract_original(ranges, row, destination):
    proof = location(ranges, row)
    destination.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    size = crc = 0
    decoder = zlib.decompressobj(-15) if row['compression'] == 8 else None
    with destination.open('xb') as target:
        def write(block):
            nonlocal size, crc
            size += len(block)
            need(size <= row['bytes'], 'exact decompressed member size bound')
            h.update(block)
            crc = zlib.crc32(block, crc)
            target.write(block)
        for compressed in ranges.chunks(proof['data_offset'], row['compressed_bytes']):
            if decoder is None:
                write(compressed)
                continue
            pending = compressed
            while True:
                expanded = decoder.decompress(pending, common.CHUNK)
                write(expanded)
                pending = decoder.unconsumed_tail
                need(not decoder.unused_data, 'no compressed suffix before original member EOF')
                if not pending and len(expanded) < common.CHUNK:
                    break
        if decoder is not None:
            write(decoder.flush())
            need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
                 'complete original DEFLATE EOF with no unused compressed byte')
    need((size, h.hexdigest(), '%08x' % (crc & 0xffffffff))
         == (row['bytes'], row['sha256'], row['crc32']), 'whole original member size, SHA256 and CRC')
    mode = (row['external_attr'] >> 16) & 0xffff
    need(stat.S_IFMT(mode) in (0, stat.S_IFREG), 'ordinary original installed member')
    destination.chmod(mode & 0o7777)
    actual = common.identity(destination)
    need(common.simple(actual) == common.simple(row) and actual['nlink'] == 1,
         'full materialized original member independently reread')
    return dict(**proof, complete_restored_file=actual)

def run(args, report):
    output = args.output.absolute()
    producers = common.source_manifest(HERE, args.source_manifest_sha256)
    repository = args.repository.resolve(strict=True)
    need(os.environ.get('GITHUB_REPOSITORY') == PINS['repository'], 'explicit authorized official CI repository')
    token = os.environ['GH_TOKEN']
    metadata = output / 'official-metadata'
    downloads = output / 'official-downloads'
    extracted = output / 'official-extracted'
    for path in (metadata, downloads, extracted):
        path.mkdir()
    source_rows = dict(producers)
    original = PINS['original']
    preserved = PINS['preservation']
    for label, run_id, commit, conclusion in (
        ('original', original['run_id'], original['commit'], 'failure'),
        ('preserver', preserved['run_id'], preserved['commit'], 'success'),
    ):
        value, raw = api('/actions/runs/' + str(run_id), token)
        need(value['id'] == run_id and value['head_sha'] == commit
             and value['status'] == 'completed' and value['conclusion'] == conclusion,
             'complete exact official historical run identity')
        path = metadata / (label + '-run.json')
        path.write_bytes(raw)
        source_rows[str(path)] = common.identity(path)
    parts = {}
    extracted_by_kind = {}
    artifact_proofs = []
    for row in PINS['artifacts']:
        value, raw = api('/actions/artifacts/' + str(row['id']), token)
        need(value['id'] == row['id'] and value['name'] == row['name']
             and value['size_in_bytes'] == row['bytes'] and value['digest'] == 'sha256:' + row['sha256']
             and value['expired'] is False and value['workflow_run']['id'] == preserved['run_id']
             and value['workflow_run']['head_sha'] == preserved['commit'], 'entire fixed official preservation artifact identity')
        artifact_metadata = metadata / (row['name'] + '.json')
        artifact_metadata.write_bytes(raw)
        source_rows[str(artifact_metadata)] = common.identity(artifact_metadata)
        archive_path = downloads / (row['name'] + '.zip')
        transport = download(row, archive_path, token)
        member_root = extracted / row['name']
        members = unzip_complete(archive_path, member_root)
        artifact_proofs.append(dict(artifact=row, transport=transport, members=members))
        source_rows[str(archive_path)] = common.identity(archive_path)
        for member in members:
            source_rows[member['path']] = common.identity(member['path'])
        extracted_by_kind[row['name']] = member_root
        if row['kind'] == 'part':
            need({member['name'] for member in members} == {row['member'], PINS['split_manifest_member']},
                 'both and only complete original raw part and split manifest')
            path = member_root / row['member']
            need(common.simple(common.identity(path)) == dict(bytes=row['member_bytes'], sha256=row['member_sha256']),
                 'complete exact original raw part')
            parts[row['index']] = path
    records = extracted_by_kind['original-49777691222-complete-preservation-records']
    manifest_raw = common.read(records / PINS['split_manifest_member'])
    split = json.loads(manifest_raw)
    need(split['schema'] == 'heptatorch.original-ci-archive.split-preservation.v1'
         and split['status'] == 'PASS_ALL_ORIGINAL_ZIP_BYTES_PRESERVED'
         and split['source_run_id'] == original['run_id'] and split['source_job_id'] == original['job_id']
         and split['source_artifact_id'] == original['artifact_id'] and split['source_commit'] == original['commit']
         and split['original_bytes'] == original['bytes'] and split['original_sha256'] == original['sha256']
         and split['part_bytes'] == PART_BYTES and split['preservation_run_id'] == preserved['run_id']
         and split['preservation_commit'] == preserved['commit'] and split['joined_full_sha256_verified'] is True,
         'entire published original whole-archive and preservation lineage')
    for row in PINS['artifacts']:
        if row['kind'] == 'part':
            need(common.read(extracted_by_kind[row['name']] / PINS['split_manifest_member']) == manifest_raw
                 and split['parts'][row['index']] == dict(filename=row['member'], bytes=row['member_bytes'],
                                                         sha256=row['member_sha256']),
                 'every complete part repeats the exact full original split manifest')
    ledger_path = records / PINS['ledger']['member']
    need(common.simple(common.identity(ledger_path)) == common.simple(PINS['ledger'])
         and split['full_original_member_readback']['ledger'] == common.simple(PINS['ledger']),
         'complete fixed all-original-member ledger')
    rows = {}
    previous_offset = -1
    with gzip.open(ledger_path, 'rb') as ledger:
        for line in ledger:
            row = json.loads(line)
            common.safe(row['name'].rstrip('/'))
            need(row['name'] not in rows and row['header_offset'] > previous_offset,
                 'entire unique ledger in physical original header order')
            previous_offset = row['header_offset']
            rows[row['name']] = row
    need(len(rows) == PINS['ledger']['members'] == split['full_original_member_readback']['complete_members']
         and sum(row['bytes'] for row in rows.values()) == split['full_original_member_readback']['complete_expanded_bytes']
         and split['full_original_member_readback']['every_member_crc_sha256_size_and_EOF_verified'] is True,
         'complete original member census and expanded byte total')
    prefix_name = PINS['private']['member_prefix']
    private_rows = {name[len(prefix_name):]: row for name, row in rows.items()
                    if name.startswith(prefix_name) and not row['directory']}
    need(len(private_rows) == PINS['private']['files']
         and sum(row['bytes'] for row in private_rows.values()) == PINS['private']['bytes'],
         'every complete original private file without additions or omissions')
    prefix = output / 'private'
    prefix.mkdir()
    ranges = OriginalRanges(parts)
    wheel_name = PINS['wheel']['file']
    wheel_row = private_rows[wheel_name]
    need(common.simple(wheel_row) == common.simple(PINS['wheel']), 'entire exact official wheel as original CI member')
    original_proofs = {wheel_name: extract_original(ranges, wheel_row, prefix / wheel_name)}
    wheel_members = []
    supplied = {wheel_name}
    with zipfile.ZipFile(prefix / wheel_name) as wheel:
        members = wheel.infolist()
        files = [m for m in members if not m.is_dir()]
        need(len(members) == PINS['wheel']['entries'] and len(files) == PINS['wheel']['files']
             and len({m.filename for m in members}) == len(members), 'all official wheel members')
        need(hashlib.sha256(wheel.read(PINS['wheel']['metadata_member'])).hexdigest()
             == PINS['wheel']['metadata_sha256'], 'complete official fixed METADATA')
        for member in files:
            common.safe(member.filename)
            if member.filename == PINS['wheel']['record_member']:
                record = wheel.read(member)
                report['official_wheel_RECORD'] = dict(**common.bytes_pin(record), crc32='%08x' % member.CRC,
                    equals_original_installed_RECORD_claimed=False,
                    reason='the original CI installer produced its separately pinned installed RECORD')
                continue
            relative = 'lib/python3.12/site-packages/' + member.filename
            need(relative in private_rows and relative not in supplied, 'exact original installed official member path')
            wanted = private_rows[relative]
            destination = prefix / common.safe(relative)
            destination.parent.mkdir(parents=True, exist_ok=True)
            h = hashlib.sha256()
            size = crc = 0
            with wheel.open(member) as source, destination.open('xb') as target:
                while block := source.read(common.CHUNK):
                    size += len(block)
                    h.update(block)
                    crc = zlib.crc32(block, crc)
                    target.write(block)
            need(size == member.file_size == wanted['bytes'] and h.hexdigest() == wanted['sha256']
                 and crc & 0xffffffff == member.CRC, 'all official installed member bytes match original CI SHA and wheel CRC')
            installed_mode = (wanted['external_attr'] >> 16) & 0xffff
            need(stat.S_IFMT(installed_mode) in (0, stat.S_IFREG), 'ordinary original installed wheel member')
            destination.chmod(installed_mode & 0o7777)
            actual = common.identity(destination)
            need(common.simple(actual) == common.simple(wanted) and actual['nlink'] == 1, 'whole materialized official member reread')
            wheel_members.append(dict(path=relative, wheel_member=member.filename, bytes=size, sha256=h.hexdigest(),
                wheel_crc32='%08x' % member.CRC, wheel_mode=(member.external_attr >> 16) & 0o7777,
                installed_original_CI_mode=installed_mode & 0o7777))
            supplied.add(relative)
    need(len(wheel_members) == PINS['private']['official_installed_members'], 'all12567 unchanged official members')
    rest = sorted(set(private_rows) - supplied)
    need(len(rest) == 4899, 'all4899 remaining original installed files including CPython and real metadata')
    for name in rest:
        original_proofs[name] = extract_original(ranges, private_rows[name], prefix / common.safe(name))
    files = common.physical_files(prefix)
    need(set(files) == set(private_rows), 'entire complete17467 restored physical installation')
    installation = {}
    for name, path in files.items():
        actual = common.identity(path)
        wanted = private_rows[name]
        need(common.simple(actual) == common.simple(wanted)
             and actual['mode'] == ((wanted['external_attr'] >> 16) & 0o7777)
             and actual['nlink'] == 1, 'every entire restored original byte, original mode and single-link identity')
        installation[name] = actual
    need(common.simple(installation[PINS['python']['path']]) == common.simple(PINS['python']),
         'whole original physical CPython binary at its new explicit path')
    reference = output / 'reference-repository'
    reference.mkdir()
    for name, wanted in PINS['reference_sources'].items():
        raw = common.read(repository / common.safe(name), common.simple(wanted))
        destination = reference / common.safe(name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open('xb') as target:
            target.write(raw)
        source_rows[str(repository / name)] = common.identity(repository / name)
        source_rows[str(destination)] = common.identity(destination)
    install_pin = PINS['install_report']
    need(common.simple(rows[install_pin['member']]) == common.simple(install_pin),
         'entire actual original pip installation report member')
    install_path = reference / 'build/pytorch-install.json'
    install_proof = extract_original(ranges, rows[install_pin['member']], install_path)
    source_rows[str(install_path)] = common.identity(install_path)
    metadata_paths = {}
    for name, value in (
        ('original-private-members.json', private_rows), ('official-wheel-members.json', wheel_members),
        ('complete-private-manifest.json', installation), ('original-member-extraction-proofs.json', original_proofs),
        ('official-artifact-proofs.json', artifact_proofs), ('original-split-manifest.json', split),
    ):
        path = output / name
        common.save(path, value)
        metadata_paths[name] = common.identity(path)
    common.unchanged(source_rows)
    common.unchanged({str(files[name]): row for name, row in installation.items()})
    report.update(status='PASS_COMPLETE_ORIGINAL17467_AND_OFFICIAL12567_NEW_CI_PREFIX',
                  private_prefix=str(prefix), reference_repository=str(reference),
                  files=17467, logical_bytes=1143467578, official_installed_members=12567,
                  original_CI_members_directly_restored=4900, new_physical_environment=True,
                  original_desktop_or_cloud_prefix_impersonated=False,
                  metadata=metadata_paths, complete_source_inputs=source_rows,
                  original_pip_report_extraction=install_proof, all_inputs_unchanged=True,
                  native_executed=False, Torch_executed=False, old_PASS_transferred=False)
    common.save(output / 'restoration-report.json', report)
    config = dict(schema='heptatorch.fixed215.complete-CI-physical-environment.v2',
        root=str(output), private_prefix=str(prefix), reference_repository=str(reference),
        original_pins=common.bytes_pin(common.read(HERE / 'pins.json')),
        restoration_report=common.simple(common.identity(output / 'restoration-report.json')),
        manifests={name: common.simple(row) for name, row in metadata_paths.items()},
        source_manifest_sha256=args.source_manifest_sha256,
        private_files=17467, private_bytes=1143467578, official_installed_members=12567)
    common.save(output / 'environment.json', config)
    return dict(status=report['status'], environment=common.identity(output / 'environment.json'),
                files=17467, official_installed_members=12567, native_executed=False, Torch_executed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'real complete isolated source restoration with assertions enabled')
    args.output = args.output.absolute()
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.fixed215.complete-CI-restore.v2', status='RUNNING',
        actual_process=dict(pid=os.getpid(), argv=list(sys.orig_argv), executable=sys.executable),
        original_pins=PINS, native_executed=False, Torch_executed=False)
    try:
        summary = run(args, report)
    except BaseException as error:
        report.update(status='FAIL_COMPLETE_CI_REFERENCE_RESTORATION',
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        common.save(args.output / 'failure-report.json', report)
        print(json.dumps(dict(status=report['status'], error=report['error'])), flush=True)
        return 1
    print(json.dumps(summary), flush=True)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
