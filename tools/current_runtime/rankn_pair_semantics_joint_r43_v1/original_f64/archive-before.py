#!/usr/bin/env python3
"""Archive every fresh native/replay payload with a verified content index."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def snapshot(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'ordinary single-link payload')
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def data(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', type=Path, required=True)
    a = p.parse_args()
    target = a.target.resolve(strict=True)
    output = target / 'evidence'
    output.mkdir(exist_ok=False)
    original = json.loads((target / 'original1175/report.json').read_bytes())
    replay = json.loads((target / 'original1175/replay.json').read_bytes())
    protocol = json.loads((target / 'protocol19/report.json').read_bytes())
    need(original['passed'] == replay['passed'] == 1174 and original['failed'] == replay['failed'] == 1,
         'retain the exact original denominator and historical failure')
    need(original['failures'] == replay['failures'] == ['packet-controls']
         and original['results'] == replay['results'] and replay['exact_dictionary_replays'] == 1175,
         'all1175 original result dictionaries independently replayed')
    need(original['strict_reference_qualified'] and replay['strict_reference_qualified']
         and original['all_inputs_unchanged'] and replay['all_inputs_unchanged'], 'complete strict readbacks')
    need(protocol['status'] == 'PASS_PROTOCOL19_PHYSICAL_DOMAIN_MIGRATION_SOURCE_HOLD'
         and protocol['observation'] == protocol['replay'] and protocol['all_inputs_unchanged'],
         'complete separate protocol19 comparison and replay')
    product = json.loads((target / 'target-index.json').read_bytes())
    image = product['members']['native/heptatorch']['sha256']
    source = product['members']['source/runtime.hepta']['sha256']
    need(original['native_sha256'] == replay['native_sha256'] == protocol['image_sha256'] == image
         and original['source_sha256'] == replay['source_sha256'] == protocol['source_sha256'] == source,
         'one exact shared product for every new result')
    failure = next(row for row in original['results'] if row['name'] == 'packet-controls')
    need(failure['error']['message'] == 'original Half/BF16 direct-view refusal retained',
         'exact original refusal failure stays explicit')
    summary = dict(schema='heptatorch.r43.f64-view-and-protocol.qualification.v1',
        status='PASS_ORIGINAL_VIEW_DOMAIN_AND_EXPLICIT_PROTOCOL_SUCCESSOR_WITH_ORIGINAL_FAILURE_RETAINED',
        native_sha256=image, source_sha256=source, native_sessions=1176,
        original_sessions=1175, original_passed=1174, original_failed=1,
        original_failure='packet-controls', original_failure_message=failure['error']['message'],
        original_fixture_modified=False, original_suite_passed=False,
        original_tensor_cases_passed=1124, original_owner_controls_passed=44,
        original_alias_chains_passed=3, original_allocation_controls_passed=3,
        original_frames=original['frames'], original_checks=original['checks'],
        original_owner_reads=original['owner_reads'], original_mapping_reads=original['mapping_reads'],
        all1175_exact_independent_dictionary_replays=True,
        original_process_finish_predicates_passed=all('finish' in row and 'finish_error' not in row for row in original['results']),
        protocol19_status=protocol['status'], protocol19_exact_dictionary_replay=True,
        protocol19_frames=protocol['observation']['finish']['frames'],
        protocol19_owner_reads=protocol['observation']['finish']['owner_reads'],
        protocol19_mapping_reads=protocol['observation']['finish']['mapping_reads'],
        protocol19_checks=protocol['observation']['checks'], retained_original_refusals=14,
        registered_dtype_refusals=2, successful_Half_BF16_views=2, successful_F64_grad_factory=1,
        explicit_changed_protocol_outcomes=5, strict_reference_qualified=True,
        Torch_executed_here=False, host_expected_values_computed=False,
        all_inputs_unchanged=True, source33_admitted=False, original35_qualified=False,
        default_promoted=False, full_pytorch_rewrite_complete=False)
    (output / 'SUMMARY.json').write_bytes(data(summary))
    payloads = {}
    for name in ('original1175', 'protocol19'):
        for path in sorted((target / name).rglob('*')):
            if path.is_file():
                payloads[str(path.relative_to(target))] = path
    for name in ('run_original.py', 'protocol19.py', 'restore_reference_files.py',
                 'archive.py', 'target-index.json', 'reference-restoration.json', 'retirement-proof.json.gz'):
        payloads['support/' + name] = target / name
    payloads['SUMMARY.json'] = output / 'SUMMARY.json'
    jobs = {
        'native1175': '1a2a1e47320-d253-113e7',
        'independent1175-replay': '1a2a1e6d513-d253-1143a',
        'protocol19': '1a2a1e6cdac-d253-11437',
        'custody-restoration': '1a2a1e35561-d253-113c8',
        'initial-missing-wheel-failure': '1a2a1da131b-d253-11274',
    }
    job_root = Path('/home/qq/.local/state/hepta-runtime-mac-worker/jobs')
    for label, job in jobs.items():
        for name in ('request.json', 'started.json', 'launch.json', 'child.json',
                     'exit.json', 'exit.witness.json', 'stdout.log', 'stderr.log'):
            path = job_root / job / name
            if path.is_file():
                payloads['authority/' + label + '/' + name] = path
    # The downloaded response is reduced to public artifact provenance. The
    # unrelated temporary CDN response cookie stays outside the evidence bundle.
    download = json.loads((target / 'wheel-download.json').read_bytes())
    clean = {key: value for key, value in download.items() if key != 'headers'}
    clean['headers'] = {key: value for key, value in download['headers'].items()
                        if key.lower() in ('date', 'content-length', 'etag', 'last-modified')}
    (output / 'wheel-download.json').write_bytes(data(clean))
    payloads['support/wheel-download.json'] = output / 'wheel-download.json'
    rows, content, physical = {}, {}, {}
    for name, path in sorted(payloads.items()):
        before = snapshot(path)
        raw = path.read_bytes()
        need(before == snapshot(path), 'unchanged archive input through read')
        digest = sha(raw)
        rows[name] = dict(bytes=len(raw), sha256=digest, mode=stat.S_IMODE(before[2]))
        content.setdefault(digest, path)
        physical[str(path)] = before
    index = dict(schema='heptatorch.complete-native-evidence-cas.v1', payloads=rows,
                 complete_fresh_native_and_replay_trees=True,
                 frozen_reference_inputs_are_external_and_pinned_in_complete_reports=True,
                 original_reference_custody_recomputed=True,
                 restore_aliases_as_independent_regular_files=True,
                 original_physical_inodes_claimed_on_restoration=False)
    index_raw = data(index)
    (output / 'MEMBERS.json.gz').write_bytes(gzip.compress(index_raw, mtime=0))
    archive = output / 'complete-native-evidence.tar.xz'
    with tarfile.open(archive, 'w:xz', preset=6) as tar:
        item = tarfile.TarInfo('MEMBERS.json')
        item.mode = 0o600; item.size = len(index_raw)
        tar.addfile(item, io.BytesIO(index_raw))
        for digest, path in sorted(content.items()):
            raw = path.read_bytes()
            need(sha(raw) == digest and snapshot(path) == physical[str(path)], 'archive source still exact')
            item = tarfile.TarInfo('blobs/' + digest)
            item.mode = 0o600; item.size = len(raw)
            tar.addfile(item, io.BytesIO(raw))
    checked_blobs = {}
    with tarfile.open(archive, 'r:xz') as tar:
        need(tar.extractfile('MEMBERS.json').read() == index_raw, 'entire archive index readback')
        for item in tar:
            if item.name == 'MEMBERS.json':
                continue
            raw = tar.extractfile(item).read()
            digest = item.name.removeprefix('blobs/')
            need(item.isfile() and sha(raw) == digest, 'every complete archived blob readback')
            checked_blobs[digest] = len(raw)
    need(set(checked_blobs) == set(content), 'exact unique payload census')
    for row in rows.values():
        need(checked_blobs[row['sha256']] == row['bytes'], 'every original path resolves to its entire payload')
    for spelling, before in physical.items():
        need(snapshot(Path(spelling)) == before, 'all source physical identities unchanged after archive')
    report = dict(status='PASS_ALL_FRESH_NATIVE_REPLAY_AND_AUTHORITY_PAYLOAD_READBACK',
                  archive=dict(path=str(archive), bytes=archive.stat().st_size, sha256=sha(archive.read_bytes())),
                  index=dict(bytes=len(index_raw), sha256=sha(index_raw)),
                  payloads=len(rows), payload_bytes=sum(row['bytes'] for row in rows.values()),
                  unique_payloads=len(content), unique_payload_bytes=sum(checked_blobs.values()),
                  all_payloads_readback=True, all_source_physical_identities_unchanged=True,
                  native_sha256=image, source_sha256=source)
    (output / 'ARCHIVE.json').write_bytes(data(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
