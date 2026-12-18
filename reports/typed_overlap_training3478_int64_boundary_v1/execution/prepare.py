import ast,gzip,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
B=R/'basis'
O=R/'repository/tests/typed_overlap_training3478_int64_boundary_v1'
P=Path('/workspace/scratch/c10d27f434b9/portable3478-int64-argument-v2/publication')
S=P/'tools/current_runtime/typed_overlap_training3478_int64_argument_v1'
A=P/'reports/typed_overlap_training3478_int64_argument_v1'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole new file '+n);return pin(b)
original=(B/'worker.py').read_bytes()
need(pin(original)==dict(bytes=4621,sha256='21ca41fdb0db6ce4e7b0f31e25f5e94c448d43255b992a962e524d6deba08cb9'),'whole original worker')
lockraw=(B/'package.json').read_bytes()
need(pin(lockraw)==dict(bytes=1409,sha256='04272da093e5ab2b8b3dec1f90df4bec9495536259426298d356cfe308771520'),'whole original lock')
old=json.loads(lockraw);current=original;edits=[]
def edit(a,b):
 global current
 a,b=a.encode(),b.encode();need(current.count(a)==1 and a!=b,'one exact source context')
 at=current.index(a);current=current[:at]+b+current[at+len(a):]
 edits.append(dict(before=a.decode(),after=b.decode(),offset=at))
edit('len(out)==3397','len(out)==3478')
edit('"whole3397"','"whole3478"')
edit('heptatorch.int64-boundary-actual-execution.r150.v1','heptatorch.typed-overlap3478.int64-boundary-actual-execution.v1')
edit(' compressed=base64.b64decode((HERE/"aggregate.hepta.gz.b64").read_bytes().strip(),validate=True)',
     ' compressed=b"".join((HERE/n).read_bytes() for n in package["source_gzip_parts"])')
line=' need(pin(previous["ranknmm_restore_v1_previous_argument"])==package["previous"],"entire previousbody")'
edit(line,line+'\n previous_source=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\\n"+b"".join(previous.values())\n need(pin(previous_source)==package["parent"],"every byte of complete original3478 parent inverse")')
edit('result.update(status="PASS_ACTUAL_COMPLETE_U64_WRAPPER_AND_BEHAVIOR_CONTROLS",source=pin(source),',
     'result.update(status="PASS_ACTUAL_COMPLETE_U64_WRAPPER_AND_BEHAVIOR_CONTROLS",source=pin(source),parent=pin(previous_source),whole3478_parent_inverse_exact=True,numerical_qualification_transferred=False,')
recovered=current
for e in reversed(edits):
 a,b=e['before'].encode(),e['after'].encode();at=e['offset']
 need(recovered[at:at+len(b)]==b,'whole inverse position')
 recovered=recovered[:at]+a+recovered[at+len(b):]
need(recovered==original,'whole original worker recovered')
def bodies(raw):return {n.name:ast.get_source_segment(raw.decode(),n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
x,y=bodies(original),bodies(current)
need(set(x)==set(y)=={'pin','need','save','module','functions'},'all five helpers')
need(all(x[n]==y[n] for n in x if n!='functions'),'four unchanged complete helper bodies')
need(x['functions'].replace('3397','3478')==y['functions'],'only strict whole-source population count changed')
start=b' target="ranknmm_restore_v1_previous_argument"'
end=b' for n,p in package["files"].items():need(pin((HERE/n).read_bytes())==p,"unchanged full input'
need(original[original.index(start):original.index(end)]==current[current.index(start):current.index(end)],'all six original behavioral mutation controls unchanged')
O.mkdir(parents=True,exist_ok=False);files={}
for name in ('boundary_domain.py','bounded_guard.py','fe_partition.py'):
 raw=(B/name).read_bytes();need(pin(raw)==old['files'][name],'whole original proof module');files[name]=put(name,raw)
files['worker.py']=put('worker.py',current)
files['basis-worker.py']=put('basis-worker.py',original)
before=(S/'before.hepta').read_bytes();need(pin(before)==old['previous'],'whole prior HIA body');files['before.hepta']=put('before.hepta',before)
gates=(A/'actual/source-gates.json').read_bytes()
need(pin(gates)==dict(bytes=91549,sha256='465261fbe6cb91a159ebf2d06973e811edb9587b5a64938114c05182798a3997'),'actual3478 gates')
files['source-gates.json']=put('source-gates.json',gates)
parts=sorted((A/'actual-source-gzip').glob('part-*.bin'));need(len(parts)==2,'all exact newsource parts')
gz=b''.join(p.read_bytes() for p in parts)
need(pin(gz)==dict(bytes=1857240,sha256='c3bff1ae9c5fe7065d8920110d40dee932547c7fc3c9b0fd2de369d4fdd9e8d6'),'whole newsource gzip')
src=gzip.decompress(gz)
need(pin(src)==dict(bytes=11523263,sha256='e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921'),'entire new3478 source')
names=[]
for i,p in enumerate(parts):
 name=f'source-gzip/part-{i:03d}.bin';files[name]=put(name,p.read_bytes());names.append(name)
inverse=dict(schema='heptatorch.typed-overlap3478.boundary-worker-inverse.v1',original=pin(original),derived=pin(current),edits=edits,whole_original_worker_inverse=True,original_complete_proof_algorithms_unchanged=True,original_six_semantic_mutations_unchanged=True,source_only=True,native_or_Torch_executed=False)
files['worker-inverse.json']=put('worker-inverse.json',enc(inverse))
package=dict(schema='heptatorch.typed-overlap3478.boundary-inputs.v1',files=files,source_gzip_parts=names,gzip=pin(gz),source=pin(src),parent=dict(bytes=11522765,sha256='a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1'),previous=pin(before))
packagepin=put('package.json',enc(package))
print(json.dumps(dict(status='PREPARED_NOT_EXECUTED',worker=pin(current),package=packagepin,files=len(files),source=pin(src),edits=len(edits)),sort_keys=True))
