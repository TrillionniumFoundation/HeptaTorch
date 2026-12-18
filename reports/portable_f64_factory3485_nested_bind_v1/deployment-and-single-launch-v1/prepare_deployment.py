"""Derive the prior successful source-only copier for the frozen 48-file tree."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
old=Path('/dev/shm/heptatorch-noalias-reader-optimization-c10d-v1/deploy_optimized_bind.py').read_bytes()
assert len(old)==4913 and hashlib.sha256(old).hexdigest()=='8302ce686ecd15c6bda85c4bdb8e1ebadf9fb0e53431cd71100eab1bf3664b18'
current=old;edits=[]
def change(before,after,count=1):
    global current
    a,b=before.encode(),after.encode();assert current.count(a)==count
    for _ in range(count):
        n=current.index(a);edits.append(dict(offset=n,before=before,after=after));current=current[:n]+b+current[n+len(a):]
files={p.relative_to(HERE/'package-v1').as_posix():p.read_bytes() for p in (HERE/'package-v1').rglob('*') if p.is_file()}
assert len(files)==48
change('eight fixed source files','48 fixed source files')
change('/tmp/heptatorch-noalias3485-optimized-bind-consumer-c10d-v1','/tmp/heptatorch-noalias3485-nested-bind-consumer-c10d-v1')
change('portable_f64_factory3485_optimized_bind_v1','portable_f64_factory3485_nested_bind_v1',2)
line=next(x for x in current.decode().splitlines(keepends=True) if x.startswith('FILES='))
change(line,'FILES={'+','.join(repr(n) for n in sorted(files))+'}\n')
change("def save(path,raw):\n need(not path.exists() and not path.is_symlink(),'new deployment file')\n",
       "def save(path,raw):\n path.parent.mkdir(parents=True,exist_ok=True)\n need(path.parent.resolve(strict=True)==path.parent and path.is_relative_to(ROOT),'canonical new deployment path')\n need(not path.exists() and not path.is_symlink(),'new deployment file')\n")
change('heptatorch.noalias3485.optimized-bind-fixed-deployment.v1','heptatorch.noalias3485.nested-bind-fixed-deployment.v1')
change('complete eight-file source package','complete 48-file source package')
change("need({p.name for p in PACKAGE.iterdir()}==FILES,'exact deployed source population')",
       "need({p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob('*') if p.is_file()}==FILES and all(not p.is_symlink() for p in PACKAGE.rglob('*')),'exact deployed source population')")
change('heptatorch.noalias3485.optimized-bind-source-deployment.v1','heptatorch.noalias3485.nested-bind-source-deployment.v1')
change('PASS_EIGHT_FIXED_SOURCE_FILES_DEPLOYED_ONLY','PASS_48_FIXED_SOURCE_FILES_DEPLOYED_ONLY')
restored=current
for row in reversed(edits):
    n=row['offset'];a=row['before'].encode();b=row['after'].encode();assert restored[n:n+len(b)]==b
    restored=restored[:n]+a+restored[n+len(b):]
assert restored==old
compile(current,'deploy_nested.py','exec',dont_inherit=True,optimize=0)
o=HERE/'deployment-v1';o.mkdir()
def save(name,b):
    with (o/name).open('xb') as f:f.write(b)
save('basis.py',old);save('executed.py',current)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
proof=dict(status='PASS_COMPLETE_SOURCE_ONLY_COPIER_INVERSE',basis=pin(old),candidate=pin(current),edits=edits,whole_inverse=pin(restored),full_binding_executed=False)
save('inverse.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
plan=dict(schema='heptatorch.noalias3485.nested-bind-fixed-deployment.v1',ref='95f6053da5b032291a477ef52a132abff278112f',files={n:pin(b) for n,b in sorted(files.items())},expected_optimization_lock_sha256=pin(files['inputs.json'])['sha256'])
save('request-payload.json',(json.dumps(plan,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(program=pin(current),payload=pin((o/'request-payload.json').read_bytes()),files=len(files)),sort_keys=True))
