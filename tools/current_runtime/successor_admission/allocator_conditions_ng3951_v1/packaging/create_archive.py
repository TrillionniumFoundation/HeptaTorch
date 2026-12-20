from pathlib import Path
import base64,gzip,hashlib,io,json,os,tarfile

Q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1')
R=Path('/run/heptatorch-ng3951-allocator-conditions-v1/publication-v1/repository/tools/current_runtime/successor_admission/allocator_conditions_ng3951_v1')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
for name in ('README.md','verify_archive.py','replay_snapshot.py'):
    (R/name).write_bytes((Q/name).read_bytes());os.chmod(R/name,0o644)
(R/'packaging/create_archive.py').write_bytes(Path(__file__).read_bytes())
assert not (R/'archive-index.json').exists() and not (R/'archive').exists()
members=[];stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT) as archive:
    for path in sorted(R.rglob('*')):
        if not path.is_file():continue
        raw=path.read_bytes();name=str(path.relative_to(R));mode=path.stat().st_mode&0o777
        info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.uid=info.gid=0;info.mtime=0
        archive.addfile(info,io.BytesIO(raw))
        members.append({'path':name,'bytes':len(raw),'sha256':sha(raw),'mode':mode})
raw_tar=stream.getvalue();gz=io.BytesIO()
with gzip.GzipFile(fileobj=gz,mode='wb',mtime=0,filename='',compresslevel=6)as zipped:zipped.write(raw_tar)
compressed=gz.getvalue();backup=Q/'complete-snapshot-v1.tar.gz';assert not backup.exists();backup.write_bytes(compressed)
assert gzip.decompress(backup.read_bytes())==raw_tar
(R/'archive').mkdir();parts=[]
for start in range(0,len(compressed),48000):
    raw=compressed[start:start+48000];encoded=base64.b64encode(raw)+b'\n';name='archive/part-%04d.b64'%(start//48000)
    (R/name).write_bytes(encoded)
    parts.append({'path':name,'bytes':len(encoded),'sha256':sha(encoded),'raw_bytes':len(raw),'raw_sha256':sha(raw),'offset':start})
index={'schema':'heptatorch.allocator.complete-draft-snapshot.v1',
       'archive':{'bytes':len(compressed),'sha256':sha(compressed),'compression':'gzip'},
       'raw_tar':{'bytes':len(raw_tar),'sha256':sha(raw_tar)},
       'member_count':len(members),'member_bytes':sum(r['bytes']for r in members),'members':members,'parts':parts,
       'full_source33_admission':'HOLD','native_executed':False,
       'scope':'All frozen draft sources, selected complete HIA inputs, four original reports, visible-tool transcriptions and review documentation. Subsequent transport/integrity receipts are separate publication files.'}
dump(R/'archive-index.json',index);dump(Q/'complete-snapshot-v1-index.json',index)
print(json.dumps({'status':'COMPLETE_EXISTING_SNAPSHOT_ARCHIVED','archive':index['archive'],'raw_tar':index['raw_tar'],
                  'members':len(members),'member_bytes':index['member_bytes'],'parts':len(parts)},sort_keys=True))
