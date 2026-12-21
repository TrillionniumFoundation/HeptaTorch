"""Restore complete archived originals with new physical identities."""
from pathlib import Path, PurePosixPath
import argparse, base64, hashlib, json, lzma, os, stat, tarfile, time

def sha(b): return hashlib.sha256(b).hexdigest()
def physical(p):
    s=p.stat()
    return [str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def safe(name):
    assert isinstance(name,str) and '\\' not in name
    p=PurePosixPath(name)
    assert name and not p.is_absolute() and '..' not in p.parts and '.' not in p.parts and str(p)==name, name
    return p
def write(p,raw,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as h:
        h.write(raw);h.flush();os.fsync(h.fileno())
    p.chmod(mode)
def save(p,value): write(p,(json.dumps(value,sort_keys=True,indent=2)+'\n').encode())

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True)
    parser.add_argument('--all-history',action='store_true')
    args=parser.parse_args(); output=Path(args.output)
    assert output.is_absolute() and not output.exists()
    output.mkdir(parents=True)
    started=time.monotonic(); package=Path(__file__).resolve().parent
    index_raw=(package/'capsule-index.json').read_bytes();index=json.loads(index_raw)
    assert index['schema']=='heptatorch.axis.transport.v2'
    parts=index['parts'];assert len(parts)==index['parts_count']
    inputs={};archive=output/'complete-corpus.tar.xz';total=0;digest=hashlib.sha256()
    with archive.open('xb') as h:
        for number,row in enumerate(parts):
            assert row['index']==number
            source=package.joinpath(*safe(row['path']).parts)
            before=physical(source);encoded=source.read_bytes()
            assert physical(source)==before
            assert (len(encoded),sha(encoded))==(row['bytes'],row['sha256'])
            assert encoded.endswith(b'\n') and b'\n' not in encoded[:-1]
            decoded=base64.b64decode(encoded[:-1],validate=True)
            assert (len(decoded),sha(decoded))==(row['decoded_bytes'],row['decoded_sha256'])
            h.write(decoded);digest.update(decoded);total+=len(decoded)
            inputs[row['path']]=before
        h.flush();os.fsync(h.fileno())
    assert (total,digest.hexdigest())==(index['archive']['bytes'],index['archive']['sha256'])
    atom_root=output/'atoms';atom_root.mkdir()
    seen=set();manifest=None;manifest_raw=None;expected_atoms=None
    with lzma.LZMAFile(archive,'rb') as decoded:
        with tarfile.open(fileobj=decoded,mode='r|') as stream:
            for member in stream:
                assert member.isfile() and member.name not in seen
                safe(member.name);raw=stream.extractfile(member).read()
                assert len(raw)==member.size
                if not seen:
                    assert member.name=='corpus-manifest.json'
                    assert (len(raw),sha(raw))==(index['manifest']['bytes'],index['manifest']['sha256'])
                    manifest=json.loads(raw);manifest_raw=raw
                    assert manifest['schema']=='heptatorch.axis.complete-corpus.v3'
                    assert manifest['chunk_bytes']==65536
                    expected_atoms={r['sha256']:r['bytes']for r in manifest['atoms']}
                    assert len(expected_atoms)==len(manifest['atoms'])
                    assert all(0<n<=65536 for n in expected_atoms.values())
                else:
                    assert member.name.startswith('atoms/')
                    key=member.name.removeprefix('atoms/')
                    assert len(key)==64 and key in expected_atoms
                    assert len(raw)==expected_atoms[key] and sha(raw)==key
                    write(atom_root/key,raw)
                seen.add(member.name)
        while decoded.read(1024*1024): pass
    assert seen=={'corpus-manifest.json'}|{'atoms/'+key for key in expected_atoms}
    assert manifest is not None
    write(output/'corpus-manifest.json',manifest_raw)
    logical=set();original_bytes=0;expanded=[];work_count=0;work_bytes=0
    for row in manifest['rows']:
        name=row['path'];safe(name);assert name not in logical;logical.add(name)
        assert type(row['mode']) is int and 0<=row['mode']<=0o7777
        size=0;digest=hashlib.sha256();chunks=row['chunks']
        expand=args.all_history or name.startswith(('work/','checkpoint-metadata/','recovery/'))
        target=output.joinpath(*safe(name).parts)
        handle=None
        if expand:
            target.parent.mkdir(parents=True,exist_ok=True);handle=target.open('xb')
        try:
            for i,key in enumerate(chunks):
                assert key in expected_atoms
                raw=(atom_root/key).read_bytes()
                assert len(raw)==expected_atoms[key] and sha(raw)==key
                assert i==len(chunks)-1 or len(raw)==65536
                size+=len(raw);digest.update(raw)
                if handle is not None:handle.write(raw)
            assert (size,digest.hexdigest())==(row['bytes'],row['sha256']),name
            assert chunks or size==0
            if handle is not None:handle.flush();os.fsync(handle.fileno())
        finally:
            if handle is not None:handle.close()
        original_bytes+=size
        if name.startswith('work/'):
            work_count+=1;work_bytes+=size
        if expand:
            target.chmod(row['mode'])
            check=target.read_bytes();assert (len(check),sha(check))==(row['bytes'],row['sha256'])
            assert stat.S_IMODE(target.stat().st_mode)==row['mode']
            expanded.append({'member':name,'bytes':size,'sha256':row['sha256'],'mode':row['mode'],'new_physical_decimal':physical(target)})
    assert (len(logical),original_bytes)==(manifest['logical_files'],manifest['logical_bytes'])
    assert (work_count,work_bytes)==(manifest['current_files'],manifest['current_bytes'])
    for name,before in inputs.items():assert physical(package/name)==before
    report={'schema':'heptatorch.axis.public-restoration.v2','status':'PASS_ALL_COMPLETE_LOGICAL_BYTES_AND_MODES',
            'seconds':time.monotonic()-started,'logical_files':len(logical),'logical_bytes':original_bytes,
            'work_files':work_count,'work_bytes':work_bytes,'expanded_files':len(expanded),'expanded_bytes':sum(r['bytes']for r in expanded),
            'atoms':len(expected_atoms),'archive_bytes':total,'archive_sha256':index['archive']['sha256'],
            'manifest_sha256':index['manifest']['sha256'],'all_history_expanded':args.all_history,
            'all_logical_mode_metadata_valid':True,'expanded_file_modes_verified':True,
            'unexpanded_historical_modes_are_metadata_not_current_physical_observations':not args.all_history,
            'public_parts_unchanged':True,'restored_identities_are_new':True,'native_torch_compiler_executed':False}
    save(output/'restored-files.json',expanded);save(output/'public-inputs.json',inputs);save(output/'report.json',report)
    print(json.dumps(report,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
