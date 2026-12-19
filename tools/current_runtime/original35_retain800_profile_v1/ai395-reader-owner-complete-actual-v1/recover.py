"""Restore all984 declared original records with exact bytes and modes."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile

HERE=Path(__file__).resolve().parent
ARCHIVE=(1009140,'b4599569df2990f35dcf80838f81cc764ee793dcb26eb13cd95b974048ef3fed')
INDEX=(5786589,'e21ad7cf1579a8af14a42dd5d17ed9e608dddeb8001cbe883b7e730f828ec94f')
COMPRESSED_INDEX=(342724,'6b81119da11324ce038b5815d1b1f13f5614c1c0bef21eb2d78729633bd44561')


def identity(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode)and not path.is_symlink()
    h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(s.st_size).encode()+b'\0')
    with path.open('rb')as f:
        while b:=f.read(1048576):h.update(b);g.update(b)
    return dict(bytes=s.st_size,sha256=h.hexdigest(),git_blob=g.hexdigest(),mode=stat.S_IMODE(s.st_mode))


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--archive-only',action='store_true')
    a=ap.parse_args();assert __debug__
    compressed=(HERE/'index.json.xz').read_bytes()
    assert(len(compressed),hashlib.sha256(compressed).hexdigest())==COMPRESSED_INDEX
    raw=lzma.decompress(compressed)
    assert(len(raw),hashlib.sha256(raw).hexdigest())==INDEX
    index=json.loads(raw);records=index['files'];expected={r['path']:r for r in records}
    assert len(expected)==len(records)==index['member_count']==984
    assert sum(r['bytes']for r in records)==index['member_bytes']==31693204
    parts=json.loads((HERE/'archive-parts.json').read_bytes())['files']
    assert len(parts)==4 and sum(r['bytes']for r in parts)==ARCHIVE[0]
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    archive=out/'complete-records.tar.xz';offset=0
    with archive.open('xb')as f:
        for r in parts:
            p=HERE/r['path'];v=identity(p)
            assert r['offset']==offset and all(v[k]==r[k]for k in('bytes','sha256','git_blob','mode'))
            with p.open('rb')as part:
                while b:=part.read(1048576):f.write(b)
            offset+=r['bytes']
    archive.chmod(0o644);v=identity(archive)
    assert(v['bytes'],v['sha256'])==ARCHIVE and all(v[k]==index['archive'][k]for k in v)
    seen=set();total=0
    with tarfile.open(archive,'r:xz')as tar:
        for member in tar:
            assert member.isfile()and member.name in expected and member.name not in seen
            rel=PurePosixPath(member.name);assert not rel.is_absolute()and '..'not in rel.parts
            row=expected[member.name];seen.add(member.name)
            assert member.size==row['bytes']and member.mode==row['mode']
            h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(member.size).encode()+b'\0');count=0
            target=None
            if not a.archive_only:
                path=out/'original'/member.name;path.parent.mkdir(parents=True,exist_ok=True)
                target=path.open('xb')
            try:
                with tar.extractfile(member)as stream:
                    while b:=stream.read(1048576):
                        h.update(b);g.update(b);count+=len(b)
                        if target is not None:target.write(b)
            finally:
                if target is not None:target.close()
            assert count==row['bytes']and h.hexdigest()==row['sha256']and g.hexdigest()==row['git_blob']
            if target is not None:
                path.chmod(row['mode']);actual=identity(path)
                assert all(actual[k]==row[k]for k in actual)
            total+=count
    assert seen==set(expected)and total==31693204
    print(json.dumps(dict(status='PASS_ALL984_ORIGINAL_RECORDS_VERIFIED',member_count=len(seen),member_bytes=total,
                          restored=not a.archive_only,original_light7_result='FIVE_PASS_TWO_BLOCKED_COMMAND_DOMAINS',
                          source_preparation_is_not_numerical_qualification=True),sort_keys=True))


if __name__=='__main__':main()
