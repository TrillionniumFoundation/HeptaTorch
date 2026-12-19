from pathlib import Path,PurePosixPath
import hashlib,json,lzma,tarfile,io
p=Path('/run/heptatorch-f64-leafview-3790-parent-recovery-v3')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
packed=b''.join(x.read_bytes() for x in sorted(p.glob('*.xzpart')))
assert pin(packed)==dict(bytes=14604788,sha256='a6dc27a992d92104d074acfb9dc8a01b7606a2f17358f5f37d5f3992e4bbf489')
d=lzma.LZMADecompressor();raw=d.decompress(packed);assert d.eof and not d.unused_data
assert pin(raw)==dict(bytes=211169280,sha256='d188aefa860fbc8ad735567a612e7fb959f843291bce131ab18982913720c3a1')
selected=None
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
 ms=t.getmembers();ns=[m.name for m in ms];assert len(ns)==len(set(ns))==594
 manifest=json.loads(t.extractfile('archive-manifest.json').read());rows={r['path']:r for r in manifest['files']};assert set(ns)==set(rows)|{'archive-manifest.json'} and len(rows)==593
 for m in ms:
  q=PurePosixPath(m.name);assert m.isfile() and not q.is_absolute() and '..' not in q.parts and str(q)==m.name
  b=t.extractfile(m).read()
  if m.name in rows:
   r=rows[m.name];assert pin(b)=={k:r[k] for k in ('bytes','sha256')} and m.mode==r['mode']
  if m.name=='fixed-build-inputs/source3786/aggregate.hepta':selected=b
assert pin(selected)==dict(bytes=12243123,sha256='6b017e067262d460fd415c6475ba78f9ee10a88cfcbc3155277f2595001c3887')
out=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2/fixed-inputs');out.mkdir(exist_ok=False)
f=out/'source3786.hepta';f.write_bytes(selected);f.chmod(0o644)
report=dict(status='PASS_COMPLETE_PUBLISHED_ARCHIVE_AND_SELECTED_PARENT',immutable_ref='ecf27ac08af7b10a22d6805db42b87c7c9f2e4b1',archive=pin(packed),tar=pin(raw),members=594,files=593,all_member_sha_modes=True,selected=str(f),source=pin(selected),native_executed=False)
(p/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,sort_keys=True))
