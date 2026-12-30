"""Verify all transport parts and original UTF-8 bytes, without parsing large JSON."""
import base64,hashlib,json,pathlib,resource,signal,time,zlib
R=pathlib.Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(30,30));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
rows=parse((R/'LARGE_ARTIFACT_INDEX.json').read_bytes());completed=[];started=time.monotonic();cpu=time.process_time()
expected={
 'installation-transport/LAUNCH_WHOLE_INVERSE.json':(9291970,'fdc95b27a300ee81b7c1a5f84407959c07d8ff3954749eddc308b2125ed8a699'),
 'installation/LAUNCH.json':(2049705,'73a2fdfc941c3eb1929188754ff5c108d2bb4c9799ffa627a45f65cf060c1869'),
 'installation/BUNDLE.json':(1711159,'5c9588771dcda1790d76eb602a18a476c04047806f6c3ac1627b1d6f14329711')}
assert len(rows)==3 and {x['name']for x in rows}==set(expected)
for row in rows:
 limit,digest=expected[row['name']];assert row['decoded']==dict(bytes=limit,sha256=digest)
 packed=bytearray();parts=[]
 for i,r in enumerate(row['parts']):
  raw=(R/r['name']).read_bytes();assert pin(raw)=={k:r[k]for k in('bytes','sha256')};p=parse(raw)
  assert p['schema']=='r54.smallint-machine.exact-artifact-zlib-part.v1'and p['original_name']==row['name']and p['compression']=='zlib'
  assert p['complete_compressed']==row['compressed']and p['complete_decoded']==row['decoded']and p['part_index']==i and p['offset']==len(packed)
  b=base64.b64decode(p['base64'],validate=True);assert len(b)==p['length']and pin(b)==p['part'];packed.extend(b);parts.append(dict(index=i,offset=p['offset'],**pin(b),envelope=pin(raw)))
 assert pin(packed)==row['compressed']
 stream=zlib.decompressobj();decoded=stream.decompress(packed,limit+1)
 assert len(decoded)<=limit and stream.eof and not stream.unused_data and not stream.unconsumed_tail
 decoded+=stream.flush();assert pin(decoded)==row['decoded'];decoded.decode('utf-8','strict')
 assert decoded==(R/row['name']).read_bytes()
 completed.append(dict(name=row['name'],compressed=pin(packed),decoded=pin(decoded),parts=parts,single_complete_zlib=True,strict_UTF8=True,whole_original_bytes_equal=True,large_JSON_tree_parsed=False))
 del packed,decoded
report=dict(schema='r54.smallint-machine.exact-artifact-whole-local-verification.v1',status='PASS_ALL3_ARTIFACTS12_PARTS_EXACT_ORIGINAL_BYTES',artifacts=completed,artifact_count=3,part_count=sum(len(x['parts'])for x in completed),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_started=False,machine_executed=False)
b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with(R/'ARCHIVE_LOCAL_VERIFICATION.json').open('xb')as f:f.write(b)
signal.alarm(0);print(json.dumps(dict(status=report['status'],report=pin(b),artifact_count=3,part_count=12),sort_keys=True))
