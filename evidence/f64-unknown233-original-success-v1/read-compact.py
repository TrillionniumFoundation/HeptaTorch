#!/usr/bin/env python3
"""Read the fixed original F64 compact ZIP/TAR; execute no archived code."""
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
OUT=ROOT/'compact-readback-v2'
ZIP_SIZE=11001042
ZIP_SHA='5c50156f01862041ebd5cd44159c202f1f4e9d175e14773057db78c7756dd391'
TAR_SIZE=73697280
TAR_SHA='0e0a0b8cef4c95d0f2f665743abfedc855e0c9d9e77b4a9263ec3c46a8c3d2d1'
MANIFEST_SHA='92547855bb1ac241ccac8842089a03866db040671940e5926bb8bce0f598263c'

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
assert shutil.disk_usage(OUT).free>=2*70832157+32*(1<<20)
actual=[];seen=set();kinds=collections.Counter()
with zipfile.ZipFile(ARCHIVE) as z:
    infos=z.infolist()
    assert len(infos)==3 and {i.filename for i in infos}=={'native-evidence.tar','manifest.json','SHA256SUMS'}
    for i in infos:
        assert not i.flag_bits&1 and not i.is_dir()
        assert i.compress_type==zipfile.ZIP_DEFLATED
    assert z.getinfo('native-evidence.tar').file_size==TAR_SIZE
    assert z.getinfo('manifest.json').file_size==553790 and z.getinfo('SHA256SUMS').file_size==166
    manifest_raw=z.read('manifest.json');checksums=z.read('SHA256SUMS')
    assert hashlib.sha256(manifest_raw).hexdigest()==MANIFEST_SHA
    assert checksums==(TAR_SHA+'  native-evidence.tar\n'+MANIFEST_SHA+'  manifest.json\n').encode()
    manifest=parse(manifest_raw)
    assert manifest['schema']=='heptatorch-evidence-archive-v1'
    assert manifest['qualification']=='transport-only' and manifest['missing_inputs']==[]
    assert manifest['archive']==dict(path='native-evidence.tar',sha256=TAR_SHA,size=TAR_SIZE)
    rows=manifest['members']
    assert len(rows)==1577 and len({r['path'] for r in rows})==1577
    expected={r['path']:r for r in rows}
    assert collections.Counter(r['kind'] for r in rows)=={'file':1531,'directory':35,'symlink':11}
    assert sum(r.get('size',0) for r in rows)==70832157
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
assert kinds=={'file':1531,'directory':35,'symlink':11}
report=dict(schema='heptatorch.f64-original1124-unknown-v2.compact-transport.v1',
    status='PASS_ALL_ORIGINAL_COMPACT_BYTES_AND_MEMBER_METADATA',
    run_id=49520215406,job_id=152457421206,attempt=1,head='118b4651060630d3369852977fda26500062dd3a',
    artifact_id=16874301188,ZIP=zp,ZIP_physical=before,
    tar=dict(bytes=TAR_SIZE,sha256=TAR_SHA),manifest=pin(manifest_raw),checksums=pin(checksums),
    logical_members=1577,regular_files=1531,regular_bytes=70832157,directories=35,symlinks=11,
    all_member_metadata_and_full_bytes=True,exact_PAX_nanoseconds=True,
    symlinks_created=False,symlink_targets_followed=False,
    regular_root=str(source),complete_records=actual,requested_inputs=manifest['requested_inputs'],
    original_metadata_is_evidence=True,local_physical_metadata_is_new=True,
    primary_artifact_download='UNKNOWN; not replayed',native_executed=False,Torch_executed=False,
    original_native_physical_main_locally_replayed=False,
    limitations=['Compact omits the complete native session recordings, actual ELF/cold bodies and private installed body population.',
        'Full raw native physical-main qualification was performed in the original successful CI; this local result only verifies the archived compact transport.'])
body=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
put(OUT/'transport-result.json',body)
print(json.dumps({k:report[k] for k in ('status','run_id','artifact_id','logical_members','regular_files','regular_bytes','directories','symlinks','native_executed','Torch_executed')},sort_keys=True))
print(json.dumps(dict(result=pin(body),path=str(OUT/'transport-result.json')),sort_keys=True))
