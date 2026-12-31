"""Verify complete genuine prelaunch output, transport, and every strict read row."""
import base64,hashlib,json,pathlib,zlib
ROOT=pathlib.Path(__file__).resolve().parent
A=ROOT/'actual-binding'
D=pathlib.Path('/tmp/heptatorch-source147-query-context-repair-v6/derived-values')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(name):return json.loads((A/name).read_bytes())
def main():
 before=read('H_COMPRESSED_BEFORE.raw.json');assert before==read('H_COMPRESSED_AFTER.raw.json')
 chunks=[];offset=0
 for p in sorted(A.glob('H_PAGE_*.raw.json')):
  j=json.loads(p.read_bytes());b=base64.b64decode(j['data_base64'],validate=True)
  assert j['path']==before['path']and j['version']==before['version']and j['size']==before['size']and j['offset']==offset
  assert j['chunk_sha256']==pin(b)['sha256'];offset+=len(b);assert j['next_offset']==offset and j['eof']==(offset==before['size']);chunks.append(b)
 zb=b''.join(chunks);assert zb==(A/'REPORT.json.zlib').read_bytes()and pin(zb)==dict(bytes=124557,sha256='dc6b58b542433cf1a59022e3b79a7796889e0d729d2d0dee7ed2ccb2cb890248')
 assert len(zb)==before['size']and pin(zb)['sha256']==before['sha256']
 d=zlib.decompressobj();rb=d.decompress(zb,1347519)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and rb==(A/'REPORT.json').read_bytes()
 assert pin(rb)==dict(bytes=1347518,sha256='73486d15ecfa89197fdb08ed80daf97df3844fef59deedfab3576c24a95852a5')
 r=json.loads(rb);assert r['schema']=='heptatorch.complete-original-source-prelaunch-binding.v6'and r['status']=='PASS_COMPLETE_ORIGINAL_BINDING_AND_ABSENT_UNIT'
 assert r['strict_read_count']==len(r['all_strict_reads'])==1902 and r['closed_original_controls']==445 and r['current_reader_rows']==1374
 for k in ['all27_stage_members_rechecked','entire_original_bind_inputs_called','entire_original_load_inputs_called','entire_original_bind_ai_io_called']:assert r[k]is True
 for k in ['source_process_started','model_executed','compiler_executed','native_executed']:assert r[k]is False
 assert r['full_SOURCE_admission']is None
 for row in r['all_strict_reads']:
  assert set(row)=={'path','expected','actual','whole_original_reader_called'}and row['whole_original_reader_called']is True
  assert pathlib.Path(row['path']).is_absolute()and set(row['actual'])=={'bytes','sha256'}and row['actual']['bytes']>=0
  if row['expected']is not None:assert row['actual']=={k:row['expected'][k]for k in ['bytes','sha256']}
 manifest_raw=(D/'stage/CONTROL_MANIFEST.json').read_bytes();manifest=json.loads(manifest_raw)
 assert r['manifest']==pin(manifest_raw)and r['controls']==manifest['files']and len(r['controls'])==26
 assert r['source_launch']==json.loads((D/'stage/RUN_SOURCE_INPUTS.json').read_bytes())
 assert r['unit']==r['source_launch']['stage']['unit']=='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service'
 assert r['unit_before']['exit_code']in(0,1,4)and 'LoadState=not-found'in r['unit_before']['stdout']and 'MainPID=0'in r['unit_before']['stdout']
 start,status,streams=read('H_START.raw.json'),read('H_STATUS_01.raw.json'),read('H_STREAMS_01.raw.json')
 assert start['job']['id']==status['job_id']==streams['job_id']=='1a2cb716214-13a23-307c'
 launch=json.loads((ROOT/'prepared/BINDING_LAUNCH.json').read_bytes())
 assert all(start['job'][k]==launch[k]for k in ['args','cwd','executable','host','idempotency_key'])and start['launch']['ok']is True and start['reused']is False
 assert status['state']=='succeeded'and status['exit_code']==0 and status['timed_out']is False and status['cancelled']is False
 for k in ['output_complete','output_durable','terminal_publication_confirmed']:assert status[k]is True
 for name,size in [('stdout',635),('stderr',0)]:
  x=streams[name];assert x['offset']==0 and x['size']==x['next_offset']==size and x['eof']is True and bytes.fromhex(x['bytes_hex'])==x['text'].encode()
  assert status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None
 printed=json.loads(streams['stdout']['text']);assert printed==dict(status=r['status'],report=dict(path=before['path'][:-5],**pin(rb)),compressed=dict(path=before['path'],**pin(zb)),strict_read_count=1902,source_process_started=False)
 assert 0<r['cpu_ns']<15_000_000_000 and 0<r['elapsed_ns']<30_000_000_000
 original_info=json.loads((ROOT/'actual-install/H_FULL_REPORT_INFO.raw.json').read_bytes());original=(ROOT/'actual-install/REPORT.json').read_bytes()
 assert original_info['size']==len(original)and original_info['sha256']==pin(original)['sha256']
 result=dict(schema='heptatorch.complete-actual-original-binding-review.v6',status='PASS_COMPLETE_ACTUAL_BINDING_AND_DURABLE_TERMINAL',strict_reads=1902,closed_original_controls=445,current_reader_rows=1374,stage_files=27,source_process_started=False,full_SOURCE_admission=None,report=pin(rb),compressed=pin(zb),job_id=status['job_id'],all_terminal_stream_bytes_verified=True,all_original_complete_bind_functions_executed=True,source_launch_and_control_manifest_equal_frozen_complete_inputs=True)
 (A/'COMPLETE_BINDING_TERMINAL_REVIEW.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
