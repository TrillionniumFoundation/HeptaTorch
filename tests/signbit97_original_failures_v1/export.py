"""Losslessly preserve all six actual failed attempts with deduplicated full files."""
from pathlib import Path
import base64,gzip,hashlib,json,stat

BASE=Path('/data')
OUT=BASE/'heptatorch-26f138-signbit97-preserved-failures-v3'
OUT.mkdir(exist_ok=False)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path):
    a=path.lstat();assert stat.S_ISREG(a.st_mode) and not path.is_symlink()
    raw=path.read_bytes();b=path.lstat()
    physical=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    assert physical(a)==physical(b) and len(raw)==a.st_size
    return raw,stat.S_IMODE(a.st_mode)
rows=[];attempts=[];objects={}
for version in (1,2,4):
    for variant in ('original-opcodes','u64max-successor'):
        root=BASE/('heptatorch-26f138-signbit97-unknown2504-v'+str(version))/'preflight'/variant/'execution-v1'
        reports={name:json.loads(stable(root/name)[0]) for name in ('report.json','native/report.json')}
        assert reports['report.json']['status']=='FAIL' and reports['native/report.json']['status']=='FAIL'
        assert reports['native/report.json']['frames']==0 and reports['native/report.json']['checks']==0
        attempts.append(dict(version=version,variant=variant,actual_native_frames=0,
            suite_status=reports['report.json']['status'],native_error=reports['native/report.json'].get('error')))
        paths=[root/'report.json',root/'native/report.json']
        paths.extend(p for p in (root/'processes/native').iterdir() if p.is_file())
        reference=root/'native/reference/report.json'
        if reference.is_file():paths.append(reference)
        for rel in ('native/reference-execution','native/reference-process'):
            folder=root/rel
            if folder.is_dir():paths.extend(p for p in folder.iterdir() if p.is_file())
        for path in sorted(set(paths)):
            raw,mode=stable(path);identity=ident(raw);key=identity['sha256']
            try:
                text=raw.decode('utf-8');assert text.encode('utf-8')==raw
                obj=dict(encoding='utf-8',content=text,**identity)
            except UnicodeDecodeError:
                obj=dict(encoding='base64',content=base64.b64encode(raw).decode('ascii'),**identity)
            if key in objects:assert objects[key]==obj
            else:objects[key]=obj
            rows.append(dict(version=version,variant=variant,relative=str(path.relative_to(root)),
                path=str(path),mode=mode,original=identity,object=key))
assert len(attempts)==6 and len({r['path'] for r in rows})==len(rows)
assert set(objects)=={r['object'] for r in rows}
payload=(json.dumps(dict(schema='heptatorch.signbit97.original-six-attempts.complete-primary-files.v2',
    attempts=attempts,originals=rows,objects=objects),sort_keys=True,indent=2)+'\n').encode()
packed=gzip.compress(payload,mtime=0);transport=base64.b64encode(packed)+b'\n'
assert gzip.decompress(base64.b64decode(transport[:-1],validate=True))==payload
for row in rows:
    obj=objects[row['object']]
    restored=obj['content'].encode('utf-8') if obj['encoding']=='utf-8' else base64.b64decode(obj['content'],validate=True)
    assert ident(restored)==row['original']
    raw,mode=stable(Path(row['path']));assert raw==restored and mode==row['mode']
index=dict(status='PRESERVED_SIX_ORIGINAL_FAILURES_ZERO_NATIVE_FRAMES',
    original_files=len(rows),original_bytes=sum(r['original']['bytes'] for r in rows),
    unique_objects=len(objects),unique_object_bytes=sum(o['bytes'] for o in objects.values()),
    attempts=attempts,transport=ident(transport),decoded=ident(payload),originals=rows,
    version3_source_preflight_only_excluded=True,all_original_files_reread_byte_equal=True,
    complete_raw_owner_archive_claimed=False,old_attempts_reclassified=False)
(OUT/'complete-primary-originals.json.gz.base64').write_bytes(transport)
(OUT/'index.json').write_text(json.dumps(index,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:index[k] for k in ('status','original_files','original_bytes','unique_objects','unique_object_bytes','transport')}))
