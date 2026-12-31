#!/usr/bin/env python3
"""Preserve exact failed-stage files without parsing or rewriting their JSON."""
import base64,hashlib,io,json,zipfile,zlib
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-precision-capacity-sgd-failure-v1')
ZIP=Path('/tmp/heptatorch-precision-capacity-sgd-failure-v1/complete.zip')
OUT=ROOT/'archive'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,raw):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 assert p.read_bytes()==raw
 return dict(name=name,**pin(raw))
def parts(prefix,raw):
 rows=[]
 for offset in range(0,len(raw),262144):
  body=raw[offset:offset+262144];name=prefix+'/part-'+str(len(rows)).zfill(3)+'.base64'
  row=put(name,base64.b64encode(body)+b'\n');row.update(offset=offset,decoded=pin(body));rows.append(row)
 recovered=b''.join(base64.b64decode((OUT/r['name']).read_bytes().strip(),validate=True)for r in rows)
 assert recovered==raw
 return rows
def main():
 OUT.mkdir(exist_ok=False)
 source=ROOT/'COMPLETE_ZIP_READBACK.json';raw=source.read_bytes();original=json.loads(raw)
 assert original['all_members_fully_crc_and_sha256_read']and original['member_count']==11283
 assert original['member_bytes']==508864074
 wanted=original['original_selected_members'];names={r['name']for r in wanted}
 assert len(names)==493
 required=[r for r in original['members']if r['name'].startswith('capacity-sgd-lifecycle/')and'/candidate110/'not in r['name']]
 assert len(required)==424 and all(r['name']in names for r in required)
 compressed=zlib.compress(raw,9);d=zlib.decompressobj();decoded=d.decompress(compressed,len(raw)+1)+d.flush()
 assert decoded==raw and d.eof and not d.unused_data and not d.unconsumed_tail
 full_manifest=dict(schema='r56.capacity-failed-artifact.complete-manifest-transport.v1',encoding='zlib of exact original checker bytes',decoded=pin(raw),compressed=pin(compressed),parts=parts('complete-manifest',compressed))
 put('COMPLETE_ZIP_MANIFEST_TRANSPORT.json',enc(full_manifest))
 packed=io.BytesIO()
 with zipfile.ZipFile(ZIP)as before,zipfile.ZipFile(packed,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as after:
  for row in wanted:
   info=before.getinfo(row['name']);body=before.read(info)
   assert pin(body)=={k:row[k]for k in('bytes','sha256')}
   assert (ROOT/'actual'/row['name']).read_bytes()==body
   new=zipfile.ZipInfo(info.filename,date_time=info.date_time);new.compress_type=zipfile.ZIP_DEFLATED;new.external_attr=info.external_attr;new.create_system=info.create_system
   after.writestr(new,body,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 archive=packed.getvalue()
 with zipfile.ZipFile(io.BytesIO(archive))as check:
  assert check.namelist()==[r['name']for r in wanted]
  for row in wanted:assert pin(check.read(row['name']))=={k:row[k]for k in('bytes','sha256')}
 fact=dict(schema='r56.capacity-failed-artifact.selected-original-members-transport.v1',original_artifact_id=18302591121,original_run_id=52896692923,original_job_id=163761457244,original_zip=dict(bytes=72220107,sha256='1b27e4d18c83f7c7ae4b62759bf7b0d1d6397619575bad081ecdd61192658236'),derived_zip=pin(archive),original_file_bytes_unchanged=True,JSON_reencoded=False,packed_zip_is_a_new_lossless_transport_not_original_archive=True,member_count=len(wanted),member_bytes=sum(r['bytes']for r in wanted),all_failed_SGD_non_candidate_members=len(required),failed_SGD_non_candidate_bytes=sum(r['bytes']for r in required),members=wanted,parts=parts('selected-original-members',archive))
 put('SELECTED_ORIGINAL_MEMBERS_TRANSPORT.json',enc(fact))
 print(json.dumps(dict(selected_members=fact['member_count'],selected_bytes=fact['member_bytes'],complete_failed_SGD_members=len(required),selected_archive=pin(archive),full_manifest=pin(raw),manifest_compressed=pin(compressed)),sort_keys=True))
if __name__=='__main__':main()
