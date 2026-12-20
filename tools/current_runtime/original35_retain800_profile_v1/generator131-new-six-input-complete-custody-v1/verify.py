"""Reconstruct the complete archive from whole recorded H/Git transfer responses."""
import argparse,base64,hashlib,importlib.util,json,pathlib,sys
def need(ok,why):
 if not ok:raise ValueError(why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(p):return json.loads(p.read_bytes())
def relative(name):
 p=pathlib.PurePosixPath(name);need(not p.is_absolute() and '..' not in p.parts and str(p)==name,'bounded packet-relative path');return p
def sdk_result(raw):
 sdk=json.loads(raw)
 if sdk.get('isError') is True:return None
 texts=[c['text'] for c in sdk['content'] if c['type']=='text'];need(len(texts)==1,'one entire H response');return json.loads(texts[0])
def main():
 need(__debug__,'assertion-enabled packet verification');p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);args=p.parse_args();root=pathlib.Path(__file__).resolve().parent;manifest=load(root/'publication-manifest.json');need(manifest['complete_archive_in_Git'] is True,'complete-custody publication required')
 files=manifest['files'];need(len({r['path'] for r in files})==len(files),'unique entire publication population')
 for r in files:
  raw=(root/relative(r['path'])).read_bytes();need(ident(raw)=={k:r[k] for k in ('bytes','sha256')},'whole publication file')
  if 'git_blob' in r:need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_blob'],'complete Git blob identity')
 index_raw=(root/'archive-manifest.json').read_bytes();need(ident(index_raw)==dict(bytes=249440,sha256='17bc1f1348e5fc63f5c9b1ffc90bea7838c05d905ff8a7405d3cabb84fc60adb'),'whole original archive index');index=json.loads(index_raw)
 expected_path='/var/tmp/HeptaTorch-generator131-new-six-input-complete-archive-v1/';part_index={r['path']:r for r in index['parts']};segments=[];versions={};failed=[];successful=[]
 for row in files:
  if not row['path'].startswith(('archive-sdk/','transfer-sdk/')):continue
  d=sdk_result((root/row['path']).read_bytes())
  if d is None:failed.append(row['path']);continue
  if row['path'].startswith('archive-sdk/'):
   raw=base64.b64decode(d['data_base64'],validate=True);need(d['path']==expected_path+'complete-originals.tar.xz' and d['size']==index['archive']['bytes'] and d['next_offset']==d['offset']+len(raw) and d['chunk_sha256']==hashlib.sha256(raw).hexdigest() and d['eof']==(d['next_offset']==d['size']),'whole actual archive chunk')
   segments.append((d['offset'],raw,row['path']));pairs=[(d['path'],d['version'])]
  else:
   need(d['truncated'] is False and d['files'],'whole complete small-file response');pairs=[]
   for item in d['files']:
    need(item['path'].startswith(expected_path),'fixed complete archive part root');rel=item['path'][len(expected_path):];need(rel in part_index,'original archive part population');part=part_index[rel];encoded=item['text'].encode('ascii');raw=base64.b64decode(encoded,validate=True)
    need(item['eof'] is True and ident(encoded)==part['encoded'] and ident(raw)==part['raw'] and item['size']==len(encoded) and item['sha256']==part['encoded']['sha256'],'whole original encoded and raw part')
    segments.append((part['offset'],raw,row['path']));pairs.append((item['path'],item['version']))
  for path,version in pairs:
   if path in versions:need(versions[path]==version,'stable full file version across original reads')
   else:versions[path]=version
  successful.append(row['path'])
 data=bytearray(index['archive']['bytes']);seen=bytearray(len(data));overlap=0
 for offset,raw,path in segments:
  need(0<=offset<=len(data)-len(raw),'complete bounded archive segment')
  for i,value in enumerate(raw,offset):
   if seen[i]:need(data[i]==value,'all independently transferred overlapping bytes equal');overlap+=1
   data[i]=value;seen[i]=1
 need(all(seen) and ident(data)==index['archive'],'every complete archive byte covered with exact whole digest')
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False);archive=out/'complete-originals.tar.xz';archive.write_bytes(data)
 spec=importlib.util.spec_from_file_location('complete_source_and_observation_verification',root/'verify_observations.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 sys.argv=[str(root/'verify_observations.py'),'--archive',str(archive),'--index',str(root/'archive-manifest.json'),'--output',str(out/'independent')]
 need(module.main()==0,'complete restored source-and-observation verification');actual=load(out/'independent/report.json')
 result=dict(status='PASS_WHOLE_GIT_PACKET_ALL_ARCHIVE_BYTES_AND_INDEPENDENT_SIX_SOURCE_REEVALUATION',packet_files=len(files),successful_original_transfer_responses=len(successful),failed_original_transfer_responses=failed,independently_equal_overlapping_bytes=overlap,archive=index['archive'],archive_members=len(index['members']),archive_original_bytes=index['original_bytes'],source_verification=ident((out/'independent/report.json').read_bytes()),new_actual_source_cases=6,independent_negative_prefix_controls=3,native_or_Torch_executed=False,historical_six_classifications_upgraded=False,original_broader_CAS_custody_complete=False,general_classifier_complete=False,whole35_qualified=False,full_pytorch_rewrite_complete=False)
 (out/'verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
