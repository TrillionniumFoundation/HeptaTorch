"""Verify every packet byte and every original archive member, without native replay."""
import argparse,base64,gzip,hashlib,io,json,lzma,pathlib,struct,tarfile
if not __debug__:raise RuntimeError('assertion-enabled complete packet verification required')
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def equal(raw,row):assert identity(raw)=={k:row[k] for k in ('bytes','sha256')}
def fulltar(raw,expected):
 decoder=lzma.LZMADecompressor();expanded=decoder.decompress(raw);assert decoder.eof and not decoder.unused_data
 rows={r['path']:r for r in expected};assert len(rows)==len(expected)
 result={}
 with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:') as stream:
  for item in stream.getmembers():
   p=pathlib.PurePosixPath(item.name);assert item.isfile() and not p.is_absolute() and '..' not in p.parts and item.name in rows and item.name not in result
   row=rows[item.name];assert item.mode==row['mode'] and item.size==row['bytes'];data=stream.extractfile(item).read();equal(data,row);result[item.name]=data
 assert set(result)==set(rows)
 return result
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--packet',type=pathlib.Path,default=pathlib.Path(__file__).parent);parser.add_argument('--output',type=pathlib.Path);args=parser.parse_args();p=args.packet.resolve(strict=True)
 publication=json.loads((p/'publication-manifest.json').read_bytes())
 for row in publication['files']:
  raw=(p/row['path']).read_bytes();equal(raw,row);assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1']
 h_manifest_raw=(p/'h-preservation-manifest.json').read_bytes();equal(h_manifest_raw,publication['h_preservation_manifest']);hm=json.loads(h_manifest_raw)
 parts=[]
 for row in hm['parts']:
  raw=(p/'payload/analysis'/pathlib.Path(row['path']).name).read_bytes();equal(raw,row['encoded']);decoded=base64.b64decode(raw,validate=True);equal(decoded,row['raw']);assert row['offset']==sum(map(len,parts));parts.append(decoded)
 h_archive=b''.join(parts);equal(h_archive,hm['archive']);h=fulltar(h_archive,hm['members']);assert len(h)==40
 expected_counts={'read-summary-v3':{'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':3,'HOLD_SOURCE_INTERPRETATION':3},'zero-pair-v4':{'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':6}}
 analyses={}
 for label,counts in expected_counts.items():
  a=json.loads(h[label+'/analysis.json']);assert a['counts']==counts and len(a['records'])==a['all_original_inputs_analyzed']==4113 and a['classification_pending'] is True and a['expected_population_classified'] is False
  analyses[label]=a
  manifest=json.loads(h[label+'/source-manifest.json'])
  for row in manifest['files']:equal(h[label+'/source/'+row['name']],row)
  for row in manifest['files']:
   if label=='zero-pair-v4':assert h[label+'/source/'+row['name']]==(p/'source'/row['name']).read_bytes()
 for a,b in zip(analyses['read-summary-v3']['records'],analyses['zero-pair-v4']['records']):
  assert {k:v for k,v in a.items() if k!='analysis'}=={k:v for k,v in b.items() if k!='analysis'}
  assert b['analysis']['allocation_success_assumed'] is False and b['analysis']['classification_complete'] is False
  assert (b['analysis']['reached_entry'] is False)==(b['analysis']['status']=='PROVED_NO_CORE_ENTRY')
 controls_manifest=json.loads((p/'controls-manifest.json').read_bytes());controls_parts=[]
 for row in controls_manifest['parts']:
  raw=(p/row['path']).read_bytes();equal(raw,row['encoded']);decoded=base64.b64decode(raw,validate=True);equal(decoded,row['raw']);controls_parts.append(decoded)
 controls_archive=b''.join(controls_parts);equal(controls_archive,controls_manifest['archive']);controls=fulltar(controls_archive,controls_manifest['members'])
 tagged=json.loads(controls['controls/tagged-reader-report.json']);assert tagged['cases']==len(tagged['records'])==8255 and len(tagged['negative_controls'])==5
 for row in tagged['records']:assert row['old_result']==row['new_result'] and row['new_summary_nodes']==1
 old=json.loads(controls['controls/zero-pair-original.json']);new=json.loads(controls['controls/zero-pair-folded.json']);assert len(old['cases'])==len(new['cases'])==334
 for a,b in zip(old['cases'],new['cases']):assert {k:v for k,v in a.items() if k not in ('steps','folds')}=={k:v for k,v in b.items() if k not in ('steps','folds')}
 loop=json.loads(controls['controls/zero-pair-report.json']);assert loop['segment_cases']==334 and len(loop['negative_controls'])==2 and loop['remaining_entry_or_allocation_holds']==6
 for row in loop['original_input_records']:assert row['strict_boolean_classifier_rejected_unresolved_resource_path'] is True and row['analysis']['reached_entry'] is None
 six_manifest_raw=(p/'six-input-manifest.json').read_bytes();equal(six_manifest_raw,publication['six_input_manifest']);sm=json.loads(six_manifest_raw)
 six_encoded=(p/'payload/six-input-domain.b64').read_bytes();equal(six_encoded,sm['base64']);six_archive=base64.b64decode(six_encoded,validate=True);equal(six_archive,sm['archive']);six=fulltar(six_archive,sm['members']);assert len(six)==35
 domain=json.loads(six['input-domain.json']);assert len(domain['records'])==6
 for row in domain['records']:
  request=six[row['original_request']['path']];assert request[:8]==b'HTOWNR01' and struct.unpack_from('<Q',request,8)[0]==len(request)-16
  assert request[16:]==six[row['request_blob']['path']];equal(request[16:],row['request'])
  owner=gzip.decompress(six[row['original_owner_gzip']['path']]);assert owner==six[row['owner_blob']['path']];equal(owner,row['owner'])
  control=six[row['original_owner_control']['path']];assert len(control)==264 and struct.unpack_from('<Q',control,40)[0]==len(owner)
  frame=json.loads(six[row['original_frame_transport']['path']]);assert frame['index']==row['frame'] and frame['request_sha256']==identity(request)['sha256'] and frame['owner_before']['length']==len(owner)
  matches=[x for x in analyses['zero-pair-v4']['records'] if (x['pid'],x['frame'])==(row['pid'],row['frame'])];assert len(matches)==1
  a=matches[0];assert a['request']==row['request'] and a['owner']==row['owner'] and a['output_capacity'] is row['output_capacity'] is None and a['analysis']['status']=='HOLD_ENTRY_OR_ALLOCATION_PATH'
 result=dict(schema='heptatorch.generator131.tagged-zero-pair-packet.complete-readback.v1',status='PASS_ALL_PACKET_BYTES_40_ANALYSIS_MEMBERS_35_INPUT_MEMBERS_AND_ALL_CONTROLS',packet_files=len(publication['files'])+1,analysis_members=40,analysis_original_bytes=sum(map(len,h.values())),controls_members=len(controls),controls_original_bytes=sum(map(len,controls.values())),input_members=35,input_original_bytes=sum(map(len,six.values())),tagged_comparisons=8255,loop_segment_comparisons=334,source_mutation_controls=7,original_inputs=4113,proved_no_core_entry=4107,remaining_entry_or_allocation_holds=6,full_boolean_classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False,no_native_replay=True,raw_readback_preserved_as_explicit_immutable_reference=True)
 if args.output:args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
