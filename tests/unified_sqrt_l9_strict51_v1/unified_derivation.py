"""Verify the complete original gate, every explicit admission edit and all unchanged predicates."""
from pathlib import Path
import base64, gzip, hashlib, json
HERE=Path(__file__).resolve().parent
BASIS_SHA='dfb14224491640e15c83822baee9cc246a08af53d4cda02eef611953349b1d51'
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def verify():
    inputs={}
    def read(name):
        path=HERE/name
        assert path.is_file() and not path.is_symlink()
        before=path.stat();raw=path.read_bytes();after=path.stat()
        fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
        assert all(getattr(before,k)==getattr(after,k) for k in fields) and len(raw)==before.st_size
        assert inputs.setdefault(name,identity(raw))==identity(raw)
        return raw
    archive=read('unified-basis-source.json.gz')
    assert identity(archive)['sha256']==BASIS_SHA
    records=json.loads(gzip.decompress(archive))
    plan=json.loads(read('unified-source-inverse.json'))
    original={name:base64.b64decode(row['base64'],validate=True) for name,row in records.items()}
    assert len(original)==plan['complete_original_files'] and identity(archive)==plan['original_archive']
    assert {name:identity(raw) for name,raw in original.items()}==plan['original_files']
    expected=dict(original)
    for edit in plan['edits']:
        before,after=edit['before'].encode(),edit['after'].encode();name=edit['file']
        assert before!=after and expected[name].count(before)==edit['count'] and after not in expected[name]
        expected[name]=expected[name].replace(before,after)
    assert {name:identity(raw) for name,raw in expected.items()}==plan['derived_files']
    inverse=dict(expected)
    for edit in reversed(plan['edits']):
        before,after=edit['before'].encode(),edit['after'].encode();name=edit['file']
        assert inverse[name].count(after)==edit['count'];inverse[name]=inverse[name].replace(after,before)
    assert inverse==original
    for name,raw in expected.items():assert read(name)==raw
    unchanged=sorted(name for name in original if original[name]==expected[name])
    assert unchanged==plan['unchanged_files']
    assert set(plan['unchanged_semantic_producers'])<=set(unchanged)
    assert {x['file'] for x in plan['edits']}=={'binding.py','admission.py'}
    assert identity(read('unified_derivation.py'))==plan['verifier_identity']
    assert {p.name for p in HERE.iterdir()}==set(original)|{
        'unified-basis-source.json.gz','unified-source-inverse.json','unified_derivation.py'}
    for name,row in list(inputs.items()):assert identity(read(name))==row
    return dict(status='PASS_COMPLETE_ORIGINAL_GATE_AND_NEW_IMAGE_ADMISSION_INVERSE',
        complete_original_inverse=True,complete_original_files=len(original),
        changed_files=['admission.py','binding.py'],unchanged_files=unchanged,inputs=inputs,
        source_sha256=plan['source_sha256'],native_sha256=plan['native_sha256'],
        comparison_predicates_unchanged=True,original_population_unchanged=True)
