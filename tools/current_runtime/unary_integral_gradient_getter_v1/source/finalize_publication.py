import base64,gzip,hashlib,json,os,stat,sys,time
from pathlib import Path
R=Path('/var/tmp/HeptaTorch-unary-integral-getter-compat-v1/publication-v1')
NS='tools/current_runtime/unary_integral_gradient_getter_v1'
P=R/'repository'/NS
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644)
def pin(p):
 s=p.stat();b=p.read_bytes();z=p.stat();fields=lambda x:[x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns]
 assert fields(s)==fields(z) and stat.S_ISREG(s.st_mode)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical=fields(s))
x=json.loads(sys.stdin.read());Q=R/'public-reader-v1'
assert json.loads((Q/'report.json').read_bytes())['status']=='PASS_COMPLETE_RESTORE_AND_SOURCE_REBUILD'
sdk=x['reader_sdk'];parse=lambda v:v.get('structuredContent') or json.loads(next(t['text'] for t in v['content'] if t['type']=='text'))
status=parse(sdk['status']);streams=parse(sdk['read'])
assert status['exit_code']==0 and status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed']
assert streams['stdout']['eof'] and streams['stderr']['eof'] and streams['stderr']['size']==0
put(R/'reader-process-sdk.json',enc(sdk))
selected=[(R/'initial-publication-manifest.json','initial-publication-manifest.json'),(R/'reader-process-sdk.json','H-reader-process-sdk.json')]
for p in sorted(Q.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(Q)
 if rel.parts[0]=='restored' or str(rel)=='complete-originals.tar.xz':continue
 if rel.parts[:2]==('source-rebuild','source') and p.name!='materialization.json':continue
 selected.append((p,str(rel)))
records=[]
for p,name in selected:
 b,m=pin(p);records.append(dict(path=name,source=str(p),content_base64=base64.b64encode(b).decode(),**m))
reuse=json.loads((Q/'source-rebuild/complete-source-byte-reuse.json').read_bytes())
observation=enc(dict(schema='heptatorch.complete-reader-observations.v1',members=records,regenerated_full_source_byte_references=reuse,restored_native_originals_refer_to_complete_custody=True,restored_physical_identity_is_new=True))
compressed=gzip.compress(observation,compresslevel=6,mtime=0)
assert gzip.decompress(compressed)==observation
decoded=json.loads(gzip.decompress(compressed));assert len(decoded['members'])==len(records)
for row in decoded['members']:
 b=base64.b64decode(row['content_base64'],validate=True)
 assert len(b)==row['bytes'] and sha(b)==row['sha256'] and b==Path(row['source']).read_bytes()
put(P/'evidence/public-reader-observations.json.gz.b64',base64.b64encode(compressed))
put(P/'evidence/public-reader-observations-index.json',enc(dict(format='gzip JSON with complete base64 members and explicit source-byte references',encoded_path='public-reader-observations.json.gz.b64',compressed=dict(bytes=len(compressed),sha256=sha(compressed)),decoded=dict(bytes=len(observation),sha256=sha(observation)),members=len(records),source_byte_references=len(reuse),whole_readback=True)))
put(P/'evidence/public-reader-report.json',(Q/'report.json').read_bytes())
put(P/'evidence/initial-publication-manifest.json',(R/'initial-publication-manifest.json').read_bytes())
put(P/'source/finalize_publication.py',Path(__file__).read_bytes())

members=[]
for p in sorted(P.rglob('*')):
 if p.is_file() and p.name!='publication-manifest.json':
  b,m=pin(p);members.append(dict(path=p.relative_to(P).as_posix(),bytes=len(b),sha256=sha(b),git_blob=git(b)))
manifest=enc(dict(schema='heptatorch.publication.manifest.v1',members=members,full_originals=3422,original_bytes=172986610,scope='one composed 31-unit cold build, unchanged226 PASS, ROOT213/219 with six preserved selection failures',source33_qualified=False,original35_qualified=False,default_promoted=False))
assert (P/'publication-manifest.json').read_bytes()==(R/'initial-publication-manifest.json').read_bytes()
(P/'publication-manifest.json').write_bytes(manifest);(P/'publication-manifest.json').chmod(0o644)
rows=[];transport=R/'transport-v1';transport.mkdir()
for i,p in enumerate(sorted(q for q in P.rglob('*') if q.is_file())):
 b,m=pin(p);text=b.decode('utf8');parts=[]
 for j,offset in enumerate(range(0,len(text),48000)):
  chunk=text[offset:offset+48000].encode();assert len(chunk)<=65536
  target=transport/f'{i:04d}-{j:04d}.txt';put(target,chunk);parts.append(dict(path=str(target),bytes=len(chunk),sha256=sha(chunk)))
 if not text:
  target=transport/f'{i:04d}-0000.txt';put(target,b'');parts.append(dict(path=str(target),bytes=0,sha256=sha(b'')))
 rows.append(dict(source=str(p),path=NS+'/'+p.relative_to(P).as_posix(),relative=p.relative_to(P).as_posix(),bytes=len(b),sha256=sha(b),git_blob=git(b),mode='100644',transport=parts,physical=m['physical']))
put(R/'prepared-rows.json',enc(rows));groups=[]
for i,offset in enumerate(range(0,len(rows),12)):
 raw=enc(rows[offset:offset+12]);name=R/'prepared-row-groups'/f'{i:04d}.json';put(name,raw);groups.append(dict(path=str(name),bytes=len(raw),sha256=sha(raw),rows=len(rows[offset:offset+12])))
result=dict(status='PASS_COMPLETE_PUBLICATION_PREPARED',files=len(rows),bytes=sum(r['bytes'] for r in rows),manifest=dict(bytes=len(manifest),sha256=sha(manifest),git_blob=git(manifest)),row_groups=groups,reader_observations=dict(members=len(records),decoded_bytes=len(observation),compressed_bytes=len(compressed)),native_reexecuted=False)
put(R/'prepared-report.json',enc(result));print(json.dumps(result,sort_keys=True))
