"""Whole stage inverses, fixed interfaces, and real pure IO-lineage regressions."""
import ast,copy,hashlib,json,os,types
from pathlib import Path
HERE=Path(__file__).parent
OLD=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration/original-stage')
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r54-matching-inspection-source-controls-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def functions(raw):
 result={}
 for n in ast.walk(ast.parse(raw)):
  if isinstance(n,ast.FunctionDef):
   key=(n.name,n.lineno)
   result[key]=b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 return result
def top(raw):return {n.name:b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def methods(raw,name):
 c=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)and n.name==name)
 return {n.name:b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in c.body if isinstance(n,ast.FunctionDef)}
def write(n,b):
 p=HERE/n
 if p.exists():need(p.read_bytes()==b,'same immutable local result')
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole local result readback');return dict(path=str(p),**pin(b))
def main():
 oldm=json.loads((OLD/'CONTROL_MANIFEST.json').read_bytes());newm=json.loads((HERE/'stage/CONTROL_MANIFEST.json').read_bytes())
 data={n:(HERE/'stage'/n).read_bytes()for n in newm['files']};old={n:(OLD/n).read_bytes()for n in oldm['files']}
 need(set(data)==set(old)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'}and len(data)==26,'all23 original roles plus two explicit shared controls')
 need(all(pin(b)==newm['files'][n]for n,b in data.items())and all(pin(b)==oldm['files'][n]for n,b in old.items()),'every entire old and new stage member')
 syntax=[]
 for n,b in data.items():
  if n.endswith('.py'):ast.parse(b);compile(b,n,'exec');syntax.append(n)
 proofs=[]
 for p in sorted((HERE/'inverses').glob('*.json')):
  v=json.loads(p.read_bytes());n=p.name.removesuffix('.inverse.json')
  if 'whole_utf8'not in v.get('before',{}):
   need(v['schema']=='r54.matching-inspection.independently-frozen-query-stage-copy.v1'and v['after']==pin(data[n]),'exact independently frozen Query copy');continue
  a=v['before']['whole_utf8'].encode();b=v['after']['whole_utf8'].encode()
  need(pin(a)==ident(v['before'])and pin(b)==ident(v['after']),'complete inverse endpoints')
  need(a==(OLD/n).read_bytes()and b==(HERE/'stage'/n).read_bytes(),'inverse endpoints equal entire actual controls')
  steps=v.get('edits',[]);forward=a
  if steps:
   for e in steps:
    x,y=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(forward)==e['input']and forward[at:at+len(x)]==x,'exact whole forward stage');forward=forward[:at]+y+forward[at+len(x):];need(pin(forward)==e['output'],'whole forward result')
   need(forward==b,'complete generated source')
   for e in reversed(steps):
    x,y=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(forward)==e['output']and forward[at:at+len(y)]==y,'whole reverse stage');forward=forward[:at]+x+forward[at+len(y):];need(pin(forward)==e['input'],'whole reverse result')
   need(forward==a,'entire original code independently restored')
  else:need(type(json.loads(a))is dict and type(json.loads(b))is dict,'both complete metadata objects retained')
  proofs.append(dict(name=n,before=pin(a),after=pin(b),steps=len(steps),whole_inverse=True))
 preserved={}
 for n in('FULL_SEMANTIC_CORE_CURRENT.py','CORE_GROUP_TASK_CURRENT.py'):
  need(top(old[n])==top(data[n]),'all complete original Core model/Owner/GC/task algorithms unchanged');preserved[n]=sorted(top(old[n]))
 for n,changed in [('SOURCE_CURRENT.py',{'main','bind_ai_io'}),('CURRENT_SOURCE_SUPPORT.py',{'load_inputs','final_extra_reads'}),('RUN_SOURCE_CURRENT.py',{'current_endpoint','bind_inputs','verify_read_roles','verify_current_construction','verify_extra_reads','verify_current_corners','bind_ai_io','verify_ai_io','main'})]:
  a,b=top(old[n]),top(data[n]);need(all(a[k]==b[k]for k in a if k not in changed),'all other complete original definitions: '+n);preserved[n]=sorted(k for k in a if a[k]==b[k])
 a,b=methods(old['AI_SOURCE_IO.py'],'AliasIO'),methods(data['AI_SOURCE_IO.py'],'AliasIO')
 need(set(b)==set(a)|{'matching_source_lineage'}and all(a[k]==b[k]for k in a if k!='verify_query_controller_derivation'),'all original alias authorities/readers/real-directory rules unchanged')
 need(top(old['AI_SOURCE_IO.py'])['QueryScope']==top(data['AI_SOURCE_IO.py'])['QueryScope'],'entire actual original model invocation and restoration scope unchanged')
 preserved['AI_SOURCE_IO.py/AliasIO']=sorted(k for k in a if a[k]==b[k])
 settings=json.loads(data['IO_BINDINGS.json']);oldsettings=json.loads(old['IO_BINDINGS.json']);ci=json.loads(data['CURRENT_INPUTS.json']);run=json.loads(data['RUN_SOURCE_INPUTS.json']);assets=json.loads(data['CURRENT_ASSETS.json'])
 resource=dict(timeout_seconds=180,memory_max_bytes=2147483648)
 need(settings['resource']==ci['resource']==assets['resource']==newm['resource']==resource and {k:run['stage'][k]for k in resource}==resource,'all exact original180s/2GiB limits')
 for key in('read_aliases','directory_aliases','read_alias_schema','directory_alias_schema','input_count','input_bytes','directory_count','closed_scope_counts','input_root','original_source_reader'):
  need(settings[key]==oldsettings[key],'whole original IO closure retained '+key)
 current={r['path']:r for r in settings['current_inputs']};need(len(current)==settings['current_input_count']==347 and sum(r['bytes']for r in current.values())==settings['current_input_bytes']==157855999,'all347 explicit current files and entire byte sum')
 need(all(current.get(r['path'])==r for r in oldsettings['current_inputs']),'all original187 current inputs preserved in addition to new revision')
 for k,n in [('source','SOURCE_CURRENT.py'),('support','CURRENT_SOURCE_SUPPORT.py'),('core_assets','CURRENT_ASSETS.json'),('static_request','CURRENT_STATIC_REQUEST.json')]:need(ci[k]==dict(path=STAGE+'/'+n,**pin(data[n])),'entire current interface '+k)
 need(newm['explicit_io_settings']==run['io_bindings']==dict(path=STAGE+'/IO_BINDINGS.json',**pin(data['IO_BINDINGS.json'])),'exact new IO binding')
 # Reuse the previously checked complete234 fixture construction statements only.
 fixture_raw=(HERE/'CHECK_SHARED_REBIND.v2.py').read_bytes();fixture=mod('_shared_fixture',fixture_raw);fixture.HERE=HERE
 fn=next(n for n in ast.parse(fixture_raw).body if isinstance(n,ast.FunctionDef)and n.name=='main');prefix=[]
 for stmt in fn.body:
  if isinstance(stmt,ast.Assign)and any(isinstance(n,ast.Name)and n.id=='gr'for n in stmt.targets):break
  prefix.append(stmt)
 else:raise AssertionError('exact fixture setup boundary missing')
 fn=ast.FunctionDef(name='whole_fixture',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=prefix+[ast.Return(value=ast.Call(func=ast.Name(id='locals',ctx=ast.Load()),args=[],keywords=[]))],decorator_list=[])
 tree=ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[]));exec(compile(tree,'<exact-234-fixture-setup>','exec'),fixture.__dict__);world=fixture.whole_fixture();table=world['table']
 def add(row,b):need(pin(b)==ident(row),'whole additional fixture bytes');table[row['path']]=b
 for row,rel in [(settings['original_ssa'],'query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py'),(settings['query_controller_relation']['original_model'],'query-page-cursor-v1/inputs/ORIGINAL_QUERY_WHOLE_SSA.py'),(settings['query_controller_relation']['whole_inverse'],'WHOLE_MODEL_INVERSE.json')]:add(row,(QUERY/rel).read_bytes())
 guard_raw=(OLD.parent.parent/'ORIGINAL_NO_EFFECTS.py').read_bytes();G=mod('_original_noeffects_stage',guard_raw)
 IO=mod('_new_source_IO',data['AI_SOURCE_IO.py']);io=object.__new__(IO.AliasIO);io.settings=copy.deepcopy(settings);calls=[]
 def read(path,expected=None):
  key=str(path);need(key in table,'finite local actual IO input');raw=table[key]
  if expected is not None:need(pin(raw)==ident(expected),'whole IO fixed read')
  calls.append(dict(path=key,**pin(raw)));return raw
 io.read=read
 with G.NoEffects()as guard:relation=io.verify_query_controller_derivation()
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','pure production IO derivation')
 need(relation['matching_source_lineage']['current_endpoint']==ci['current_endpoint']and relation['matching_source_lineage']['original_endpoint']==oldsettings['current_endpoint']and relation['source_identity_edits']==3,'old three-edit SSA proof plus full current lineage')
 positive=list(calls);negative=[]
 for name,path in [('modified_current_tensor',world['index']['client14']['heptatorch/_tensor.py']['path']),('modified_original_HIA',world['old_index']['source82']['tools/current_runtime/source/runtime.hepta']['path']),('modified_original_SSA',settings['query_controller_relation']['original_model']['path']),('modified_current_SSA',settings['original_ssa']['path'])]:
  saved=table[path];table[path]=saved+b'\n';calls=[]
  try:
   with G.NoEffects()as guard:
    try:io.verify_query_controller_derivation()
    except AssertionError as e:error=str(e)
    else:raise AssertionError('accepted changed complete source '+name)
   need(not guard.events,'refusal without effects');negative.append(dict(name=name,rejected=True,error=error,reads=len(calls)))
  finally:table[path]=saved
 original_spec=copy.deepcopy(settings['query_controller_relation']);inverse_row=original_spec['whole_inverse'];inverse_raw=table[inverse_row['path']];wrong=json.loads(inverse_raw);wrong['source_endpoint']=ci['current_endpoint'];wrongraw=enc(wrong);table[inverse_row['path']]=wrongraw;io.settings['query_controller_relation']['whole_inverse']=dict(path=inverse_row['path'],**pin(wrongraw));calls=[]
 with G.NoEffects()as guard:
  try:io.verify_query_controller_derivation()
  except AssertionError as e:error=str(e)
  else:raise AssertionError('accepted silently relabelled historical SSA inverse')
 need(not guard.events,'false historical-label refusal without effects');negative.append(dict(name='relabelled_old_SSA_inverse_as_new',rejected=True,error=error,reads=len(calls)));table[inverse_row['path']]=inverse_raw;io.settings=copy.deepcopy(settings)
 Support=mod('_new_support',data['CURRENT_SOURCE_SUPPORT.py'])
 for name,mutate in [('raised_SOURCE_memory',lambda q:q['resource'].__setitem__('memory_max_bytes',2147483649)),('raised_SOURCE_time',lambda q:q['resource'].__setitem__('timeout_seconds',181)),('missing_Core_role',lambda q:q['modules'].pop('core')),('wrong_SOURCE_bytes',lambda q:q['source'].__setitem__('bytes',1))]:
  q=copy.deepcopy(ci);mutate(q);attempts=[]
  def no_read(*a):attempts.append(a);raise AssertionError('unexpected read in early refusal')
  with G.NoEffects()as guard:
   try:Support.load_inputs(q,dict(path=STAGE+'/CURRENT_INPUTS.json',**pin(data['CURRENT_INPUTS.json'])),Path(ci['source']['path']),data['SOURCE_CURRENT.py'],no_read)
   except AssertionError as e:error=str(e)
   else:raise AssertionError('accepted invalid source budget/role')
  need(not guard.events and not attempts,'refuse before any input/effect');negative.append(dict(name=name,rejected=True,error=error,reads=0))
 result=dict(schema='r54.matching-inspection.source-stage-complete-local-check.v1',status='PASS_ALL_STAGE_INVERSES_AND_NINE_REAL_INTERFACE_REFUSALS',complete_files=27,original_roles=23,added_roles=3,syntax_files=syntax,whole_inverses=proofs,whole_original_definitions_preserved=preserved,resource=resource,current_input_count=347,current_input_bytes=157855999,query_IO_actual_ordered_reads=len(positive),query_IO_unique_reads=len({r['path']for r in positive}),query_IO_relation=relation,negative_controls=negative,full_original_model_algorithms_unchanged=True,model_executed=False,SOURCE_executed=False,H_executed=False,full_SOURCE_admission=None)
 print(json.dumps(write('SOURCE_STAGE_LOCAL_CHECK.v2.json',enc(result)),sort_keys=True))
if __name__=='__main__':main()
