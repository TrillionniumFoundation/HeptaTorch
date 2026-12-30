"""Run the exact complete SOURCE26 materializer derivation against original bytes."""
import ast,base64,copy,hashlib,json,os,resource,time,types,zlib
from pathlib import Path
HERE=Path(__file__).parent
INTEGRATION=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def top(b):return{n.name:b''.join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 started=time.monotonic();code=(HERE/'install-v2/MATERIALIZE_SOURCE_STAGE.v2.py').read_bytes();M=mod('_complete_SOURCE26_installer',code);packet=json.loads((HERE/'SOURCE_INSTALL_PACKET.json').read_bytes());q=packet['request']
 need(pin((HERE/'SOURCE_INSTALL_PACKET.json').read_bytes())==M.INSTALL_PACKET_PIN and pin(enc(q))==M.INSTALL_SPEC_PIN,'exact complete packet/authority')
 # The exact preexisting 234-input fixture setup is reused without models.
 fixture_raw=(HERE/'CHECK_SHARED_REBIND.v1.py').read_bytes();fixture=mod('_shared_install_fixture',fixture_raw);fixture.HERE=HERE
 fn=next(n for n in ast.parse(fixture_raw).body if isinstance(n,ast.FunctionDef)and n.name=='main');prefix=[]
 for stmt in fn.body:
  if isinstance(stmt,ast.Assign)and any(isinstance(n,ast.Name)and n.id=='gr'for n in stmt.targets):break
  prefix.append(stmt)
 else:raise AssertionError('original exact fixture boundary')
 fn=ast.FunctionDef(name='whole_fixture',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=prefix+[ast.Return(value=ast.Call(func=ast.Name(id='locals',ctx=ast.Load()),args=[],keywords=[]))],decorator_list=[])
 tree=ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[]));exec(compile(tree,'<exact-234-install-fixture>','exec'),fixture.__dict__);world=fixture.whole_fixture();table=world['table']
 local=json.loads((HERE/'SOURCE_INSTALL_LOCAL_INPUT_MAP.json').read_bytes())
 for path,filename in local.items():table[path]=Path(filename).read_bytes()
 missing=[r['path']for r in q['fixed_inputs']if r['path']not in table];need(not missing,'missing complete actual fixture inputs '+repr(missing))
 need(all(pin(table[r['path']])=={k:r[k]for k in ('bytes','sha256')}for r in q['fixed_inputs']),'all complete real fixed input bytes')
 guard_raw=(INTEGRATION.parent/'ORIGINAL_NO_EFFECTS.py').read_bytes();G=mod('_source_install_original_noeffects',guard_raw)
 calls=[]
 def read(r):calls.append(r);return table[r['path']]
 with G.NoEffects()as guard:files,proof=M.derive_install(read,packet)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','exact whole derive without any effects')
 need(len(calls)==q['fixed_input_count']==312 and sum(r['bytes']for r in calls)==75211984 and calls==q['fixed_inputs'],'all312 fixed whole reads in exact order')
 need(set(files)==set(q['output_pins'])and all(files[n]==(HERE/'stage'/n).read_bytes()for n in files),'all exact26 production payloads')
 positive=dict(ordered_reads=len(calls),input_bytes=sum(r['bytes']for r in calls),complete_files=len(files),whole_inverse_checks=len(proof['whole_inverse_checks']),AST_count=len(proof['AST']),proof=pin(enc(proof)))
 negative=[]
 def refuse(name,call):
  calls.clear()
  with G.NoEffects()as guard:
   try:call()
   except (ValueError,AssertionError,KeyError)as error:message=str(error)
   else:raise AssertionError('accepted '+name)
  need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','refusal before filesystem/process effects')
  negative.append(dict(name=name,rejected=True,error=message,whole_reads=len(calls),effects=0))
 for name,change in [('unbound_predecessors',lambda x:x['request'].__setitem__('ready',False)),('increased_CPU',lambda x:x['request']['resource'].__setitem__('cpu_seconds',16)),('increased_SOURCE_budget',lambda x:x['request']['SOURCE_resource'].__setitem__('timeout_seconds',181)),('increased_outer_budget',lambda x:x['request']['outer_resource'].__setitem__('timeout_seconds',421)),('removed_fixed_input',lambda x:x['request']['fixed_inputs'].pop())]:
  wrong=copy.deepcopy(packet);change(wrong);refuse(name,lambda wrong=wrong:M.derive_install(read,wrong))
 wrong=copy.deepcopy(packet);wrong['bundle_zlib_base64']=base64.b64encode(base64.b64decode(wrong['bundle_zlib_base64'])[:-1]).decode();refuse('truncated_complete_bundle',lambda:M.derive_install(read,wrong))
 for name,path in [('changed_original_SOURCE',q['original_stage']['SOURCE_CURRENT.py']['path']),('changed_current_tensor',q['current_endpoint']['source_index']['path'].rsplit('/',1)[0]+'/candidate/client14/heptatorch/_tensor.py'),('changed_actual_Client_report',q['actual_reports']['client_report']['path']),('changed_actual_Query_report',q['actual_reports']['query_report']['path'])]:
  saved=table[path];table[path]=saved+b'\n'
  try:refuse(name,lambda:M.derive_install(read,packet))
  finally:table[path]=saved
 cached={p:table[p]for p in q['cache_paths']}
 for name,role,field,value in [('Client_not_PASS','client_report','status','FAIL'),('Client_false_SOURCE_qualification','client_report','full_SOURCE_admission','PASS'),('Query_not_PASS','query_report','status','FAIL'),('Query_model_execution_relabel','query_report','model_executed',True),('source110_false_native_claim','source110_report','source_compiler_linker_native_executed',True)]:
  wrong=dict(cached);j=json.loads(wrong[q['actual_reports'][role]['path']]);j[field]=value;wrong[q['actual_reports'][role]['path']]=enc(j);refuse(name,lambda wrong=wrong:M.install_validate_actual(q,files,wrong))
 bundle=json.loads(zlib.decompress(base64.b64decode(packet['bundle_zlib_base64'])));v=json.loads(bundle['proofs']['stage/RUN_SOURCE_CURRENT.py.inverse.json']);bad=copy.deepcopy(v);bad['edits'][0]['offset']+=1
 refuse('altered_full_original_RUN_inverse',lambda:M.install_inverse(bad,v['before']['whole_utf8'].encode(),v['after']['whole_utf8'].encode()))
 # Independently reconstruct the complete additive source and its reverse.
 whole=json.loads((HERE/'install-v2/CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json').read_bytes());before=whole['before']['whole_utf8'].encode();value=before
 for e in whole['edits']:
  at=e['offset'];x=e['before_utf8'].encode();y=e['after_utf8'].encode();need(pin(value)==e['input']and value[at:at+len(x)]==x,'full installer forward input');value=value[:at]+y+value[at+len(x):];need(pin(value)==e['output'],'full installer forward output')
 need(value==code,'entire candidate installer reconstructed')
 for e in reversed(whole['edits']):
  at=e['offset'];x=e['before_utf8'].encode();y=e['after_utf8'].encode();need(pin(value)==e['output']and value[at:at+len(y)]==y,'full installer reverse input');value=value[:at]+x+value[at+len(y):];need(pin(value)==e['input'],'full installer reverse output')
 need(value==before==(INTEGRATION/'MATERIALIZE_SOURCE110.v2.py').read_bytes(),'entire original39823 restored')
 original_top=top(before);new_top=top(code);need(all(new_top[n]==b for n,b in original_top.items()),'every original full helper/function/class retained unchanged')
 args=json.loads((HERE/'install-v2/SOURCE_INSTALL_EXECUTION_ARGS.v2.json').read_bytes());need(args['args'][-1].encode()==code and args['stdin'].encode()==(HERE/'SOURCE_INSTALL_PACKET.json').read_bytes(),'whole exact installation tool projection')
 outer_raw=(HERE/'SOURCE_EXECUTION_ARGS.json').read_bytes();need(json.loads(outer_raw)==q['outer_args']and pin(outer_raw)=={k:q['outer_launch'][k]for k in ('bytes','sha256')},'entire original-resource outer projection')
 oldouter=json.loads((HERE/'ORIGINAL_OUTER_LAUNCH.json').read_bytes());need({k:v for k,v in q['outer_args'].items()if k not in ('args','cwd','idempotency_key')}=={k:v for k,v in oldouter.items()if k not in ('args','cwd','idempotency_key')},'only explicit outer identity/path fields changed')
 report=dict(schema='r54.matching-inspection.source26-install-complete-local-check.v1',status='PASS_COMPLETE312_REAL_INPUTS_AND_SIXTEEN_REFUSALS',candidate=pin(code),packet=pin((HERE/'SOURCE_INSTALL_PACKET.json').read_bytes()),positive=positive,negative_controls=negative,negative_count=len(negative),whole_installer_inverse_steps=4,all_original_functions_preserved=sorted(original_top),original_resource=q['resource'],original_SOURCE_resource=q['SOURCE_resource'],original_outer_resource=q['outer_resource'],elapsed_seconds=time.monotonic()-started,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 need(len(negative)==16,'all16 meaningful refusal boundaries')
 raw=enc(report);p=HERE/'install-v2/SOURCE_INSTALL_LOCAL_CHECK.v2.json';need(not p.exists(),'new exact check result')
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'whole local result');print(json.dumps(dict(path=str(p),**pin(raw),positive=positive,refusals=len(negative)),sort_keys=True))
if __name__=='__main__':main()
