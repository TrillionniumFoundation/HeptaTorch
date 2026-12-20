"""Package the new actual 403-case run with exact source and all stage archives."""
from pathlib import Path
import base64, hashlib, json

R = Path(__file__).resolve().parent
U = Path('/run/heptatorch-compat-dirty-recovery-v1')
STAGE = U / 'physical-publication-v1'
REPOSITORY = STAGE / 'repository'
PREFIX = Path('tools/current_runtime/f64_version_dirty_view_ad_v1')
ROOT = REPOSITORY / PREFIX
PERSISTENT = R / 'physical-publication-v1'

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def packed(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def write(path, value):
    raw = value if isinstance(value, bytes) else packed(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    assert path.read_bytes() == raw
    return pin(raw)

def main():
    STAGE.mkdir(parents=True, exist_ok=False)
    PERSISTENT.mkdir(parents=True, exist_ok=False)
    roots = [(name, R / (name + '-archive-v1')) for name in
             ('parent-C-admission', 'source', 'native', 'frozen403')]
    roots += [(path.name[:-len('-archive-v1')], path) for path in
              sorted((R / 'frozen403-stages-v1').glob('*-archive-v1'))]
    assert len(roots) == 12
    archives, original_counts = [], []
    for name, directory in roots:
        index_raw = (directory / 'index.json').read_bytes()
        index = json.loads(index_raw)
        archive_raw = (directory / 'complete-originals.tar.gz').read_bytes()
        result_raw = (directory / 'result.json').read_bytes()
        result = json.loads(result_raw)
        assert pin(archive_raw) == index['archive'] == result['archive']
        assert result['status'] == 'PASS' and index['process_success'] is True
        assert index['complete_member_readback'] and index['complete_population_unchanged']
        output = ROOT / 'evidence/fresh-physical-v1/archives' / name
        container = dict(schema='heptatorch.complete-archive.base64-transport.v1', name=name,
                         original_archive_path=str(directory / 'complete-originals.tar.gz'),
                         original_index_path=str(directory / 'index.json'),
                         original_member_count=index['member_count'], original_bytes=index['original_bytes'])
        for kind, raw in [('archive', archive_raw), ('index', index_raw)]:
            chunks = []
            for number, start in enumerate(range(0, len(raw), 96000)):
                decoded = raw[start:start+96000]
                encoded = base64.b64encode(decoded) + b'\n'
                relative = Path(kind + '-parts') / (str(number).zfill(6) + '.b64')
                write(output / relative, encoded)
                chunks.append(dict(ordinal=number, path=relative.as_posix(),
                                   decoded=pin(decoded), encoded=pin(encoded)))
            container[kind] = dict(identity=pin(raw), chunks=chunks)
        write(output / 'result.json', result_raw)
        identity = write(output / 'container.json', container)
        archives.append(dict(path=(output / 'container.json').relative_to(REPOSITORY).as_posix(), **identity))
        original_counts.append(dict(name=name, members=index['member_count'], bytes=index['original_bytes'], archive=index['archive']))
    evidence = ROOT / 'evidence/fresh-physical-v1'
    copies = {
        'source-report.json': U / 'prepared-v1/source-report.json',
        'parent-C-source-report.json': U / 'parent-C-prepared-v1/source-report.json',
        'native-report.json': U / 'native-first-v1/report.json',
        'report403.json': U / 'frozen403-v1/report.json',
        'report32.json': U / 'frozen403-v1/dirty32/report.json',
        'frozen19-source-recovery.json': R / 'frozen19-source-recovery.json',
        'restore_frozen19.py': R / 'restore_frozen19.py',
        'restore_parent_c.py': R / 'restore_parent_c.py',
        'run_frozen403.py': R / 'run_frozen403.py',
        'make_physical_publication.py': Path(__file__).resolve(),
    }
    for name, path in copies.items():
        write(evidence / name, path.read_bytes())
    for path in sorted((R / 'frozen-test-repository').rglob('*')):
        if path.is_file():
            write(evidence / 'frozen-test-repository' / path.relative_to(R / 'frozen-test-repository'), path.read_bytes())
    write(ROOT / 'verify_physical_archives.py', (R / 'verify_physical_archives.py').read_bytes())
    before = (R / 'README.md').read_text()
    marker = '## Evidence status after the executor restart\n'
    assert before.count(marker) == 1
    extra = '''## Fresh physical qualification\n\nA new, independent recovery execution has now passed all 403 frozen cases on its own freshly compiled image: 32 new Version-dirty-view cases and all 371 prior cases (260 frontend/leaf/shape, 52 F64 lifecycle, 16 strided, 9 binary, 8 permutation, 22 scan lifecycle, and 4 frozen reconstructed F64 controls). All test sources, assertions, and the independent 32-case expectation matrix are unchanged. The native image is 13,783,040 bytes / `5d25cb752a79546922214610374bc25e43c2cc57b12ab6560735f56898efb19b`. All 32 compiler/linker processes exited successfully under the original 120/1200-second limits; no object reuse was used.\n\nThe C parent runtime/full aggregate, all 31 units, parser, and manifest were restored byte for byte. A new C admission report explicitly records that the old C report itself was not restored. The successor source admission is 30,970 bytes / `25b50cf2f6adc165361b8f7bfd84b6dadd2a99230e9040430e88dde1d682d942`. The fresh combined report is 10,412 bytes / `f0c3ef284c53b8f94572c52de27efb8274382e4766c94a8af2be3ebcbfc01413`.\n\nTwelve complete stage archives contain the new parent admission, successor admission, cold build, combined execution, and all eight per-suite executions. Every archive member, mode, byte count, hash, and population was reread before publication. Archive member occurrences overlap where the combined archive also retains the per-suite raw outputs. They are not additional tests. `verify_physical_archives.py --repository <checkout>` checks every published file and decodes and verifies every complete original archive without executing native code.\n\nThis new physical result does not change the unknown outcome of the old 371-case process. The historical 32-case terminal observations and missing-custody disclosure below remain separate. The equal image hash alone is not used to transfer any physical qualification.\n\n'''
    after = before.replace(marker, extra + marker, 1)
    after = after.replace('Fresh source admission, native compilation, and numerical execution need their own physical identities and complete evidence.',
                          'Fresh source admission, native compilation, and numerical execution require their own physical identities and complete evidence; the new qualification above supplies those records separately.')
    write(ROOT / 'README.md', after.encode())
    summary = dict(schema='heptatorch.dirty-view-recovery.complete-physical-summary.v1',
                   status='PASS_FRESH_403_WITH_COMPLETE_ORIGINALS', archives=original_counts,
                   new_cases=32, prior_cases=371, total=403, native_replayed_for_archiving=False,
                   original_371_terminal='UNKNOWN_AFTER_PRIMARY_RESET', original_32_full_originals_lost=True,
                   old_physical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    write(evidence / 'summary.json', summary)
    rows = []
    for path in sorted(REPOSITORY.rglob('*')):
        if path.is_file():
            raw = path.read_bytes()
            assert raw.decode('utf-8').encode('utf-8') == raw
            rows.append(dict(path=path.relative_to(REPOSITORY).as_posix(), mode='100644',
                             git_blob=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest(),
                             **pin(raw)))
    manifest = dict(schema='heptatorch.dirty-view-recovery.physical-publication.v1',
                    member_count=len(rows), members=rows, archives=archives,
                    old_physical_qualification_transferred=False)
    path = ROOT / 'physical-publication-manifest.json'
    write(path, manifest)
    raw = path.read_bytes()
    rows.append(dict(path=path.relative_to(REPOSITORY).as_posix(), mode='100644',
                     git_blob=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest(), **pin(raw)))
    prepared = [dict(source=str(REPOSITORY / row['path']), **row) for row in rows]
    write(PERSISTENT / 'prepared-rows.json', prepared)
    write(PERSISTENT / 'physical-publication-manifest.json', manifest)
    write(PERSISTENT / 'summary.json', summary)
    print(json.dumps(dict(status='PACKAGED_FOR_INDEPENDENT_VERIFICATION', repository=str(REPOSITORY),
                          files=len(rows), bytes=sum(row['bytes'] for row in rows), manifest=pin(raw),
                          archives=len(archives)), sort_keys=True))

if __name__ == '__main__':
    main()
