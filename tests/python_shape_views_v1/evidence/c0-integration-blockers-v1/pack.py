from pathlib import Path
import ast, base64, difflib, gzip, hashlib, io, json, stat, tarfile
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent
OUT=ROOT/'publication-v2';OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(name,value):(OUT/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def functions(raw):
    text=raw.decode();lines=text.splitlines(keepends=True);result={}
    for node in ast.parse(text).body:
        children=node.body if isinstance(node,ast.ClassDef) else[node]
        for child in children:
            if isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef)):
                name=(node.name+'.'if isinstance(node,ast.ClassDef)else'')+child.name
                start=min([child.lineno]+[d.lineno for d in child.decorator_list])
                result[name]=''.join(lines[start-1:child.end_lineno]).encode()
    return result
before=(ROOT/'baseline/_tensor.py').read_bytes()
after=(WORK/'repository/bindings/python/heptatorch/_tensor.py').read_bytes()
assert pin(before)==dict(bytes=24411,sha256='5ef05ff3968a37cd008ece8728817017fca95e66b7e9d15408cadfb0922eeb58')
bfunc,afunc=functions(before),functions(after)
changed=sorted(k for k in bfunc if afunc.get(k)!=bfunc[k]);added=sorted(set(afunc)-set(bfunc))
assert changed==['Tensor.view']
assert added==sorted(['_reshape_shape','_axis','Tensor.permute','Tensor.unsqueeze','Tensor.squeeze','Tensor.reshape'])
edits=[];before_lines=before.decode().splitlines(keepends=True);after_lines=after.decode().splitlines(keepends=True)
for kind,a,b,c,d in difflib.SequenceMatcher(None,before_lines,after_lines,autojunk=False).get_opcodes():
    if kind!='equal':edits.append(dict(before_range=[a,b],after_range=[c,d],range_unit='line',before=before_lines[a:b],after=after_lines[c:d]))
reconstructed=after_lines[:]
for e in reversed(edits):
    a,b=e['after_range'];assert reconstructed[a:b]==e['after'];reconstructed=reconstructed[:a]+e['before']+reconstructed[b:]
assert ''.join(reconstructed).encode()==before
write('source-inverse.json',dict(before=pin(before),after=pin(after),changed_existing=changed,added=added,untouched_functions=len(bfunc)-len(changed),full_byte_inverse_verified=True,edits=edits))
files=[('shape-views/'+p.relative_to(WORK/'shape-views').as_posix(),p)for p in sorted((WORK/'shape-views').rglob('*'))if p.is_file()]
files.append(('baseline/_tensor.py',ROOT/'baseline/_tensor.py'))
files.extend(('packing-attempts/'+p.name,p)for p in sorted((ROOT/'packing-attempts').iterdir()))
for p in sorted((WORK/'repository/bindings/python/heptatorch').glob('*.py')):
    files.append(('candidate/bindings/python/heptatorch/'+p.name,p))
for name in('run_native.py','execute.py'):
    files.append(('candidate/tests/python_shape_views_v1/'+name,WORK/'repository/tests/python_shape_views_v1'/name))
files.sort();index=[];contents={}
for name,path in files:
    st=path.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not path.is_symlink()
    raw=path.read_bytes();later=path.lstat()
    assert(st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(later.st_dev,later.st_ino,later.st_mode,later.st_size,later.st_mtime_ns,later.st_ctime_ns)
    assert len(raw)==st.st_size and name not in contents
    contents[name]=raw;index.append(dict(path=name,mode=stat.S_IMODE(st.st_mode),**pin(raw)))
archive=ROOT/'complete-originals.tar.gz'
with archive.open('xb')as target,gzip.GzipFile(fileobj=target,mode='wb',mtime=0,filename='',compresslevel=9)as compressed:
    with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT)as tar:
        for record in index:
            member=tarfile.TarInfo(record['path']);member.size=record['bytes'];member.mode=record['mode'];member.mtime=0
            tar.addfile(member,io.BytesIO(contents[record['path']]))
parts=[];packed=archive.read_bytes()
for start in range(0,len(packed),48000):
    name='archive-part-'+str(len(parts)).zfill(4)+'.b64';raw=base64.b64encode(packed[start:start+48000])+b'\n'
    (OUT/name).write_bytes(raw);parts.append(dict(path=name,**pin(raw)))
write('originals-index.json',dict(schema='heptatorch.python.shape-views.complete-originals.v1',files=index,file_count=len(index),original_bytes=sum(r['bytes']for r in index),archive=pin(packed),parts=parts))
for version in(1,2):
    source=WORK/'shape-views'/('public-actual-v'+str(version))/'actual/report.json'
    raw=source.read_bytes();(OUT/('actual-v'+str(version)+'.report.json')).write_bytes(raw);result=json.loads(raw)
    assert result['status']=='FAIL'and result['total']==68 and result['passed']==(47 if version==1 else 53)
print(json.dumps(dict(files=len(index),original_bytes=sum(r['bytes']for r in index),archive=pin(packed),parts=len(parts)),sort_keys=True))
