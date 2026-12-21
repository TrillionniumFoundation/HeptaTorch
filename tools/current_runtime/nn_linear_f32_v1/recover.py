"""Restore the complete explicitly selected Linear source and record capsule."""
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile

ARCHIVE = {'bytes': 4551372, 'sha256': '05350fa40ec88ec8015503f5c3e726b40af2128d4749d7b4fc51bd74dbd90bfe'}
MANIFEST = {'bytes': 1289954, 'sha256': 'a92a9d292a6a336b0672b9b9ffd8831d4786e81a1a94c533aad1994590a5edac'}
COUNT = 2614
BYTES = 48643572


def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def recover(package,output):
    package=Path(package);output=Path(output)
    index=json.loads((package/'archive/index.json').read_bytes())
    assert index['archive']==ARCHIVE and index['manifest']==MANIFEST
    assert index['originals']==COUNT and index['original_bytes']==BYTES
    parts=[];offset=0
    for row in index['parts']:
        name=PurePosixPath(row['path'])
        assert not name.is_absolute() and '..' not in name.parts and name.parts[0]=='parts'
        encoded=(package/'archive'/name).read_bytes()
        assert pin(encoded)==row['encoded'] and encoded.endswith(b'\n')
        raw=base64.b64decode(encoded[:-1],validate=True)
        assert base64.b64encode(raw)+b'\n'==encoded and pin(raw)==row['decoded']
        assert row['offset']==offset;offset+=len(raw);parts.append(raw)
    packed=b''.join(parts);assert pin(packed)==ARCHIVE
    decoder=lzma.LZMADecompressor();plain=decoder.decompress(packed)
    assert decoder.eof and not decoder.unused_data
    output.mkdir(parents=True,exist_ok=False)
    restored=[]
    with tarfile.open(fileobj=io.BytesIO(plain),mode='r:') as archive:
        members=archive.getmembers();by_name={m.name:m for m in members}
        assert len(members)==len(by_name)==COUNT+1
        assert all(m.isfile() and not m.issym() and not m.islnk() and not m.mode&0o7000 for m in members)
        raw_manifest=archive.extractfile('manifest.json').read();assert pin(raw_manifest)==MANIFEST
        manifest=json.loads(raw_manifest);rows=manifest['files']
        assert len(rows)==manifest['count']==COUNT
        assert sum(r['bytes'] for r in rows)==manifest['bytes']==BYTES
        assert set(by_name)=={'manifest.json'}|{'originals/'+r['path'] for r in rows}
        for row in rows:
            name=PurePosixPath(row['path']);assert not name.is_absolute() and '..' not in name.parts
            member=by_name['originals/'+row['path']];raw=archive.extractfile(member).read()
            assert pin(raw)=={k:row[k] for k in ('bytes','sha256')} and member.mode==row['mode']
            path=output/name;path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
            path.chmod(row['mode']);s=path.lstat()
            assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink()
            assert path.read_bytes()==raw and s.st_mode&0o777==row['mode']
            restored.append({'path':row['path'],**pin(raw),'mode':row['mode'],
                'new_physical':[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]})
    return {'status':'PASS_COMPLETE_SELECTED_ORIGINAL_RECOVERY','originals':COUNT,'original_bytes':BYTES,
        'archive':ARCHIVE,'manifest':MANIFEST,'files':restored,'old_physical_identity_transferred':False,
        'complete_historical_cold_objects_embedded':False}
