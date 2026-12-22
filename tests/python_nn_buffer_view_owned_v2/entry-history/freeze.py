from pathlib import Path
import hashlib,json,tarfile,io,subprocess
public=Path('/var/tmp/HeptaTorch-e822-buffer-view-owned-public-v2')
root=public/'evidence'
def pin(p):
 b=Path(p).read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
files=sorted(p for p in root.rglob('*') if p.is_file())
entries=[{'path':str(p.relative_to(root)),**pin(p)} for p in files]
archive=public/'evidence.tar.xz'
assert not archive.exists()
with tarfile.open(archive,'w:xz',preset=6) as tf:
 for p in files:
  data=p.read_bytes();info=tarfile.TarInfo(str(p.relative_to(root)))
  info.size=len(data);info.mode=0o644;info.uid=info.gid=0;info.mtime=0
  tf.addfile(info,io.BytesIO(data))
variants={}
for name in ['isolated12','current13']:
 q=json.loads((root/'qualification'/name/'report.json').read_text())
 variants[name]={'qualified_root':'qualification/'+name,'products':{k:{f:v[f] for f in ['bytes','sha256']} for k,v in q['products'].items()},'modules':{k:{f:v[f] for f in ['bytes','sha256']} for k,v in q['bindings'].items()}}
index={'schema':'heptatorch.buffer-view-owned.archive-index.v2','archive':pin(archive),'files':entries,'qualified_variants':['qualification/isolated12','qualification/current13'],'variants':variants,'unique_real_oracle_cases':122,'historical_wire_is_hashed_but_excluded_from_qualified_wire_gate':True}
(public/'evidence-index.json').write_text(json.dumps(index,indent=2)+'\n')
print(json.dumps({'archive':index['archive'],'files':len(files),'uncompressed_bytes':sum(x['bytes'] for x in entries)}),flush=True)
cmd=['python3','-I','-S','-B',str(public/'verify.py'),'--output',str(public/'verification.json')]
r=subprocess.run(cmd,capture_output=True,timeout=180)
(public/'verification.stdout').write_bytes(r.stdout);(public/'verification.stderr').write_bytes(r.stderr)
(public/'verification.process.json').write_text(json.dumps({'argv':cmd,'returncode':r.returncode},indent=2)+'\n')
print(json.dumps({'verify_exit':r.returncode}),flush=True)
print(r.stdout.decode());print(r.stderr.decode())
assert r.returncode==0
receipt={'schema':'heptatorch.buffer-view-owned.public-receipt.v2','files':{p.name:pin(p) for p in sorted(public.iterdir()) if p.is_file()},'public_directory':'tests/python_nn_buffer_view_owned_v2','archive_members':len(entries),'archive_uncompressed_bytes':sum(x['bytes'] for x in entries)}
(public/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt),flush=True)
