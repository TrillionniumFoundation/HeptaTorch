"""Recover every selected original, with deduplicated transport only."""
import base64, hashlib, io, json, lzma, os, stat, tarfile
from pathlib import Path, PurePosixPath

ARCHIVE = {'bytes': 19851112, 'sha256': '25cc4b57912f19855679308d185c6c62c7df53656166008ceb1e3eab2d7b8445'}
MANIFEST = {'bytes': 1144730, 'sha256': 'bdb5779e3d0332ac7a7813b03999fbc658dd6929926a73ebef74f4682b09633c'}

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def safe(name):
    p=PurePosixPath(name)
    assert not p.is_absolute() and p.parts and '..' not in p.parts and '.' not in p.parts
    assert p.as_posix()==name
    return p
def recover(package,output):
    package=Path(package);output=Path(output)
    index=json.loads((package/'archive/index.json').read_bytes())
    assert index['archive']==ARCHIVE and index['manifest']==MANIFEST
    packed=bytearray();offset=0
    for row in index['parts']:
        p=safe(row['path']);assert p.parts[0]=='parts'
        encoded=(package/'archive'/p).read_bytes()
        assert pin(encoded)==row['encoded'] and encoded.endswith(b'\n')
        raw=base64.b64decode(encoded[:-1],validate=True)
        assert base64.b64encode(raw)+b'\n'==encoded and pin(raw)==row['decoded']
        assert row['offset']==offset;offset+=len(raw);packed.extend(raw)
    assert pin(packed)==ARCHIVE
    output.mkdir(parents=True,exist_ok=False)
    restored=[];seen=set();logical=set()
    with lzma.LZMAFile(io.BytesIO(packed),'rb') as stream:
        with tarfile.open(fileobj=stream,mode='r|') as tar:
            members=iter(tar);first=next(members)
            assert first.name=='manifest.json' and first.isfile() and first.mode==0o644
            raw=tar.extractfile(first).read();assert pin(raw)==MANIFEST
            manifest=json.loads(raw);rows=manifest['files'];by_hash={}
            assert manifest['schema']=='heptatorch.linear-f64.complete-selected-originals.v1'
            assert len(rows)==manifest['count']==index['originals']
            assert sum(r['bytes'] for r in rows)==manifest['bytes']==index['original_bytes']
            for row in rows:
                safe(row['path']);assert row['path'] not in logical;logical.add(row['path'])
                assert isinstance(row['mode'],int) and row['mode']&~0o777==0
                by_hash.setdefault(row['sha256'],[]).append(row)
            assert len(by_hash)==manifest['objects']==index['objects']
            for member in members:
                assert member.isfile() and not member.issym() and not member.islnk() and member.mode==0o644
                p=safe(member.name);assert len(p.parts)==2 and p.parts[0]=='objects'
                key=p.parts[1];assert key in by_hash and key not in seen;seen.add(key)
                raw=tar.extractfile(member).read();actual=pin(raw)
                assert actual['sha256']==key
                for row in by_hash[key]:
                    assert actual=={k:row[k] for k in ('bytes','sha256')}
                    target=output/safe(row['path']);target.parent.mkdir(parents=True,exist_ok=True)
                    with target.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
                    target.chmod(row['mode']);s=target.lstat()
                    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not target.is_symlink()
                    assert target.read_bytes()==raw and stat.S_IMODE(s.st_mode)==row['mode']
                    restored.append({'path':row['path'],**actual,'mode':row['mode'],
                       'new_physical':[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]})
        while True:
            tail=stream.read(65536)
            if not tail:break
            assert not tail.strip(b'\0')
    assert seen==set(by_hash) and len(restored)==len(rows)
    return {'status':'PASS_COMPLETE_SELECTED_ORIGINAL_RECOVERY','originals':len(rows),
            'original_bytes':manifest['bytes'],'objects':len(seen),'files':restored,
            'archive':ARCHIVE,'manifest':MANIFEST,'old_physical_identity_transferred':False}
