import difflib,gzip,hashlib,json,os,resource,sys,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,v):
 p=Path(p);need(p.is_file()and not p.is_symlink(),'regular exact input');b=p.read_bytes()
 need(pin(b)=={k:v[k]for k in('bytes','sha256')},'whole original input '+str(p));return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback');return dict(path=str(p),**pin(b))
q=json.loads(sys.stdin.buffer.read());start=time.monotonic();cpu=time.process_time()
out=Path(q['diagnostic_output']);need(not out.exists(),'fresh diagnostic');out.mkdir()
source=q['original_request'];base=Path(source['base_candidate']);index_raw=read(source['base_index']['path'],source['base_index']);index=json.loads(index_raw)
need(pin(index_raw)==dict(bytes=22935,sha256='2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e'),'fixed2c09')
before={n:read(base/n,v)for n,v in index['files'].items()};need(len(before)==110,'all110')
B=types.ModuleType('original_builder');B.__file__=str(base/'source82/tools/current_runtime/build.py')
need(pin(before['source82/tools/current_runtime/build.py'])==dict(bytes=18797,sha256='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),'original builder')
exec(compile(before['source82/tools/current_runtime/build.py'],B.__file__,'exec'),B.__dict__)
c=source['composer'];cr=c['text'].encode();need(pin(cr)==dict(bytes=18007,sha256='7427830c29584c67b1777fbe84938f3bdd21a68c76c6c1fc83e0b8ee2403aa5d'),'original compose')
C=types.ModuleType('original_composer');C.__file__=str(out/'frozen-controls/compose.py');exec(compile(cr,C.__file__,'exec'),C.__dict__)
C.tree(base,before);after,*unused=C.compose(B,before,dict(native_functions={},owner_moves={},client_files={}))
deltas=[]
for n,a in before.items():
 z=after[n]
 if a==z:continue
 row=dict(name=n,before=dict(path=str(base/n),**pin(a)),after=put(out/'canonical-changes'/n,z))
 if n.endswith('.hepta'):
  unit=n!=C.RUNTIME;pa=B.parse_source(a,unit=unit);pz=B.parse_source(z,unit=unit)
  first_a=next(iter(pa['definitions'].values()));first_z=next(iter(pz['definitions'].values()))
  ap=a[:a.index(first_a)];zp=z[:z.index(first_z)]
  row.update(kind='hia',complete_definition_population_equal=pa['definitions']==pz['definitions'],
   complete_ABIs_equal=pa['signatures']==pz['signatures'],complete_calls_equal=pa['calls']==pz['calls'],
   full_before_declaration_prefix=dict(**pin(ap),text=ap.decode()),
   full_after_declaration_prefix=dict(**pin(zp),text=zp.decode()),
   all_function_bytes_equal={fn:pin(body)==pin(pz['definitions'].get(fn,b''))for fn,body in pa['definitions'].items()},
   full_prefix_unified_diff=''.join(difflib.unified_diff(ap.decode().splitlines(True),zp.decode().splitlines(True))))
 else:
  row.update(kind='json'if n.endswith('.json')else'other',
   full_before=dict(**pin(a),text=a.decode()),full_after=dict(**pin(z),text=z.decode()),
   parsed_json_equal=json.loads(a)==json.loads(z)if n.endswith('.json')else None)
 deltas.append(row)
for n,raw in before.items():need(read(base/n,index['files'][n])==raw,'all110 stable final')
need(read(source['base_index']['path'],source['base_index'])==index_raw,'stable original index');C.tree(base,before)
report=dict(schema='r54.module80.original-empty-compose-differences.v1',status='PASS_COMPLETE_READONLY_DIAGNOSTIC',
 source_index=source['base_index'],original_files=110,changed_file_count=len(deltas),changes=deltas,
 all110_original_inputs_equal=True,compiler_executed=False,native_executed=False,
 source_candidate_qualified=False,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,
 maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
row=put(out/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=row,changed_files=[x['name']for x in deltas]),sort_keys=True),flush=True)
