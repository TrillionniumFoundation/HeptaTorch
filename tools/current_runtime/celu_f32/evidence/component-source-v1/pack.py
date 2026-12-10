#!/usr/bin/env python3
"""Combine frozen CELU model evidence with all component source and source-stage evidence."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import sys
import tarfile

B = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
R = B / 'HeptaTorch'
OLD = B / 'publication-celu-source-model-v2'
OUT = B / 'publication-celu-complete-source-v1'
COMP = Path('tools/current_runtime/celu_f32')
PREFIX = COMP / 'evidence/component-source-v1'
RESTORER = B / 'restore-celu-source-evidence-v1.py'
SOURCE = 'd15a2c2f878d01088e3ee7152734e788509390e361527797819d253526d91cfe'
PROJECT = '53700d2b961d8ecfcd3e9a1f6fa1c5381963c8d1ca7f2e21516d277a4580bfb0'
CONTRACT = 'afa3814dfda353e1c3fd2036c19f08cca13ed29dbac8bc57f7a2d4ea430b8a9d'


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(raw):
    return hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()


def data(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def write(path, raw, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(mode)


def stable(path, expected=None):
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         'canonical single-link regular complete file')
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and (expected is None or sha(raw) == expected),
         'complete stable bytes match independently pinned identity')
    return raw, dict(bytes=len(raw), mode=stat.S_IMODE(before.st_mode), sha256=sha(raw))


def main():
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and not sys.flags.optimize, 'isolated unoptimized CPython3.12')
    OUT.mkdir(exist_ok=False)
    files = OUT / 'files'
    previous_raw, _ = stable(OLD / 'manifest.json',
        '685d0e6b40168c1347376dc7f20b318f1251cd870373aa5e46bb5ccc786e274e')
    previous = json.loads(previous_raw)
    need(previous['count'] == 41 and len(previous['binary_blobs']) == 13,
         'complete already verified model publication population')
    copied_previous = []
    for row in previous['files']:
        original = Path(row['physical_path'])
        need(original == OLD / 'files' / row['path'], 'exact previous physical publication path')
        raw, actual = stable(original, row['sha256'])
        need(actual == {k: row[k] for k in ('bytes', 'mode', 'sha256')}
             and git(raw) == row['git_blob_sha1'], 'all previous model member bytes/modes/Git identity')
        write(files / row['path'], raw, row['mode'])
        copied_previous.append(dict(path=row['path'], sha256=sha(raw), bytes=len(raw)))
    need(stable(OLD / 'manifest.json')[0] == previous_raw, 'original model manifest unchanged')
    model_restore = json.loads(stable(OLD / 'roundtrip-report.json',
        'b24ae9c0d41899ce7876fa3b25c5b83fc04e4ebef02d6769e456dff7230b3195')[0])
    need(model_restore['files'] == 345 and model_restore['all_member_sha256_size_mode_exact']
         and model_restore['no_symlinks_or_hardlinks'], 'complete345 model archive roundtrip passed')
    review_path = B / 'celu-component-readonly-review-v1/independent-source-review.json'
    review_raw, review_row = stable(review_path,
        'b3f2bc2d33b04a265406e9dd1224bac603751309323e1d4f1197bfcd0b899858')
    review = json.loads(review_raw)
    need(review['status'] == 'PASS_BOUNDED_COMPLETE_SOURCE_ROLE_AND_BODY_REVIEW_ONLY'
         and review['complete_component_files'] == 23
         and not review['blocking_source_defects_found']
         and not review['native_executed'], 'actual independent complete source review')
    need(stable(R / COMP / 'project.py', PROJECT)
         and stable(R / COMP / 'source-contract.json', CONTRACT), 'exact final project/contract')
    source_raw, _ = stable(B / 'celu-component-preflight-v2/sealed/aggregate.hepta', SOURCE)
    selected = set()
    populations = {}
    for relative in ('celu-component-preflight-v1', 'celu-component-preflight-v2',
                     'celu-component-readonly-review-v1', 'HeptaTorch/' + str(COMP)):
        root = B / relative
        names = set()
        for path in root.rglob('*'):
            need(not path.is_symlink(), 'no link in complete component evidence')
            if path.is_file():
                selected.add(path)
                names.add(str(path.relative_to(root)))
        need(names, 'nonempty complete component evidence population')
        populations[relative] = names
    need(len(populations['HeptaTorch/' + str(COMP)]) == 23
         and populations['HeptaTorch/' + str(COMP)] == set(review['files']),
         'complete exact23 sealed component roles')
    for path, expected in review['files'].items():
        raw, row = stable(R / COMP / path, expected['sha256'])
        need(row['bytes'] == expected['bytes'], 'reviewed component bytes unchanged')
        write(files / COMP / path, raw, row['mode'])
    selected.update((B / 'celu-component-preflight-authoritative-terminals-v1.json',
                     B / 'review-celu-component-v1.py', RESTORER, Path(__file__).resolve()))
    originals, objects = [], {}
    for path in sorted(selected):
        raw, row = stable(path)
        row['path'] = str(path.relative_to(B))
        originals.append(row)
        need(row['sha256'] not in objects or objects[row['sha256']] == raw,
             'one complete byte identity per digest')
        objects.setdefault(row['sha256'], raw)
    members = dict(schema='heptatorch.celu-source-reference-model.cas.v1', original_base=str(B),
        scope='complete1095-component-and-source-preflight-evidence', files=originals,
        file_count=len(originals), original_bytes=sum(row['bytes'] for row in originals),
        unique_objects=len(objects), unique_bytes=sum(map(len, objects.values())),
        native_qualification_transferred=False)
    member_raw = data(members)
    member_path = OUT / 'complete-component-members.json'
    write(member_path, member_raw)
    archive = OUT / 'complete-component-source-v1.cas.tar.xz'
    with tarfile.open(archive, 'w:xz', format=tarfile.USTAR_FORMAT, preset=6) as stream:
        def add(name, raw):
            item = tarfile.TarInfo(name)
            item.size = len(raw)
            item.mode = 0o400
            item.uid = item.gid = item.mtime = 0
            item.uname = item.gname = ''
            stream.addfile(item, io.BytesIO(raw))
        add('manifest.json', member_raw)
        for digest in sorted(objects):
            add('objects/' + digest, objects[digest])
    archive.chmod(0o600)
    archive_raw = stable(archive)[0]
    spec = importlib.util.spec_from_file_location('celu_component_restore', RESTORER)
    restorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(restorer)
    restored = restorer.restore(archive, member_path, sha(archive_raw), sha(member_raw), OUT / 'roundtrip-restored')
    write(OUT / 'roundtrip-report.json', data(restored))
    try:
        restorer.restore(archive, member_path, sha(archive_raw), sha(member_raw), OUT / 'roundtrip-restored')
    except ValueError as error:
        need('fresh output' in str(error), 'existing output rejected at exact no-overwrite gate')
    else:
        raise AssertionError('component evidence restoration overwrote an existing output')
    parts = []
    for index, offset in enumerate(range(0, len(archive_raw), 1048576)):
        raw = archive_raw[offset:offset + 1048576]
        path = PREFIX / ('archive/complete.cas.tar.xz.part-%03d' % index)
        write(files / path, raw)
        parts.append(dict(path=str(path), bytes=len(raw), sha256=sha(raw), git_blob_sha1=git(raw), offset=offset))
    need(b''.join((files / row['path']).read_bytes() for row in parts) == archive_raw,
         'component parts reconstruct exact new container')
    archive_index = dict(schema='heptatorch.celu-component-source.archive-parts.v1',
        archive_name=archive.name, archive_bytes=len(archive_raw), archive_sha256=sha(archive_raw),
        complete_members_manifest_sha256=sha(member_raw), parts=parts,
        previous_model_archive_sha256=previous['archive_sha256'],
        previous_model_archive_bytes_unchanged=True, new_component_container=True,
        raw_transport_uploaded=False)
    write(files / PREFIX / 'archive-index.json', data(archive_index))
    key_sources = {
        'complete-members.json': member_path,
        'roundtrip-report.json': OUT / 'roundtrip-report.json',
        'source-stage-authoritative-terminals.json': B / 'celu-component-preflight-authoritative-terminals-v1.json',
        'original-v1/pre-seal-report.json': B / 'celu-component-preflight-v1/pre-seal-report.json',
        'original-v1/installation.json': B / 'celu-component-preflight-v1/installation.json',
        'revised-v2/report.json': B / 'celu-component-preflight-v2/report.json',
        'revised-v2/wrapper-correction.json': B / 'celu-component-preflight-v2/wrapper-correction.json',
        'revised-v2/seal-process.json': B / 'celu-component-preflight-v2/seal/process.json',
        'revised-v2/local-controls-process.json': B / 'celu-component-preflight-v2/local-controls/process.json',
        'revised-v2/local-controls-report.json': B / 'celu-component-preflight-v2/local-controls/report.json',
        'independent-review/report.json': review_path,
        'independent-review/authoritative-terminal.json': B / 'celu-component-readonly-review-v1/authoritative-terminal.json',
        'independent-review/review.py': B / 'review-celu-component-v1.py',
        'pack.py': Path(__file__).resolve(),
    }
    for name, original in key_sources.items():
        raw, row = stable(original)
        write(files / PREFIX / name, raw, row['mode'])
    readme = '''# CELU F32: complete component source and preserved source-model evidence

The component implements CELU in HIA on the frozen 1083-function parent. Its
sealed aggregate contains 1095 functions: six parent bodies change and twelve
functions are added, including two aliases of complete previous dispatch bodies.
The public record uses command 3, selector 65558, input at byte 16, and the raw
F64 alpha parameter at byte 24. Graph 79 stores the original alpha at its existing
parameter slot 176. No native CELU qualification is claimed by this package.

## Source identities and actual executed checks

| Role | SHA256 |
| --- | --- |
| Complete1095 HIA | d15a2c2f878d01088e3ee7152734e788509390e361527797819d253526d91cfe |
| Project | 53700d2b961d8ecfcd3e9a1f6fa1c5381963c8d1ca7f2e21516d277a4580bfb0 |
| Source contract | afa3814dfda353e1c3fd2036c19f08cca13ed29dbac8bc57f7a2d4ea430b8a9d |

The actual source chain completed with exit0 and complete stdout/stderr EOF in
job1a261168a63-10ced-5253. The source-seal stage reread 775 complete source files
and recovered the complete original800 source by the declared inverse chain.
The following local-only source-control stage executed all197 mutants and394
production refusals,18 HIA ABI checks, and1620 membership checks. The inherited111
source-control suite was not reexecuted by this local-only component preflight.
These counts are source checks, not tensor cases or native numerical passes.

The previous job1a2611402e7-10ced-5230 failed because its external driver tried to
run an unavailable rg executable while locating the fixed858 source. Its failure,
pre-seal report and installation receipt remain intact. The corrected external
driver used bounded directory traversal; all22 preexisting production source
files are byte-identical across that correction. The23rd file is the actual
sealed source contract. Complete original terminal records accompany both runs.

An independent read-only review in job1a2612934b6-10ced-536c completed with exit0
and full EOF. It checked all23 component source roles, all66 exact HIA function
bodies used by the arithmetic model, the six changed parent bodies, and four
whole-body inverses for the scalar/vector expm1 and forward/backward tensor paths.
It found no blocking source defect within that bounded review. It did not execute
the native compiler, the resulting runtime, or complete tensor transactions.

## Preserved arithmetic failure and corrected model

The source-model-v2 evidence directory contains the original1093-function draft,
its full original failure, the revised draft, the exact two-helper byte inverse,
the executed checkers, and all frozen reference observations. The1093 draft has
the ten CELU arithmetic/tensor helpers but not the two integration aliases. The
production1095 component uses the exact same66 model-read function bodies.

The first actual model completed all1600 cases and failed685 raw F32 word
comparisons in34 cases: negative-NaN alpha lost its sign/payload through generic
div64. The revised two inverse helpers preserve and quiet the raw NaN before
division. No case, expected result, comparator, arithmetic operation or layout
predicate was removed. All1091 other complete function bodies stayed unchanged.

The corrected model completed all1600 original cases,32730 strict raw F32 words,
1264 forward layouts,1224 direct-gradient layouts, and1600 parameter/refusal
phases. NaN signs and payloads remain part of raw-word equality. Its original
interpreter run AST is unmodified; only dptr/getw/putw are supplied as memory
primitives, and memoization is limited to transitively closed memory-free HIA
functions. There is no Torch, host-float or libm arithmetic substitute.

The additional149 generic-div64 raw64 diagnostics are retained. They concern
the unchanged generic helper outside the corrected CELU NaN bypass; they are
not the required CELU word comparisons and are not silently converted to passes.

The reference population comprises1360 original cases,128 scalar/empty cases,
and112 reciprocal-boundary cases. Forty boundary cases have a valid forward but
an invalid backward reciprocal conversion. Another12 frozen reference cases
establish that a saved-input Version error precedes backward reciprocal overflow.
The12 Saved-priority observations are preserved, but are not credited as executed
Saved/Owner checks by the1600 arithmetic model.

## Parameter, layout and ownership boundaries

Both signed-zero alpha values are rejected before allocation. Forward conversion
uses the reciprocal of the original F64 alpha. Backward conversion first narrows
alpha to F32 and widens it again before division, so forward success does not
imply backward success. Both conversions occur outside the element loop, even
for empty tensors. Parameter conversion refusal uses status1; Saved Version
errors, saved-free errors and unsupported dtypes retain their existing protocols.

Forward layout uses integer_pointwise_layout; direct incoming layout uses the
existing parameterized-ELU layout helper. The tensor forward refreshes view history
before successful graph creation. Existing Saved checking and gradient_apply
bodies are unchanged; graph79 is explicitly added to the relevant preservation,
incoming-layout, direct-gradient and parent-record dispatches. Actual allocation,
retained-gradient metadata, repeat backward, Saved lifetime, error ordering,
whole Owner rollback and real resource refusal still require native execution.

## Complete original bytes and restoration

Two independent containers retain all original source and evidence. The first
model container remains byte-identical to its previously roundtripped archive:
345 original files,214377295 bytes,218 unique objects,13118676 compressed bytes,
SHA256063edd698ffe061edc8a0721fe68fa31b982be8bf3bcbc9052b23a2d44b2d18b.
The second container adds the complete23 component files, both source preflight
directories, the independent review, exact terminal records and packaging sources.
Its own complete-members.json and archive-index.json give every path, byte count,
filesystem mode, SHA256, archive part and new container identity.

Both containers have been restored in full as independent regular single-link
files, with every original path, size, mode and SHA256 checked. Equal content is
never restored through a hardlink or symlink. The shared restore.py rejects path
escape, duplicate members, links, unexpected data and existing output. To restore
either container, concatenate its archive parts in index order, verify the full
archive hash, then run evidence/source-model-v2/restore.py with --archive,
--manifest, --expected-archive-sha256, --expected-manifest-sha256, --output and
--report. The output directory must not exist.

The source/model/reference files are prepared for Git publication with explicit
physical manifests. Archive indices intentionally retain raw_transport_uploaded
as false until a separately recorded upload actually completes. This source
package grants no native qualification to1095 or a later combined candidate.
The final1131 image must obtain its own cold pair, source admission, original1600
native comparisons,12 Saved-priority checks, full lifetime/resource gates and
complete physical replay before any native success is reported.
'''
    write(files / COMP / 'README.md', readme.encode())
    for row in originals:
        _, now = stable(B / row['path'], row['sha256'])
        need(now == {k: row[k] for k in ('bytes', 'mode', 'sha256')},
             'all component source/evidence bytes/modes remain unchanged')
    for relative, names in populations.items():
        need({str(p.relative_to(B / relative)) for p in (B / relative).rglob('*') if p.is_file()} == names,
             'complete original component directory census unchanged')
    rows, entries, binaries = [], [], []
    for path in sorted(files.rglob('*')):
        if not path.is_file():
            continue
        raw, row = stable(path)
        row.update(path=str(path.relative_to(files)), physical_path=str(path),
                   git_mode='100755' if row['mode'] & 0o111 else '100644', git_blob_sha1=git(raw))
        rows.append(row)
        try:
            text = raw.decode('utf-8')
            need('\x00' not in text, 'no NUL in inline text')
        except (UnicodeDecodeError, ValueError):
            entries.append(dict(path=row['path'], mode=row['git_mode'], type='blob', sha=row['git_blob_sha1']))
            binaries.append(row)
        else:
            entries.append(dict(path=row['path'], mode=row['git_mode'], type='blob', content=text))
    manifest = dict(schema='heptatorch.celu-complete-source-model.publication.v1',
        count=len(rows), bytes=sum(row['bytes'] for row in rows), files=rows, binary_blobs=binaries,
        all23_component_source_files=True, previous_model_publication_files_copied_byte_identically=41,
        previous_model_archive_sha256=previous['archive_sha256'],
        component_archive_sha256=sha(archive_raw), component_archive_bytes=len(archive_raw),
        component_original_members=len(originals), component_original_bytes=members['original_bytes'],
        previous_model_original_members=345, previous_model_original_bytes=214377295,
        original_failures_preserved=True, full_original_component_source_and_evidence_preserved=True,
        native_qualification_granted=False, github_tree_created=False,
        github_commit_created=False, github_ref_updated=False)
    write(OUT / 'manifest.json', data(manifest))
    write(OUT / 'tree-entries.json', data(entries))
    report = dict(status='PASS_COMPLETE_CELU_SOURCE_MODEL_PUBLICATION_AND_FULL_MEMBER_ROUNDTRIP_ONLY',
        output=str(OUT), count=len(rows), binary_count=len(binaries), bytes=manifest['bytes'],
        manifest_sha256=sha(data(manifest)), tree_entries_sha256=sha(data(entries)),
        complete_component_members=len(originals), complete_component_bytes=members['original_bytes'],
        component_archive_bytes=len(archive_raw), component_archive_sha256=sha(archive_raw),
        component_roundtrip_report_sha256=sha(data(restored)),
        previous345_member_model_roundtrip_preserved=True, previous41_files_identical=True,
        independent_source_review_sha256=review_row['sha256'],
        readme=str(files / COMP / 'README.md'), readme_sha256=sha(readme.encode()),
        native_execution_performed=False, native_qualification_transferred=False,
        github_blobs_uploaded=False, github_tree_created=False, github_ref_updated=False)
    write(OUT / 'report.json', data(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
