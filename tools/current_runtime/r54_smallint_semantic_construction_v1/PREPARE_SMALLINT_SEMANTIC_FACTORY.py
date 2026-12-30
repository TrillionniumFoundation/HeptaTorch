import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,raw):
 p=D/name
 with p.open('xb')as f:f.write(raw)
 assert p.read_bytes()==raw
 return dict(path=str(p),**pin(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
raw=(D/'inputs/R54_C8FD_COMPLETE_SEMANTIC_UNION_FACTORY.v1.py').read_bytes()
assert pin(raw)==dict(bytes=26755,sha256='8bbb3e0d7d30a474de9c5caa98d294fbaf0ee5f868c34f78e8e80ba85052f6ee')
text=raw.decode();lines=text.splitlines(keepends=True);node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='derive')
before=''.join(lines[node.lineno-1:node.end_lineno]).encode()
assert pin(before)==dict(bytes=8287,sha256='3cf131d6cdf04f9b1f519b5b29929688968748a1d49ae88dbf3ec0c72c75ee8b')
edits=[
 ('def derive(M,baseline,prior_physical,prior_semantic,current_physical,prior_union_raw,old19_raw,projection_raw,query_after_raw):',
  'def derive_smallint_expected(M,baseline,prior_physical,prior_semantic,current_physical,prior_union_raw,old19_raw,projection_raw,query_after_raw,expected_delta_rows):'),
 (' need(counts==dict(changed=65,added=9,removed=0,unchanged=4396),"actual complete38d-to-c8fd population")',
  ' need(delta==expected_delta_rows and counts==smallint_delta_counts(expected_delta_rows),"every exact original38d-to-smallint complete delta row")')]
current=before;steps=[]
for a,b in edits:
 a=a.encode();b=b.encode();assert current.count(a)==1;at=current.index(a);after=current[:at]+b+current[at+len(a):]
 assert after[:at]+a+after[at+len(b):]==current
 steps.append(dict(offset=at,before=pin(current),after=pin(after),removed_utf8=a.decode(),inserted_utf8=b.decode()));current=after
back=current
for step in reversed(steps):
 a=step['removed_utf8'].encode();b=step['inserted_utf8'].encode();at=step['offset'];assert pin(back)==step['after']and back[at:at+len(b)]==b;back=back[:at]+a+back[at+len(b):];assert pin(back)==step['before']
assert back==before
extension=(D/'SMALLINT_EXTENSION.py.txt').read_bytes();append=b'\n'+current+b'\n'+extension
after=raw+append
ast.parse(after);compile(after,'SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py','exec')
assert after[:len(raw)]==raw and after[len(raw):]==append
source=save('SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py',after)
function_inverse=save('DERIVE_COMPLETE_FUNCTION_INVERSE.json',enc(dict(schema='r54.smallint.semantic-derive-complete-function-inverse.v1',original_factory=pin(raw),original_line_range=[node.lineno,node.end_lineno],before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(current),whole_utf8=current.decode()),steps=steps,all_other_derive_bytes_identical=True)))
whole_inverse=save('FACTORY_COMPLETE_PREFIX_APPEND_INVERSE.json',enc(dict(schema='r54.smallint.semantic-factory-complete-prefix-inverse.v1',before=dict(pin(raw),whole_utf8=raw.decode()),after=dict(pin(after),whole_utf8=after.decode()),steps=[dict(offset=len(raw),removed_utf8='',inserted_utf8=append.decode(),before=pin(raw),after=pin(after))],original_all_functions_and_main_block_unchanged=True,module_import_only=True)))
print(json.dumps(dict(factory=source,derive_inverse=function_inverse,whole_inverse=whole_inverse,actual_derivation_executed=False,full_SOURCE_admission=None),sort_keys=True))
