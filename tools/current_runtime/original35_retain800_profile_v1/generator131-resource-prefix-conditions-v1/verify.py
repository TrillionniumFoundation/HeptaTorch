"""Full-byte verification of the separately identified conditional prefix work."""
import argparse,base64,hashlib,importlib.util,io,json,lzma,pathlib,tarfile
if not __debug__:raise RuntimeError('assertion-enabled resource packet verification required')
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def equal(raw,row):assert identity(raw)=={k:row[k] for k in ('bytes','sha256')}
def archive(raw,rows):
 d=lzma.LZMADecompressor();expanded=d.decompress(raw);assert d.eof and not d.unused_data;expected={r['path']:r for r in rows};assert len(expected)==len(rows);out={}
 with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:') as tar:
  for item in tar.getmembers():
   path=pathlib.PurePosixPath(item.name);assert item.isfile() and not path.is_absolute() and '..' not in path.parts and item.name in expected and item.name not in out
   row=expected[item.name];assert item.mode==row['mode'] and item.size==row['bytes'];data=tar.extractfile(item).read();equal(data,row);out[item.name]=data
 assert set(out)==set(expected);return out
def sdk(raw):return json.loads(next(x['text'] for x in json.loads(raw)['content'] if x['type']=='text'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--packet',type=pathlib.Path,default=pathlib.Path(__file__).parent);ap.add_argument('--output',type=pathlib.Path);args=ap.parse_args();p=args.packet.resolve(strict=True);m=json.loads((p/'publication-manifest.json').read_bytes())
 for row in m['files']:
  raw=(p/row['path']).read_bytes();equal(raw,row);assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1']
 hmraw=(p/'h-preservation-manifest.json').read_bytes();equal(hmraw,m['H_manifest']);hm=json.loads(hmraw);encoded=(p/'payload/complete-H.b64').read_bytes();equal(encoded,hm['parts'][0]['encoded']);compressed=base64.b64decode(encoded,validate=True);equal(compressed,hm['archive']);h=archive(compressed,hm['members']);assert len(h)==54
 lm=json.loads((p/'local-evidence-manifest.json').read_bytes());encoded=(p/'payload/complete-primary-and-sdk.b64').read_bytes();equal(encoded,lm['encoded']);compressed=base64.b64decode(encoded,validate=True);equal(compressed,lm['archive']);local=archive(compressed,lm['members'])
 H=json.loads(h['analysis/report.json']);P=json.loads(local['primary/report.json']);assert H['records']==P['records'] and H['model_sources']==P['model_sources'] and H['negative_controls']==P['negative_controls'] and H['interpreted_full_definitions']==P['interpreted_full_definitions']
 assert H['source_cases']==P['source_cases']==6 and H['conditional_worlds']==P['conditional_worlds']==72 and len(H['negative_controls'])==10
 for row in H['model_sources']:
  raw=(p/'source'/row['path']).read_bytes();equal(raw,row);assert raw==h['source/'+row['path']]
 spec=importlib.util.spec_from_file_location('resource_conditions_whole_derivation',p/'source/resource_model_derivation.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 assert module.verify((p/'basis/previous_entry_exclusion.py').read_bytes(),(p/'source/entry_exclusion.py').read_bytes())
 worlds=0;entries=0
 for case in H['records']:
  assert case['actual_reached_entry'] is None and case['original_output_capacity'] is None and case['default_strict_classifier_rejected'] is True and case['default_analysis_unchanged']['reached_entry'] is None
  assert len(case['resource_worlds'])==12
  observed=set()
  for world in case['resource_worlds']:
   cap=world['capacity_interval'];flags=world['hypothetical_allocation_conditions'];observed.add((cap['minimum'],cap['maximum'],*flags));worlds+=1
   assert world['actual_reached_entry'] is None and world['historical_allocation_result_supplied'] is False and world['resource_results_are_hypothetical'] is True and world['opaque_callee_count']==0 and world['all_capacity_interval_members_proved'] is True
   assert world['hypothetical_reached_core_entry']==(cap['minimum']>=32 and all(flags)) and world['steps']<=4096
   assert all(x['all_interval_bounds_proved'] is True for x in world['memory_operations'])
   entries+=int(world['hypothetical_reached_core_entry'])
  expected={(lo,hi,a,b) for lo,hi in [(0,31),(32,63),(64,(1<<64)-1)] for a in [False,True] for b in [False,True]};assert observed==expected
 assert worlds==72 and entries==12
 for control in H['negative_controls']:assert control['rejected'] is True
 optimized=json.loads(local['primary/optimized-python-rejections.json']);assert len(optimized['records'])==3
 for row in optimized['records']:assert row['exit_code']!=0 and 'RuntimeError' in row['stderr']
 start=sdk(local['evidence/analysis/start-sdk.json']);status=sdk(local['evidence/analysis/status-sdk.json']);streams=sdk(local['evidence/analysis/streams-sdk.json'])
 assert start['job']['id']==status['job_id']==streams['job_id']=='1a291c8f0e5-774e-b320' and start['job']['host']=='ai395'
 assert status['state']=='succeeded' and status['exit_code']==0 and status['output_complete'] is True and status['timed_out'] is False
 for name,size in [('stdout',1424),('stderr',0)]:
  row=streams[name];assert row['eof'] is True and row['size']==row['next_offset']==size and row['offset']==0 and bytes.fromhex(row['bytes_hex'])==row['text'].encode() and len(row['text'].encode())==size
 summary=json.loads(streams['stdout']['text']);equal(h['analysis/report.json'],summary['report'])
 result=dict(schema='heptatorch.generator131.resource-conditions-publication.complete-readback.v1',status='PASS_FULL_BYTES_ALL54_H_MEMBERS_AND_PRIMARY_H_72_WORLDS_EQUAL',published_files=len(m['files'])+1,H_members=54,H_original_bytes=sum(map(len,h.values())),local_members=len(local),local_original_bytes=sum(map(len,local.values())),source_cases=6,unique_input_pairs=2,conditional_worlds=72,conditional_entry_worlds=12,negative_controls=10,optimized_python_rejections=3,all_six_strict_classifications_still_rejected=True,historical_allocation_results_supplied=False,classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False,no_native_replay=True)
 if args.output:args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
