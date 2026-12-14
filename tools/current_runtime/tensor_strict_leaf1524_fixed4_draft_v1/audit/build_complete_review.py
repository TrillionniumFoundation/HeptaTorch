#!/usr/bin/env python3
"""Read whole frozen local files into an immutable review; no H or native action."""
import hashlib
import json
from pathlib import Path

ROOT=Path('/dev/shm/scope_leaf1524_fixed4_v173')
OUT=Path('/dev/shm/scope_leaf1524_fixed4_v173_review')

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def main():
    review=json.loads((OUT/'review-header.json').read_bytes())
    files=[]
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        raw=path.read_bytes()
        files.append(dict(path=str(path.relative_to(ROOT)),text=raw.decode(),**pin(raw)))
    source_count=len(files)
    for name,path in (
        ('audit/local-source-controls-report.json',OUT/'source-controls-local-report.json'),
        ('audit/inactive-corrections-full.json',OUT/'inactive-corrections-full.json'),
        ('audit/build_frozen_manifests.py',Path('/dev/shm/scope_leaf1524_fixed4_v173_build.py')),
        ('audit/build_complete_review.py',Path(__file__))):
        raw=path.read_bytes()
        files.append(dict(path=name,text=raw.decode(),**pin(raw)))
    assert len({x['path'] for x in files})==len(files)
    manifest=json.loads((ROOT/'static-source-manifest.json').read_bytes())
    for row in files:
        if row['path'] in manifest['files']:
            assert {k:row[k] for k in ('bytes','sha256','git_blob_sha1')}==manifest['files'][row['path']]
    report=(OUT/'source-controls-local-report.json').read_bytes()
    assert review['local_source_controls_SDK']['exit_code']==0
    assert review['local_source_controls_SDK']['output'].encode()==report
    review.update(complete_files=files,complete_file_count=len(files),source_file_count=source_count,
        static_manifest_files=len(manifest['files']),local_report_identity=pin(report),
        source_directory=str(ROOT),local_review_directory=str(OUT),
        materialization_scope='Only local inactive review files; no remote production, reference, or record directory changes.')
    raw=(json.dumps(review,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    target=OUT/'complete-inactive-review.json'
    with target.open('xb') as stream:
        stream.write(raw)
    metadata=dict(path=str(target),**pin(raw),complete_files=len(files),source_files=source_count,
                  static_manifest_files=len(manifest['files']),local_static_exit=0,
                  actual_HIA_native_Torch_execution=False)
    with (OUT/'complete-inactive-review-metadata.json').open('x') as stream:
        stream.write(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
    print(json.dumps(metadata,sort_keys=True))

if __name__=='__main__':main()
