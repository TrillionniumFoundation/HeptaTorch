import base64,hashlib,json,lzma,pathlib,zlib
root=pathlib.Path('/tmp/heptatorch-root-copy-review-v1')
inputs=json.loads((root/'INPUTS.json').read_bytes())['files']
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
rows=[]
for name, text in inputs.items():
 if not name.startswith('envelopes/'):continue
 e=json.loads(text);packed=base64.b64decode(e['data_base64'],validate=True)
 assert pin(packed)==e['compressed']
 z=zlib.decompressobj();raw=z.decompress(packed,e['original']['bytes']+1)
 assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==e['original']
 (root/e['name']).write_bytes(raw)
 if e['name'].endswith('.json'):
  d=json.loads(raw)
  rows.append(dict(name=e['name'],pin=pin(raw),keys=list(d)[:16] if isinstance(d,dict) else [],count=len(d),rows=len(d.get('rows',[])) if isinstance(d,dict) else None))
 else:rows.append(dict(name=e['name'],pin=pin(raw)))
expected={'018':('d962c744ac083017f511696c00dabf7082a364b6','06bf18ca2026b254fffba812beb932336c1f0a5f550d54dfbdec51ae8d83d518'), '050':('0025079e267f5371dacf850a58610638156ce1c0','10135503d7bf0ab112ef9fc17a5b5c44295a0d5d1944933264ad9b3420721233'), '058':('fff91851f87b8d44bd281147a7948bc4b7a00d8d','fccc24e106ad4987bf036454f7f777c4d81fb6b6b8d9781c64dd497041add6a4')}
for case,(git,sha) in expected.items():
 raw_mcp=inputs['actual-snapshots/'+case+'/OWNER_XZ_MCP.raw.json'].encode()
 assert hashlib.sha1(b'blob '+str(len(raw_mcp)).encode()+b'\0'+raw_mcp).hexdigest()==git
 m=json.loads(raw_mcp);p=base64.b64decode(m['data_base64'],validate=True)
 assert len(p)==m['size']==m['next_offset'] and m['offset']==0 and m['eof'] and hashlib.sha256(p).hexdigest()==m['chunk_sha256']
 z=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=64<<20);b=z.decompress(p,max_length=436881)
 assert z.eof and not z.unused_data and len(b)==436880 and hashlib.sha256(b).hexdigest()==sha
 (root/('OWNER_'+case+'.raw')).write_bytes(b)
print(json.dumps({'status':'PASS_ALL10_COMPLETE_ENVELOPES_AND3_ORIGINAL_OWNERS','records':rows},sort_keys=True))
