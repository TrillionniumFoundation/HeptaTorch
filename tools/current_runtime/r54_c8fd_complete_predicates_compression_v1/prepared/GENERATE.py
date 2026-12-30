from pathlib import Path
import ast,hashlib,json
ROOT=Path('/workspace/scratch/d5c0a953b5f8/type54-contract-compression-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,b):
 with (ROOT/name).open('xb')as f:f.write(b)
 assert (ROOT/name).read_bytes()==b
 return dict(name=name,**pin(b))
old=Path('/workspace/scratch/d5c0a953b5f8/type54-preloader/ORIGINAL_MATERIALIZER.py').read_bytes()
assert len(old)==4492 and hashlib.sha1(b'blob 4492\0'+old).hexdigest()=='59293b2d919008da6b1e9ae726b21639b3f4b199'
fixed=json.loads((ROOT/'FIXED.json').read_bytes())
body=(ROOT/'BODY.py').read_bytes()
assert body.count(b'__FIXED_LITERAL__')==1
body=body.replace(b'__FIXED_LITERAL__',('json.loads('+json.dumps(json.dumps(fixed,separators=(',',':')))+')').encode())
doc=old.splitlines(keepends=True)[0]
changes=[(doc,b'"""Create-only compression of two fixed complete contract artifacts; no evidence code execution."""\n'),(old[old.index(b'resource.setrlimit'):],body)]
current=old;edits=[]
for a,b in changes:
 assert a!=b and current.count(a)==1
 at=current.index(a);after=current[:at]+b+current[at+len(a):]
 edits.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(current),whole_after=pin(after)))
 current=after
restored=current
for e in reversed(edits):
 at=e['offset'];a=e['before'].encode();b=e['after'].encode()
 assert pin(restored)==e['whole_after'] and restored[at:at+len(b)]==b
 restored=restored[:at]+a+restored[at+len(b):];assert pin(restored)==e['whole_before']
assert restored==old
def functions(raw):
 text=raw.decode();return{n.name:ast.get_source_segment(text,n).encode()for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
a,b=functions(old),functions(current)
assert len(a)==9 and all(b[k]==v for k,v in a.items())
compile(current,'COMPRESS_COMPLETE_CONTRACT.py','exec')
q=dict(schema=fixed['schema'],controller=pin(current),inputs=fixed['inputs'],output=fixed['output'],resource=fixed['resource']);qraw=enc(q)
launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',current.decode()],cwd='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1',env={},stdin=qraw.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,idempotency_key='r54-c8fd-puretype-contract-compress-two-v1')
assert len(qraw)<=16384 and 'cpu_quota'not in launch
inverse=dict(schema='r54.c8fd.puretype-contract-compressor-whole-source-inverse.v1',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(current),whole_utf8=current.decode()),edits=edits,whole_forward_equal=True,whole_reverse_equal=True,preserved_original_functions={k:pin(v)for k,v in a.items()})
rows=[save('ORIGINAL_MATERIALIZER.py',old),save('COMPRESS_COMPLETE_CONTRACT.py',current),save('SOURCE_WHOLE_INVERSE.json',enc(inverse)),save('REQUEST.json',qraw),save('LAUNCH.json',enc(launch))]
report=dict(schema='r54.c8fd.puretype-contract-compressor-local-generation.v1',status='PASS_COMPLETE_SOURCE_DERIVATION_AND_AST_ONLY',files=rows,whole_source_edits=2,preserved_original_functions={k:pin(v)for k,v in a.items()},fixed_input_count=2,total_input_bytes=sum(r['bytes']for r in fixed['inputs']),resource=fixed['resource'],actual_predicates_bytes_read=False,H_process_started=False,actual_compressed_files=None,qualification_changed=False)
save('GENERATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
