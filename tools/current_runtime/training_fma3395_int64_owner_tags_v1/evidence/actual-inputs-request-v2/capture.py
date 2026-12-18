import gzip, hashlib, io, json, os, pathlib, re, stat, tarfile

ROOT = pathlib.Path('/tmp/HeptaTorch-I64-full35-owner-tags-inputs-v2')
CURRENT = pathlib.Path('/tmp/HeptaTorch-fma3395-int64-argument-paired-v1/build/composed/aggregate.hepta')
PARENT = pathlib.Path('/tmp/HeptaTorch-f32-tanh-vjp-fma-paired-v1/build/composed/aggregate.hepta')
PREP = pathlib.Path('/tmp/HeptaTorch-I64-full35-consumer-prepared-v6')
OUTER = pathlib.Path('/tmp/HeptaTorch-I64-full35-consumer-preparation-v6')
GATES = pathlib.Path('/tmp/HeptaTorch-I64-full35-original33-source-v1')
FIELDS = ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
FUNCTION = re.compile(rb'^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)',re.M|re.S)
inputs = {}
source_gaps = {}

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def read(path, expected=None):
    a=path.lstat(); assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and path.resolve(strict=True)==path
    raw=path.read_bytes(); b=path.lstat(); assert all(getattr(a,k)==getattr(b,k) for k in FIELDS)
    if expected is not None: assert pin(raw)==expected, str(path)
    row=dict(**pin(raw),mode=stat.S_IMODE(b.st_mode),physical={k:getattr(b,k) for k in FIELDS})
    assert str(path) not in inputs or inputs[str(path)]==row
    inputs[str(path)]=row
    return raw

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def functions(raw):
    matches=list(FUNCTION.finditer(raw)); cursor=0; pieces=[]; gaps=[]
    for match in matches:
        gap=raw[cursor:match.start()]
        if gap: gaps.append(dict(offset=cursor,hex=gap.hex(),**pin(gap)))
        pieces.extend((gap,match.group(1))); cursor=match.end()
    gap=raw[cursor:]
    if gap: gaps.append(dict(offset=cursor,hex=gap.hex(),**pin(gap)))
    pieces.append(gap); assert b''.join(pieces)==raw
    source_gaps[hashlib.sha256(raw).hexdigest()]=gaps
    result={m.group(2).decode():m.group(1) for m in matches}
    assert len(result)==len(matches)==3395
    return result

assert not ROOT.exists() and ROOT.resolve()==ROOT
os.umask(0o022); ROOT.mkdir()
source=read(CURRENT,dict(bytes=11118177,sha256='0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad'))
parent=read(PARENT,dict(bytes=11117679,sha256='b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9'))
actual,original=functions(source),functions(parent)
assert set(actual)==set(original)
assert [n for n in actual if actual[n]!=original[n]]==['ranknmm_restore_v1_previous_argument']
roots=('init_state','state_header','so_state_init','so_state_header')
pending=['state_header','so_state_header']; selected=set(roots); closure=set(); edges={}; missing=set()
while pending:
    name=pending.pop()
    if name in closure: continue
    closure.add(name); body=actual[name]
    callees=sorted(set(n.decode() for n in re.findall(rb'call\([^\n]*\)\s*\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}',body)))
    edges[name]=callees
    for callee in callees:
        if callee not in actual: missing.add(callee)
        else: selected.add(callee); pending.append(callee)
assert not missing
assert all(actual[n]==original[n] for n in selected)
captures={}
for name,path,expected in [
 ('preparation.json',PREP/'preparation.json',dict(bytes=1927041,sha256='8ba213a81ff095bc89497699fb41747272f113f52bcf68e7bed619598cf56f38')),
 ('preparation-outer.json',OUTER/'report.json',dict(bytes=463039,sha256='a9558465d1b40e310762815aa3b73f216b0f3ad69f2eb93946b3d4dbfd17e807')),
 ('complete-cold-admission.json',OUTER/'actual-profile/admission.json',dict(bytes=918886,sha256='50750530bd1681c79ddfd4facd9561a046af2d79c8cba50737efe85162132e89')),
 ('complete-FE97-report.json',OUTER/'FE97-readback/report.json',dict(bytes=3962453,sha256='246b4e3c63228a5ae503834c613e6dbd9fdbfd1321991e4699a54bcb84e1d8af')),
 ('original33-report.json',GATES/'gates/report.json',None),
 ('original33-outer.json',GATES/'report.json',None),
 ('original33-process-request.json',GATES/'processes/all-original33-source-gates/request.json',None),
 ('original33-child.stdout',GATES/'processes/all-original33-source-gates/runner.stdout',None),
 ('original33-child.stderr',GATES/'processes/all-original33-source-gates/runner.stderr',None),
 ('actual-observer.py',PREP/'candidate/tests/current_runtime_original35/observer.py',dict(bytes=17827,sha256='fc54db55e73d75e89c20336c379b0c7aac722f498fffc88d3e6c8af308110770')),
 ('actual-binding.py',PREP/'candidate/tests/current_runtime_original35/binding.py',dict(bytes=2773,sha256='29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a')),
]:
    captures[name]=read(path,expected)
g=json.loads(captures['original33-report.json'])
assert len(g['stages'])==33 and len(g['failures'])==1 and g['failures']==['actual-original35-constructor-observer-configure']
assert sum(x['status']=='PASS_SOURCE_ADMISSION_ONLY' for x in g['stages'])==32
report=dict(schema='heptatorch.I64-full35.actual-owner-tag-inputs.v1',source=pin(source),parent=pin(parent),actual_source_path=str(CURRENT),parent_source_path=str(PARENT),all3395_names_equal=True,changed_functions=['ranknmm_restore_v1_previous_argument'],roots=list(roots),checker_closure=sorted(closure),call_edges=edges,missing_callees=[],selected_bodies={n:dict(**pin(actual[n]),body=actual[n].decode()) for n in sorted(selected)},all_selected_bodies_equal_actual_parent=True,original33_failures=g['failures'],original33_passes=32,original33_stage_count=33,native_executed=False,Torch_executed=False,qualification_granted=False)
for path,row in list(inputs.items()): read(pathlib.Path(path),{k:row[k] for k in ('bytes','sha256')})
report['source_nonfunction_bytes']=source_gaps
report['inputs']=inputs; report['all_whole_inputs_unchanged']=True
captures['owner-tags-complete-inputs.json']=encode(report)
(ROOT/'report.json').write_bytes(captures['owner-tags-complete-inputs.json'])
manifest=dict(schema='heptatorch.I64-full35.source-and-original33-complete-archive.v1',files={name:dict(**pin(raw),mode=0o644) for name,raw in sorted(captures.items())},complete_original33_32_pass_1_fail_preserved=True,complete_V6_preparation_and_cold_and_FE_preserved=True,native_executed=False,Torch_executed=False)
captures['archive-manifest.json']=encode(manifest)
tarpath=ROOT/'complete.tar'
with tarfile.open(tarpath,'x',format=tarfile.PAX_FORMAT) as archive:
    for name,raw in sorted(captures.items()):
        info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.mtime=0;archive.addfile(info,io.BytesIO(raw))
tarraw=tarpath.read_bytes(); compressed=gzip.compress(tarraw,compresslevel=9,mtime=0)
assert gzip.decompress(compressed)==tarraw
(ROOT/'complete-source-and-original33.tar.gz').write_bytes(compressed)
result=dict(status='PASS_COMPLETE_READONLY_CAPTURE_ONLY',report=pin(captures['owner-tags-complete-inputs.json']),archive=pin(compressed),tar=pin(tarraw),members=len(captures),selected_whole_functions=len(selected),original33=dict(passed=32,failed=1),native_executed=False,Torch_executed=False)
(ROOT/'capture-result.json').write_bytes(encode(result));print(json.dumps(result,sort_keys=True),flush=True)
