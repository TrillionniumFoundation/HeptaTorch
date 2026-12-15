#!/usr/bin/env python3
"""Read the fixed original Saved ADleaf20 compact ZIP/TAR; execute no archived code."""
import collections
from decimal import Decimal
import hashlib
import io
import json
import os
from pathlib import Path,PurePosixPath
import shutil
import stat
import tarfile
import zipfile

ROOT=Path(__file__).resolve().parent
ARCHIVE=ROOT/'compact.zip'
OUT=ROOT/'compact-readback-v1'
ZIP_SIZE=3323858
ZIP_SHA='1cabed5c52e006c2d72a32f708d7393722a06ccc6b6924e7e8746d43072e9460'
TAR_SIZE=29470720
TAR_SHA='17b65953c8222099fe8c389b9e9a92b1ccf320403de7e274e889f1ff3f5a4555'
MANIFEST_SHA='6c35b21ceb29e4fe03928677578f0d482e0baa042809a4fc1ea6843f0ad1e9da'

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise AssertionError('duplicate JSON member '+k)
        out[k]=v
    return out
def parse(raw):
    return json.loads(raw,object_pairs_hook=unique,
        parse_constant=lambda x:(_ for _ in ()).throw(AssertionError('nonfinite '+x)))
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def physical(p):
    s=p.lstat()
    return dict(device=s.st_dev,inode=s.st_ino,size=s.st_size,mode=stat.S_IMODE(s.st_mode),
        nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def filepin(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
    h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(s.st_size).encode()+b'\0');n=0
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b);g.update(b);n+=len(b)
    assert n==s.st_size
    return dict(bytes=n,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest())
def put(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==raw
def safe(name):
    p=PurePosixPath(name)
    assert name and not p.is_absolute() and p.as_posix()==name
    assert all(x not in ('','.','..') for x in p.parts)
    assert p.parts[0] in ('runner-temp','workspace')
    return p
class CountHash:
    def __init__(self,stream):
        self.stream=stream;self.sha=hashlib.sha256();self.size=0
    def read(self,n=-1):
        assert 0<=n<=1<<20
        b=self.stream.read(n);self.size+=len(b)
        assert self.size<=TAR_SIZE
        self.sha.update(b);return b

before=physical(ARCHIVE);zp=filepin(ARCHIVE)
assert zp['bytes']==ZIP_SIZE and zp['sha256']==ZIP_SHA
assert not OUT.exists()
OUT.mkdir(mode=0o700)
source=OUT/'regular'
source.mkdir(mode=0o700)
assert shutil.disk_usage(OUT).free>=2*29256203+32*(1<<20)
actual=[];seen=set();kinds=collections.Counter()
with zipfile.ZipFile(ARCHIVE) as z:
    infos=z.infolist()
    assert len(infos)==3 and {i.filename for i in infos}=={'native-evidence.tar','manifest.json','SHA256SUMS'}
    for i in infos:
        assert not i.flag_bits&1 and not i.is_dir()
        assert i.compress_type==zipfile.ZIP_DEFLATED
    assert z.getinfo('native-evidence.tar').file_size==TAR_SIZE
    assert z.getinfo('manifest.json').file_size==39574 and z.getinfo('SHA256SUMS').file_size==166
    manifest_raw=z.read('manifest.json');checksums=z.read('SHA256SUMS')
    assert hashlib.sha256(manifest_raw).hexdigest()==MANIFEST_SHA
    assert checksums==(TAR_SHA+'  native-evidence.tar\n'+MANIFEST_SHA+'  manifest.json\n').encode()
    manifest=parse(manifest_raw)
    assert manifest['schema']=='heptatorch-evidence-archive-v1'
    assert manifest['qualification']=='transport-only' and manifest['missing_inputs']==[]
    assert manifest['archive']==dict(path='native-evidence.tar',sha256=TAR_SHA,size=TAR_SIZE)
    rows=manifest['members']
    assert len(rows)==125 and len({r['path'] for r in rows})==125
    expected={r['path']:r for r in rows}
    assert collections.Counter(r['kind'] for r in rows)=={'file':95,'directory':25,'symlink':5}
    assert sum(r.get('size',0) for r in rows)==29256203
    for r in rows:safe(r['path'])
    with z.open('native-evidence.tar') as raw:
        stream=CountHash(raw)
        with tarfile.open(fileobj=stream,mode='r|',bufsize=65536) as tar:
            for member in tar:
                name=member.name;parts=safe(name)
                assert name not in seen and name in expected;seen.add(name)
                r=expected[name]
                assert member.uid==r['uid'] and member.gid==r['gid']
                assert member.mode==int(r['mode'],8)
                mtime=Decimal(member.pax_headers.get('mtime',str(member.mtime)))
                assert mtime*Decimal(10**9)==r['mtime_ns']
                assert set(member.pax_headers).issubset({'mtime','path','linkpath'})
                kind='file' if member.isfile() else 'directory' if member.isdir() else 'symlink' if member.issym() else 'INVALID'
                assert kind==r['kind'];kinds[kind]+=1
                if kind=='file':
                    assert member.size==r['size']
                    f=tar.extractfile(member);assert f is not None
                    p=source.joinpath(*parts.parts)
                    p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
                    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
                    h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(member.size).encode()+b'\0');n=0
                    with os.fdopen(fd,'wb') as out:
                        for b in iter(lambda:f.read(1<<20),b''):
                            n+=len(b);assert n<=member.size;h.update(b);g.update(b);out.write(b)
                        out.flush();os.fsync(out.fileno())
                    assert n==member.size and h.hexdigest()==r['sha256']
                    after=filepin(p)
                    assert after==dict(bytes=n,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest())
                    actual.append(dict(path=name,kind=kind,original=r,
                        identity=after,local_physical=physical(p)))
                elif kind=='symlink':
                    assert member.size==0 and member.linkname==r['target']
                    assert hashlib.sha256(member.linkname.encode()).hexdigest()==r['target_sha256']
                    assert r['target']=='/usr/local/bin/node'
                    actual.append(dict(path=name,kind=kind,original=r,link_created=False,target_followed=False))
                else:
                    assert member.size==0
                    actual.append(dict(path=name,kind=kind,original=r,directory_metadata_only=True))
            while True:
                b=tar.fileobj.read(65536)
                if not b:break
                assert not any(b)
        assert stream.size==TAR_SIZE and stream.sha.hexdigest()==TAR_SHA
    assert seen==set(expected)
    put(OUT/'manifest.json',manifest_raw)
    put(OUT/'SHA256SUMS',checksums)
assert physical(ARCHIVE)==before and filepin(ARCHIVE)==zp
assert kinds=={'file':95,'directory':25,'symlink':5}
report=dict(schema='heptatorch.saved-adleaf235-original20.compact-transport.v1',
    status='PASS_ALL_ORIGINAL_COMPACT_BYTES_AND_MEMBER_METADATA',
    run_id=49524736400,job_id=152473214004,attempt=1,head='e003318a37ae98edb2ff3b70a00e0931d3bd7b3a',
    artifact_id=16877146291,ZIP=zp,ZIP_physical=before,
    tar=dict(bytes=TAR_SIZE,sha256=TAR_SHA),manifest=pin(manifest_raw),checksums=pin(checksums),
    logical_members=125,regular_files=95,regular_bytes=29256203,directories=25,symlinks=5,
    all_member_metadata_and_full_bytes=True,exact_PAX_nanoseconds=True,
    symlinks_created=False,symlink_targets_followed=False,
    regular_root=str(source),complete_records=actual,requested_inputs=manifest['requested_inputs'],
    original_metadata_is_evidence=True,local_physical_metadata_is_new=True,
    primary_artifact_download='NOT_REQUESTED; full wheel and private installed bodies omitted from compact',native_executed=False,Torch_executed=False,
    original_reference_reader_locally_replayed=False,
    limitations=['Compact omits the official wheel and private installed body population; complete original reference records are present.',
        'This collector verifies only archived compact bytes and metadata; original reference-reader replay is a separate step.'])
body=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
put(OUT/'transport-result.json',body)
print(json.dumps({k:report[k] for k in ('status','run_id','artifact_id','logical_members','regular_files','regular_bytes','directories','symlinks','native_executed','Torch_executed')},sort_keys=True))
print(json.dumps(dict(result=pin(body),path=str(OUT/'transport-result.json')),sort_keys=True))
