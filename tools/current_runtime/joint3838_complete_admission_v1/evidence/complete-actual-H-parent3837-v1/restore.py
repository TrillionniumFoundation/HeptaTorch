"""Restore all eight original parent-J files without replacing physical identity."""
from pathlib import Path,PurePosixPath
import base64,hashlib,json,stat,sys,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 assert len(sys.argv)==3 and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 root,out=map(Path,sys.argv[1:]);index_raw=(root/'index.json').read_bytes();index=json.loads(index_raw)
 assert pin(index_raw)==dict(bytes=3242,sha256='be303c951273056e122e9b069a0b69ed387970d3262b79b48a318a974e976417')
 encoded=(root/'complete-originals.json.gz.b64').read_bytes();assert encoded.endswith(b'\n') and encoded.count(b'\n')==1
 compressed=base64.b64decode(encoded[:-1],validate=True)
 assert pin(compressed)==index['archive']==dict(bytes=409117,sha256='ae4bbeece59bed43fcd5ee2c8ea7e6c2bdcea0e784f46c0af76d8eae153d916a')
 d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(compressed)+d.flush()
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['decoded']
 a=json.loads(raw);assert a['missing']==index['missing']==[] and len(a['files'])==len(index['files'])==8 and a['original_root']==index['original_root']
 out.mkdir(parents=True,exist_ok=False);seen=set();total=0
 for r,e in zip(a['files'],index['files']):
  assert {k:v for k,v in r.items()if k!='data_base64'}==e
  name=r['path'];p=PurePosixPath(name);assert not p.is_absolute() and '..'not in p.parts and name not in seen
  seen.add(name);b=base64.b64decode(r['data_base64'],validate=True);assert pin(b)=={k:r[k]for k in('bytes','sha256')}and r['mode']==0o644
  target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:f.write(b)
  target.chmod(0o644);assert target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==r['mode'];total+=len(b)
 assert total==index['original_bytes']==1880213
 jr_raw=(out/'admission.json').read_bytes();jr=json.loads(jr_raw)
 assert pin(jr_raw)==dict(bytes=1873721,sha256='128f461d05b34b3d9b3c67a548b2c69852044974b9f842e148d8244e3e543a74')
 assert jr['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION' and jr['audit']==dict(process_attempts=0,Torch_import_attempts=0)
 assert jr['units']==31 and jr['products_per_side']==66 and jr['processes']==64 and jr['external_call_sites']==31560
 assert (out/'control/runner.json').read_bytes()==(out/'control/terminal.json').read_bytes() and (out/'control/runner.stderr').read_bytes()==b''
 term=json.loads((out/'control/terminal.json').read_bytes());request=json.loads((out/'control/request-intent.json').read_bytes())
 report=dict(status='PASS_FULL_EIGHT_ORIGINAL_PARENT_J_FILES_RESTORED',archive=pin(compressed),decoded=pin(raw),admission=pin(jr_raw),files=8,original_bytes=total,units=31,products_per_side=66,processes=64,external_call_sites=31560,audit=jr['audit'],native=jr['native'],original_terminal=term,original_request=request,physical_identity_not_transferred=True,producer_executed=False,native_executed=False,Torch_executed=False)
 b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
 with(root/'restore-report.json').open('xb')as f:f.write(b)
 (root/'restore-report.json').chmod(0o644)
 print(json.dumps(dict(status=report['status'],report=pin(b),files=8,original_bytes=total,original_terminal=term,original_request=request),sort_keys=True))
if __name__=='__main__':main()
