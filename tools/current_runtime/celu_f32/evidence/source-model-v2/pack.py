#!/usr/bin/env python3
"""Snapshot complete CELU reference/model evidence, deduplicate storage, and restore every member."""
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import stat
import sys
import tarfile

B = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
OUT = B / 'publication-celu-source-model-v2'
PREFIX = Path('tools/current_runtime/celu_f32/evidence/source-model-v2')
RESTORER = B / 'restore-celu-source-evidence-v1.py'
SOURCE1 = 'f2a135ddbcf2a2694e53748d78ca53921f57ab877b3866cc77ff6dc8cca494f6'
SOURCE2 = '0791bee67ff0704d17132c57454c9c79afc89620e72dcf3ea79270546f438b2a'


def need(condition, message):
    if not condition:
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
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'physical complete single-link source')
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and (expected is None or sha(raw) == expected), 'complete stable source digest')
    return raw, dict(bytes=len(raw), mode=stat.S_IMODE(before.st_mode), sha256=sha(raw))


def main():
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and not sys.flags.optimize, 'isolated unoptimized CPython3.12')
    OUT.mkdir(exist_ok=False)
    files = OUT / 'files'
    selected = set()
    groups = ('celu-native-model-v1', 'celu-native-model-v2',
              'celu-native-draft-v1/source-v1', 'celu-native-draft-v1/source-v2',
              'activation-gap-audit-v1')
    groups_census = {}
    for name in groups:
        root = B / name
        members = set()
        for path in root.rglob('*'):
            need(not path.is_symlink(), 'no symbolic link in complete source/model/reference tree')
            if path.is_file():
                selected.add(path)
                members.add(str(path.relative_to(root)))
        need(members, 'nonempty complete original evidence tree')
        groups_census[name] = members
    expected_inputs = {}
    for version in (1, 2):
        watched = json.loads((B / ('celu-native-model-v%d' % version) /
                              'all-source-reference-provenance-before.json').read_bytes())
        after = json.loads((B / ('celu-native-model-v%d' % version) /
                            'all-source-reference-provenance-after.json').read_bytes())
        need(watched == after and len(watched) == 131, 'every original model input unchanged before/after')
        for name, row in watched.items():
            path = Path(name)
            need(path.is_relative_to(B) and (path not in expected_inputs or expected_inputs[path] == row),
                 'one complete input identity per original absolute source')
            selected.add(path)
            expected_inputs[path] = row
    for name in ('check-celu-native-model-v1.py', 'check-celu-native-model-v2.py',
                 'celu-native-model-v2-reachable.json', 'celu-native-model-v2-checker-derivation.json',
                 'celu-native-model-v2-source-delta.json', 'restore-celu-source-evidence-v1.py',
                 'package-celu-source-model-v2.py'):
        selected.add(B / name)
    source1, _ = stable(B / 'celu-native-draft-v1/source-v1/model-aggregate.hepta', SOURCE1)
    source2, _ = stable(B / 'celu-native-draft-v1/source-v2/model-aggregate.hepta', SOURCE2)
    parse = lambda raw: {m[1].decode(): m[0] for m in re.finditer(rb'^fn (\w+)\(.*?^end\n', raw, re.M | re.S)}
    old, new = parse(source1), parse(source2)
    changed = {n for n in old if old[n] != new[n]}
    need(len(old) == len(new) == 1093 and set(old) == set(new)
         and changed == {'native_celu_forward_inverse', 'native_celu_backward_inverse'},
         'exact two inverse helper changes and all other1091 complete functions unchanged')
    recovered = source2
    edits = []
    for name in sorted(changed):
        need(recovered.count(new[name]) == 1, 'one complete revised function body')
        recovered = recovered.replace(new[name], old[name], 1)
        edits.append(dict(function=name, before_sha256=sha(old[name]), after_sha256=sha(new[name]),
                          before_bytes=len(old[name]), after_bytes=len(new[name]),
                          before_file='inverse-fix/' + name + '.v1.hepta',
                          after_file='inverse-fix/' + name + '.v2.hepta'))
        write(files / PREFIX / ('inverse-fix/' + name + '.v1.hepta'), old[name])
        write(files / PREFIX / ('inverse-fix/' + name + '.v2.hepta'), new[name])
    need(recovered == source1 and sha(recovered) == SOURCE1, 'full original aggregate recovered byte for byte')
    proof = dict(schema='heptatorch.celu-two-inverse-helpers.complete-byte-inverse.v1',
                 status='PASS_COMPLETE_SOURCE_INVERSE_ONLY', original_source_sha256=SOURCE1,
                 revised_source_sha256=SOURCE2, restored_source_sha256=sha(recovered),
                 original_functions=1093, revised_functions=1093, unchanged_functions=1091,
                 complete_original_bytes_recovered=True, edits=edits,
                 numeric_comparison_or_reference_changes=False, native_execution_performed=False)
    write(files / PREFIX / 'inverse-fix/complete-source-inverse.json', data(proof))
    snapshots, blobs = [], {}
    for path in sorted(selected):
        raw, row = stable(path, expected_inputs.get(path, {}).get('sha256'))
        if path in expected_inputs:
            need(row == expected_inputs[path], 'whole original model input retains size/mode/hash')
        row['path'] = str(path.relative_to(B))
        snapshots.append(row)
        need(row['sha256'] not in blobs or blobs[row['sha256']] == raw, 'one full byte identity per object')
        blobs.setdefault(row['sha256'], raw)
    snapshots.sort(key=lambda r: r['path'])
    manifest = dict(schema='heptatorch.celu-source-reference-model.cas.v1',
                    original_base=str(B), files=snapshots, file_count=len(snapshots),
                    original_bytes=sum(row['bytes'] for row in snapshots), unique_objects=len(blobs),
                    unique_bytes=sum(map(len, blobs.values())), native_qualification_transferred=False)
    manifest_raw = data(manifest)
    manifest_path = OUT / 'complete-members.json'
    write(manifest_path, manifest_raw)
    archive = OUT / 'complete-source-reference-model-v2.cas.tar.xz'
    with tarfile.open(archive, 'w:xz', format=tarfile.USTAR_FORMAT, preset=6) as stream:
        def add(name, raw):
            item = tarfile.TarInfo(name)
            item.size = len(raw)
            item.mode = 0o400
            item.uid = item.gid = item.mtime = 0
            item.uname = item.gname = ''
            stream.addfile(item, io.BytesIO(raw))
        add('manifest.json', manifest_raw)
        for digest in sorted(blobs):
            add('objects/' + digest, blobs[digest])
    archive.chmod(0o600)
    archive_raw = archive.read_bytes()
    print(json.dumps(dict(stage='complete-CELU-source-reference-model-container', files=len(snapshots),
                         original_bytes=manifest['original_bytes'], unique_objects=len(blobs),
                         unique_bytes=manifest['unique_bytes'], archive_bytes=len(archive_raw)), sort_keys=True), flush=True)
    spec = importlib.util.spec_from_file_location('celu_complete_evidence_restore', RESTORER)
    restorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(restorer)
    restored = restorer.restore(archive, manifest_path, sha(archive_raw), sha(manifest_raw), OUT / 'roundtrip-restored')
    write(OUT / 'roundtrip-report.json', data(restored))
    try:
        restorer.restore(archive, manifest_path, sha(archive_raw), sha(manifest_raw), OUT / 'roundtrip-restored')
    except ValueError as error:
        need('fresh output' in str(error), 'existing-output refusal happens at the intended gate')
    else:
        raise AssertionError('restorer overwrote existing output')
    negatives = []
    for label, transform in (
        ('parent-traversal', lambda m: m['files'][0].update(path='../outside')),
        ('absolute-path', lambda m: m['files'][0].update(path='/outside')),
        ('backslash-path', lambda m: m['files'][0].update(path='a\\outside')),
        ('duplicate-path', lambda m: m['files'][1].update(path=m['files'][0]['path'])),
        ('unexpected-mode', lambda m: m['files'][0].update(mode=0o4755)),
        ('changed-object-length', lambda m: m['files'][0].update(bytes=m['files'][0]['bytes'] + 1)),
    ):
        damaged = copy.deepcopy(manifest)
        transform(damaged)
        try:
            restorer.validate_manifest(data(damaged))
        except (ValueError, KeyError) as error:
            negatives.append(dict(name=label, rejected=True, message=str(error)))
        else:
            raise AssertionError('damaged manifest admitted: ' + label)
    controls = dict(status='PASS_MANIFEST_REFUSALS_AND_EXISTING_OUTPUT_REFUSAL',
                    negative_manifest_controls=negatives, existing_output_refused=True,
                    no_source_or_reference_modified=True)
    write(OUT / 'restore-controls.json', data(controls))
    for row in snapshots:
        raw, current = stable(B / row['path'], row['sha256'])
        need(current == {k: row[k] for k in ('bytes', 'mode', 'sha256')}, 'all original source/evidence unchanged')
    for name, names in groups_census.items():
        need({str(p.relative_to(B / name)) for p in (B / name).rglob('*') if p.is_file()} == names,
             'all original complete directory populations unchanged')
    key_sources = {
        'original-v1/checker.py': B / 'check-celu-native-model-v1.py',
        'original-v1/report.json': B / 'celu-native-model-v1/report.json',
        'original-v1/failure-summary.json': B / 'celu-native-model-v1/failure-summary.json',
        'original-v1/authoritative-terminal.json': B / 'celu-native-model-v1/authoritative-terminal.json',
        'revised-v2/checker.py': B / 'check-celu-native-model-v2.py',
        'revised-v2/report.json': B / 'celu-native-model-v2/report.json',
        'revised-v2/checker-derivation.json': B / 'celu-native-model-v2-checker-derivation.json',
        'revised-v2/reachable-model-source.json': B / 'celu-native-model-v2-reachable.json',
        'revised-v2/interpreter-admission.json': B / 'celu-native-model-v2/interpreter-admission.json',
        'revised-v2/authoritative-terminal.json': B / 'celu-native-model-v2/authoritative-terminal.json',
        'reference-studies/registry.json': B / 'activation-gap-audit-v1/study-registry-v2.json',
        'reference-studies/README.md': B / 'activation-gap-audit-v1/celu-study-readme-v2.md',
        'restore.py': RESTORER,
        'pack.py': Path(__file__).resolve(),
        'complete-members.json': manifest_path,
        'roundtrip-report.json': OUT / 'roundtrip-report.json',
        'restore-controls.json': OUT / 'restore-controls.json',
    }
    for name, original in key_sources.items():
        write(files / PREFIX / name, stable(original)[0])
    for kind, dirname in (('original1360', 'celu-reference-execution-v1'),
                          ('scalar-empty128', 'celu-empty-reference-execution-v1'),
                          ('reciprocal-boundary112', 'celu-reciprocal-reference-execution-v1'),
                          ('saved-error-priority12', 'celu-error-priority-execution-v1')):
        write(files / PREFIX / ('reference-studies/' + kind + '.json'),
              stable(B / 'activation-gap-audit-v1' / dirname / 'report.json')[0])
    parts = []
    for index, offset in enumerate(range(0, len(archive_raw), 1048576)):
        raw = archive_raw[offset:offset + 1048576]
        path = PREFIX / ('archive/complete.cas.tar.xz.part-%03d' % index)
        write(files / path, raw)
        parts.append(dict(path=str(path), bytes=len(raw), sha256=sha(raw), git_blob_sha1=git(raw), offset=offset))
    need(b''.join((files / row['path']).read_bytes() for row in parts) == archive_raw,
         'complete ordered split container reconstructs exact new archive')
    archive_index = dict(schema='heptatorch.celu-source-model.archive-parts.v1',
                        archive_name=archive.name, archive_bytes=len(archive_raw), archive_sha256=sha(archive_raw),
                        complete_members_manifest_sha256=sha(manifest_raw), parts=parts,
                        byte_identity_with_previous_archive_claimed=False, raw_transport_uploaded=False)
    write(files / PREFIX / 'archive-index.json', data(archive_index))
    readme = '''# CELU source model: preserved failure and corrected result

This evidence covers interpretation of the actual HIA arithmetic and layout
functions. It grants no native runtime qualification. The full tensor allocation,
SavedTensor, Owner transaction and dispatcher paths still need native execution.

## Actual results

The original 1,093-function draft was executed against all 1,600 frozen reference
cases: the original 1,360 cases, 128 scalar/empty cases and 112 reciprocal-boundary
cases. Its process ended with authoritative exit 1 after completing the full
corpus. There were 685 F32 word mismatches in 34 cases. Every mismatch came from
negative-NaN alpha `0xfff8000000000456`: the generic reciprocal had discarded the
NaN sign. Forward/direct-gradient layout and parameter-refusal phases matched.
All original failure records and complete per-case comparisons are preserved.

The revised draft changes exactly `native_celu_forward_inverse` and
`native_celu_backward_inverse`. They preserve and quiet NaN before the generic
division route. Every other one of the 1,091 function bodies is byte-identical.
The included inverse proof replaces both complete revised bodies with the
complete original bodies and recovers the entire original aggregate byte for byte.

The revised model completed all 1,600 cases with authoritative exit 0, both stream
EOFs, no stderr and no timeout. All 32,730 F32 words matched exactly, including NaN
payload/sign and signed zero: 16,370 forward words and 16,360 direct-gradient
words. All 1,264 forward layouts, 1,224 direct-gradient layouts and 1,600 parameter
refusal phases matched. The unchanged 112 boundary cases include the 40 cases
where forward succeeds but backward must refuse the rounded-alpha reciprocal.

The checker executes the unchanged `run` AST from the pinned HIA interpreter
`6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9`.
Only `dptr`, `getw` and `putw` are provided as memory primitives. Arithmetic uses
the original HIA integer bodies; no host floating-point/libm function replaces
them. Memoization is confined to functions whose complete transitive call graph
is closed and contains no memory primitive. The full 65-function call graph,
every body digest and all memoization decisions are recorded. An additional
outer-forward check exercises the actual zero-alpha entry and refusal path only.

The v2 checker is derived from the v1 checker by changing source identity,
metadata location and output location only. Its complete byte inverse is included.
All reference inputs, comparisons, strict NaN predicates and interpreter AST stay
unchanged. All 131 complete source/reference/provenance inputs were reread and
matched before and after each model run.

The report retains 149 raw64 diagnostic differences from an extra direct call
to the unchanged generic `div64`. Those diagnostic calls are not the revised
CELU NaN-preserving wrapper path. The required forward/direct-gradient word,
layout and refusal comparisons execute the actual revised CELU helpers.

## Fixed reference and remaining runtime work

All four complete reference studies are preserved, including the separate 12
SavedTensor-version versus reciprocal-overflow priority observations. Those 12
reference observations show SavedTensor version rejection takes precedence when
both errors apply. They are not counted in the 1,600 interpreted word/layout
cases; this model did not execute the complete SavedTensor transaction path.

Each reference study retains its actual process, all eleven original provenance
checks, complete installed-member custody before/after, raw parameters, all
observations and input/source manifests. The fixed oracle commit and project
target commit remain distinct. Global API/numerical equivalence is not claimed.
The model executes neither Torch, native code nor compiler/linker processes.
No earlier image's native PASS is transferred to this component.

## Complete evidence archive

`complete-members.json` records every original relative path, complete byte size,
SHA-256 and mode. `archive-index.json` records the exact new container digest and
ordered binary parts. Reassemble those parts in listed order, verify the full
container digest, then run `restore.py` with independently supplied archive and
manifest digests and a nonexistent output directory. The archive contains one
complete object for each distinct content hash; its full member map reconstructs
all original paths. Restoration creates separate regular single-link files and
preserves every file's original bytes and mode, even when contents repeat.

The complete member roundtrip was actually executed. The path/duplicate/mode/size
refusals and existing-output refusal also executed. Original source and evidence
files were reread after packaging and left unchanged. This is a new content-
addressed container; its SHA is not claimed to equal an earlier tar archive.
Binary transport status is recorded separately from the successful local
roundtrip. The key human-readable reports are also included outside the archive.
'''
    write(files / PREFIX / 'README.md', readme.encode())
    entries, rows = [], []
    for path in sorted(files.rglob('*')):
        if not path.is_file():
            continue
        raw, row = stable(path)
        relative_path = str(path.relative_to(files))
        row.update(path=relative_path, git_mode='100644', git_blob_sha1=git(raw), physical_path=str(path))
        rows.append(row)
        item = dict(path=relative_path, mode='100644', type='blob')
        if '/archive/' in relative_path:
            item['sha'] = git(raw)
        else:
            text = raw.decode('utf-8')
            need(text.encode() == raw, 'lossless inline UTF8 publication')
            item['content'] = text
        entries.append(item)
    publication = dict(schema='heptatorch.celu-model.source-evidence-publication.v2',
                       count=len(rows), bytes=sum(r['bytes'] for r in rows), files=rows,
                       binary_blobs=[r for r in rows if '/archive/' in r['path']],
                       complete_original_members=len(snapshots), complete_original_bytes=manifest['original_bytes'],
                       archive_sha256=sha(archive_raw), archive_bytes=len(archive_raw),
                       original_v1_failures_preserved=True, native_qualification_granted=False,
                       github_tree_created=False, github_commit_created=False, github_ref_updated=False)
    write(OUT / 'manifest.json', data(publication))
    write(OUT / 'tree-entries.json', data(entries))
    terminal = dict(status='PASS_COMPLETE_CELU_SOURCE_MODEL_EVIDENCE_PACKAGING_ONLY',
                    original_files=len(snapshots), original_bytes=manifest['original_bytes'],
                    unique_objects=len(blobs), archive_bytes=len(archive_raw), archive_sha256=sha(archive_raw),
                    publication_files=len(rows), publication_bytes=publication['bytes'],
                    tree_entries_sha256=sha(data(entries)), manifest_sha256=sha(data(publication)),
                    complete_member_roundtrip=restored, restore_controls=controls,
                    original_bytes_and_modes_unchanged=True, native_executed=False,
                    source_model_v1_status='FAIL_WITH_COMPLETE_ORIGINAL_RESULTS_RETAINED',
                    source_model_v2_status='PASS_COMPLETE_ORIGINAL1600_MODEL_ONLY')
    write(OUT / 'packaging-report.json', data(terminal))
    print(json.dumps(terminal, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
