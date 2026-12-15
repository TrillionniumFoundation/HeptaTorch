import ast,hashlib,json
from pathlib import Path
root=Path('/tmp/heptatorch-f64-evidence-tools-v1')
p=root/'archive_complete.py'
raw=p.read_bytes()
if len(raw)==14241 and raw.endswith(b'\n\n'):p.write_bytes(raw[:-1])
sources={}
for name in ('archive_complete.py','publish_complete.py','readback_complete.py','verify_archive.py'):
 raw=(root/name).read_bytes();ast.parse(raw,filename=str(root/name))
 sources[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),AST_valid=True)
edits=json.loads((root/'explicit-source-inverses.json').read_bytes())
proof={}
for label,current,original in (('publisher','publish_complete.py','original_publisher.py'),('remote','readback_complete.py','original_remote_reader.py')):
 raw=(root/current).read_bytes();inverse=raw.decode()
 for edit in reversed(edits[label]):
  at=edit['at'];before=edit['before'];after=edit['after']
  assert inverse[at:at+len(after)]==after
  inverse=inverse[:at]+before+inverse[at+len(after):]
 prior=(root/original).read_bytes()
 assert inverse.encode()==prior
 proof[label]=dict(whole_source_inverse_exact=True,explicit_edit_count=len(edits[label]),current_sha256=hashlib.sha256(raw).hexdigest(),original_sha256=hashlib.sha256(prior).hexdigest())
report=dict(status='PASS_SOURCE_AST_AND_EXPLICIT_TRANSPORT_INVERSES',native_executed=False,archive_executed=False,publish_executed=False,remote_readback_executed=False,sources=sources,inverses=proof)
(root/'source-validation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
