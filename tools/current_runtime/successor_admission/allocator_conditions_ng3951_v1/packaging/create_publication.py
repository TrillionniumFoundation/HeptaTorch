from pathlib import Path
import gzip,hashlib,io,json,tarfile

Q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1')
N='tools/current_runtime/successor_admission/allocator_conditions_ng3951_v1'
R=Path('/run/heptatorch-ng3951-allocator-conditions-v1/publication-v1/repository')/N
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
assert not (R/'publication-manifest.json').exists()
(R/'packaging/create_publication.py').write_bytes(Path(__file__).read_bytes())
index=json.loads((R/'archive-index.json').read_text())
for member in index['members']:
    p=R/member['path'];raw=p.read_bytes()
    assert len(raw)==member['bytes'] and sha(raw)==member['sha256'] and p.stat().st_mode&0o777==member['mode']
integrity=json.loads((R/'integrity/report.json').read_text());assert integrity['status']=='PASS_ARCHIVE_INTEGRITY_ONLY'
files=[]
for p in sorted(R.rglob('*')):
    if p.is_file():
        raw=p.read_bytes();assert p.stat().st_mode&0o777==0o644
        files.append({'path':str(p.relative_to(R)),'bytes':len(raw),'sha256':sha(raw),'git_blob':blob(raw),'mode':'100644'})
manifest={'schema':'heptatorch.allocator.review-only-unreferenced-packet.v1',
          'status':'COMPLETED_DEVELOPMENT_CHECKS_ARCHIVED_WITH_OWNER_INDUCTION_HOLD',
          'namespace':N,'file_count':len(files),'bytes':sum(row['bytes']for row in files),'files':files,
          'source33_admission':'HOLD','whole_owner_kind_induction':'HOLD',
          'native_executed':False,'original_assertions_changed':False,'main_ref_updated':False,
          'new_allocator_mutation_controls':'NOT_EXECUTED',
          'final_combined_source_independent_replay':'NOT_EXECUTED',
          'archive_integrity':'PASS_COMPLETE_96_MEMBER_READ_AND_RESTORE_ONLY',
          'original_execution_records':'Complete original report files plus explicitly labelled visible-tool/request transcriptions; split original stderr unavailable.',
          'complete_snapshot_archive':{k:index[k]for k in ['archive','raw_tar','member_count','member_bytes']},
          'canonical_status':'status.json'}
dump(R/'publication-manifest.json',manifest);dump(Q/'publication-manifest-v1.json',manifest)
rows=[]
for p in sorted(R.rglob('*')):
    if p.is_file():
        raw=p.read_bytes();rows.append({'path':N+'/'+str(p.relative_to(R)),'source':str(p),'bytes':len(raw),
                                      'sha256':sha(raw),'git_blob':blob(raw),'mode':'100644'})
dump(Q/'publication-rows-v1.json',rows)
stream=io.BytesIO();members=[]
with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT)as archive:
    for row in rows:
        p=Path(row['source']);raw=p.read_bytes();name=str(p.relative_to(R));info=tarfile.TarInfo(name)
        info.size=len(raw);info.mode=0o644;info.uid=info.gid=0;info.mtime=0
        archive.addfile(info,io.BytesIO(raw));members.append({'path':name,'bytes':len(raw),'sha256':sha(raw),'mode':0o644})
raw_tar=stream.getvalue();compressed=gzip.compress(raw_tar,compresslevel=6,mtime=0)
backup=Q/'complete-publication-v1.tar.gz';assert not backup.exists();backup.write_bytes(compressed)
assert gzip.decompress(backup.read_bytes())==raw_tar
seen=set()
with tarfile.open(fileobj=io.BytesIO(gzip.decompress(backup.read_bytes())),mode='r:')as archive:
    expected={row['path']:row for row in members}
    for member in archive:
        assert member.isfile() and member.name not in seen;seen.add(member.name);item=expected[member.name]
        raw=archive.extractfile(member).read();assert len(raw)==item['bytes'] and sha(raw)==item['sha256']
        assert raw==(R/member.name).read_bytes() and member.mode==item['mode']
assert seen==set(expected)
outer={'namespace':N,'archive':{'path':str(backup),'bytes':len(compressed),'sha256':sha(compressed)},
       'raw_tar':{'bytes':len(raw_tar),'sha256':sha(raw_tar)},'members':members,
       'member_count':len(members),'member_bytes':sum(row['bytes']for row in members),
       'complete_member_readback':True,'source_proofs_reexecuted':False}
dump(Q/'complete-publication-v1-index.json',outer)
mraw=(R/'publication-manifest.json').read_bytes()
result={'namespace':N,'files':len(rows),'member_bytes':outer['member_bytes'],
        'manifest':{'path':N+'/publication-manifest.json','bytes':len(mraw),'sha256':sha(mraw),'git_blob':blob(mraw)},
        'complete_publication_backup':outer['archive'],'raw_tar':outer['raw_tar'],
        'prepared_rows':str(Q/'publication-rows-v1.json'),'complete_readback':True,
        'source33_admission':'HOLD','main_ref_updated':False}
dump(Q/'package-v1.json',result);print(json.dumps(result,sort_keys=True))
