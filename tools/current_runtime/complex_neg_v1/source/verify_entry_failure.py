"""Verify every byte of the failed entry using the two immutable object pools."""
import argparse, base64, hashlib, io, json, lzma, os, stat, tarfile
from pathlib import Path, PurePosixPath

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def put(p,b,mode=0o600):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(mode)

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--capsule',type=Path,required=True)
    ap.add_argument('--base-objects',type=Path,required=True)
    ap.add_argument('--extension-objects',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--restore-files',action='store_true')
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def read(p):
        before=physical(p);b=p.read_bytes();assert physical(p)==before
        row={'physical':before,**pin(b)};assert str(p) not in inputs or inputs[str(p)]==row
        inputs[str(p)]=row;return b
    read(Path(__file__).resolve())
    index=json.loads(read(a.capsule/'index.json'))
    assert index['schema']=='heptatorch.complex-neg.failed-entry-capsule.v1'
    chunks=[];offset=0
    for row in index['parts']:
        rel=PurePosixPath(row['path']);assert not rel.is_absolute() and '..' not in rel.parts
        raw=read(a.capsule/rel);assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
        data=base64.b64decode(raw,validate=False)
        assert raw==base64.b64encode(data)+b'\n' and pin(data)==row['decoded'] and row['decoded_offset']==offset
        offset+=len(data);chunks.append(data)
    compressed=b''.join(chunks);assert pin(compressed)==index['archive']
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(compressed)
    assert decoder.eof and not decoder.unused_data and pin(raw)==index['tar']
    local={}
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as archive:
        members=iter(archive);first=next(members)
        assert first.name=='manifest.json' and first.isreg() and first.mode==0o600
        manifest_raw=archive.extractfile(first).read();assert pin(manifest_raw)==index['manifest']
        manifest=json.loads(manifest_raw)
        expected={r['sha256']:r for r in manifest['local_objects']}
        for member in members:
            assert member.isreg() and member.mode==0o600 and member.name.startswith('objects/')
            name=member.name[8:];assert name in expected and name not in local
            b=archive.extractfile(member).read();assert pin(b)==expected[name];local[name]=b
        assert set(local)==set(expected) and len(local)==index['local_objects']
    assert manifest['schema']=='heptatorch.complex-neg.failed-entry-custody.v1'
    rows=manifest['files'];assert len(rows)==manifest['logical_files']==index['logical_files']
    assert len({r['path'] for r in rows})==len(rows)
    pools={'base':a.base_objects,'extension':a.extension_objects};cache={};logical={};counts={}
    def content(row):
        h=row['sha256'];assert len(h)==64 and all(c in '0123456789abcdef' for c in h)
        if row['pool']=='local':return local[h]
        assert row['pool'] in pools
        path=pools[row['pool']]/h
        if (row['pool'],h) not in cache:
            b=read(path);assert pin(b)=={k:row[k] for k in ('bytes','sha256')};cache[row['pool'],h]=pin(b)
            return b
        assert cache[row['pool'],h]=={k:row[k] for k in ('bytes','sha256')}
        return path.read_bytes() if a.restore_files else None
    for row in rows:
        rel=PurePosixPath(row['path']);assert not rel.is_absolute() and rel.as_posix()==row['path'] and '..' not in rel.parts
        assert rel.parts[0] in ('actual','controller','development') and row['mode']&~0o777==0
        b=content(row)
        if b is not None:assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
        counts[row['pool']]=counts.get(row['pool'],0)+1;logical[row['path']]=row
        if a.restore_files:
            assert b is not None;put(a.output/'originals'/rel,b,row['mode'])
    assert sum(r['bytes'] for r in rows)==manifest['logical_bytes']==index['logical_bytes']
    def original(name):
        row=logical[name]
        return local[row['sha256']] if row['pool']=='local' else read(pools[row['pool']]/row['sha256'])
    terminal=json.loads(original('controller/terminal.json'))
    assert terminal['exit_code']==1 and not terminal['timed_out'] and terminal['process_stopped']
    assert terminal['stdout_eof'] and terminal['stderr_eof']
    for stream in ('stdout','stderr'):assert pin(original('controller/'+stream+'.bin'))==terminal[stream]
    failed=json.loads(original('actual/failure.json'))
    assert failed['status']=='FAIL_PUBLIC_REPRODUCTION' and failed['exception']=='KeyError'
    assert failed['message']=="'stdout_eof'" and len(failed['completed_phases'])==9
    assert all(x['terminal']['exit_code']==0 for x in failed['completed_phases'])
    assert not any('fresh-capture' in x['name'] for x in failed['completed_phases'])
    old=original('development/source/run.py')
    fix=json.loads(original('development/schema-correction.json'))
    assert pin(old)==fix['before']
    projected=old.decode()
    for c in fix['changes']:
        assert projected.count(c['before'])==1;projected=projected.replace(c['before'],c['after'],1)
    assert pin(projected.encode())==fix['after']
    for c in reversed(fix['changes']):
        assert projected.count(c['after'])==1;projected=projected.replace(c['after'],c['before'],1)
    assert projected.encode()==old
    for path,row in inputs.items():
        p=Path(path);assert physical(p)==row['physical'] and pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    report={'status':'PASS_COMPLETE_FAILED_ENTRY_CUSTODY','logical_files':len(rows),'logical_bytes':index['logical_bytes'],
            'pool_file_counts':counts,'original_exit_code':1,'original_failure_reclassified_as_pass':False,
            'schema_correction_whole_inverse':True,'all_complete_inputs_unchanged':True,'inputs':inputs,
            'new_native_execution':False,'new_Torch_capture':False,'historical_physical_identity_transferred':False,
            'original_files_restored':a.restore_files,'originals_manifest':index['manifest']}
    put(a.output/'manifest.json',manifest_raw);put(a.output/'report.json',enc(report))
    print(json.dumps({k:v for k,v in report.items() if k!='inputs'}),flush=True)

if __name__=='__main__':main()
