"""Recover every archived original, checking complete transport, CAS, bytes and modes."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import stat
import tarfile

def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def safe(name):
    p=PurePosixPath(name)
    assert name and not p.is_absolute() and '..' not in p.parts and str(p)==name
    return p
class HashReader:
    def __init__(self,stream):self.stream=stream;self.digest=hashlib.sha256();self.count=0
    def read(self,n=-1):
        raw=self.stream.read(n);self.digest.update(raw);self.count+=len(raw);return raw
def recover(package,output):
    output.mkdir(parents=True,exist_ok=False)
    index=json.loads((package/'archive-index.json').read_bytes())
    assert index['schema']=='heptatorch.conj.fresh80.archive-transport.v1'
    manifest_raw=None;manifest=None;records=None;objects={}
    compressed=output/'originals.tar.gz';h=hashlib.sha256();size=0
    seen_parts=set()
    with compressed.open('xb')as out:
        for number,part in enumerate(index['parts']):
            assert part['path']==f'transport/part-{number:04d}.b64' and part['path']not in seen_parts
            seen_parts.add(part['path']);safe(part['path'])
            text=(package/part['path']).read_bytes();assert pin(text)==part['encoded']
            assert text.endswith(b'\n') and b'\n'not in text[:-1]
            raw=base64.b64decode(text[:-1],validate=True)
            assert pin(raw)==part['decoded'] and base64.b64encode(raw)+b'\n'==text
            out.write(raw);h.update(raw);size+=len(raw)
    assert dict(bytes=size,sha256=h.hexdigest())==index['archive']
    cas=output/'cas';cas.mkdir();seen=set()
    with gzip.open(compressed,'rb')as gz:
        stream=HashReader(gz)
        with tarfile.open(fileobj=stream,mode='r|')as tar:
            for member in tar:
                assert member.isfile() and member.name not in seen
                seen.add(member.name);safe(member.name)
                file=tar.extractfile(member);assert file is not None
                if member.name=='manifest.json':
                    assert manifest is None and seen=={'manifest.json'}
                    manifest_raw=file.read();assert pin(manifest_raw)==index['original_manifest']
                    (output/'original-manifest.json').write_bytes(manifest_raw)
                    manifest=json.loads(manifest_raw)
                    assert manifest['schema']=='heptatorch.conj.fresh80.complete-originals.v1'
                    records=manifest['records']
                    assert len(records)==index['logical_files']==manifest['logical_files']
                    assert len({row['path']for row in records})==len(records)
                    for row in records:
                        safe(row['path']);assert 0<=row['mode']<=0o777
                        ident={k:row[k]for k in('bytes','sha256')}
                        assert len(row['sha256'])==64 and all(c in '0123456789abcdef'for c in row['sha256'])
                        assert row['sha256']not in objects or objects[row['sha256']]==ident
                        objects[row['sha256']]=ident
                    assert len(objects)==index['unique_blobs']==manifest['unique_blobs']
                    assert sum(r['bytes']for r in records)==index['logical_bytes']==manifest['logical_bytes']
                    assert sum(r['bytes']for r in objects.values())==index['unique_bytes']==manifest['unique_bytes']
                else:
                    assert manifest is not None and member.name.startswith('blobs/')
                    digest=member.name.removeprefix('blobs/')
                    assert digest in objects and member.size==objects[digest]['bytes']
                    target=cas/digest;hashed=hashlib.sha256();count=0
                    with target.open('xb')as out:
                        while True:
                            block=file.read(1048576)
                            if not block:break
                            out.write(block);hashed.update(block);count+=len(block)
                    assert dict(bytes=count,sha256=hashed.hexdigest())==objects[digest]
        while stream.read(1048576):pass
        assert dict(bytes=stream.count,sha256=stream.digest.hexdigest())==index['raw_tar']
    assert seen=={'manifest.json',*('blobs/'+h for h in objects)}
    originals=output/'originals';originals.mkdir();restored=[]
    for row in records:
        path=originals/safe(row['path']);path.parent.mkdir(parents=True,exist_ok=True)
        with (cas/row['sha256']).open('rb')as source,path.open('xb')as target:
            shutil.copyfileobj(source,target,1048576)
        path.chmod(row['mode'])
        current=path.stat();identity=pin(path.read_bytes())
        assert identity=={k:row[k]for k in('bytes','sha256')}
        assert stat.S_IMODE(current.st_mode)==row['mode'] and not path.is_symlink()
        restored.append(dict(path=row['path'],**identity,mode=row['mode'],
            new_physical={k:getattr(current,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')}))
    assert len(list(originals.rglob('*')))>len(records)
    assert sorted(str(p.relative_to(originals))for p in originals.rglob('*')if p.is_file())==sorted(r['path']for r in records)
    (output/'restored-index.json').write_bytes(enc(restored))
    report=dict(schema='heptatorch.conj.fresh80.complete-recovery.v1',status='PASS',logical_files=len(records),
        logical_bytes=index['logical_bytes'],unique_blobs=len(objects),unique_bytes=index['unique_bytes'],
        compressed_archive=index['archive'],raw_tar=index['raw_tar'],whole_bytes_and_modes_equal=True,
        new_physical_identities=True,old_physical_identities_reused=False,native_capsule_includes_reference_report=False,
        native_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,default_changed=False)
    (output/'report.json').write_bytes(enc(report))
    return report
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    print(json.dumps(recover(args.package,args.output),sort_keys=True))
if __name__=='__main__':main()
