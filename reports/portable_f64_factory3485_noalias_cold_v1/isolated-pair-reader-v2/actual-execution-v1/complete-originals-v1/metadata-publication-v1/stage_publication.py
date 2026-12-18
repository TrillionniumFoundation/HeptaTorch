import hashlib
import json
from pathlib import Path

ROOT = Path('/workspace/scratch/c10d27f434b9/heptatorch-pair633f-custody-recovery-c10d-v1')
OUTPUT = ROOT / 'publication-actual-v1'
ARCHIVE = ROOT / 'heptatorch-pair633f-complete-custody-c10d-v2'
TRANSPORT1 = ROOT / 'heptatorch-pair633f-zip-transport-c10d-v1'
TRANSPORT2 = ROOT / 'transport-v2-preparation'

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha1': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}

def exact(path, size, sha):
    raw = path.read_bytes()
    assert len(raw) == size and hashlib.sha256(raw).hexdigest() == sha, str(path)
    return raw

def main():
    assert not OUTPUT.exists(), 'fresh publication staging required'
    archive_raw = exact(ARCHIVE / 'archive-report.json', 2833,
        '1446bf0d219532bcb8afb3cbfc57cc0e644db2465d4d336954c9d40bcf77a0fa')
    report = json.loads(archive_raw)
    terminal = json.loads((ARCHIVE / 'archive-terminal-original.json').read_bytes())
    assert report['status'] == 'PASS_COMPLETE_FAILED_PAIR_ORIGINALS_CUSTODY'
    assert report['original_pair_qualified'] is False
    assert terminal['state'] == 'succeeded' and terminal['exit_code'] == 0
    assert terminal['output_complete'] and terminal['output_durable']
    assert report['archive']['bytes'] == 39624671
    assert report['archive']['sha256'] == '892619a3c8200f3b829bab113d8add9f06890ac470aca75563e91ce62c69bd3f'
    assert (report['whole_zip_member_count'], report['whole_zip_file_count'],
            report['whole_zip_uncompressed_bytes']) == (104, 99, 866373443)
    failed = json.loads(exact(TRANSPORT1 / 'report.json', 4284,
        'fb2bb6cb73b57ee0b3027cf12333428afd860351ba579ae9db1bb4c07f4dc38d'))
    assert failed['status'] == 'FAIL_EXISTING_FILE_TRANSPORT'
    assert failed['parts'] == [] and failed['metadata_blobs'] == []
    assert failed['git_remote_refs_written'] is False
    assert failed['natural_rate_before']['remaining'] == 0
    assert failed['natural_rate_before']['reset'] == 1797629261
    assert failed['complete_original_zip_verification']['complete_crc_eof'] is True
    exact(TRANSPORT1 / 'transport.py', 10402,
        'b4a90773aff8f7a765fb3ede1043db034b1b7af29dc31a3334d5322400cc6ef6')
    exact(TRANSPORT2 / 'transport.py', 10402,
        'cc635580416dbe10bda1797c8cdb227425f5ce7c41046f7d3b31da2155fe2709')
    exact(ROOT / 'verify_git_archive.py', 6014,
        'f359d54c958bfff45055fe391f66f22bb117de72a7b3c22e2733886100ff2cba')
    selected = []
    def group(base, prefix, names):
        for name in names:
            selected.append((base / name, prefix + '/' + name))
    group(ARCHIVE, 'archive-v2/actual', [
        'archive-launch.json', 'archive-terminal-original.json', 'archive-streams-original.json',
        'archive-status-read-failure.txt', 'archive-report-transport.json', 'archive-report.json',
        'complete-file-manifest.json', 'complete-member-readback.json', 'publication-postread.json',
        'preflight.json', 'preflight-transport.json', 'manifest-chunk-0.json', 'manifest-chunk-1.json',
        'member-readback-transport.json'])
    group(TRANSPORT1, 'transport-v1/source', [
        'transport.py', 'basis-transport.py', 'inverse.json', 'controls.py', 'controls-report.json',
        'request.json', 'launch-original.json', 'program-write-original.json'])
    group(TRANSPORT1, 'transport-v1/actual', [
        'terminal-original.json', 'streams-original.json', 'natural-rate-transport.json',
        'natural-rate-original.json', 'report-transport.json', 'report.json', 'quota-small-read-failure.txt'])
    group(TRANSPORT2, 'transport-v2/preparation', [
        'basis-transport.py', 'transport.py', 'source-inverse.json', 'request.json',
        'program-write-original.json'])
    selected.append((ROOT / 'derive_transport_v2.py', 'transport-v2/preparation/derive_transport_v2.py'))
    group(TRANSPORT2, 'transport-v2/observed-launch', [
        'launch-original.json', 'status-attempt1-error.txt', 'status-operation-start.json',
        'status-operation-state1.json', 'status-operation-result.json', 'status-operation-original-payload.json',
        'status-attempt2-error.txt', 'report-read-attempt1-error.txt'])
    selected.append((ROOT / 'verify_git_archive.py', 'verification/verify_git_archive.py'))
    assert len(selected) == 44 and len({p for _, p in selected}) == 44
    captured = [(source, relative, source.read_bytes()) for source, relative in selected]
    qualification = {
        'schema': 'heptatorch.pair633f.complete-originals.publication-progress.v1',
        'status': 'ORIGINAL_ARCHIVE_COMPLETE_GIT_ZIP_TRANSPORT_NOT_YET_OBSERVED_COMPLETE',
        'original_pair': {'job_id': '1a28aa46262-774e-633f',
            'status': report['original_pair_status'], 'qualified': False,
            'successful_complete_binding_reports': 3, 'fourth_failed_child_preserved': True},
        'archive': {'job_id': terminal['job_id'], 'exit_code': terminal['exit_code'],
            'status': report['status'], 'stdout_bytes': 2497, 'stderr_bytes': 0,
            'original_execution_files': 23, 'original_execution_bytes': 864592845,
            'declared_and_archive_source_files': 75, 'zip_members': 104,
            'zip_files': 99, 'zip_uncompressed_bytes': 866373443,
            'zip_bytes': report['archive']['bytes'], 'zip_sha256': report['archive']['sha256'],
            'zip_version': '2050:44318068:39624671:1797627321049417543:1797627321049417543'},
        'transport_v1': {'job_id': '1a28af4f806-774e-658d',
            'status': failed['status'], 'exit_code': 1,
            'independent_original_zip_crc_sha_mode_eof_verification': True,
            'natural_rate_before': failed['natural_rate_before'],
            'POST_count': 0, 'remote_ref_writes': False},
        'transport_v2': {'job_id': '1a28b0e49fb-774e-660d',
            'idempotency_key': 'heptatorch-pair633f-complete-existing-zip-git-transport-c10d-v2',
            'request_digest': '85a770111314df26460010170479665a9b5add499c2237436284d98f9b8a7c71',
            'state': 'launch_unknown', 'terminal_observed': False,
            'same_id_status_reads': 'SSH original deadline expired',
            'existing_report_path_read': 'FileNotFoundError for output root; not a proven job terminal',
            'restarted': False},
        'complete_zip_parts_published': False,
        'cloud_whole_zip_verifier_executed': False,
        'binding_reader_reexecuted': False, 'HIA_executed': False,
        'compiler_executed': False, 'Torch_executed': False,
        'qualification_transferred': False,
    }
    OUTPUT.mkdir()
    rows = []
    for source, relative, raw in captured:
        destination = OUTPUT / 'staged' / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        assert destination.read_bytes() == raw and source.read_bytes() == raw
        rows.append({'path': relative, 'source': str(source), 'local_path': str(destination), **pin(raw)})
    q = json.dumps(qualification, sort_keys=True, indent=2).encode() + b'\n'
    destination = OUTPUT / 'staged/qualification-pending.json'
    destination.write_bytes(q)
    rows.append({'path': 'qualification-pending.json', 'source': 'new progress observation',
                 'local_path': str(destination), **pin(q)})
    rows.sort(key=lambda row: row['path'])
    manifest = {'schema': 'heptatorch.pair633f.actual-metadata-publication-inputs.v1',
                'files': rows, 'file_count': len(rows), 'total_bytes': sum(row['bytes'] for row in rows),
                'all_existing_source_bytes_unchanged': True, 'original_gate_executed': False}
    (OUTPUT / 'files.json').write_bytes(json.dumps(rows, sort_keys=True, indent=2).encode() + b'\n')
    (OUTPUT / 'manifest.json').write_bytes(json.dumps(manifest, sort_keys=True, indent=2).encode() + b'\n')
    print(json.dumps({'status': 'PASS_COMPLETE_EXISTING_METADATA_BYTES_STAGED',
                      'file_count': len(rows), 'total_bytes': manifest['total_bytes'],
                      'manifest': pin((OUTPUT / 'manifest.json').read_bytes())}, sort_keys=True))

if __name__ == '__main__':
    main()
