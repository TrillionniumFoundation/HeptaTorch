"""Restore every complete archived byte with fresh local physical identities."""
import argparse, base64, hashlib, json, os, stat, tarfile
from pathlib import Path, PurePosixPath


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def identity(path):
    s=path.lstat(); assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f: f.write(raw); f.flush(); os.fsync(f.fileno())
    path.chmod(mode)


def encode(value): return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()


def restore(package, output):
    index=json.loads((package/'archive-index.json').read_bytes())
    output.mkdir(parents=True,exist_ok=False)
    archive=output/'originals.tar.xz'; digest=hashlib.sha256(); total=0
    with archive.open('xb') as f:
        for row in index['parts']:
            encoded=(package/row['path']).read_bytes(); assert pin(encoded)==row['encoded']
            assert encoded.endswith(b'\n') and encoded.count(b'\n')==1
            raw=base64.b64decode(encoded[:-1],validate=True); assert pin(raw)==row['decoded']
            digest.update(raw);total+=len(raw);f.write(raw)
        f.flush();os.fsync(f.fileno())
    assert {'bytes':total,'sha256':digest.hexdigest()}==index['archive']
    target=output/'originals';target.mkdir();fresh=[];mapping={};seen=set()
    with tarfile.open(archive,'r|xz') as tar:
        first=tar.next();assert first and first.isfile() and first.name=='manifest.json'
        mr=tar.extractfile(first).read();assert pin(mr)==index['manifest'];manifest=json.loads(mr)
        rows=manifest['files'];assert len(rows)==manifest['logical_files']==index['logical_files']
        groups={}
        for row in rows:
            name=PurePosixPath(row['path']);assert str(name)==row['path'] and not name.is_absolute() and '..' not in name.parts
            assert row['path'] not in seen;seen.add(row['path']);groups.setdefault(row['sha256'],[]).append(row)
        assert len(groups)==index['unique_blobs']
        blob_names=[]
        while True:
            entry=tar.next()
            if entry is None:break
            assert entry.isfile() and entry.mode==0o644 and entry.name.startswith('blobs/')
            sha=entry.name[6:];assert sha in groups and sha not in blob_names;blob_names.append(sha)
            raw=tar.extractfile(entry).read();assert hashlib.sha256(raw).hexdigest()==sha
            for row in groups[sha]:
                assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
                p=target/row['path'];save(p,raw,row['mode']);assert p.read_bytes()==raw and (p.stat().st_mode&0o777)==row['mode']
                fresh.append({'path':row['path'],'bytes':len(raw),'sha256':sha,'mode':row['mode'],'new_physical':identity(p)})
                old=row.get('source_path')
                if old:
                    if old in mapping:
                        previous=target/mapping[old];assert previous.read_bytes()==raw and (previous.stat().st_mode&0o777)==row['mode']
                    else:mapping[old]=row['path']
        assert sorted(blob_names)==sorted(groups)
    assert len(fresh)==len(rows) and sum(r['bytes'] for r in rows)==manifest['logical_bytes']==index['logical_bytes']
    save(output/'original-manifest.json',mr);save(output/'restored-index.json',encode(sorted(fresh,key=lambda r:r['path'])))
    save(output/'input-map.json',encode({old:str(target/rel) for old,rel in sorted(mapping.items())}))
    report={'status':'PASS_COMPLETE_COLD_AND_REGRESSIONS_RESTORED','files':len(rows),'bytes':manifest['logical_bytes'],'archive':index['archive'],'all_bytes_and_modes_verified':True,'new_physical_identities':True,'old_physical_identities_reused':False,'native_executed':False,'Torch_executed':False,'source33_qualified':False,'original35_qualified':False}
    save(output/'report.json',encode(report));return report


def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    print(json.dumps(restore(Path(__file__).resolve().parent,a.output.resolve()),sort_keys=True))


if __name__=='__main__':main()
