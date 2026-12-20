"""Verify the exact small source package; full physical custody is separate."""
import argparse,base64,hashlib,json
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--basis-source',type=Path);a=p.parse_args()
 root=Path(__file__).resolve().parent;m=json.loads((root/'source-publication-manifest.json').read_text())
 for row in m['files']:
  relative=Path(row['path']);assert not relative.is_absolute() and '..' not in relative.parts
  raw=(root/relative).read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
  assert hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest()==row['git_blob']
 for row in json.loads((root/'binary-originals.json').read_text())['files']:
  raw=base64.b64decode((root/row['encoded_path']).read_bytes(),validate=False)
  assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
 delta=json.loads((root/'source/delta/source-change.json').read_text())
 assert len(delta['changes'])==11 and delta['added_functions']==4
 proof=json.loads((root/'evidence/static-v4/materialization.json').read_text())
 assert proof['status']=='PASS_COMPLETE_SOURCE_CHECK_ONLY'
 assert proof['complete_source_inverse'] and proof['complete_unit_inverses'] and proof['all_inputs_unchanged']
 assert proof['external_calls']==32482
 build=json.loads((root/'evidence/native-v4/build.json').read_text())
 assert build['status']=='PASS_NATIVE_BUILD_ONLY' and not build['objects_reused']
 assert len(build['processes'])==32
 assert all(x['exit_code']==0 and x['stdout_EOF'] and x['stderr_EOF'] for x in build['processes'])
 assert build['source_sha256']==proof['source_sha256']==delta['result_source_sha256']
 assert build['native_sha256']=='4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef'
 scope=json.loads((root/'evidence/scope.json').read_text())
 assert scope['complete_authoritative_status']['exit_code']==0
 assert not scope['source33_qualified'] and not scope['default_qualified']
 assert not scope['full_native_originals_transferred']
 reconstructed=False
 if a.basis_source:
  original=a.basis_source.read_bytes();assert sha(original)==delta['basis_source_sha256'];result=original;pairs=[]
  for row in delta['changes']:
   old=(root/'source/delta'/row['before']['path']).read_bytes();new=(root/'source/delta'/row['after']['path']).read_bytes()
   assert result.count(old)==1;result=result.replace(old,new);pairs.append((old,new))
  added=[(root/'source/delta'/row['path']).read_bytes() for row in delta['additions']];result+=b''.join(added)
  assert sha(result)==delta['result_source_sha256']
  for body in reversed(added):
   assert result.count(body)==1;result=result.replace(body,b'')
  for old,new in reversed(pairs):
   assert result.count(new)==1;result=result.replace(new,old)
  assert result==original;reconstructed=True
 print(json.dumps(dict(status='PASS_SMALL_SOURCE_PACKAGE',files=len(m['files']),complete_source_inverse_recomputed=reconstructed,native_execution_repeated=False,full_physical_custody_transferred=False),sort_keys=True))
if __name__=='__main__':main()
