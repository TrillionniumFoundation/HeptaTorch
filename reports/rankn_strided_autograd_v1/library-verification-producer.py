#!/usr/bin/env python3
"""Fully read saved archive members and recheck all original paths after download."""
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('frozen_strided2394_archive_verifier', HERE / 'archive.py')
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)
rows = json.loads((HERE / 'materialization-result.json').read_bytes())
archive.need(len(rows) == 3 and all(row['version'] == 0 and row['full_byte_for_byte_equality'] for row in rows),
             'all three exact saved versions')
for row in rows:
    original = HERE / 'files' / row['file_name']
    saved = Path(row['workspace_path'])
    archive.need(archive.read(saved)[0] == archive.read(original)[0], 'all saved bytes remain identical')
    for path in (original, saved):
        archive.need(os.getxattr(path, 'user.library-file-id').decode() == row['library_file_id'] and
                     os.getxattr(path, 'user.library-file-version').decode() == '0', 'original and saved Library metadata')
manifest_path = HERE / 'library-readback' / (archive.PREFIX + '.manifest.json')
manifest_raw = archive.read(manifest_path)[0]
manifest = json.loads(manifest_raw)
package = HERE / 'library-readback' / (archive.PREFIX + '.tar.gz')
full = archive.verify_archive(package, manifest_raw, manifest['objects'])
archive.need(archive.census() == manifest['original_paths'], 'all complete original paths unchanged after Library roundtrip')
result = dict(status='PASS_LIBRARY_ALL_MEMBERS_AND_ALL_ORIGINAL_PATHS',
    schema='heptatorch.strided-autograd2394.complete-library-roundtrip.v1',
    complete_original_paths=manifest['complete_original_paths'],
    complete_original_bytes=manifest['complete_original_bytes'],
    unique_objects=manifest['unique_content_objects'], **full,
    exact_saved_items=[{key: row[key] for key in ('file_name', 'library_file_id', 'file_id', 'version', 'bytes', 'sha256')}
                       for row in rows],
    all_saved_bytes_equal_to_originals=True, all_original_paths_modes_and_bytes_unchanged=True,
    all_original_and_materialized_library_metadata_verified=True,
    archive_contains_complete_actual_reference_and_all_bound_build_products=True,
    original_evidence_modified=False, native_or_torch_executed_by_verifier=False,
    full_pytorch_rewrite_complete=False,
    verifier=archive.identity(Path(__file__)))
target = HERE / 'files' / (archive.PREFIX + '.Library_Verification.json')
raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
with target.open('xb') as output:
    output.write(raw)
archive.need(archive.read(target)[0] == raw, 'whole final Library verification')
print(json.dumps(dict(status=result['status'], full=full, original_paths=result['complete_original_paths'],
    output=str(target), identity=archive.identity(target)), sort_keys=True))
