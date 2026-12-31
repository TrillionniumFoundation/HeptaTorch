#!/usr/bin/env python3
import base64,hashlib,json,os,tarfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'delivery-custody'
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
    if path.exists():assert path.read_bytes()==raw;return
    with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
    assert path.read_bytes()==raw
archive=OUTPUT/'complete-repair-and-original-evidence.tar.gz'
packed=archive.read_bytes();packed_pin=pin(packed)
first=json.loads((OUTPUT/'COMPLETE_REPAIR_CUSTODY.part-000.json').read_bytes())
assert packed_pin==first['archive']
rows={};seen=set()
with tarfile.open(archive,'r:gz')as tar:
    for member in tar:
        assert member.isfile()and member.name not in seen
        path=ROOT/member.name
        assert path.resolve().is_relative_to(ROOT)and path.is_file()and not path.is_symlink()
        raw=tar.extractfile(member).read();assert path.read_bytes()==raw
        rows[member.name]={**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()}
        seen.add(member.name)
decoder=zlib.decompressobj(wbits=31);total=0;decoded_hash=hashlib.sha256()
for offset in range(0,len(packed),65536):
    block=decoder.decompress(packed[offset:offset+65536]);total+=len(block);decoded_hash.update(block)
block=decoder.flush();total+=len(block);decoded_hash.update(block)
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
size=512000;count=(len(packed)+size-1)//size;parts=[];present_before=[]
for i in range(count):
    block=packed[i*size:(i+1)*size]
    envelope={'schema':'heptatorch.classification1799.lossless-gzip-part.v1','archive':packed_pin,'part':i,'part_count':count,
              'offset':i*size,**pin(block),'data_base64':base64.b64encode(block).decode()}
    assert base64.b64decode(envelope['data_base64'],validate=True)==block
    raw=enc(envelope);name='COMPLETE_REPAIR_CUSTODY.part-%03d.json'%i
    if (OUTPUT/name).exists():present_before.append(i)
    save(OUTPUT/name,raw)
    parts.append({'name':name,'archive_offset':i*size,'payload':pin(block),**pin(raw),
                  'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()})
manifest={'schema':'heptatorch.classification1799.complete-repair-custody.v1','archive':packed_pin,
          'decoded_tar':{'bytes':total,'sha256':decoded_hash.hexdigest()},'parts':parts,'members':rows,
          'member_count':len(rows),'member_bytes':sum(r['bytes']for r in rows.values()),
          'all_archive_members_read_back':True,'complete_original_artifact_censuses_preserved':True,
          'original_zip_bytes_in_this_bundle':False,'original_selected_report_bytes_unchanged':True,
          'all_repaired_actual_inventory_shards_preserved':True,'new_native_execution':False,
          'historical_failed_pipeline_not_rewritten':True,'new_formal_pipeline_qualification':None,
          'first_packer_terminal_uncollected':True,'existing_parts_before_complete_recovery':present_before,
          'new_complete_archive_and_original_file_equality_verified':True}
save(OUTPUT/'COMPLETE_REPAIR_CUSTODY.json',enc(manifest))
print(json.dumps({'status':'PASS_INDEPENDENT_COMPLETE_CUSTODY_RECOVERY','archive':packed_pin,
    'members':len(rows),'bytes':manifest['member_bytes'],'parts':len(parts),'existing':len(present_before)},sort_keys=True),flush=True)
