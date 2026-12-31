from pathlib import Path
import base64,hashlib,json,zlib
w=Path(__file__).resolve().parent/'actual-install'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(n):return json.loads((w/n).read_bytes())
def save(n,b):
 p=w/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
handoff=json.loads(read('H_STREAMS_01.raw.json')['stdout']['text'])
for label,key in [('REPORT','report'),('ZLIB','report_compressed')]:
 a=read('H_'+label+'_BEFORE.raw.json');b=read('H_'+label+'_AFTER.raw.json');assert a==b and a['path']==handoff[key]['path'] and a['size']==handoff[key]['bytes'] and a['sha256']==handoff[key]['sha256']
version=read('H_ZLIB_BEFORE.raw.json');parts=[];offset=0
for p in sorted(w.glob('H_PAGE_*.raw.json')):
 r=json.loads(p.read_bytes());body=base64.b64decode(r['data_base64'],validate=True);assert r['version']==version['version']and r['path']==version['path']and r['size']==version['size']and r['offset']==offset and hashlib.sha256(body).hexdigest()==r['chunk_sha256'];offset+=len(body);assert r['next_offset']==offset and r['eof']==(offset==version['size']);parts.append(body)
zb=b''.join(parts);assert offset==version['size']and pin(zb)=={k:handoff['report_compressed'][k]for k in ['bytes','sha256']}
d=zlib.decompressobj();rb=d.decompress(zb,handoff['report']['bytes']+1);assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(rb)=={k:handoff['report'][k]for k in ['bytes','sha256']};save('REPORT.json.zlib',zb);save('REPORT.json',rb)
small=read('H_SMALL.raw.json');assert small['truncated']is False and len(small['files'])==2
for r in small['files']:
 body=r['text'].encode();assert r['eof']is True and pin(body)==dict(bytes=r['size'],sha256=r['sha256']);save(Path(r['path']).name,body)
h=read('HANDOFF.json');assert pin((w/'HANDOFF.json').read_bytes())=={k:handoff['handoff'][k]for k in ['bytes','sha256']}and h['report']==handoff['report']and h['report_compressed']==handoff['report_compressed'];assert pin((w/'SOURCE_EXECUTION_ARGS.json').read_bytes())=={k:h['source_execution_args'][k]for k in ['bytes','sha256']}
print(json.dumps(dict(status='PASS_ENTIRE_SINGLE_ZLIB_INVERSE_AND_STABLE_REMOTE_VERSIONS',report=pin(rb),compressed=pin(zb),pages=len(parts))))
