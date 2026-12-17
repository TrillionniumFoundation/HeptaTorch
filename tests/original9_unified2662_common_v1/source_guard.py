"""Check complete frozen predecessors and every counted successor edit."""
import hashlib,json,stat
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected):
    path=Path(path)
    before=path.stat();raw=path.read_bytes();after=path.stat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and fields(before)==fields(after),str(path)
    assert pin(raw)=={k:expected[k] for k in ('bytes','sha256')},str(path)
    assert stat.S_IMODE(after.st_mode)==expected['mode'],str(path)
    return raw
def verify(root):
    root=Path(root).resolve(strict=True)
    manifest=json.loads((root/'source-inverse.json').read_bytes())
    assert manifest['schema']=='heptatorch.original9.common2662.full-wrapper-inverse.v1'
    assert manifest['source_sha256']=='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
    assert manifest['native_sha256']=='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
    expected=set(manifest['files'])|{'source-inverse.json'}
    actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
    assert actual==expected and all(not p.is_symlink() for p in root.rglob('*'))
    raws={name:read(root/name,row) for name,row in manifest['files'].items()}
    for name,row in manifest['derivations'].items():
        original=raws[row['original_path']];current=raws[name]
        derived=original
        for edit in row['edits']:
            before=edit['before'].encode();after=edit['after'].encode()
            assert before!=after and derived.count(before)==edit['count'],(name,edit['reason'])
            derived=derived.replace(before,after)
        assert derived==current,(name,'whole forward equality')
        inverse=current
        for edit in reversed(row['edits']):
            before=edit['before'].encode();after=edit['after'].encode()
            assert inverse.count(after)==edit['count'],(name,'whole inverse count',edit['reason'])
            inverse=inverse.replace(after,before)
        assert inverse==original,(name,'whole original byte inverse')
    for path,row in manifest['external_inputs'].items():read(path,row)
    return dict(files=sorted(expected),external_inputs=manifest['external_inputs'],complete_original_inverse=True,
        complete_current_files=len(expected),native_qualification_inferred=False)
def dependencies(root):
    return sorted(verify(root)['external_inputs'])
