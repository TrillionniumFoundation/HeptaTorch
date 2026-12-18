#!/usr/bin/env python3
"""Bind every complete source/evidence file for an unreferenced publication."""
import hashlib
import json
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
REPOSITORY=ROOT/'evidence-repository'
PREFIX='reports/owned_rmsprop_default3542_public_v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    original=json.loads((ROOT/'evidence-file-index.json').read_text())
    assert original['file_count']==109 and original['bytes']==2012083
    index_bytes=js(original)
    assert pin(index_bytes)==dict(bytes=39774,sha256='8c601763ba0b4d445c1e0934b1d04361b4aa7a2f91e697cab08a911c9efee63b')
    (REPOSITORY/PREFIX/'staging-file-index.json').write_bytes(index_bytes)
    shutil.copyfile(Path(__file__),REPOSITORY/'tests/owned_rmsprop_default3542_public_v1/prepare_publication.py')
    files={};texts={}
    for path in sorted(REPOSITORY.rglob('*')):
        if not path.is_file():continue
        name=str(path.relative_to(REPOSITORY))
        if name==PREFIX+'/bundle-manifest.json':continue
        raw=path.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        if name in original['files']:
            old=original['files'][name];assert pin(raw)=={key:old[key] for key in ('bytes','sha256')} and blob==old['git_blob_sha1']
            origin=old['origin']
        else:origin='Complete local preservation, recovery, documentation or publication source and its actual saved-data replay.'
        files[name]=dict(**pin(raw),git_blob_sha1=blob,mode='100644',origin=origin)
        texts[name]=raw.decode()
    comparison=json.loads(texts[PREFIX+'/comparison-report.json'])
    portable=json.loads(texts[PREFIX+'/portable-observations/manifest.json'])
    replay=json.loads(texts[PREFIX+'/portable-replay-report.json'])
    assert comparison['difference_count']==replay['difference_count']==0 and replay['recovered_files']==portable['file_count']==332
    manifest=dict(schema='heptatorch.owned-rmsprop-default3542.public-evidence-bundle.v1',
        status='PASS_COMPLETE_SOURCE_BUILD_REFERENCE_PUBLIC_OBSERVATION_AND_SAVED_DATA_REPLAY',
        source_commit='456b1e84baa8c55f4f9e7a6bc955e84c9a09cafe',
        source_integration_commit='322b0da0a74789672a54a81800d14b1645fa054c',
        original_public_evidence_commit='aee427c07fa55ef45dc69fa9307cf20f6a76b754',
        source=comparison['source'],native=comparison['native'],cases_file=comparison['cases_file'],
        cases=31,cycles=154,snapshots=1740,metadata_fields=19140,f32_words=5488,f64_words=16,frames=7691,
        difference_count=0,original_public_regression=comparison['original_public_regression'],
        reference_wheel='2.15.0+cpu',reference_build='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
        inventory_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457',
        full_production_paired_build=True,paired_units=31,complete_paired_products=100,build_resource_samples=39,
        default_dtype_scope='Only RMSprop lazy scalar step consumes the ambient F32/F64 setting.',
        complete_torch_set_default_dtype_coverage=False,F64_parameter_arithmetic_qualified=False,
        original_math_cases_unchanged=26,original_F32_mathematical_helpers_unchanged=16,
        portable_files=332,portable_zip=portable['zip'],original_H_staging_files=109,
        files=files,file_count=len(files),logical_bytes=sum(v['bytes'] for v in files.values()),
        manifest_excludes_itself=True,whole_PyTorch_rewrite_complete=False,
        original_reference_launch_historical_outcome='unknown',original_reference_future_launch_fenced=True)
    manifest_raw=js(manifest);(REPOSITORY/PREFIX/'bundle-manifest.json').write_bytes(manifest_raw)
    texts[PREFIX+'/bundle-manifest.json']=manifest_raw.decode()
    payload=dict(parent='322b0da0a74789672a54a81800d14b1645fa054c',files=texts,manifest=pin(manifest_raw),
        manifest_path=PREFIX+'/bundle-manifest.json',count=len(texts),bytes=sum(len(t.encode()) for t in texts.values()))
    (ROOT/'evidence-publication.json').write_bytes(js(payload))
    print(json.dumps({key:payload[key] for key in ('parent','manifest','manifest_path','count','bytes')}))
if __name__=='__main__':main()
