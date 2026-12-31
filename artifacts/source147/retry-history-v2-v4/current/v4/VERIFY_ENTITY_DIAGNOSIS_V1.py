"""Recheck the full actual read-only diagnosis without asserting a copy event."""
import base64,hashlib,json,pathlib,zlib
ROOT=pathlib.Path(__file__).resolve().parent
A=ROOT/'actual-entity-diagnosis'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def main():
 info=json.loads((A/'H_COMPRESSED_BEFORE.raw.json').read_bytes());assert info==json.loads((A/'H_COMPRESSED_AFTER.raw.json').read_bytes())
 chunks=[];offset=0
 for p in sorted(A.glob('H_PAGE_*.raw.json')):
  j=json.loads(p.read_bytes());raw=base64.b64decode(j['data_base64'],validate=True)
  assert j['path']==info['path']and j['version']==info['version']and j['size']==info['size']and j['offset']==offset and j['chunk_sha256']==pin(raw)['sha256']
  offset+=len(raw);assert j['next_offset']==offset and j['eof']==(offset==info['size']);chunks.append(raw)
 zb=b''.join(chunks);assert len(chunks)==4 and pin(zb)==dict(bytes=246202,sha256='4590f4f8259c2609015ec6b1bfa6a3260ee0a09f8d80c28902d2651230744eb9')
 assert len(zb)==info['size']and pin(zb)['sha256']==info['sha256']
 d=zlib.decompressobj();rb=d.decompress(zb,3198746)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(rb)==dict(bytes=3198745,sha256='a3d12381df076781bca685221f3f1fad878b5cca3465db5348076d3ce5c75799')
 report=json.loads(rb);assert report['schema']=='heptatorch.original300.complete-destination-entity-diagnosis.v1'and report['status']=='COMPLETE_ALL1046_BYTES_AND_CURRENT_ENTITIES_DIAGNOSED_ONLY'
 copyraw=report['old_copy_custody']['whole_utf8'].encode();assert pin(copyraw)=={k:report['old_copy_custody'][k]for k in['bytes','sha256']}==dict(bytes=475369,sha256='6cb36c0b6783d4a54b638794e1b4c4dd54b820d1f32e24465a72f8529802017b')
 copydoc=json.loads(copyraw);oldrows={r['logical']['path']:r for r in copydoc['rows']};assert len(oldrows)==300
 first,final=report['all1046_initial_reads'],report['all1046_final_reads'];assert len(first)==len(final)==1046
 by={r['logical']['path']:r for r in first};assert len(by)==1046 and len({r['actual']['path']for r in first})==1046
 fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode','st_nlink','st_uid','st_gid')
 for a,b in zip(first,final):
  assert a['whole_original_stable_read']is b['whole_original_stable_read']is True
  assert a['logical']['path']==b['logical']and a['actual']['path']==b['actual']and a['observed_actual_entity']==b['entity']
  assert a['complete_bytes']==b['complete_bytes']=={k:a['actual'][k]for k in['bytes','sha256']}=={k:a['logical'][k]for k in['bytes','sha256']}
  e=a['observed_actual_entity'];assert set(e)==set(fields)and all(type(e[k])is int and e[k]>=0 for k in fields)
  assert e['st_size']==a['complete_bytes']['bytes']and e['st_nlink']==1 and e['st_ino']>0
 assert sum(r['complete_bytes']['bytes']for r in first)==report['complete_alias_bytes']==249582537
 relations=report['original300_rows'];assert len(relations)==300 and {r['logical']['path']for r in relations}==set(oldrows)
 changes=[];counts={}
 for row in relations:
  p=row['logical']['path'];old=oldrows[p];current=by[p]
  assert row['logical']==old['logical']==current['logical']and row['actual']==old['actual']==current['actual']
  assert row['old_destination_entity']==old['actual_entity']and row['current_destination_entity']==current['observed_actual_entity']and row['complete_bytes_equal']is True
  difference={k:dict(previous=old['actual_entity'][k],observed=current['observed_actual_entity'][k],difference=current['observed_actual_entity'][k]-old['actual_entity'][k])for k in fields if old['actual_entity'][k]!=current['observed_actual_entity'][k]}
  assert row['changed_fields']==difference
  if difference:
   changes.append(row)
   for k in difference:counts[k]=counts.get(k,0)+1
 assert changes==report['all_changed_destinations']and len(changes)==report['old_destination_mismatch_count']==1
 assert counts==report['changed_entity_fields']==dict(st_ino=1,st_mode=1,st_mtime_ns=1,st_ctime_ns=1)
 assert report['original_bytes']==sum(r['logical']['bytes']for r in relations)==97308752
 assert report['source_model_or_compiler_executed']is report['old_files_modified']is report['old_entity_authority_changed']is False
 assert report['full_SOURCE_admission']is None and report['all1046_bytes_equal_original_pins']is True and report['all1046_actual_entities_stable_across_two_complete_reads']is True
 status=json.loads((A/'H_STATUS_01.raw.json').read_bytes());streams=json.loads((A/'H_STREAMS_01.raw.json').read_bytes());start=json.loads((A/'H_START.raw.json').read_bytes())
 assert start['job']['id']==status['job_id']==streams['job_id']=='1a2cb3a8ef8-13a23-29d2'and status['exit_code']==0 and status['state']=='succeeded'and status['timed_out']is False and status['cancelled']is False
 for k in['output_complete','output_durable','terminal_publication_confirmed']:assert status[k]is True
 for name,size in[('stdout',2377),('stderr',0)]:
  x=streams[name];assert x['offset']==0 and x['next_offset']==x['size']==size and x['eof']is True and bytes.fromhex(x['bytes_hex'])==x['text'].encode()
  assert status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None
 printed=json.loads(streams['stdout']['text']);assert printed['report']==dict(path=info['path'][:-5],**pin(rb))and printed['compressed']==dict(path=info['path'],**pin(zb))and printed['first_three_differences']==changes and printed['changed_entity_fields']==counts
 assert 0<report['cpu_ns']<30_000_000_000 and 0<report['elapsed_ns']<90_000_000_000
 for name,raw in [('REPORT.json',rb),('REPORT.json.zlib',zb),('ORIGINAL_COPY_CUSTODY.json',copyraw)]:
  p=A/name
  if p.exists():assert p.read_bytes()==raw
  else:p.write_bytes(raw)
 (A/'REPORT.json.zlib.envelope.json').write_bytes(enc(dict(schema='heptatorch.exact-binary-envelope.v1',original=pin(zb),decoded=pin(rb),encoding='base64',base64=base64.b64encode(zb).decode())))
 review=dict(schema='heptatorch.complete-original300-entity-diagnosis-review.v1',status='PASS_COMPLETE_ACTUAL_DIAGNOSIS_READBACK_ONLY',job_id=status['job_id'],whole_report=pin(rb),original_copy_custody=pin(copyraw),complete1046_initial_and_final_reads=True,complete_read_bytes=2*249582537,original300_bytes=97308752,unchanged_original_destination_entities=299,changed_destination_entities=changes,changed_entity_fields=counts,observed_copy_event=False,historical_change_cause=None,source_executed=False,full_SOURCE_admission=None)
 (A/'COMPLETE_DIAGNOSIS_REVIEW.json').write_bytes(enc(review))
 print(json.dumps(dict(status=review['status'],read_bytes=review['complete_read_bytes'],unchanged_entities=299,changed_entities=1,actual_destination_host=copydoc['actual_destination_host'],custody_keys=list(copydoc),row_keys=list(copydoc['rows'][0]),source_routes=[json.loads(v)for v in sorted({json.dumps(r['source_route'],sort_keys=True)for r in copydoc['rows']})]),sort_keys=True))
if __name__=='__main__':main()
