"""Derive the complete fresh SOURCE27 stage from exact executed v4 bytes."""
import ast,base64,copy,hashlib,json,pathlib,zlib
P=pathlib.Path(__file__).absolute().parent
R=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-recovery-v3')
Q=P.parent/'query/prepared'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
OLD_STAGE=H+'/r54-matching-inspection-source-controls-v4';STAGE=H+'/r54-matching-inspection-source-controls-v5'
OLD_QUERY=H+'/r54-matching-inspection-query-source-controls-v4';QUERY=H+'/r54-matching-inspection-query-source-controls-v5'
OLD_NAME='r54-matching-inspection-source-v4';NAME='r54-matching-inspection-source-v5'
OLD_UNIT='heptatorch-r47-c188-'+OLD_NAME+'-followupv2.service';UNIT='heptatorch-r47-c188-'+NAME+'-followupv2.service'
PROPOSAL=H+'/r54-matching-inspection-source-proposal-v5';ACTUAL=H+'/r54-matching-inspection-source-actual-v5'
RESOURCE=dict(timeout_seconds=180,memory_max_bytes=2147483648)
RENAMES=[(OLD_STAGE,STAGE),(OLD_QUERY,QUERY),(H+'/r54-matching-inspection-source-proposal-v4',PROPOSAL),(H+'/r54-matching-inspection-source-actual-v4',ACTUAL),(OLD_NAME,NAME)]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def compact(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(n,b):
 p=P/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable local output '+n)
 else:
  with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole local readback');return dict(path=str(p),**pin(b))
def rename(b):
 for a,z in RENAMES:b=b.replace(a.encode(),z.encode())
 return b
def defs(b):return {n.name:ast.get_source_segment(b.decode(),n)for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def verify_inverse(v):
 a=v['before']['whole_utf8'].encode();b=v['after']['whole_utf8'].encode();need(pin(a)==ident(v['before'])and pin(b)==ident(v['after']),'whole inverse endpoints');x=a
 for e in v.get('edits',[]):
  before=e.get('before_utf8',e.get('before')).encode();after=e.get('after_utf8',e.get('after')).encode();pi=e.get('input',e.get('whole_before'));po=e.get('output',e.get('whole_after'))
  need(pin(x)==pi,'full forward input');at=e.get('offset',x.find(before));need(at>=0 and x[at:at+len(before)]==before,'full forward span');x=x[:at]+after+x[at+len(before):];need(pin(x)==po,'full forward output')
 if v.get('edits'):need(x==b,'complete forward result')
 else:
  x=b
  if 'changed_top_level_fields'in v:
   aa,bb=json.loads(a),json.loads(b);need(sorted(k for k in set(aa)|set(bb)if aa.get(k)!=bb.get(k))==v['changed_top_level_fields'],'complete metadata difference')
 for e in reversed(v.get('edits',[])):
  before=e.get('before_utf8',e.get('before')).encode();after=e.get('after_utf8',e.get('after')).encode();pi=e.get('input',e.get('whole_before'));po=e.get('output',e.get('whole_after'));at=e.get('offset',x.find(after))
  need(pin(x)==po and at>=0 and x[at:at+len(after)]==after,'full reverse span');x=x[:at]+before+x[at+len(after):];need(pin(x)==pi,'full reverse result')
 if v.get('edits'):need(x==a,'complete original reconstruction')
 return dict(before=pin(a),after=pin(b),steps=len(v.get('edits',[])),whole_inverse=True)
class Patch:
 def __init__(self,n,b):self.name=n;self.before=b;self.body=b;self.edits=[]
 def edit(self,a,z,why,count=1):
  a=a.encode()if isinstance(a,str)else a;z=z.encode()if isinstance(z,str)else z
  need(a!=z and self.body.count(a)==count,'exact code occurrence '+self.name+' '+why)
  start=0
  for _ in range(count):
   at=self.body.index(a,start);old=self.body;self.body=old[:at]+z+old[at+len(a):];need(self.body[:at]+a+self.body[at+len(z):]==old,'whole positional edit reverse')
   self.edits.append(dict(ordinal=len(self.edits)+1,reason=why,offset=at,before_utf8=a.decode(),after_utf8=z.decode(),input=pin(old),output=pin(self.body)));start=at+len(z)
 def paths(self):
  for a,z in RENAMES:
   count=self.body.count(a.encode())
   if count:self.edit(a,z,'exact fresh namespace '+a,count)
 def assign(self,name,value,fn=None):
  scope=ast.parse(self.body).body
  if fn:scope=next(n for n in scope if isinstance(n,ast.FunctionDef)and n.name==fn).body
  n=next(n for n in scope if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name);old=b''.join(self.body.splitlines(keepends=True)[n.lineno-1:n.end_lineno]);indent=old[:len(old)-len(old.lstrip())];new=indent+name.encode()+b'='+compact(value).encode()+b'\n'
  if old!=new:self.edit(old,new,'whole fixed binding '+(fn+'/'if fn else'')+name)
 def proof(self):
  ast.parse(self.body);compile(self.body,self.name,'exec');v=dict(schema='r54.matching.source-v4-v5.complete-code-inverse.v1',name=self.name,before=dict(pin(self.before),whole_utf8=self.before.decode()),after=dict(pin(self.body),whole_utf8=self.body.decode()),edits=self.edits,whole_forward_inverse=True);verify_inverse(v);return v
def main():
 launch=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-v4-preparation/source/preload/LAUNCH.json').read_bytes();need(pin(launch)==dict(bytes=985801,sha256='5a44833b09bb6a38d92ed6ff5d50452a7ed1e721e2462b8c72efc7adb6fbeddd'),'whole actual v4 preload launcher')
 preload=json.loads(json.loads(launch)['stdin']);parts={x['row']['path']:x['utf8'].encode()for x in preload['files']};joined=b''.join(parts[r['path']]for r in preload['bundle']['parts']);need(pin(joined)==preload['bundle']['base64'],'whole old eight parts');packed=base64.b64decode(joined,validate=True);need(pin(packed)==preload['bundle']['compressed'],'old compressed');raw=zlib.decompress(packed);need(pin(raw)==preload['bundle']['decoded'],'old decoded');bundle=json.loads(raw)
 original={n:s.encode()for n,s in bundle['stage'].items()};need(len(original)==27,'whole original stage27');old_request_raw=pathlib.Path('/tmp/heptatorch-d5c0a953b5f8-source-v4-installer/prepared/SOURCE_INSTALL_REQUEST.json').read_bytes();need(pin(old_request_raw)==dict(bytes=357505,sha256='ae6fc407b27159ae0a3fd4c0403430161111d76c522d0c947928666df59f23fc'),'whole executed v4 installer request');old_request=json.loads(old_request_raw);need(all(pin(b)==old_request['output_pins'][n]for n,b in original.items()),'all actual v4 outputs equal frozen successful install authority')
 files=dict(original);proofs=dict(bundle['proofs']);direct={};contract_raw=(Q/'PRODUCER_CONTRACT.json').read_bytes();contract=json.loads(contract_raw)
 need(contract['stage_name']==NAME and contract['unit']==UNIT and contract['query_root']==QUERY and contract['resource']==RESOURCE,'one exact fresh v5 Query contract');query_rows={r['path']:r for r in contract['all26_control_rows']}
 query_values={}
 for row in list(query_rows.values())+[contract['query_inputs'],contract['query_asset_manifest']]:
  name=str(pathlib.PurePosixPath(row['path']).relative_to(QUERY));b=(Q/name).read_bytes();need(pin(b)==ident(row),'whole exact prepared Query role '+name);query_values[row['path']]=b
 def current_row(n):return dict(path=STAGE+'/'+n,**pin(files[n]))
 def rebind(v):
  if isinstance(v,dict):
   if {'path','bytes','sha256'}<=set(v):
    path=v['path']
    if path.startswith(STAGE+'/'):
     n=path[len(STAGE)+1:];need(n in files,'known exact stage row');v.update(pin(files[n]))
    elif path in query_values:v.update(pin(query_values[path]))
   for x in v.values():rebind(x)
  elif isinstance(v,list):
   for x in v:rebind(x)
 def metadata(n,value):
  b=enc(value);old=original[n];files[n]=b
  if b!=old:direct[n]=dict(schema='r54.matching.source-v4-v5.complete-metadata-inverse.v1',name=n,before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(b),whole_utf8=b.decode()),changed_top_level_fields=sorted(k for k in set(json.loads(old))|set(value)if json.loads(old).get(k)!=value.get(k)),whole_original_object_recoverable=True)
 def save(p):files[p.name]=p.body;direct[p.name]=p.proof()
 assets=json.loads(rename(original['CURRENT_ASSETS.json']));need(assets['source_unit']==UNIT and assets['resource']==RESOURCE,'complete original Core asset authority');metadata('CURRENT_ASSETS.json',assets)
 p=Patch('FULL_SEMANTIC_CORE_CURRENT.py',original['FULL_SEMANTIC_CORE_CURRENT.py']);p.paths();p.assign('CURRENT_MANIFEST',pin(files['CURRENT_ASSETS.json']));save(p)
 p=Patch('CORE_GROUP_TASK_CURRENT.py',original['CORE_GROUP_TASK_CURRENT.py']);p.paths();p.assign('CURRENT_MANIFEST',pin(files['CURRENT_ASSETS.json']));save(p)
 for n,rel in [('PAGE_CURSOR_QUERY_INTEGRATION.py','query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py'),('PAGE_CURSOR_QUERY_GROUP_TASK.py','query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py'),('PAGE_CURSOR_QUERY_INPUTS.json','PAGE_CURSOR_QUERY_INPUTS.json'),('QUERY_ASSET_UNIT_BINDING.json','QUERY_ASSET_UNIT_BINDING.json')]:
  files[n]=(Q/rel).read_bytes();direct[n]=dict(schema='r54.matching.source-v4-v5.complete-query-copy.v1',name=n,before=dict(pin(original[n]),whole_utf8=original[n].decode()),after=dict(pin(files[n]),whole_utf8=files[n].decode()),producer_contract=pin(contract_raw),relative_path=rel,whole_copy_equal=True)
 static=json.loads(rename(original['CURRENT_STATIC_REQUEST.json']));rebind(static)
 # Derive the one authoritative matching_revision identity before binding its helper row.
 def helper_K(raw):
  node=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='K')
  need(isinstance(node.value,ast.Call)and isinstance(node.value.func,ast.Attribute)and node.value.func.attr=='loads','original exact JSON K constructor')
  return json.loads(ast.literal_eval(node.value.args[0]))
 original_K=helper_K(original['CURRENT_TARGET_INTEGRATION.py']);previous_static=json.loads(original['CURRENT_STATIC_REQUEST.json'])
 need(pin(enc(previous_static['matching_revision']))==dict(bytes=238388,sha256='e9539344f1ec370cc38072b0c2dc7d4a049517d36ea473838c85939199d8244f'),'entire actual v4 revision contract')
 need(original_K['matching_revision']==dict(bytes=238388,sha256='1545997ffaf9e23593b2c8d8e3c08a8f56be9319803e9353da513099be01591a'),'preserve actual failed v4 stale K identity')
 revision_pin=pin(enc(static['matching_revision']));need(revision_pin['bytes']==238388,'whole original matching revision size')
 p=Patch('CURRENT_TARGET_INTEGRATION.py',original['CURRENT_TARGET_INTEGRATION.py']);p.edit(original_K['matching_revision']['sha256'],revision_pin['sha256'],'bind exact entire new matching_revision contract without changing any predicate');save(p)
 new_K=helper_K(files['CURRENT_TARGET_INTEGRATION.py']);expected_K=copy.deepcopy(original_K);expected_K['matching_revision']=revision_pin
 need(new_K==expected_K and defs(files['CURRENT_TARGET_INTEGRATION.py'])==defs(original['CURRENT_TARGET_INTEGRATION.py']),'all K fields except exact matching_revision digest and every complete helper function unchanged')
 rebind(static);metadata('CURRENT_STATIC_REQUEST.json',static)
 need(static['helper']==current_row('CURRENT_TARGET_INTEGRATION.py')and pin(enc(static['matching_revision']))==new_K['matching_revision'],'final static helper row and entire matching_revision share exact authority')
 p=Patch('CURRENT_SOURCE_SUPPORT.py',original['CURRENT_SOURCE_SUPPORT.py']);p.paths();p.assign('CORE_MANIFEST',pin(files['CURRENT_ASSETS.json']));p.assign('QUERY_ASSET_REPORT',ident(contract['query_asset_manifest']));p.edit('1046531',str(contract['all26_total_bytes']),'complete26 Query final read bytes');save(p)
 p=Patch('AI_SOURCE_IO.py',original['AI_SOURCE_IO.py']);p.paths();p.assign('QUERY_PIN',ident(contract['modules']['query']));save(p)
 io=json.loads(rename(original['IO_BINDINGS.json']));rebind(io);io['current_input_count']=len(io['current_inputs']);io['current_input_bytes']=sum(r['bytes']for r in io['current_inputs']);need(io['current_input_count']==347 and io['current_input_bytes']==157860302,'entire347 finite fixed inputs and exact1089-byte Query inverse delta');metadata('IO_BINDINGS.json',io)
 p=Patch('SOURCE_CURRENT.py',original['SOURCE_CURRENT.py']);p.paths();p.assign('helper_row',current_row('AI_SOURCE_IO.py'),'bind_ai_io');p.assign('settings_row',current_row('IO_BINDINGS.json'),'bind_ai_io');save(p)
 p=Patch('RUN_SOURCE_CURRENT.py',original['RUN_SOURCE_CURRENT.py']);p.paths();p.assign('CONTROL_PINS',dict(core=pin(files['FULL_SEMANTIC_CORE_CURRENT.py']),core_task=pin(files['CORE_GROUP_TASK_CURRENT.py']),helper=pin(files['CURRENT_TARGET_INTEGRATION.py']),query=ident(contract['modules']['query']),query_task=ident(contract['modules']['query_task'])));p.assign('SOURCE_CURRENT',pin(files['SOURCE_CURRENT.py']));p.assign('SUPPORT',pin(files['CURRENT_SOURCE_SUPPORT.py']));p.assign('helper_row',current_row('AI_SOURCE_IO.py'),'bind_ai_io');p.assign('settings_row',current_row('IO_BINDINGS.json'),'bind_ai_io');save(p)
 ci=json.loads(rename(original['CURRENT_INPUTS.json']));rebind(ci);metadata('CURRENT_INPUTS.json',ci)
 run=json.loads(rename(original['RUN_SOURCE_INPUTS.json']));rebind(run);metadata('RUN_SOURCE_INPUTS.json',run)
 manifest=json.loads(rename(original['CONTROL_MANIFEST.json']));manifest['files']={n:pin(b)for n,b in sorted(files.items())if n!='CONTROL_MANIFEST.json'};rebind(manifest);metadata('CONTROL_MANIFEST.json',manifest)
 # Extend the complete original23 cumulative proofs; retain the historical physical and shared prefixes.
 for name,rawproof in list(proofs.items()):
  v=json.loads(rawproof)
  if name.startswith('stage/'):
   n=name[len('stage/'):].removesuffix('.inverse.json')
   if v['schema']=='r54.matching-inspection.independently-frozen-query-stage-copy.v1':v['after']=pin(files[n]);v['producer_contract']=pin(contract_raw);proofs[name]=enc(v).decode();continue
  else:n={'physical/PHYSICAL_GATE_WHOLE_INVERSE.json':'CURRENT_PHYSICAL_GATE.py','shared/SHARED_HELPER_WHOLE_SOURCE_INVERSE.json':'CURRENT_TARGET_INTEGRATION.py','shared/STATIC_REQUEST_WHOLE_METADATA_INVERSE.json':'CURRENT_STATIC_REQUEST.json'}[name]
  need(v['after']['whole_utf8'].encode()==original[n],'complete previous cumulative endpoint '+n)
  if files[n]==original[n]:verify_inverse(v);continue
  v['after']=dict(pin(files[n]),whole_utf8=files[n].decode())
  if v.get('edits'):
   need(n in direct and 'edits'in direct[n],'complete current code edit chain');oldlen=len(v['edits'])
   for i,e in enumerate(direct[n]['edits'],1):e=copy.deepcopy(e);e['ordinal']=oldlen+i;v['edits'].append(e)
   a,c=defs(v['before']['whole_utf8'].encode()),defs(files[n]);v['unchanged_complete_definitions']=sorted(k for k in a if c.get(k)==a[k]);v['changed_complete_definitions']=sorted(k for k in a if c.get(k)!=a[k]);v['added_complete_definitions']=sorted(set(c)-set(a))
  else:
   a,b=json.loads(v['before']['whole_utf8']),json.loads(files[n]);v['changed_top_level_fields']=sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))
  verify_inverse(v);proofs[name]=enc(v).decode()
 need(len(proofs)==18 and len(files)==27,'complete original proof and stage populations')
 checks=[]
 for n,b in files.items():
  if n.endswith('.py'):ast.parse(b,n);compile(b,n,'exec');checks.append(n)
 need(len(checks)==16 and len(manifest['files'])==26 and all(pin(files[n])==x for n,x in manifest['files'].items()),'all16 ASTs and complete26 manifest pins')
 for v in direct.values():
  if v['schema'].endswith('complete-query-copy.v1'):continue
  verify_inverse(v)
 for n in ('CURRENT_PHYSICAL_GATE.py','CHECK_MODELS_RELOCATED.py','MODEL_BINDING_CHECK_RELOCATED.py','MODEL_ENTITY_RELOCATION.py','ORIGINAL_SOURCE_SUPERVISOR.py','SOURCE_SUPERVISOR_CPU_WEIGHT.py','LOCAL_STAGE_ENTRY.py'):need(files[n]==original[n],'entire unchanged authority '+n)
 need(defs(files['CORE_GROUP_TASK_CURRENT.py'])==defs(original['CORE_GROUP_TASK_CURRENT.py']),'whole original Core task unchanged')
 core_before,core_after=defs(original['FULL_SEMANTIC_CORE_CURRENT.py']),defs(files['FULL_SEMANTIC_CORE_CURRENT.py']);need(core_before==core_after,'all complete Core functions including GraphTask and request baseline unchanged')
 for n in ('SOURCE_CURRENT.py','RUN_SOURCE_CURRENT.py'):
  old,new=defs(original[n]),defs(files[n]);expected=['bind_ai_io']if n=='SOURCE_CURRENT.py'else['bind_inputs','bind_ai_io'];need([k for k in old if old[k]!=new[k]]==expected,'exact fixed IO bindings and supervisor stage-name predicate')
  if n=='RUN_SOURCE_CURRENT.py':need(old['bind_inputs'].count(OLD_NAME)==1 and old['bind_inputs'].replace(OLD_NAME,NAME)==new['bind_inputs'],'whole supervisor bind_inputs changes only one exact stage-name literal')
 need(ci['resource']==io['resource']==assets['resource']==manifest['resource']==RESOURCE and {k:run['stage'][k]for k in RESOURCE}==RESOURCE,'all original SOURCE budgets')
 need(run['stage']['unit']==UNIT and run['stage']['name']==NAME and run['actual_output']==ACTUAL and run['proposal_output']==PROPOSAL,'fresh exact SOURCE identity')
 # Directly close the three source-owned revision consumers and every helper locator.
 helper=files['CURRENT_TARGET_INTEGRATION.py'];tree=ast.parse(helper);consumers={}
 for node in tree.body:
  if isinstance(node,ast.FunctionDef):
   hits=[n for n in ast.walk(node)if isinstance(n,ast.Subscript)and isinstance(n.value,ast.Name)and n.value.id=='K'and isinstance(n.slice,ast.Constant)and n.slice.value=='matching_revision']
   if hits:consumers[node.name]=len(hits)
 need(consumers=={'prior_environment':1,'load_endpoint':1,'static_input_plan':1},'all three entire original revision consumers accounted for')
 need(all(ast.get_source_segment(helper.decode(),n)==ast.get_source_segment(original['CURRENT_TARGET_INTEGRATION.py'].decode(),next(v for v in ast.parse(original['CURRENT_TARGET_INTEGRATION.py']).body if isinstance(v,ast.FunctionDef)and v.name==n.name))for n in tree.body if isinstance(n,ast.FunctionDef)),'all helper predicate bodies wholly unchanged')
 helper_rows=[]
 def check_rows(v,where):
  if isinstance(v,dict):
   if {'path','bytes','sha256'}<=set(v)and v['path']==STAGE+'/CURRENT_TARGET_INTEGRATION.py':need(ident(v)==pin(helper),'exact helper consumer row '+where);helper_rows.append(where)
   for key,value in v.items():check_rows(value,where+'/'+key)
  elif isinstance(v,list):
   for i,value in enumerate(v):check_rows(value,where+'/'+str(i))
 for n in ('CURRENT_STATIC_REQUEST.json','CURRENT_INPUTS.json','RUN_SOURCE_INPUTS.json','CONTROL_MANIFEST.json'):check_rows(json.loads(files[n]),n)
 runner_ast=ast.parse(files['RUN_SOURCE_CURRENT.py']);control_node=next(n for n in runner_ast.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='CONTROL_PINS')
 need(ast.literal_eval(control_node.value)['helper']==pin(helper)and helper_rows==['CURRENT_STATIC_REQUEST.json/helper','CURRENT_INPUTS.json/modules/helper']and manifest['files']['CURRENT_TARGET_INTEGRATION.py']==pin(helper),'whole runner, two explicit helper rows, and complete manifest helper pin')
 write('MATCHING_REVISION_BINDING_PROOF.json',enc(dict(schema='r54.matching.source-v5.exact-revision-binding.v1',actual_v4_contract=pin(enc(previous_static['matching_revision'])),actual_v4_K=original_K['matching_revision'],actual_v4_rejected=True,current_contract=revision_pin,current_K=new_K['matching_revision'],complete_revision_utf8=enc(static['matching_revision']).decode(),helper_before=pin(original['CURRENT_TARGET_INTEGRATION.py']),helper_after=pin(helper),all_other_K_fields_unchanged=True,all_helper_functions_byte_identical=True,consumer_counts=consumers,helper_row_consumers=helper_rows,full_SOURCE_admission=None,H_executed=False)))
 for n,b in sorted(files.items()):write('stage/'+n,b)
 for n,s in sorted(proofs.items()):write('cumulative-inverses/'+n, s.encode())
 for n,v in sorted(direct.items()):write('v4-v5-inverses/'+n+'.json',enc(v))
 outbundle=dict(stage={n:b.decode()for n,b in sorted(files.items())},proofs=proofs,query_contract=contract_raw.decode());data=enc(outbundle);write('COMPLETE_SOURCE27_BUNDLE.json',data)
 handoff=dict(schema='r54.matching.source-v5.complete-stage-preparation.v1',status='PREPARED_ONLY',stage=STAGE,stage_name=NAME,unit=UNIT,proposal_output=PROPOSAL,actual_output=ACTUAL,query_root=QUERY,current_endpoint=ci['current_endpoint'],resource=RESOURCE,files={n:dict(path=STAGE+'/'+n,**pin(b))for n,b in sorted(files.items())},proofs={n:pin(s.encode())for n,s in proofs.items()},query_contract=pin(contract_raw),bundle=pin(data),original_stage_files=27,original_execution_roles=23,additional_shared_roles=3,AST=checks,complete_current_inputs=io['current_inputs'],current_input_count=347,current_input_bytes=157860302,query_population=dict(assets=22,asset_bytes=592130,complete_roles=26,complete_role_bytes=contract['all26_total_bytes'],endpoint_reads=231),graph_original_model=pin((R/'core-graph-repair-v1/originals/GRAPH_MODEL.original.py').read_bytes()),graph_local_complete_proof=pin((R/'core-graph-repair-v1/model-fixture/result/COMPLETE_PROOF.json').read_bytes()),Query_actual_materialization=None,SOURCE_executed=False,model_qualification=None,full_SOURCE_admission=None,H_executed=False)
 print(json.dumps(write('SOURCE_STAGE_HANDOFF.prepared.json',enc(handoff)),sort_keys=True))
if __name__=='__main__':main()
