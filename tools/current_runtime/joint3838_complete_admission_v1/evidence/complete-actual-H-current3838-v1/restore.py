"""Verify and restore every original current3838 J record, preserving raw JSON bytes."""
from pathlib import Path,PurePosixPath
import base64,hashlib,json,stat,sys,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 assert len(sys.argv)==3 and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 root,out=map(Path,sys.argv[1:]);index_raw=(root/'index.json').read_bytes();index=json.loads(index_raw)
 assert pin(index_raw)==dict(bytes=3239,sha256='f4ef7c902cf170ea27e3580ddbe48096aba6d80ca51bfa27c0b16d385de4ea26')
 encoded=(root/'complete-originals.json.gz.b64').read_bytes();assert encoded.endswith(b'\n')and encoded.count(b'\n')==1
 compressed=base64.b64decode(encoded[:-1],validate=True)
 assert pin(compressed)==index['archive']==dict(bytes=690049,sha256='c1ce3fae50a4d164bd60e1d32f5c3bf090b636eff7901833b59b8b279e30e6fa')
 d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(compressed)+d.flush()
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['decoded']==dict(bytes=4345085,sha256='beaf6db9eeb2faa51ecd59cef9ee4a3136b7cc63a653242eef421027e2e1e7d2')
 a=json.loads(raw);assert a['missing']==index['missing']==[] and len(a['files'])==len(index['files'])==8 and a['original_root']==index['original_root']
 out.mkdir(parents=True,exist_ok=False);seen=set();total=0
 for row,e in zip(a['files'],index['files']):
  assert {k:v for k,v in row.items()if k!='data_base64'}==e
  name=row['path'];p=PurePosixPath(name);assert not p.is_absolute()and '..'not in p.parts and name not in seen
  seen.add(name);body=base64.b64decode(row['data_base64'],validate=True);assert pin(body)=={k:row[k]for k in('bytes','sha256')}and row['mode']==0o644
  target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:f.write(body)
  target.chmod(0o644);assert target.read_bytes()==body and stat.S_IMODE(target.stat().st_mode)==row['mode'];total+=len(body)
 assert total==index['original_bytes']==3256445
 jr_raw=(out/'admission.json').read_bytes();jr=json.loads(jr_raw)
 assert pin(jr_raw)==dict(bytes=3249894,sha256='58814b0b77d3fc0de6f78347e5dde1572c70c2fcfe540ee420ff1898461e826f')
 assert jr['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and jr['audit']==dict(process_attempts=0,Torch_import_attempts=0)
 assert jr['units']==31 and jr['products_per_side']==66 and jr['processes']==64 and jr['external_call_sites']==31568 and jr['original_global_patch_capacity']==32768 and len(jr['inputs'])==1981
 assert jr['native']==dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
 assert jr['source']==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
 assert jr['all_actual_modes_and_executable_bits_verified']and jr['all_inputs_whole_bytes_and_identity_rechecked']
 assert not any(jr[k]for k in('original14_qualified','original35_qualified','full_PyTorch_rewrite_complete'))
 term_raw=(out/'control/terminal.json').read_bytes();assert term_raw==(out/'control/runner.json').read_bytes()
 term=json.loads(term_raw);request=json.loads((out/'control/request-intent.json').read_bytes())
 assert term['started']and term['exit_code']==0 and term['timeout_seconds']==request['timeout_seconds']==1200 and term['stdout_EOF']and term['stderr_EOF']and term['stderr_bytes']==0
 assert not any(term.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 for stream in ('stdout','stderr'):
  b=(out/('control/runner.'+stream)).read_bytes();assert len(b)==term[stream+'_bytes']and hashlib.sha256(b).hexdigest()==term[stream+'_sha256']
 report=dict(status='PASS_FULL_EIGHT_ORIGINAL_CURRENT3838_J_FILES_RESTORED',archive=pin(compressed),decoded=pin(raw),admission=pin(jr_raw),files=8,original_bytes=total,units=31,products_per_side=66,processes=64,external_call_sites=31568,global_patch_capacity=32768,inputs=1981,audit=jr['audit'],native=jr['native'],source=jr['source'],original_terminal=term,original_request=request,physical_identity_not_transferred=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False,original14_qualified=False)
 b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
 with(root/'restore-report.json').open('xb')as f:f.write(b)
 (root/'restore-report.json').chmod(0o644)
 print(json.dumps(dict(status=report['status'],report=pin(b),files=8,original_bytes=total,inputs=1981,admission=pin(jr_raw),original_terminal=term,report_top_keys=list(jr)),sort_keys=True))
if __name__=='__main__':main()
