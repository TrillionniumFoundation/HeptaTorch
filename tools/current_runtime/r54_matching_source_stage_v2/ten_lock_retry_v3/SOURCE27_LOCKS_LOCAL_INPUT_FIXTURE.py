"""Read only the existing complete endpoint fixture and exact installed inputs."""
import ast,hashlib,json,types
from pathlib import Path
HERE=Path(__file__).parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def build(q):
 raw=(HERE/'CHECK_SHARED_REBIND.v2.py').read_bytes();fixture=module('_whole_shared_retry_fixture',raw);fixture.HERE=HERE
 main=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='main');prefix=[]
 for stmt in main.body:
  if isinstance(stmt,ast.Assign)and any(isinstance(n,ast.Name)and n.id=='gr'for n in stmt.targets):break
  prefix.append(stmt)
 else:raise AssertionError('exact preexisting full fixture boundary')
 fn=ast.FunctionDef(name='whole_fixture',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=prefix+[ast.Return(value=ast.Call(func=ast.Name(id='locals',ctx=ast.Load()),args=[],keywords=[]))],decorator_list=[])
 tree=ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[]));exec(compile(tree,'<exact-236-fixture-prefix>','exec'),fixture.__dict__)
 world=fixture.whole_fixture();table=world['table']
 for path,filename in json.loads((HERE/'install-locks-v3/SOURCE_INSTALL_LOCAL_INPUT_MAP.json').read_bytes()).items():table[path]=Path(filename).read_bytes()
 need(all(r['path']in table and pin(table[r['path']])=={k:r[k]for k in('bytes','sha256')}for r in q['fixed_inputs']),'every complete real fixed input')
 table={r['path']:table[r['path']]for r in q['fixed_inputs']}
 need(len(table)==362 and sum(len(b)for b in table.values())==77278922,'all362 exact input bytes')
 return table
