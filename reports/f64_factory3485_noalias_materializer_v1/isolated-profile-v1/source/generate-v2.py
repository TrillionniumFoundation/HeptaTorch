import ast, hashlib, importlib.util, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
P=ROOT/'repository/tools/current_runtime/f64_factory3485_noalias_materializer_v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def save(path,raw):
    if path.exists():raise ValueError('fresh output '+str(path))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(raw);path.chmod(0o644)
    if path.read_bytes()!=raw:raise ValueError('whole output')
spec=importlib.util.spec_from_file_location('origin_source_generation',P/'profile_origin.py')
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
before=(ROOT/'basis/prepare_execution.py').read_bytes()
new,proof=M.transform_prepare(before)
save(ROOT/'source-generation-v2/prepare_execution.py',new)
old=(ROOT/'basis/derive.py').read_bytes()
edits=[
 ('include complete original sources and selector in source_paths',
  '    return list(dict.fromkeys(paths))\n',
  "    paths.extend(local('profile_origin.py').source_paths())\n    return list(dict.fromkeys(paths))\n"),
 ('append explicit origin layer after all complete c1ec derivation stages',
  '    current,proof=C.adapt(original,rows)\n',
  "    rows.extend(local('profile_origin.py').prepare_edits())\n    current,proof=C.adapt(original,rows)\n"),
 ('explicit isolated profile identity only in the actual Generator bridge recipe',
  "       '882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597'),\n",
  "       '8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607'),\n"),
 ('explicit isolated profile length only in the actual Generator bridge recipe',
  "('whole actual profile producer length','len(profile) == 28023','len(profile) == 28576')",
  "('whole actual profile producer length','len(profile) == 28023','len(profile) == 31627')"),
]
raw=old;records=[]
for label,left,right in edits:
    a,b=left.encode(),right.encode()
    if raw.count(a)!=1 or b in raw:raise ValueError('one generator anchor '+label)
    at=raw.index(a);raw=raw[:at]+b+raw[at+len(a):]
    records.append(dict(label=label,offset=at,before=left,after=right))
restored=raw
for r in reversed(records):
    a,b=r['before'].encode(),r['after'].encode();at=r['offset']
    if restored[at:at+len(b)]!=b:raise ValueError('whole generator inverse range')
    restored=restored[:at]+a+restored[at+len(b):]
if restored!=old:raise ValueError('whole original generator inverse')
def bodies(data):
    text=data.decode();result=[]
    for n in ast.parse(text).body:
        if isinstance(n,ast.FunctionDef):result.append((n.name,ast.get_source_segment(text,n)))
    return result
a,b=bodies(old),bodies(raw)
if [n for n,_ in a]!=[n for n,_ in b]:raise ValueError('same complete definitions and order')
changed=[n for (n,x),(m,y) in zip(a,b) if x!=y]
if changed!=['source_paths','derive_generator_bridge','derive_prepare_execution']:
    raise ValueError(('only the three declared generator bodies',changed))
if raw!=(P/'derive.py').read_bytes():raise ValueError('entire actual generator forward')
save(ROOT/'source-generation-v2/derive.py',raw)
proof2=dict(before=pin(old),after=pin(raw),edits=records,whole_inverse_exact=True,changed_definitions=changed,
           unchanged_complete_definitions=[n for (n,x),(m,y) in zip(a,b) if x==y and n not in changed],
           original_c755_composition_retained=True,actual_cold_profile_admitted=False)
for name in ('prepare_execution.py','derive.py','profile_origin.py'):
    data=(P/name).read_bytes();compile(data,str(P/name),'exec',dont_inherit=True,optimize=0)
save(ROOT/'source-generation-v2/inverse.json',(json.dumps(dict(
    status='PASS_COMPLETE_C1EC_PROFILE_ORIGIN_SOURCE_INVERSES_ONLY',
    prepare=proof,generator=proof2,selector=pin((P/'profile_origin.py').read_bytes()),
    no_native_or_binding_execution=True,original33_source_gates_passed=False,
    original206_materialized=False,original221_inputs_materialized=False,
    full_original35_qualified=False),sort_keys=True,indent=2)+'\n').encode())
print(json.dumps({'status':'PASS_COMPLETE_C1EC_PROFILE_ORIGIN_SOURCE_INVERSES_ONLY',
                  'prepare':pin(new),'derive':pin(raw)},sort_keys=True),flush=True)
