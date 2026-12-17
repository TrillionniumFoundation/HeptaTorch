#!/usr/bin/env python3
"""Preserve the four original hosted ZIPs and read every PAX byte without extraction.

Plan mode only writes a resource plan. Download requires explicit fresh
GitHub download-tool receipts; read mode never starts native code or Torch.
"""
from pathlib import Path, PurePosixPath
import argparse
import datetime
import gzip
import hashlib
import io
import json
import os
import stat
import tarfile
import time
import traceback
import urllib.request
import zipfile

B = Path('/workspace/scratch/d5c0a953b5f8')
SMALL = B / 'original76-hosted49900942145-small-v1'
RECEIPT = SMALL / 'original76-composed2537-49900942145-receipt.zip'
RECEIPT_SHA = '211a8e1355eace745b64c8d8c5871e9cc209a441df5d9321469208345b2a7653'
ARTIFACT_METADATA_SHA = 'c519dbd1fe5c921c0d068e69ec089a33bca9e3be36f9a0ee99f94aed881fa804'
RUN = 49900942145
COMMIT = 'ea7e40799897cbb88d606b58c754c474fad17f9f'
ARCHIVE_BYTES = 399737019
ARCHIVE_SHA = 'a960ac2642ec6a374e406ce90fae8cd462949a068a9eef90c4d20d86a545e6a3'
CHUNK = 1024 * 1024
RESERVE = 96 * 1024 * 1024
SMALL_OUTPUT_CAP = 8 * 1024 * 1024
ARTIFACTS = (17050790467, 17048284230, 17048928508, 17049963178)
META_NAMES = ('original.manifest.jsonl.gz', 'original.verification.json', 'split-manifest.json')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def stamp(path):
    s = Path(path).lstat()
    need(stat.S_ISREG(s.st_mode), 'complete ordinary input file: ' + str(path))
    return dict(dev=s.st_dev, ino=s.st_ino, mode=stat.S_IMODE(s.st_mode),
                bytes=s.st_size, mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns)


def identity(path):
    before = stamp(path)
    digest = file_sha(path)
    need(stamp(path) == before, 'input unchanged while hashing: ' + str(path))
    return dict(path=str(path), sha256=digest, **before)


def write_json(path, data):
    raw = (json.dumps(data, sort_keys=True, indent=2) + '\n').encode()
    need(len(raw) <= SMALL_OUTPUT_CAP, 'bounded metadata JSON')
    with Path(path).open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def space(path):
    s = os.statvfs(path)
    result = dict(filesystem_free_bytes=s.f_bavail * s.f_frsize)
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            result['mem_available_bytes'] = int(line.split()[1]) * 1024
    for name in ('memory.current', 'memory.max'):
        p = Path('/sys/fs/cgroup') / name
        if p.exists():
            text = p.read_text().strip()
            result['cgroup_' + name.replace('.', '_')] = int(text) if text.isdigit() else text
    return result


def guard(path, extra=0):
    observed = space(path)
    need(observed['filesystem_free_bytes'] >= RESERVE + extra,
         'resource reserve: at least96MiB plus next bounded write; observed=' + json.dumps(observed, sort_keys=True))
    need(observed.get('mem_available_bytes', 0) >= 256 * 1024 * 1024,
         'at least256MiB MemAvailable for bounded pure streaming reader')
    limit = observed.get('cgroup_memory_max')
    used = observed.get('cgroup_memory_current')
    if isinstance(limit, int) and isinstance(used, int):
        need(limit - used >= 128 * 1024 * 1024, 'at least128MiB actual cgroup headroom')
    return observed


def safe_name(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and '..' not in p.parts and '\\' not in name,
         'safe unchanged archive name')


def manifest_rows(raw):
    rows = {}
    with gzip.GzipFile(fileobj=io.BytesIO(raw), mode='rb') as source:
        for line in source:
            need(len(line) <= 65536, 'bounded manifest line')
            row = json.loads(line)
            name = row.pop('path')
            safe_name(name)
            need(name not in rows, 'one original manifest path')
            need(row['type'] in ('file', 'directory', 'symlink'), 'original manifest entry kind')
            need(isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o7777, 'original permission bits')
            if row['type'] == 'file':
                need(isinstance(row['bytes'], int) and row['bytes'] >= 0, 'original complete file size')
                need(len(row['sha256']) == 64 and set(row['sha256']) <= set('0123456789abcdef'),
                     'original complete file digest')
            if row['type'] == 'symlink':
                need(isinstance(row['target'], str), 'original literal symlink target')
            rows[name] = row
        need(source.read() == b'', 'complete manifest gzip CRC and EOF')
    return rows


def load_fixed_inputs():
    receipt = identity(RECEIPT)
    need(receipt['bytes'] == 424524 and receipt['sha256'] == RECEIPT_SHA, 'exact previously read official receipt ZIP')
    prefix = 'hia2537original76-artifact/evidence.tar.gz.'
    names = (prefix + 'manifest.jsonl.gz', prefix + 'verification.json',
             'hia2537original76-parts/part-01/split-manifest.json', 'hia2537original76-parts/report.json')
    with zipfile.ZipFile(RECEIPT) as archive:
        infos = archive.infolist()
        need(len(infos) == len({x.filename for x in infos}) == 4, 'exact four small receipt members')
        need({x.filename for x in infos} == set(names), 'unchanged receipt member names')
        blobs = {name: archive.read(name) for name in names}
        need(archive.testzip() is None, 'all small receipt ZIP CRCs')
    raw_index, raw_verify, raw_split, raw_report = [blobs[name] for name in names]
    split, verification = json.loads(raw_split), json.loads(raw_verify)
    report = json.loads(raw_report)
    rows = manifest_rows(raw_index)
    need(len(rows) == verification['entries'] == 9532, 'complete original9532-member inventory')
    need(sum(x['type'] == 'file' for x in rows.values()) == verification['files'] == 8821, 'complete original8821 files')
    need(sum(x.get('bytes', 0) for x in rows.values()) == verification['original_bytes'] == 2283852483,
         'complete original2,283,852,483 logical bytes')
    need(verification['status'] == 'PASS_COMPLETE_EVIDENCE_TAR_READBACK'
         and verification['full_gzip_crc_read'] is True
         and verification['original_inputs_unchanged'] is True
         and verification['all_original_paths_bytes_modes_and_links_retained'] is True,
         'full original hosted packager result')
    need(verification['exclusions'] == [], 'no original76 indexed paths excluded')
    need(split['part_count'] == len(split['parts']) == 4 and split['maximum_part_count'] == 16,
         'original four-part split under unchanged16-part ceiling')
    need(split['complete_reassembly']['bytes'] == ARCHIVE_BYTES
         and split['complete_reassembly']['sha256'] == ARCHIVE_SHA
         and split['complete_reassembly']['complete_ordered_stream_rehashed'] is True
         and split['complete_reassembly']['every_part_completely_rehashed'] is True,
         'entire original ordered archive identity')
    need(report['status'] == 'PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY', 'hosted original split result')
    for key, raw in [('manifest', raw_index), ('verification', raw_verify)]:
        expected = split['source_files'][key]
        need(expected['bytes'] == len(raw) and expected['sha256'] == sha(raw), 'complete original metadata: ' + key)
    metadata = dict(zip(META_NAMES, (raw_index, raw_verify, raw_split)))
    artifact_path = SMALL / 'artifact-list.json'
    artifact_identity = identity(artifact_path)
    need(artifact_identity['bytes'] == 4636 and artifact_identity['sha256'] == ARTIFACT_METADATA_SHA,
         'complete previously Library-saved official artifact metadata')
    captured = json.loads(artifact_path.read_text())
    if isinstance(captured, dict) and 'structuredContent' in captured:
        captured = captured['structuredContent']
    if isinstance(captured, dict) and 'artifacts' not in captured and 'structuredContent' in captured:
        captured = captured['structuredContent']
    artifacts = captured['artifacts']
    expected = []
    offset = 0
    for index, (part, artifact_id) in enumerate(zip(split['parts'], ARTIFACTS), 1):
        official = next(a for a in artifacts if a['id'] == artifact_id)
        need(official['workflow_run']['id'] == RUN and official['workflow_run']['head_sha'] == COMMIT,
             'official artifact bound to exact run/commit')
        need(official['name'].endswith('-part-' + str(index).zfill(2)) and official['expired'] is False,
             'exact official part identity at captured metadata time')
        need(part['index'] == index and part['offset'] == offset, 'continuous ordered raw parts')
        expected.append(dict(index=index, raw=part, official=official))
        offset += part['bytes']
    need(offset == ARCHIVE_BYTES, 'all exact archive bytes counted once')
    return dict(receipt=receipt, artifact_metadata=artifact_identity, metadata=metadata,
                original_manifest=rows, split=split, verification=verification, expected=expected)


class ConcatenatedParts(io.RawIOBase):
    """Hash each raw ZipExtFile and the exact concatenation while consuming once."""
    def __init__(self, paths, expected, metadata):
        super().__init__()
        self.paths, self.expected, self.metadata = list(paths), list(expected), metadata
        self.position = 0
        self.zip = self.raw = None
        self.part_digest = None
        self.part_bytes = 0
        self.archive_digest = hashlib.sha256()
        self.archive_bytes = 0
        self.verified = []
        self.eof = False
        self.current_zip_members = []

    def readable(self):
        return True

    def start(self):
        if self.position >= len(self.paths):
            self.eof = True
            return False
        self.zip = zipfile.ZipFile(self.paths[self.position])
        infos = self.zip.infolist()
        need(len(infos) == len({x.filename for x in infos}) == 4, 'exact four ordinary files in every original ZIP')
        names = {PurePosixPath(x.filename).name: x for x in infos}
        raw_name = self.expected[self.position]['raw']['filename']
        need(set(names) == {raw_name, *META_NAMES}, 'one exact raw part and three original metadata members')
        need(len({str(PurePosixPath(x.filename).parent) for x in infos}) == 1, 'one consistent artifact path prefix')
        for item in infos:
            safe_name(item.filename)
            need(not item.is_dir() and not (item.flag_bits & 1), 'ordinary unencrypted complete ZIP member')
            need(item.external_attr >> 16 == 0o100644, 'full original ZIP regular-file mode')
        self.current_zip_members = []
        for name in META_NAMES:
            item = names[name]
            need(item.file_size == len(self.metadata[name]), 'exact original metadata byte count')
            raw = self.zip.read(item)
            need(raw == self.metadata[name], 'complete identical original metadata in every part: ' + name)
            self.current_zip_members.append(dict(path=item.filename, bytes=len(raw), sha256=sha(raw),
                                                mode=item.external_attr >> 16, CRC32=item.CRC,
                                                complete_member_CRC_checked=True))
        item = names[raw_name]
        need(item.file_size == self.expected[self.position]['raw']['bytes'], 'exact full raw ZIP member size')
        self.raw_info = item
        self.raw = self.zip.open(item)
        self.part_digest, self.part_bytes = hashlib.sha256(), 0
        return True

    def finish(self):
        expected = self.expected[self.position]['raw']
        need(self.part_bytes == expected['bytes'] and self.part_digest.hexdigest() == expected['sha256'],
             'complete independently hashed raw part ' + str(self.position + 1))
        self.current_zip_members.append(dict(path=self.raw_info.filename, bytes=self.part_bytes,
                                            sha256=self.part_digest.hexdigest(), mode=self.raw_info.external_attr >> 16,
                                            CRC32=self.raw_info.CRC, complete_member_CRC_checked=True))
        self.verified.append(dict(index=self.position + 1, bytes=self.part_bytes,
                                  sha256=self.part_digest.hexdigest(), ZIP_members=self.current_zip_members))
        self.raw.close()
        self.zip.close()
        self.raw = self.zip = None
        self.position += 1

    def readinto(self, buffer):
        if not len(buffer):
            return 0
        while True:
            if self.raw is None and not self.start():
                return 0
            chunk = self.raw.read(min(len(buffer), CHUNK))
            if chunk:
                self.part_bytes += len(chunk)
                self.archive_bytes += len(chunk)
                self.part_digest.update(chunk)
                self.archive_digest.update(chunk)
                buffer[:len(chunk)] = chunk
                return len(chunk)
            self.finish()

    def close(self):
        if self.raw is not None:
            self.raw.close()
        if self.zip is not None:
            self.zip.close()
        super().close()


def read_all(paths, expected, metadata, original, archive_identity, output, enforce_resource=True, input_pins=()):
    """Pure byte readback. No archive extraction, native launch, or Tensor code."""
    output = Path(output)
    need(not output.exists(), 'fresh complete readback directory')
    output.mkdir(parents=True)
    before = []
    stream = None
    started = time.monotonic()
    seen = set()
    count = logical_bytes = 0
    output_bytes = 0
    last_space = None
    try:
        for pin in input_pins:
            need(identity(Path(pin['path'])) == pin, 'complete fixed input/source identity before readback')
        need(len(paths) == len(expected), 'complete ordered ZIP population')
        before = [identity(p) for p in paths]
        for actual, declared in zip(before, expected):
            official = declared['official']
            need(actual['bytes'] == official['size_in_bytes'] and actual['sha256'] == official['digest'].removeprefix('sha256:'),
                 'complete original provider ZIP size and digest')
        stream = ConcatenatedParts(paths, expected, metadata)
        with (output / 'complete-readback-members.jsonl').open('xb') as recorded:
            with io.BufferedReader(stream, buffer_size=CHUNK) as concatenation:
                with gzip.GzipFile(fileobj=concatenation, mode='rb') as inflated:
                    with tarfile.open(fileobj=inflated, mode='r|', bufsize=10240) as archive:
                        for member in archive:
                            name = member.name
                            need(name in original and name not in seen, 'one indexed original PAX member: ' + name)
                            row = dict(mode=member.mode)
                            if member.isfile():
                                digest = hashlib.sha256()
                                size = 0
                                source = archive.extractfile(member)
                                need(source is not None, 'complete regular PAX file stream')
                                with source:
                                    while True:
                                        chunk = source.read(CHUNK)
                                        if not chunk:
                                            break
                                        digest.update(chunk)
                                        size += len(chunk)
                                need(size == member.size, 'complete PAX member byte count')
                                row.update(type='file', bytes=size, sha256=digest.hexdigest())
                                logical_bytes += size
                                count += 1
                            elif member.isdir():
                                row.update(type='directory')
                            elif member.issym():
                                row.update(type='symlink', target=member.linkname)
                            else:
                                raise ValueError('unexpected hardlink/device/PAX member kind: ' + name)
                            need(row == original[name], 'entire original path, mode, bytes, digest and literal link: ' + name)
                            seen.add(name)
                            raw = (json.dumps(dict(path=name, **row), sort_keys=True) + '\n').encode()
                            output_bytes += len(raw)
                            need(output_bytes <= SMALL_OUTPUT_CAP, 'bounded complete readback member index')
                            if enforce_resource and (len(seen) % 64 == 1):
                                last_space = guard(output, CHUNK)
                            recorded.write(raw)
                    # Tar iteration may stop before gzip trailer; keep reading the same
                    # original ZIP streams until gzip checks every trailer and EOF.
                    while inflated.read(CHUNK):
                        pass
                need(concatenation.read(1) == b'', 'all complete raw parts reached EOF after full gzip CRC')
            recorded.flush()
            os.fsync(recorded.fileno())
        need(seen == set(original), 'complete original member census, with no omission or duplicate')
        need(stream.eof and len(stream.verified) == len(paths), 'all original ZIP raw members reached checked EOF')
        need(stream.archive_bytes == archive_identity['bytes']
             and stream.archive_digest.hexdigest() == archive_identity['sha256'], 'entire original compressed archive bytes')
        after = [identity(p) for p in paths]
        need(before == after, 'all complete ZIP bytes/modes/incarnations unchanged before and after')
        for pin in input_pins:
            need(identity(Path(pin['path'])) == pin, 'complete fixed input/source identity after readback')
        report = dict(schema='heptatorch.hosted-original76.four-ZIP-stream-readback.v1',
                      status='PASS_COMPLETE_PROVIDER_ZIPS_ORDERED_PARTS_GZIP_AND_ALL_PAX_MEMBERS',
                      observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                      elapsed_seconds=time.monotonic() - started, ZIP_inputs=before,
                      parts=stream.verified, entries=len(seen), files=count, original_bytes=logical_bytes,
                      archive=dict(bytes=stream.archive_bytes, sha256=stream.archive_digest.hexdigest()),
                      complete_provider_ZIP_bytes_rehashed=True, all_ZIP_member_CRCs_checked=True,
                      all_parts_completely_hashed=True, ordered_archive_completely_hashed=True,
                      all_original_PAX_paths_bytes_modes_links_compared=True,
                      full_gzip_CRC_and_EOF_read=True, all_inputs_unchanged=True,
                      second_archive_file_written=False, original_payload_files_extracted=False,
                      native_or_Torch_executed=False, numerical_qualification_added=False,
                      all_owners_or_numeric_predicates_reexecuted=False,
                      bounded_new_member_index_bytes=output_bytes, last_resource_observation=last_space,
                      unchanged_complete_fixed_inputs=list(input_pins),
                      complete_member_readback_index=identity(output / 'complete-readback-members.jsonl'))
        write_json(output / 'report.json', report)
        return report
    except BaseException:
        if stream is not None:
            stream.close()
        write_json(output / 'failure.json', dict(status='FAIL_COMPLETE_BYTE_READBACK',
                   completed_members=len(seen), completed_files=count, completed_logical_bytes=logical_bytes,
                   fully_verified_raw_parts=0 if stream is None else len(stream.verified),
                   archive_stream_bytes=0 if stream is None else stream.archive_bytes,
                   traceback=traceback.format_exc(), all_input_ZIPs_retained=True,
                   numerical_qualification_added=False))
        raise


def find_urls(value):
    found = []
    if isinstance(value, dict):
        for key, child in value.items():
            if key == 'download_url' and isinstance(child, str):
                found.append(child)
            else:
                found.extend(find_urls(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(find_urls(child))
    return sorted(set(found))


def zip_paths(directory, expected):
    return [Path(directory) / ('original76-part-' + str(p['index']).zfill(2) + '.zip') for p in expected]


def fixed_plan(inputs, zip_directory):
    expected = inputs['expected']
    ancestor = Path(zip_directory)
    while not ancestor.exists():
        ancestor = ancestor.parent
    total = sum(x['official']['size_in_bytes'] for x in expected)
    current = space(ancestor)
    return dict(schema='heptatorch.hosted-original76.four-ZIP-stream-preservation-plan.v1',
                status='SOURCE_AND_COMPLETE_SMALL_INPUTS_VERIFIED_DOWNLOAD_NOT_STARTED',
                run_id=RUN, commit=COMMIT, source=identity(Path(__file__)),
                original_small_receipt=inputs['receipt'], official_artifact_metadata=inputs['artifact_metadata'],
                parts=[dict(expected=p, local_path=str(path)) for p, path in zip(expected, zip_paths(zip_directory, expected))],
                total_ZIP_download_bytes=total, archive_bytes=ARCHIVE_BYTES,
                archive_sha256=ARCHIVE_SHA, original_manifest_entries=len(inputs['original_manifest']),
                original_logical_bytes=inputs['verification']['original_bytes'],
                reserve_bytes=RESERVE, new_metadata_output_cap_bytes=SMALL_OUTPUT_CAP,
                minimum_initial_filesystem_free_bytes=total + RESERVE + SMALL_OUTPUT_CAP,
                current_resources=current,
                current_free_meets_full_four_ZIP_plan=current['filesystem_free_bytes'] >= total + RESERVE + SMALL_OUTPUT_CAP,
                Python_stream_buffer_bytes=CHUNK, minimum_mem_available_bytes=256 * 1024 * 1024,
                minimum_actual_cgroup_headroom_bytes=128 * 1024 * 1024,
                no_second_full_archive_copy=True, no_original_payload_extraction=True,
                no_background_wait_or_poll=True, no_native_or_Torch_execution=True,
                no_download_started=True,
                Library_steps='After complete byte readback, save all four unchanged original ZIPs with Library; verify each returned size, identity, every xattr, and complete local SHA again. No automatic cache deletion is authorized by this script.')


def download_all(inputs, receipts_path, zip_directory, output):
    output, zip_directory = Path(output), Path(zip_directory)
    need(not output.exists() and not zip_directory.exists(), 'fresh download control and ZIP directories')
    output.mkdir(parents=True)
    started = time.monotonic()
    completed = []
    partial = None
    try:
        plan = fixed_plan(inputs, zip_directory)
        write_json(output / 'plan.json', plan)
        need(plan['current_free_meets_full_four_ZIP_plan'], 'full four-ZIP budget plus96MiB reserve and8MiB metadata')
        guard(zip_directory.parent, plan['total_ZIP_download_bytes'] + SMALL_OUTPUT_CAP)
        receipt_identity = identity(receipts_path)
        receipt_rows = json.loads(Path(receipts_path).read_text())['receipts']
        need(len(receipt_rows) == 4 and {x['artifact_id'] for x in receipt_rows} == set(ARTIFACTS),
             'four explicit fresh download-tool receipts for only the frozen artifact IDs')
        by_id = {x['artifact_id']: x for x in receipt_rows}
        zip_directory.mkdir()
        for declared, target in zip(inputs['expected'], zip_paths(zip_directory, inputs['expected'])):
            official = declared['official']
            receipt = by_id[official['id']]
            urls = find_urls(receipt['tool_result'])
            need(len(urls) == 1 and urls[0].startswith('https://'), 'one actual signed HTTPS URL returned by the tool')
            partial = target.with_name(target.name + '.partial')
            need(not partial.exists() and not target.exists(), 'fresh byte-preserving target')
            remaining = sum(x['official']['size_in_bytes'] for x in inputs['expected'] if x['index'] >= declared['index'])
            guard(zip_directory, remaining + SMALL_OUTPUT_CAP)
            digest, size = hashlib.sha256(), 0
            with urllib.request.urlopen(urls[0], timeout=30) as source:
                need(source.status == 200, 'successful exact artifact response')
                length = source.headers.get('Content-Length')
                if length is not None:
                    need(int(length) == official['size_in_bytes'], 'complete official Content-Length')
                with partial.open('xb') as target_stream:
                    while True:
                        need(time.monotonic() - started < 300, 'bounded five-minute download window; preserve partial on expiry')
                        chunk = source.read(min(CHUNK, official['size_in_bytes'] - size + 1))
                        if not chunk:
                            break
                        need(size + len(chunk) <= official['size_in_bytes'], 'no bytes beyond declared full artifact')
                        guard(zip_directory, len(chunk) + CHUNK)
                        target_stream.write(chunk)
                        digest.update(chunk)
                        size += len(chunk)
                    target_stream.flush()
                    os.fsync(target_stream.fileno())
            need(size == official['size_in_bytes'], 'every original provider ZIP byte downloaded')
            need(digest.hexdigest() == official['digest'].removeprefix('sha256:'), 'official full provider ZIP digest')
            need(file_sha(partial) == digest.hexdigest(), 'whole saved ZIP completely rehashed from disk')
            os.replace(partial, target)
            partial = None
            row = dict(index=declared['index'], artifact_id=official['id'],
                       file=identity(target), complete_response_EOF=True,
                       complete_provider_digest_verified=True, signed_URL_in_report=False)
            completed.append(row)
            write_json(output / ('part-' + str(declared['index']).zfill(2) + '.json'), row)
        need(identity(receipts_path) == receipt_identity, 'complete private download receipts unchanged')
        report = dict(schema='heptatorch.hosted-original76.four-original-ZIP-download.v1',
                      status='PASS_FOUR_ORIGINAL_ZIPS_COMPLETE_PROVIDER_BYTES',
                      elapsed_seconds=time.monotonic() - started, run_id=RUN, commit=COMMIT,
                      parts=completed, total_ZIP_bytes=sum(x['file']['bytes'] for x in completed),
                      private_download_receipts=receipt_identity,
                      final_resources=space(zip_directory),
                      all_original_ZIPs_retained=True, large_PAX_readback_performed=False,
                      Library_saved=False, numerical_qualification_added=False)
        write_json(output / 'report.json', report)
        return report
    except BaseException:
        write_json(output / 'failure.json', dict(status='FAIL_DOWNLOAD_OR_RESOURCE_GUARD',
                   elapsed_seconds=time.monotonic() - started, completed=completed,
                   partial_path=None if partial is None else str(partial),
                   partial_bytes=None if partial is None or not partial.exists() else partial.stat().st_size,
                   traceback=traceback.format_exc(), all_acquired_original_bytes_retained=True,
                   no_cache_or_evidence_deleted=True))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--plan', action='store_true')
    modes.add_argument('--download', action='store_true')
    modes.add_argument('--read', action='store_true')
    parser.add_argument('--zip-directory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--download-receipts', type=Path)
    args = parser.parse_args()
    inputs = load_fixed_inputs()
    if args.plan:
        need(not args.output.exists(), 'fresh plan directory')
        args.output.mkdir(parents=True)
        report = fixed_plan(inputs, args.zip_directory)
        write_json(args.output / 'plan.json', report)
    elif args.download:
        need(args.download_receipts is not None, 'explicit original GitHub download-tool receipts required')
        report = download_all(inputs, args.download_receipts, args.zip_directory, args.output)
    else:
        need(args.download_receipts is None, 'pure readback has no download URLs or network action')
        guard(args.output.parent, SMALL_OUTPUT_CAP)
        report = read_all(zip_paths(args.zip_directory, inputs['expected']), inputs['expected'],
                          inputs['metadata'], inputs['original_manifest'],
                          {'bytes': ARCHIVE_BYTES, 'sha256': ARCHIVE_SHA}, args.output,
                          input_pins=(inputs['receipt'], inputs['artifact_metadata'], identity(Path(__file__))))
    print(json.dumps({'status': report['status'], 'output': str(args.output),
                      'large_data_downloaded_this_command': bool(args.download),
                      'native_or_Torch_executed': False}, sort_keys=True))


if __name__ == '__main__':
    main()
