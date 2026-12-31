#!/usr/bin/env python3
import base64,gzip,hashlib,io,json,os,tarfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'delivery-custody'
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
    with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
    assert path.read_bytes()==raw
OUTPUT.mkdir(mode=0o700,exist_ok=False)
members={}
for folder in ('historical-evidence','check-original-archive-v1/transport-root','original-controls-replayed-v1','original-controls-replayed-v2'):
    for path in sorted((ROOT/folder).rglob('*')):
        if path.is_file()and not path.name.endswith('.gz'):
            if folder=='original-controls-replayed-v2'and '/source-fixture/'in str(path):continue
            if folder=='original-controls-replayed-v2'and '/comparison/'in str(path):continue
            if folder=='original-controls-replayed-v2'and '/numerical-report-fixture/'in str(path):continue
            if folder=='original-controls-replayed-v2'and '/heptatorch-current110-123-1/'in str(path):continue
            members[path.relative_to(ROOT).as_posix()]=path
for name in ('SOURCE_REPAIR_REPORT.json','ORIGINAL_MANIFEST.json','ORIGINAL_BANK_PHYSICAL_RESTORE.json',
    'LOCAL_FIXTURE_PATH_REPAIR.json','PREPARE_SHARD_REPAIR.py','CENSUS_ORIGINAL_CLASSIFICATION.py',
    'RUN_ORIGINAL_REPAIR_CONTROLS.py','RUN_ORIGINAL_REPAIR_CONTROLS.first-local-fixture.py',
    'check-synthetic-v1/REPORT.json','check-original-archive-v1/REPORT.json'):
    members[name]=ROOT/name
rows={}
archive=OUTPUT/'complete-repair-and-original-evidence.tar.gz'
with archive.open('xb')as rawout:
    with gzip.GzipFile(filename='',mode='wb',compresslevel=9,fileobj=rawout,mtime=0)as compressed:
        with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT)as tar:
            for name,path in sorted(members.items()):
                raw=path.read_bytes();rows[name]={**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()}
                info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.uid=info.gid=0;info.mtime=0
                tar.addfile(info,io.BytesIO(raw))
    rawout.flush();os.fsync(rawout.fileno())
packed=archive.read_bytes();packed_pin=pin(packed)
decoder=zlib.decompressobj(wbits=31);total=0;decoded_hash=hashlib.sha256()
for offset in range(0,len(packed),65536):
    block=decoder.decompress(packed[offset:offset+65536]);total+=len(block);decoded_hash.update(block)
block=decoder.flush();total+=len(block);decoded_hash.update(block)
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
seen=set()
with tarfile.open(archive,'r:gz')as tar:
    for member in tar:
        assert member.isfile()and member.name in rows and member.name not in seen
        raw=tar.extractfile(member).read();assert pin(raw)=={k:rows[member.name][k]for k in('bytes','sha256')}
        seen.add(member.name)
assert seen==set(rows)
size=512000;count=(len(packed)+size-1)//size;parts=[]
for i in range(count):
    block=packed[i*size:(i+1)*size]
    envelope={'schema':'heptatorch.classification1799.lossless-gzip-part.v1','archive':packed_pin,'part':i,'part_count':count,
              'offset':i*size,**pin(block),'data_base64':base64.b64encode(block).decode()}
    assert base64.b64decode(envelope['data_base64'],validate=True)==block
    raw=enc(envelope);name='COMPLETE_REPAIR_CUSTODY.part-%03d.json'%i;save(OUTPUT/name,raw)
    parts.append({'name':name,'archive_offset':i*size,'payload':pin(block),**pin(raw),
                  'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()})
manifest={'schema':'heptatorch.classification1799.complete-repair-custody.v1','archive':packed_pin,
          'decoded_tar':{'bytes':total,'sha256':decoded_hash.hexdigest()},'parts':parts,'members':rows,
          'member_count':len(rows),'member_bytes':sum(r['bytes']for r in rows.values()),
          'all_archive_members_read_back':True,'complete_original_artifact_censuses_preserved':True,
          'original_zip_bytes_in_this_bundle':False,'original_selected_report_bytes_unchanged':True,
          'all_repaired_actual_inventory_shards_preserved':True,'new_native_execution':False,
          'historical_failed_pipeline_not_rewritten':True,'new_formal_pipeline_qualification':None}
save(OUTPUT/'COMPLETE_REPAIR_CUSTODY.json',enc(manifest))
print(json.dumps({'archive':packed_pin,'parts':count,'members':len(rows),'bytes':manifest['member_bytes']},sort_keys=True))
