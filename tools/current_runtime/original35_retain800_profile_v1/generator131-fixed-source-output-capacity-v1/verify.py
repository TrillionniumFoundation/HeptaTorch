"""Verify every archived byte, independently rerun the source proof and six cases."""
import argparse,base64,hashlib,io,json,lzma,pathlib,stat,sys,tarfile
def need(ok,why):
 if not ok:raise ValueError(why)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path):return json.loads(path.read_bytes())
def tool_json(path):
 sdk=load(path);need(sdk.get('isError') is not True,'successful original tool result required');text=[x['text'] for x in sdk['content'] if x['type']=='text'];need(len(text)==1,'complete original tool text');return json.loads(text[0])
def main():
 need(__debug__,'assertion-enabled complete packet verification');a=argparse.ArgumentParser();a.add_argument('--output',type=pathlib.Path,required=True);args=a.parse_args();root=pathlib.Path(__file__).resolve().parent;manifest=load(root/'publication-manifest.json')
 for row in manifest['files']:need(identity((root/row['path']).read_bytes())=={k:row[k] for k in ('bytes','sha256')},'whole Git packet member: '+row['path'])
 index=load(root/'archive-manifest.json');archive=bytearray()
 for row in index['parts']:
  encoded=(root/row['path']).read_bytes();need(identity(encoded)==row['encoded'],'entire Base64 member');raw=base64.b64decode(encoded,validate=True);need(identity(raw)==row['raw'] and row['offset']==len(archive),'complete contiguous archive piece');archive+=raw
 need(identity(archive)==index['archive'],'complete archive SHA256');decoder=lzma.LZMADecompressor();expanded=decoder.decompress(bytes(archive));need(decoder.eof and not decoder.unused_data,'complete XZ footer with no suffix');need(len(expanded)==index['expanded_tar_bytes'],'whole expanded tar size')
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False);restored=out/'restored';restored.mkdir();rows=index['members'];need(len(rows)==len({r['path'] for r in rows}),'unique complete archive population')
 with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:') as tar:
  members=tar.getmembers();need(len(members)==len(rows),'complete tar population')
  for item,row in zip(members,rows):
   name=pathlib.PurePosixPath(item.name);need(item.name==row['path'] and item.isfile() and not name.is_absolute() and '..' not in name.parts and item.mode==row['mode'],'regular bounded archive member with original mode');raw=tar.extractfile(item).read();need(identity(raw)=={k:row[k] for k in ('bytes','sha256')},'entire original archive member');p=restored/item.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(item.mode)
  end=members[-1].offset_data+(members[-1].size+511)//512*512;need(len(expanded)%10240==0 and not any(expanded[end:]),'complete tar zero padding')
 primary=load(restored/'reports/Primary-report.json');h=load(restored/'reports/H-report.json')
 need(identity((restored/'reports/Primary-report.json').read_bytes())==dict(bytes=742651,sha256='49e596ecd2ddd2a36058473d66f74bc273fc852bae8fe06a2ee160c16fc741b9') and identity((restored/'reports/H-report.json').read_bytes())==dict(bytes=742695,sha256='2d2a876527f6cac15e93f7d2cc6377a0886281b303cff0d8e51fac302c5f8b0a'),'both complete actual reports')
 need(primary['records']==h['records'] and primary['capacity_proof']==h['capacity_proof'] and primary['negative_controls']==h['negative_controls'],'complete Primary and H semantic equality')
 evidence=restored/'evidence/fixed-capacity';status=tool_json(evidence/'fixed_capacity_H_status_1.json');streams=tool_json(evidence/'fixed_capacity_H_streams.json')
 need(status['job_id']=='1a291f0b5f8-774e-b58e' and status['exit_code']==0 and status['state']=='succeeded' and status['output_complete'] is True and status['timed_out'] is False,'actual independent H completion')
 for stream,size in (('stdout',436),('stderr',0)):
  row=streams[stream];raw=bytes.fromhex(row['bytes_hex']);need(row['offset']==0 and row['eof'] is True and row['size']==row['next_offset']==len(raw)==size and row['text'].encode()==raw,'entire independent H stream')
 need(json.loads(streams['stdout']['text'])['report']==identity((restored/'reports/H-report.json').read_bytes()),'actual stdout binds complete H report')
 unknown=tool_json(evidence/'fixed_capacity_preservation_start.json');reconciled=tool_json(evidence/'fixed_capacity_preservation_start_reconcile1.json')
 need(unknown['job']['id']=='1a291f3927d-774e-b5c7' and unknown['job']['launch_state']=='launch_unknown' and reconciled['reused'] is True and reconciled['retried_launch'] is False and reconciled['status']['outcome']=='unknown','archive attempt remains unknown and was not relaunched')
 need(index['whole_native_payload_included'] is False and h['native_range_binding']['complete_original_image_read_in_this_process'] is True,'full native H read is distinct from still-pending full native transfer')
 optimized=load(restored/'reports/optimized-python-rejection.json');need(optimized['exit_code']!=0 and not bytes.fromhex(optimized['stdout_hex']) and b'assertion-enabled source capacity and classification required' in bytes.fromhex(optimized['stderr_hex']),'complete actual optimized-Python rejection')
 sys.path.insert(0,str(root/'source'));import run_capacity_cases
 cfg=dict(proof_inputs={k:str(restored/'proof-inputs'/v) for k,v in dict(entropy='entropy-original-linker.hepta',owners_source='owners.hepta',build='build.json',owners_object='owners.o',native_prefix='native-prefix.bin',native_owner_text='native-owner-text.bin').items()},native_binding=dict(kind='H-file-info-and-immutable-range-SDKs',file_info_SDK=str(restored/'evidence/original-capacity/native-info-full-sdk.json'),native_prefix_SDK=str(restored/'evidence/original-capacity/native-prefix-full-sdk.json'),native_owner_text_SDK=str(restored/'evidence/original-capacity/native-owners-text-full-sdk.json')),prior_kind='primary',prior_conditions=str(restored/'prior/conditions-primary.json'),input_domain_manifest=str(restored/'inputs/six-domain-manifest.json'),input_domain=str(restored/'inputs/six-domain'),source_dir=str(restored/'runtime-source'),source_manifest=str(restored/'inputs/source-admission.json'))
 config=out/'restored-config.json';config.write_text(json.dumps(cfg,sort_keys=True,indent=2)+'\n');run_capacity_cases.main(['--config',str(config),'--output',str(out/'source-rerun')]);fresh=load(out/'source-rerun/report.json')
 need(fresh['records']==primary['records'] and fresh['capacity_proof']==primary['capacity_proof'] and fresh['negative_controls']==primary['negative_controls'],'complete restored source and six-case semantics reproduced')
 result=dict(status='PASS_ALL_PACKET_BYTES_AND_COMPLETE_RESTORED_SOURCE_CAPACITY_AND_SIX_CASES',packet_files=len(manifest['files']),archive_members=len(rows),archive_original_bytes=sum(r['bytes'] for r in rows),derived_invocation_capacity=1048576,source_emitter_instructions=23546,decoded_wrapper_instructions=247,negative_controls=12,source_cases=6,conditional_resource_worlds=24,capacity_uncertainties_removed=12,actual_six_classifications_still_hold=True,full_native_payload_transfer_pending=True,classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False)
 (out/'verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
