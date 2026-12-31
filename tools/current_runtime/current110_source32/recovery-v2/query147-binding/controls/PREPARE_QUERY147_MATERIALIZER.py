"""Adapt the original full27 Query installer by exact identities and full source inverses."""
import ast,base64,copy,hashlib,json,os,types
from pathlib import Path
ROOT=Path('/tmp/heptatorch-source32-query147-binding-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def source_function(s,name):return ast.get_source_segment(s,next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name==name))
def main():
 prepared=ROOT/'prepared-v4';settings=json.loads((ROOT/'SETTINGS.json').read_bytes());QR=settings['query_root'];H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1';prefix=H+'/r56-current110-source147-query-v1'
 originals={n:(ROOT/'original-bootstrap'/n).read_bytes()for n in('MATERIALIZE.py','REQUEST.json','QUERY_ASSETS.json','QUERY_ANCILLARY.json')}
 asset=json.loads(originals['QUERY_ASSETS.json']);extra=json.loads(originals['QUERY_ANCILLARY.json']);asset['output']=extra['output']=QR;values={}
 for f in asset['files']+extra['files']:
  b=(prepared/f['name']).read_bytes();values[f['name']]=b;f.update(path=QR+'/'+f['name'],**pin(b))
  if f['encoding']=='utf-8':f['utf8']=b.decode()
  else:need(f['encoding']=='base64','known original binary encoding');f['data_base64']=base64.b64encode(b).decode()
 total=sum(f['bytes']for f in asset['files']);asset['complete_decoded_bytes']=total
 packet=json.loads(values['PAGE_CURSOR_QUERY_INPUTS.json']);page=packet['page_inputs'];written={n:dict(path=QR+'/'+n,**pin(b))for n,b in values.items()};pfx='query-page-cursor-v1/'
 manifest=dict(schema='r54.c8fd.complete-query-source-asset-binding.v1',asset_count=22,complete_decoded_bytes=total,original_asset_count=17,original_complete_decoded_bytes=290090,unchanged_original_assets=14,derived_original_assets=3,added_assets=5,assets={f['name']:written[f['name']]for f in asset['files']},page_inputs=page,current_endpoint=packet['current_endpoint'],whole_control_inverses={n:written[n]for n in('WHOLE_INTEGRATION_INVERSE.json','WHOLE_TASK_INVERSE.json','WHOLE_MODEL_INVERSE.json')},original_binding=written['PRIOR_QUERY_ASSET_UNIT_BINDING.json'],bound_inputs=written['PAGE_CURSOR_QUERY_INPUTS.json'],original_provenance_documents_preserved=[pfx+'PAGE_CURSOR_QUERY_GROUP_TASK_ADAPTATION.json',pfx+'PAGE_CURSOR_QUERY_INPUTS.template.json',pfx+'README.md'],stage_name=packet['stage_name'],unit=packet['unit'],original_total_resource=packet['resource'],all_python_ast_parsed=True,all_whole_forward_reverse_verified=True,all22_current_final_reads=True,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 manifest_raw=enc(manifest);s=originals['MATERIALIZE.py'].decode();before=s;edits=[]
 def once(a,b,label):
  nonlocal s
  need(s.count(a)==1 and a!=b,'one original materializer preimage '+label);old=s;at=s.index(a);s=s.replace(a,b,1);need(s.count(b)==1 and s.replace(b,a,1)==old,'whole materializer inverse '+label);edits.append(dict(label=label,offset=at,before_utf8=a,after_utf8=b,whole_before=pin(old.encode()),whole_after=pin(s.encode())))
 once('sum(f["bytes"]for f in asset["files"])==705375','sum(f["bytes"]for f in asset["files"])=='+str(total),'complete22 exact payload bytes')
 once('complete_decoded_bytes=705375','complete_decoded_bytes='+str(total),'whole exact actual binding byte total')
 once('("WHOLE_INTEGRATION_INVERSE.json",36)','("WHOLE_INTEGRATION_INVERSE.json",46)','all original and new integration inverse edits')
 once('("WHOLE_TASK_INVERSE.json",18)','("WHOLE_TASK_INVERSE.json",22)','all original and new task inverse edits')
 once('len(factory_inverse["edits"])==7,"all seven exact current factory edits"','len(factory_inverse["edits"])==14,"all fourteen exact original and current factory edits"','all cumulative factory inverse edits')
 once("packet[\"stage_name\"]=='r54-unified-matching-copy-phase64-source-v1'","packet[\"stage_name\"]=="+repr(settings['stage']),'fresh exact stage')
 once("I.K[\"unit\"]=='heptatorch-r47-c188-r54-unified-matching-copy-phase64-source-v1-followupv2.service'","I.K[\"unit\"]=="+repr(settings['unit']),'fresh exact unchanged-budget unit')
 node=next(n for n in ast.walk(ast.parse(s))if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='new_map_guard'for t in n.targets));old_guard=ast.get_source_segment(s,node)
 task=values[pfx+'PAGE_CURSOR_QUERY_GROUP_TASK.py'].decode();start=task.index('  need(endpoint==MATCHING_SOURCE_LINEAGE["current_endpoint"]');end=task.index('\n  def check(v):',start);guard=task[start:end].encode();once(old_guard,'new_map_guard='+repr(guard),'entire new exact map guard with unchanged remaining fork/wait/collection class')
 once("{'bytes': 18257, 'sha256': 'd6793c3bd27b35d998cd2c3a9cafcb5acde2e8f5f8c8e72f2c0a6e9bccd6a450'}",repr(pin(manifest_raw)),'whole exact expected actual asset binding')
 oldfunc={n.name:ast.get_source_segment(before,n)for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)};newfunc={n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)};need(set(oldfunc)==set(newfunc)and all(oldfunc[n]==newfunc[n]for n in oldfunc if n!='main'),'all twelve original non-main helpers unchanged')
 inverse=dict(schema='heptatorch.query147.materializer-whole-inverse.v1',before=dict(pin(before.encode()),whole_utf8=before),after=dict(pin(s.encode()),whole_utf8=s),edits=edits)
 module=types.ModuleType('query147_materializer');exec(compile(s,prefix+'.MATERIALIZE.py','exec'),module.__dict__);module.full_inverse(inverse)
 bs={'MATERIALIZE.py':s.encode(),'QUERY_ASSETS.json':enc(asset),'QUERY_ANCILLARY.json':enc(extra)}
 q=json.loads(originals['REQUEST.json']);oldq=copy.deepcopy(q);q['output']=QR
 for k,n,suffix in [('controller','MATERIALIZE.py','.MATERIALIZE.py'),('asset_bundle','QUERY_ASSETS.json','.ASSETS.json'),('ancillary_bundle','QUERY_ANCILLARY.json','.ANCILLARY.json')]:q[k]=dict(path=prefix+suffix,**pin(bs[n]))
 need(q['resource']==oldq['resource']==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),'original15/30/512MiB unchanged');bs['REQUEST.json']=enc(q)
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',q['controller']['path'],'--request',prefix+'.REQUEST.json','--request-sha256',pin(bs['REQUEST.json'])['sha256']],cwd=H,env={},stdin='',timeout_seconds=35,memory_max_bytes=536870912,nice=19,idempotency_key='r56-current110-source147-query-v1-materialize-original27')
 main_body=source_function(s,'main');a=main_body.index(' asset=parse(bind(q["asset_bundle"]))');b=main_body.index('\n out.mkdir()',a);part=main_body[a:b];runner='def prewrite(q,bind):\n'+part+'\n return dict(values=values,packet=packet,inverses=inverse_rows,ast=ast_rows)\n';ns=dict(module.__dict__);exec(compile(runner,'<original-complete-prewrite>','exec'),ns)
 def evaluate(A,E):
  raw={q['asset_bundle']['path']:enc(A),q['ancillary_bundle']['path']:enc(E)}
  def bind(row):
   value=raw[row['path']];need(pin(value)=={k:row[k]for k in('bytes','sha256')},'exact fixture input row');return value
  Q=copy.deepcopy(q);Q['asset_bundle'].update(pin(raw[Q['asset_bundle']['path']]));Q['ancillary_bundle'].update(pin(raw[Q['ancillary_bundle']['path']]));return ns['prewrite'](Q,bind)
 actual=evaluate(asset,extra);need(actual['values']==values and len(actual['ast'])==8 and len(actual['inverses'])==3,'actual original complete27 prewrite allchecks')
 negatives=[]
 for label,mutate in [('missing-asset',lambda a,e:a['files'].pop()),('changed-whole-asset',lambda a,e:a['files'][0].__setitem__('sha256','0'*64)),('duplicate-path',lambda a,e:a['files'][1].__setitem__('path',a['files'][0]['path'])),('missing-whole-ancillary',lambda a,e:e['files'].pop())]:
  a,e=copy.deepcopy(asset),copy.deepcopy(extra);mutate(a,e)
  try:evaluate(a,e)
  except(AssertionError,ValueError,KeyError,TypeError)as err:negatives.append(dict(name=label,rejected=True,error_type=type(err).__name__,error=str(err)))
  else:raise AssertionError('original prewrite negative accepted '+label)
 out=ROOT/'materializer-v1';need(not out.exists(),'new frozen materializer');out.mkdir()
 def put(n,b):
  p=out/n
  with p.open('xb')as f:f.write(b)
  need(p.read_bytes()==b,'whole frozen output');return dict(path=str(p),**pin(b))
 for n,b in bs.items():put(n,b)
 put('EXPECTED_QUERY_ASSET_UNIT_BINDING.json',manifest_raw);put('LAUNCH.template.json',enc(launch));put('MATERIALIZER_WHOLE_INVERSE.json',enc(inverse));put('REQUEST_WHOLE_ENDPOINT_INVERSE.json',enc(dict(before=dict(pin(originals['REQUEST.json']),whole_utf8=originals['REQUEST.json'].decode()),after=dict(pin(bs['REQUEST.json']),whole_utf8=bs['REQUEST.json'].decode()),resources_unchanged=True)))
 put('PREWRITE_CHECKS.json',enc(dict(status='PASS_ORIGINAL27_PREWRITE_8AST_4REFUSALS_ONLY',all27_whole_payloads_verified=True,original_helpers_unchanged=sorted(n for n in oldfunc if n!='main'),full_inverse_counts=[46,22,3],complete_factory_inverse_steps=14,negative_controls=negatives,original_controller_prewrite_body=pin(part.encode()),materialization_executed=False,models_executed=False,full_SOURCE_admission=None)))
 contract=dict(schema='heptatorch.current110.query147-final-producer-contract.v1',query_output=QR,stage=settings['stage'],unit=settings['unit'],current_endpoint=packet['current_endpoint'],original_resource=q['resource'],bootstrap_rows={n:dict(path=q[k]['path']if k else prefix+'.REQUEST.json',**pin(bs[n]))for n,k in [('MATERIALIZE.py','controller'),('QUERY_ASSETS.json','asset_bundle'),('QUERY_ANCILLARY.json','ancillary_bundle'),('REQUEST.json',None)]},expected_binding=dict(path=QR+'/QUERY_ASSET_UNIT_BINDING.json',**pin(manifest_raw)),all27_rows=written,asset22_total_bytes=total,final26_total_bytes=sum(written[f['name']]['bytes']for f in asset['files'])+sum(written[n]['bytes']for n in('WHOLE_INTEGRATION_INVERSE.json','WHOLE_TASK_INVERSE.json','WHOLE_MODEL_INVERSE.json','PRIOR_QUERY_ASSET_UNIT_BINDING.json')),current_fixed_read_rows=json.loads((prepared/'REPORT.json').read_bytes())['current_fixed_read_rows'],historical_provenance_documents_byte_identical=True,full_SOURCE_admission=None,models_executed=False,materialization_executed=False)
 put('PRODUCER_CONTRACT.json',enc(contract));print(json.dumps(dict(status='PASS_COMPLETE_QUERY147_MATERIALIZER_PREPARATION_ONLY',controller=pin(bs['MATERIALIZE.py']),binding=pin(manifest_raw),asset22_total_bytes=total,final26_total_bytes=contract['final26_total_bytes'],original_helper_count=len(oldfunc)-1,complete_materializer_edits=len(edits))))
if __name__=='__main__':main()
