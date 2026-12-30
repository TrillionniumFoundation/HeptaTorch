"""Freeze every original SOURCE stage role with explicit matching-client lineage."""
import ast,copy,hashlib,json,os
from pathlib import Path
HERE=Path(__file__).parent
OLD=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration/original-stage')
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2/prepared')
CLIENT=HERE.parent/'expected-client'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r54-matching-inspection-source-controls-v2'
PROPOSAL=H+'/r54-matching-inspection-source-proposal-v2'
ACTUAL=H+'/r54-matching-inspection-source-actual-v2'
OLD_STAGE=H+'/r54-c8fd-source-controls-v5'
NAME='r54-matching-inspection-source-v2'
UNIT='heptatorch-r47-c188-'+NAME+'-followupv2.service'
OLD_UNIT='heptatorch-r47-c188-r54-c8fd-source-v5-followupv2.service'
RESOURCE=dict(timeout_seconds=180,memory_max_bytes=2147483648)
SCOPE='PHYSICAL_MATCHING_INSPECTION_AND_COMPLETE_ORIGINAL_POPULATIONS'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def compact(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(name,b):
 p=HERE/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable complete local output '+name)
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback');return dict(path=str(p),**pin(b))
def embedded(value):
 rows={}
 def walk(v):
  if type(v)is dict:
   if {'path','bytes','sha256'}<=set(v):
    r=dict(path=v['path'],**ident(v));need(r['path']not in rows or rows[r['path']]==r,'one complete embedded identity');rows[r['path']]=r
   for x in v.values():walk(x)
  elif type(v)is list:
   for x in v:walk(x)
 walk(value);return rows
def functions(raw):
 out={}
 for n in ast.parse(raw).body:
  if isinstance(n,(ast.FunctionDef,ast.ClassDef)):out[n.name]=b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 return out
class Patch:
 def __init__(self,name,b):self.name=name;self.before=b;self.body=b;self.edits=[]
 def replace(self,a,b,why,count=1):
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  need(a and a!=b and self.body.count(a)==count,'exact edit occurrence count: '+self.name+' / '+why)
  start=0
  for _ in range(count):
   at=self.body.index(a,start);old=self.body;self.body=old[:at]+b+old[at+len(a):]
   need(self.body[at:at+len(b)]==b and self.body[:at]+a+self.body[at+len(b):]==old,'entire positional source inverse')
   self.edits.append(dict(ordinal=len(self.edits)+1,reason=why,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=pin(old),output=pin(self.body)))
   start=at+len(b)
 def all(self,a,b,why):
  x=a.encode()if isinstance(a,str)else a;self.replace(a,b,why,self.body.count(x))
 def assign(self,name,value):
  n=next(n for n in ast.parse(self.body).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name)
  a=b''.join(self.body.splitlines(keepends=True)[n.lineno-1:n.end_lineno]);b=(name+'='+compact(value)+'\n').encode()
  self.replace(a,b,'exact '+name+' identity binding')
 def finish(self):
  ast.parse(self.body);compile(self.body,self.name,'exec');b=self.body
  for e in reversed(self.edits):
   x,y=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(b)==e['output']and b[at:at+len(y)]==y,'entire reverse stage');b=b[:at]+x+b[at+len(y):];need(pin(b)==e['input'],'entire reverse result')
  need(b==self.before,'entire original source restored')
  a,c=functions(self.before),functions(self.body)
  return self.body,dict(schema='r54.matching-inspection.source-stage-whole-code-inverse.v1',name=self.name,before=dict(pin(self.before),whole_utf8=self.before.decode()),after=dict(pin(self.body),whole_utf8=self.body.decode()),edits=self.edits,whole_forward_inverse=True,unchanged_complete_definitions=sorted(n for n in a if c.get(n)==a[n]),changed_complete_definitions=sorted(n for n in a if c.get(n)!=a[n]),added_complete_definitions=sorted(set(c)-set(a)))
def main():
 old_manifest_raw=(OLD/'CONTROL_MANIFEST.json').read_bytes();old_manifest=json.loads(old_manifest_raw)
 need(pin(old_manifest_raw)==dict(bytes=4668,sha256='b0d24271fcb4fc153499db69392aaf7011e85fc7b08a24f3b3e0ece5c7ce886a'),'entire original stage manifest')
 original={n:(OLD/n).read_bytes()for n in old_manifest['files']}
 need(len(original)==23 and all(pin(b)==old_manifest['files'][n]for n,b in original.items()),'all23 original controls whole bytes')
 files=dict(original);proofs={};old_json={n:json.loads(b)for n,b in original.items()if n.endswith('.json')}
 def code(p):
  body,inverse=p.finish();files[p.name]=body;proofs[p.name]=inverse;return pin(body)
 def metadata(n,v):
  b=enc(v);a=files.get(n);files[n]=b
  if a is not None and a!=b:proofs[n]=dict(schema='r54.matching-inspection.source-stage-whole-metadata-inverse.v1',name=n,before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),changed_top_level_fields=sorted(k for k in set(json.loads(a))|set(v)if json.loads(a).get(k)!=v.get(k)),whole_original_object_recoverable=True)
  return pin(b)
 def row(n):return dict(path=STAGE+'/'+n,**pin(files[n]))
 qcontract=json.loads((QUERY/'PRODUCER_CONTRACT.json').read_bytes());qc=json.loads((QUERY/'QUERY_ASSET_UNIT_BINDING.json').read_bytes())
 need(qcontract['stage_name']==NAME and qcontract['unit']==UNIT and qcontract['resource']==RESOURCE,'same independently fixed stage/unit/resources')
 shared=json.loads((HERE/'prepared/SHARED_PRODUCER_CONTRACT.json').read_bytes());static=json.loads((HERE/'prepared/CURRENT_STATIC_REQUEST.json').read_bytes())
 client=json.loads((CLIENT/'CLIENT_INPUT_HANDOFF.prepared.json').read_bytes())
 for n in('CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'):files[n]=(HERE/'prepared'/n).read_bytes()
 need(row('CURRENT_TARGET_INTEGRATION.py')==shared['helper']and row('CURRENT_STATIC_REQUEST.json')==shared['static_request']and row('CURRENT_PHYSICAL_GATE.py')==shared['physical_gate'],'exact whole shared controller and request')
 ep=shared['current_endpoint'];need(ep==qcontract['current_endpoint']and client['source_index']==ep['source_index'],'same complete new endpoint')
 assets=copy.deepcopy(old_json['CURRENT_ASSETS.json']);assets['source_unit']=UNIT;assets['client'].update(client['client'])
 need(len(embedded(assets))==38 and assets['resource']==RESOURCE,'all38 original asset roles remain finite')
 metadata('CURRENT_ASSETS.json',assets)
 for n,const in [('FULL_SEMANTIC_CORE_CURRENT.py','CURRENT_UNIT'),('CORE_GROUP_TASK_CURRENT.py','UNIT')]:
  p=Patch(n,original[n]);p.assign(const,UNIT);p.assign('CURRENT_MANIFEST',pin(files['CURRENT_ASSETS.json']));code(p)
  need(functions(original[n])==functions(files[n]),'all complete original Core/model/task definitions unchanged')
 for n,rel in [('PAGE_CURSOR_QUERY_INTEGRATION.py','query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py'),('PAGE_CURSOR_QUERY_GROUP_TASK.py','query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py'),('PAGE_CURSOR_QUERY_INPUTS.json','PAGE_CURSOR_QUERY_INPUTS.json'),('QUERY_ASSET_UNIT_BINDING.json','QUERY_ASSET_UNIT_BINDING.json')]:
  b=(QUERY/rel).read_bytes();files[n]=b
  proofs[n]=dict(schema='r54.matching-inspection.independently-frozen-query-stage-copy.v1',before=pin(original[n]),after=pin(b),producer_contract=dict(bytes=89649,sha256='e3fe11663dff0116e82aae9f3dc87d658650e7070b729a2e6e0f950443784fcb'),whole_byte_equal_to_independent_payload=True,source_relative_path=rel)
 p=Patch('CURRENT_SOURCE_SUPPORT.py',original['CURRENT_SOURCE_SUPPORT.py']);p.assign('UNIT',UNIT);p.assign('CORE_MANIFEST',pin(files['CURRENT_ASSETS.json']));p.assign('QUERY_ASSET_REPORT',ident(qcontract['query_asset_manifest']))
 p.all('"r54-c8fd-source-v5"',repr(NAME),'same explicit stage name')
 p.all('575611','592107','all22 complete independently fixed Query payload bytes')
 p.all('963887','1043317','all26 complete independently fixed Query roles')
 p.all('111614472','111617467','all original587 reads with exact2995-byte current-only delta');code(p)
 p=Patch('AI_SOURCE_IO.py',original['AI_SOURCE_IO.py']);p.assign('QUERY_PIN',ident(qcontract['modules']['query']))
 query_packet=json.loads((QUERY/'PAGE_CURSOR_QUERY_INPUTS.json').read_bytes())
 p.assign('QUERY_GROUPS_ROW',query_packet['page_inputs']['original_query_integration'])
 add=(HERE/'IO_LINEAGE_METHOD.py.txt').read_bytes()
 p.replace(' def verify_query_controller_derivation(self):\n',add+b' def verify_query_controller_derivation(self):\n','explicit whole old/new source lineage for retained original SSA inverse')
 p.replace('  v=parse(self.read(spec["whole_inverse"]["path"],spec["whole_inverse"]))\n','  v=parse(self.read(spec["whole_inverse"]["path"],spec["whole_inverse"]))\n  matching=self.matching_source_lineage()\n','recompute complete new Query endpoint before original SSA relation')
 p.replace('   and v["source_endpoint"]==self.settings["current_endpoint"]\n','   and v["source_endpoint"]==matching["original_endpoint"]and matching["current_endpoint"]==self.settings["current_endpoint"]\n   and v["current_runtime"]==matching["original_runtime"]\n','keep original SSA proof historical endpoint and explicit whole-byte current HIA equality')
 p.replace('   original_case_VM_and_mutant_callables_unchanged=True,full_SOURCE_admission=None)\n','   original_case_VM_and_mutant_callables_unchanged=True,matching_source_lineage=matching,full_SOURCE_admission=None)\n','report current lineage without altering the retained three source-identity inverses');code(p)
 # Original1046 aliases and all169 real directory mappings remain untouched.
 io=copy.deepcopy(old_json['IO_BINDINGS.json']);io.update(stage_root=STAGE,source_output=PROPOSAL,actual_output=ACTUAL,current_endpoint=ep)
 for v in io['model_relocation'].values():v['path']=STAGE+'/'+Path(v['path']).name
 io['original_query']=qcontract['modules']['query'];io['original_ssa']=query_packet['page_inputs']['model_controller']
 io['query_controller_relation']['original_model']=query_packet['page_inputs']['original_model']
 io['query_controller_relation']['whole_inverse']=qc['whole_control_inverses']['WHOLE_MODEL_INVERSE.json']
 current={r['path']:r for r in io['current_inputs']}
 def include(rows):
  for r in rows:
   value=dict(path=r['path'],**ident(r));need(value['path']not in current or current[value['path']]==value,'same exact finite input identity');current[value['path']]=value
 include(qcontract['endpoint_read_rows']);include(qcontract['all26_control_rows']);include(embedded(assets).values())
 include([qcontract['query_inputs'],qcontract['query_asset_manifest']]);include([static['matching_revision'][k]for k in('original_request','original_helper','query_integration')])
 client_outputs=json.loads((HERE.parent/'EXPECTED_CLIENT_OUTPUTS.json').read_bytes())
 client_root=H+'/r54-matching-inspection-client-inputs-v1'
 include([dict(path=client_root+'/'+n,**v)for n,v in client_outputs.items()])
 io['current_inputs']=[current[k]for k in sorted(current)if not k.startswith(STAGE+'/')]
 io['current_input_count']=len(io['current_inputs']);io['current_input_bytes']=sum(r['bytes']for r in io['current_inputs'])
 need(io['input_count']==1046 and io['input_bytes']==249582537 and io['directory_count']==169 and len(io['closed_scope_counts'])==10 and io['resource']==RESOURCE,'entire original IO population and resources')
 metadata('IO_BINDINGS.json',io)
 # Remaining SOURCE and outer edits are generated from exact whole original spans.
 prepare_runners(original,files,proofs,row,code,metadata,ep,qcontract,shared,io)
 ci=copy.deepcopy(old_json['CURRENT_INPUTS.json']);ci.update(current_endpoint=ep,core_assets=row('CURRENT_ASSETS.json'),source=row('SOURCE_CURRENT.py'),support=row('CURRENT_SOURCE_SUPPORT.py'),static_request=row('CURRENT_STATIC_REQUEST.json'),query_inputs=qcontract['query_inputs'],query_asset_manifest=qcontract['query_asset_manifest'])
 ci['modules'].update(helper=row('CURRENT_TARGET_INTEGRATION.py'),core=row('FULL_SEMANTIC_CORE_CURRENT.py'),core_task=row('CORE_GROUP_TASK_CURRENT.py'),**qcontract['modules'])
 metadata('CURRENT_INPUTS.json',ci)
 run=copy.deepcopy(old_json['RUN_SOURCE_INPUTS.json']);run.update(actual_output=ACTUAL,proposal_output=PROPOSAL,io_bindings=row('IO_BINDINGS.json'));run['stage'].update(name=NAME,unit=UNIT)
 run['stage']['command']=[s.replace(OLD_STAGE,STAGE).replace(H+'/r54-c8fd-source-proposal-v5',PROPOSAL)for s in run['stage']['command']]
 need(run['stage']['timeout_seconds']==180 and run['stage']['memory_max_bytes']==2147483648,'unchanged actual SOURCE bound')
 metadata('RUN_SOURCE_INPUTS.json',run)
 manifest=copy.deepcopy(old_manifest);manifest['files']={n:pin(b)for n,b in sorted(files.items())};manifest['explicit_io_settings']=row('IO_BINDINGS.json')
 need(set(files)==set(original)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'}and len(files)==26,'all23 original execution roles plus two explicit shared controls')
 need(manifest['resource']==RESOURCE and manifest['full_SOURCE_admission']is None,'unqualified input controls')
 files['CONTROL_MANIFEST.json']=enc(manifest)
 proofs['CONTROL_MANIFEST.json']=dict(schema='r54.matching-inspection.stage-manifest-whole-metadata-inverse.v1',before=dict(pin(old_manifest_raw),whole_utf8=old_manifest_raw.decode()),after=dict(pin(files['CONTROL_MANIFEST.json']),whole_utf8=files['CONTROL_MANIFEST.json'].decode()),original23_retained=True,added_roles=['CURRENT_PHYSICAL_GATE.py','CURRENT_STATIC_REQUEST.json','CURRENT_TARGET_INTEGRATION.py'])
 rows=[]
 for n,b in sorted(files.items()):rows.append(dict(name=n,H=dict(path=STAGE+'/'+n,**pin(b)),local=write('stage/'+n,b)))
 for n,v in sorted(proofs.items()):write('inverses/'+n+'.inverse.json',enc(v))
 handoff=dict(schema='r54.matching-inspection.complete-source-stage-producer.v1',status='PREPARED_ONLY_UNQUALIFIED',stage=STAGE,stage_name=NAME,unit=UNIT,source_output=PROPOSAL,actual_output=ACTUAL,current_endpoint=ep,resource=RESOURCE,original_execution_roles=23,additional_shared_roles=3,complete_files=27,files=rows,whole_current_inputs=io['current_inputs'],current_input_count=io['current_input_count'],current_input_bytes=io['current_input_bytes'],original_final_roles=587,original_final477_bytes=78620494,new_final110_bytes=32996973,new_final_total_bytes=111617467,query_original_SSA_inverse_bytes_retained=True,new_query_lineage_reexecuted_before_SSA_relation=True,model_executed=False,H_executed=False,full_SOURCE_admission=None)
 print(json.dumps(write('SOURCE_STAGE_HANDOFF.prepared.json',enc(handoff)),sort_keys=True))

def prepare_runners(original,files,proofs,row,code,metadata,ep,qcontract,shared,io):
 def local_assign(p,fn,key,value):
  f=next(n for n in ast.parse(p.body).body if isinstance(n,ast.FunctionDef)and n.name==fn)
  n=next(n for n in f.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id==key)
  a=b''.join(p.body.splitlines(keepends=True)[n.lineno-1:n.end_lineno]);indent=a[:len(a)-len(a.lstrip())]
  p.replace(a,indent+key.encode()+b'='+compact(value).encode()+b'\n','exact '+fn+'/'+key+' whole identity')
 def io_binding(p):
  local_assign(p,'bind_ai_io','helper_row',row('AI_SOURCE_IO.py'));local_assign(p,'bind_ai_io','settings_row',row('IO_BINDINGS.json'))
  p.all(OLD_STAGE,STAGE,'new closed execution stage directory')
  p.replace('"PAGE_CURSOR_QUERY_INPUTS.json","QUERY_ASSET_UNIT_BINDING.json"},"all twenty-three new execution controls and complete manifest"',
   '"PAGE_CURSOR_QUERY_INPUTS.json","QUERY_ASSET_UNIT_BINDING.json","CURRENT_TARGET_INTEGRATION.py","CURRENT_STATIC_REQUEST.json","CURRENT_PHYSICAL_GATE.py"},"all23 original roles plus three exact shared controls and complete manifest"',
   'retain complete original23 and explicitly include both new shared inputs')
 p=Patch('SOURCE_CURRENT.py',original['SOURCE_CURRENT.py']);io_binding(p)
 p.all('111614472','111617467','exact new complete587 final byte count with original role plan')
 p.all('PHYSICAL_CANONICAL_E04B_C8FD_AND_COMPLETE_ORIGINAL_POPULATIONS',SCOPE,'explicit current matching-client physical scope')
 code(p)
 # All original SOURCE definitions outside main and its added explicit IO adapter survive byte-for-byte.
 before,after=functions(original['SOURCE_CURRENT.py']),functions(files['SOURCE_CURRENT.py'])
 need(all(before[n]==after[n]for n in before if n not in('main','bind_ai_io')),'all original reader writer scheduler tail and model helpers unchanged')
 p=Patch('RUN_SOURCE_CURRENT.py',original['RUN_SOURCE_CURRENT.py'])
 p.assign('UNIT',UNIT);p.assign('SCOPE',SCOPE);p.assign('EP',ep)
 controls=dict(core=pin(files['FULL_SEMANTIC_CORE_CURRENT.py']),core_task=pin(files['CORE_GROUP_TASK_CURRENT.py']),helper=pin(files['CURRENT_TARGET_INTEGRATION.py']),query=ident(qcontract['modules']['query']),query_task=ident(qcontract['modules']['query_task']))
 p.assign('CONTROL_PINS',controls);p.assign('SOURCE_CURRENT',pin(files['SOURCE_CURRENT.py']));p.assign('SUPPORT',pin(files['CURRENT_SOURCE_SUPPORT.py']))
 p.all('"r54-c8fd-source-v5"',repr(NAME),'one exact new SOURCE stage and unchanged original service rules')
 p.all('32993978','32996973','all110 complete new source byte sum independently recomputed')
 p.all('111614472','111617467','original477 plus exact new110 complete byte sum')
 io_binding(p)
 # New16->new16->old16->selected18 is explicit, while the original old16 ancestry is still checked.
 a=''' need(len(source)==len(origin)==16 and len(selected)==18
  and source["parent_index"]==origin["parent_index"]==origin["original_index"]==q["current_relation"]["selected_index"],
  "entire canonical16/origin16/selected18 ancestry")'''
 b=''' old_current=endpoint["original_current_endpoint"]
 need(len(source)==len(origin)==len(old_current["index"])==len(old_current["origin"])==16 and len(selected)==18
  and source["original_index"]==EP["original_index"]
  and source["parent_index"]==origin["parent_index"]==origin["original_index"]==old_current["endpoint"]["source_index"]
  and old_current["index"]["parent_index"]==old_current["origin"]["parent_index"]==old_current["origin"]["original_index"]==q["current_relation"]["selected_index"],
  "complete new16/new16/original16/original16/selected18 ancestry")
 need(endpoint["matching_inspection_lineage"]["current_endpoint"]==EP
  and endpoint["matching_inspection_lineage"]["original_endpoint"]==old_current["endpoint"]
  and endpoint["matching_inspection_lineage"]["unchanged_members"]==109
  and len(endpoint["matching_inspection_lineage"]["changed_members"])==1,
  "complete independently recalculated matching source lineage")'''
 p.replace(a,b,'extend exact original ancestry to the explicitly new source revision')
 a=functions(p.body)['verify_current_construction'];b=a
 # These references occur only in the current constructor. The whole prior47 verifier is unchanged.
 need(b.count(b'endpoint["map"]["original_index_bytes"]')==2 and b.count(b'endpoint["map"]["original_origin_index_bytes"]')==2,'only current index provenance references')
 b=b.replace(b'endpoint["map"]["original_index_bytes"]',b'endpoint["endpoint"]["source_index"]')
 b=b.replace(b'endpoint["map"]["original_origin_index_bytes"]',b'endpoint["endpoint"]["original_index"]')
 anchor=b' Prior=endpoint["prior_helper"];prior_q=endpoint["prior_request"];prior=endpoint["prior_endpoint"]\n'
 addition=''' need(value["matching_inspection_lineage"]==endpoint["matching_inspection_lineage"],
  "entire actual construction lineage equals freshly rerun original and current endpoints")
 old_current=endpoint["original_current_endpoint"];old_indexes=value["matching_original_current_raw_indexes"]
 need(set(old_indexes)=={"source","origin"},"both complete original current index envelopes retained")
 for name,key,obj in(("source","source_index","index"),("origin","original_index","origin")):
  row=old_current["endpoint"][key];record=old_indexes[name];raw=record["whole_utf8"].encode()
  need(set(record)=={"row","local_copy","whole_utf8","parsed"}and record["row"]==record["local_copy"]==row
   and pin(raw)==ident(row)and raw==S.read(row["path"],row)and parse(raw)==record["parsed"]==old_current[obj],
   "every original current index byte and ancestry field independently checked")
'''.encode()
 need(b.count(anchor)==1,'unique original construction entry');b=b.replace(anchor,addition+anchor,1)
 anchor=b' need(static["counts"]==COUNTS and static["all14_limits"]==LIMITS and static["unit_function_instances"]==4498\n'
 addition=b' need(static["matching_inspection_lineage"]==endpoint["matching_inspection_lineage"],"complete final static matching lineage independently bound")\n'
 need(b.count(anchor)==1,'unique complete static count gate');b=b.replace(anchor,addition+anchor,1)
 anchor=b' return dict(all_six_original_raw_indexes_verified=True,all110_current_members_verified=True,\n'
 addition=b' return dict(all_six_original_raw_indexes_verified=True,all110_current_members_verified=True,\n  complete_matching_lineage_independently_recomputed=True,both_original_current_raw_indexes_verified=True,\n'
 need(b.count(anchor)==1,'unique original construction return');b=b.replace(anchor,addition,1)
 check=(HERE/'OUTER_MATCHING_BINDING_CHECK.py.txt').read_bytes()
 anchor=b' return dict(all_six_original_raw_indexes_verified=True,all110_current_members_verified=True,\n'
 need(b.count(anchor)==1,'one complete outer matching binder review entry');b=b.replace(anchor,check+anchor,1)
 p.replace(a,b,'retain full original construction verification and add exact matching ancestry/raw-index checks')
 p.replace('all1046 original inputs, all187 declared current inputs, all10 real directory closures and the complete stage independently reread',
  'all1046 original inputs, every explicitly declared current input, all10 real directory closures and the complete stage independently reread',
  'describe the complete expanded finite input population accurately')
 code(p)
 need(functions(original['RUN_SOURCE_CURRENT.py'])['verify_prior47_construction_bytes']==functions(files['RUN_SOURCE_CURRENT.py'])['verify_prior47_construction_bytes'],
  'whole prior47 source inverse algorithm and every original predicate unchanged')

if __name__=='__main__':main()
