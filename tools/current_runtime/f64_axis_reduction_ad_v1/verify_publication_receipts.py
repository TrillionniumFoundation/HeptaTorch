"""Read all first/final public-entry originals; never execute tensor producers."""
import argparse,base64,gzip,hashlib,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def safe(s):
    p=PurePosixPath(s);assert s and str(p)==s and not p.is_absolute() and '..' not in p.parts and '\\' not in s
    return p
def write(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(mode)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--restore-all',action='store_true');a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);Q=Path(__file__).resolve().parent
    index=json.loads((Q/'evidence/public-entry-v2/index.json').read_bytes());assert index['schema']=='heptatorch.axis.public-entry-proof-transport.v2'
    path=a.output/'receipt-archive.tar.gz'
    with path.open('xb') as f:
        for number,row in enumerate(index['parts']):
            assert row['index']==number;b=Q.joinpath(*safe(row['path']).parts).read_bytes();assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
            assert b.endswith(b'\n') and b'\n' not in b[:-1]
            raw=base64.b64decode(b[:-1],validate=True);assert pin(raw)==row['decoded'];f.write(raw)
        f.flush();os.fsync(f.fileno())
    assert pin(path.read_bytes())==index['archive'];objects={};seen=set();manifest=None
    with gzip.open(path,'rb') as gz:
        with tarfile.open(fileobj=gz,mode='r|') as tf:
            for member in tf:
                assert member.isfile() and member.name not in seen;safe(member.name);seen.add(member.name)
                raw=tf.extractfile(member).read();assert len(raw)==member.size
                if manifest is None:
                    assert member.name=='manifest.json' and pin(raw)==index['manifest'];manifest=json.loads(raw)
                    expected={r['sha256']:r['bytes'] for r in manifest['new_objects']};assert len(expected)==len(manifest['new_objects'])
                    write(a.output/'manifest.json',raw)
                else:
                    assert member.name.startswith('objects/');h=member.name[8:]
                    assert h in expected and pin(raw)=={'bytes':expected[h],'sha256':h}
                    write(a.output/'objects'/h,raw);objects[h]=a.output/'objects'/h
        while gz.read(1048576):pass
    assert set(objects)==set(expected)
    mr=(a.restored/'corpus-manifest.json').read_bytes();assert pin(mr)==manifest['corpus_manifest']
    corpus=json.loads(mr);members={r['path']:r for r in corpus['rows']};rows=[];paths=set();total=0
    for row in manifest['files']:
        rel=row['path'];safe(rel);assert rel not in paths;paths.add(rel);assert type(row['mode']) is int and 0<=row['mode']<=0o7777
        ref=row['content'];kind=ref['kind']
        if kind=='corpus_member':
            original=members[ref['path']];assert original['mode']==row['mode']
            b=b''.join((a.restored/'atoms'/h).read_bytes() for h in original['chunks'])
        elif kind=='corpus_atom':b=(a.restored/'atoms'/ref['sha256']).read_bytes()
        elif kind=='corpus_manifest':b=mr
        elif kind=='corpus_archive':b=(a.restored/'complete-corpus.tar.xz').read_bytes()
        else:assert kind=='new_object';b=objects[ref['sha256']].read_bytes()
        assert pin(b)=={k:row[k] for k in ('bytes','sha256')};total+=len(b)
        if a.restore_all:write(a.output/'complete-originals'/rel,b,row['mode'])
        if rel in ('first-control/terminal.json','final-control/terminal.json','final-entry/report.json'):
            rows.append((rel,json.loads(b)))
    assert len(paths)==manifest['logical_files']==index['logical_files'] and total==manifest['logical_bytes']==index['logical_bytes']
    r=dict(rows);assert r['first-control/terminal.json']['exit_code']==1 and r['final-control/terminal.json']['exit_code']==0
    for n in ('first-control/terminal.json','final-control/terminal.json'):
        assert r[n]['stdout_EOF'] and r[n]['stderr_EOF'] and r[n]['process_stopped'] and not r[n]['timed_out']
    final=r['final-entry/report.json'];assert final['status']=='PASS_COMPLETE_REPRODUCTION_OF_RECORDED_RESULTS'
    assert final['total_recorded_native_sessions']==895 and final['total_recorded_native_frames']==110929
    report={'status':'PASS_ALL_PUBLIC_ENTRY_ORIGINALS','files':len(paths),'bytes':total,'new_objects':len(objects),
            'first_failed_entry_preserved':True,'final_entry_pass_preserved':True,'full_original_bytes_recoverable':True,
            'native_torch_cold_executed':False,'all_originals_expanded':a.restore_all,
            'recorded_physical_identity_not_inherited':True}
    write(a.output/'report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode());print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
