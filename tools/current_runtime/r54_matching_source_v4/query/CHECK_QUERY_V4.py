"""Run the complete original prewrite verifier and exact postwrite manifest constructor."""
import ast,base64,copy,hashlib,json,pathlib,sys,types
P=pathlib.Path(__file__).absolute().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def same(v):return {k:v[k]for k in('bytes','sha256')}
delivery=json.loads((P/'prepared/EXACT_MATERIALIZATION_DELIVERY.json').read_bytes());base={r['path']:r['whole_utf8'].encode()for r in delivery['files']}
for r in delivery['files']:assert pin(base[r['path']])==same(r)
request_path=next(p for p in base if p.endswith('.REQUEST.json'));q=json.loads(base[request_path]);controller=base[q['controller']['path']];before=(P/'original-v3/MATERIALIZE.py').read_bytes()
tree=ast.parse(controller);main=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main');lines=controller.splitlines(keepends=True)
boundary=b' out.mkdir()\n';assert controller.count(boundary)==1;cut=controller.index(boundary)
prefix=controller[:cut]+b' return locals()\n'
old_def={n.name:ast.get_source_segment(before.decode(),n)for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)}
new_def={n.name:ast.get_source_segment(controller.decode(),n)for n in tree.body if isinstance(n,ast.FunctionDef)}
assert set(old_def)==set(new_def)and all(old_def[n]==new_def[n]for n in old_def if n!='main')
manifest_node=next(n for n in main.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='manifest');manifest_source=ast.get_source_segment(controller.decode(),manifest_node)
manifest_code=compile(ast.Module(body=[copy.deepcopy(manifest_node)],type_ignores=[]),'exact-original-manifest-constructor','exec')
def execute(values):
 q=json.loads(values[request_path]);reads=[]
 class MappedPath(pathlib.PurePosixPath):
  def read_bytes(self):return values[str(self)]
  def exists(self):return str(self)!=q['output']
 def read(row):
  raw=values[row['path']];assert pin(raw)==same(row),'whole mapped input pin';reads.append(row['path']);return raw,[1,2,33152,1,1000,1000,len(raw),0,0]
 m=types.ModuleType('whole_actual_query_prewrite');m.__file__=q['controller']['path'];exec(compile(prefix,m.__file__,'exec'),m.__dict__);m.Path=MappedPath;m.read=read
 previous=sys.argv;sys.argv=[m.__file__,'--request',request_path,'--request-sha256',pin(values[request_path])['sha256']]
 try:env=m.main()
 finally:sys.argv=previous
 return m,env,reads
m,env,reads=execute(base);assert len(env['values'])==27 and len(env['ast_rows'])==8 and len(env['inverse_rows'])==3
written={n:dict(path=q['output']+'/'+n,**pin(b))for n,b in env['values'].items()}
env['written']=written;exec(manifest_code,m.__dict__,env);binding=enc(env['manifest']);expected=(P/'prepared/QUERY_ASSET_UNIT_BINDING.json').read_bytes();assert binding==expected
rows={r['path']:r for r in written.values()};values_by_path={q['output']+'/'+n:b for n,b in env['values'].items()}
asset_reads=[]
def asset_read(path,expected=None):
 p=str(path);raw=values_by_path[p]
 if expected is not None:assert pin(raw)==same(expected)
 asset_reads.append(p);return raw
class AssetPath(pathlib.PurePosixPath):
 def read_bytes(self):return values_by_path[str(self)]
 def resolve(self):
  assert self.is_absolute()and '..'not in self.parts
  return self
saved_path=env['I'].Path;env['I'].Path=AssetPath
try:assets=env['I'].assets(env['page'],asset_read)
finally:env['I'].Path=saved_path
assert len(assets)==17
def altered(kind):
 values=dict(base);r=json.loads(values[request_path]);a=json.loads(values[r['asset_bundle']['path']]);x=json.loads(values[r['ancillary_bundle']['path']])
 if kind=='original_budget':r['resource']['cpu_seconds']=16
 elif kind=='missing_asset':a['files'].pop();a['asset_count']-=1
 else:
  name='PAGE_CURSOR_QUERY_INPUTS.json'if kind=='wrong_unit'else'WHOLE_INTEGRATION_INVERSE.json'
  row=next(y for y in x['files']if y['name']==name);v=json.loads(row['utf8'])
  if kind=='wrong_unit':v['unit']='heptatorch-r47-c188-invalid.service'
  else:v['edits']=v['edits'][:-1]
  raw=enc(v);row['utf8']=raw.decode();row.update(pin(raw))
 for key,v in [('asset_bundle',a),('ancillary_bundle',x)]:
  raw=enc(v);values[r[key]['path']]=raw;r[key].update(pin(raw))
 values[request_path]=enc(r);return values
negative=[]
for name in('original_budget','missing_asset','wrong_unit','missing_cumulative_edit'):
 try:execute(altered(name))
 except AssertionError as e:negative.append(dict(name=name,error=str(e),rejected_before_output_creation=True))
 else:raise AssertionError('accepted '+name)
result=dict(schema='r54.matching.query-v4.original-prewrite-verification.v1',status='PASS_ALL27_ORIGINAL_PREWRITE_8AST_3WHOLE_INVERSES_AND4_REFUSALS',controller=pin(controller),original_controller=pin(before),original_helpers_byte_identical=sorted(n for n in old_def if n!='main'),full_original_prewrite_prefix=dict(pin(controller[:cut]),whole_utf8=controller[:cut].decode()),all27_payloads=True,AST_count=8,cumulative_edits={k:v['edits']for k,v in env['inverse_rows'].items()},complete_four_input_reads=reads,original_assets_loader_reads=asset_reads,original_assets_count=17,original_manifest_constructor=dict(pin(manifest_source.encode()),whole_utf8=manifest_source),manifest_whole_equal=pin(binding),refusals=negative,actual_filesystem_publication_executed=False,H_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
out=P/'prepared/LOCAL_COMPLETE_CHECK.json';raw=enc(result)
with out.open('xb')as f:f.write(raw)
assert out.read_bytes()==raw;print(json.dumps(dict(path=str(out),**pin(raw),refusals=negative),sort_keys=True))
