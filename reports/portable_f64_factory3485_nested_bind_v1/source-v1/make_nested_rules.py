"""Freeze narrow source-loader edits from already pinned complete local originals."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROLES={
 'final-source':('final-source.py',{'common'}),
 'final-common':('final-common.py',{'bootstrap'}),
 'factory-common':('factory-common.py',{'parent_custody'}),
 'factory-source':('factory-consumer-source.py',{'common'}),
 'e891-common':('e891-common.py',{'parent_custody'}),
 'e891-source':('e891-source.py',{'common'}),
 'parent-custody':('parent-custody.py',{'load'}),
 'parent-source-binding':('parent-source-binding.py',{'custody','verify'}),
 'compose3476':('compose3476.py',{'compose'}),
 'compose3478':('parent-compose.py',{'compose'}),
}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def get_line(raw,function,needle):
 lines=raw.splitlines(keepends=True);tree=ast.parse(raw)
 f=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==function)
 found=[line for line in lines[f.lineno-1:f.end_lineno] if needle in line]
 assert len(found)==1,(function,needle,len(found))
 return found[0]
def edit(raw,fn,needle,call):
 before=get_line(raw,fn,needle);indent=before[:len(before)-len(before.lstrip())]
 after=indent+call+b'\n';assert raw.count(before)==1 and before.count(b'\n')==after.count(b'\n')==1
 return {'before':before.decode(),'after':after.decode()}
result={}
for role,(filename,changed) in ROLES.items():
 raw=(HERE/'basis'/filename).read_bytes();edits=[]
 if role=='final-source':edits.append(edit(raw,'common',b'exec(compile(',b'_explicit_nested_reader.execute(raw, path, C.__dict__, "final-common")'))
 elif role=='final-common':edits.append(edit(raw,'bootstrap',b'exec(compile(',b'_explicit_nested_reader.execute(raw, Path(spec.origin), F.__dict__, "factory-common")'))
 elif role in ('factory-common','e891-common'):
  edits.append(edit(raw,'parent_custody',b'exec(compile(',b'_explicit_nested_reader.execute(raw, path, K.__dict__, "parent-custody")'))
 elif role in ('factory-source','e891-source'):
  target=b'factory-common' if role=='factory-source' else b'e891-common'
  edits.append(edit(raw,'common',b'exec(compile(',b'_explicit_nested_reader.execute(raw, path, C.__dict__, "'+target+b'")'))
 elif role=='parent-custody':edits.append(edit(raw,'load',b'exec(compile(',b'_explicit_nested_reader.execute(raw, path, module.__dict__)'))
 elif role=='parent-source-binding':
  edits.append(edit(raw,'custody',b'exec(compile(',b'_explicit_nested_reader.execute(raw, path, value.__dict__, "parent-custody")'))
  edits.append(edit(raw,'verify',b'outputs = ReadbackOutputs(',b'outputs = _explicit_nested_reader.wrap_outputs(ReadbackOutputs(C, prepared, report))'))
 else:
  before=get_line(raw,'compose',b"load(paths['basis']")
  assert before.count(b'load(')==1
  edits.append({'before':before.decode(),'after':before.replace(b'load(',b'_explicit_nested_reader.load_join(',1).decode()})
 result[role]={'basis':pin(raw),'filename':filename,'changed_functions':sorted(changed),'edits':edits}
path=HERE/'nested-loader-rules.json';data=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with path.open('xb') as f:f.write(data)
print(json.dumps({'rules':len(result),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}))
