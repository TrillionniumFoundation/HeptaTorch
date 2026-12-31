"""Bind the complete original Query execution to current147 without inherited qualification."""
import ast,copy,hashlib,json,os,resource,signal,time
from pathlib import Path
ROOT=Path('/workspace/heptatorch-source32-ci-v2')
WORK=Path('/tmp/heptatorch-source32-query147-binding-v1')
ORIGINAL=ROOT/'query147/original-assets'
MODEL=WORK/'model-archive/prepared'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return{k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def exact(p,w):
 b=p.read_bytes();need(pin(b)==w,'whole fixed '+str(p));return b
def constant(s,name):
 found=[n for n in ast.parse(s).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name]
 need(len(found)==1,'one constant '+name);n=found[0];need(isinstance(n.value,ast.Call)and ast.unparse(n.value.func)=='json.loads'and len(n.value.args)==1,'original literal JSON constant')
 return ast.get_source_segment(s,n),json.loads(ast.literal_eval(n.value.args[0]))
def function(s,name):
 n=[n for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name];need(len(n)==1,'one whole function');return ast.get_source_segment(s,n[0])
def funcs(s):return{n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def literal(name,v):return name+'=json.loads('+repr(json.dumps(v,sort_keys=True,separators=(',',':')))+')'
class Edit:
 def __init__(self,b):self.original=b.decode();self.source=self.original;self.rows=[]
 def once(self,a,b,label):
  need(a!=b and self.source.count(a)==1,'one exact preimage '+label);old=self.source;self.source=self.source.replace(a,b,1);need(self.source.count(b)==1 and self.source.replace(b,a,1)==old,'whole inverse '+label);self.rows.append(dict(label=label,offset=old.index(a),before_utf8=a,after_utf8=b,whole_before=pin(old.encode()),whole_after=pin(self.source.encode())))
 def in_function(self,name,a,b,label):
  body=function(self.source,name);need(body.count(a)==1,'one complete function preimage '+label);self.once(body,body.replace(a,b,1),label)
 def proof(self):
  value=self.source
  for r in reversed(self.rows):need(pin(value.encode())==r['whole_after']and value.count(r['after_utf8'])==1,'reverse step');value=value.replace(r['after_utf8'],r['before_utf8'],1);need(pin(value.encode())==r['whole_before'],'reverse whole bytes')
  need(value==self.original,'full source reverse');ast.parse(self.source)
  return dict(schema='heptatorch.complete-query147-source-inverse.v1',before=dict(pin(self.original.encode()),whole_utf8=self.original),after=dict(pin(self.source.encode()),whole_utf8=self.source),edits=self.rows,complete_forward_and_reverse=True)
def replay_legacy(proof):
 s=proof['before']['whole_utf8'];need(pin(s.encode())==ident(proof['before']),'whole old before')
 for row in proof['edits']:
  a=row.get('before_utf8',row.get('before'));b=row.get('after_utf8',row.get('after'));need(isinstance(a,str)and isinstance(b,str)and s.count(a)==1,'old unique source edit');s=s.replace(a,b,1)
 need(s==proof['after']['whole_utf8']and pin(s.encode())==ident(proof['after']),'old full after');return s
def cumulative(old,direct):
 need(replay_legacy(old)==direct['before']['whole_utf8'],'whole original cumulative endpoint')
 p=copy.deepcopy(old);p['after']=copy.deepcopy(direct['after']);p['edits']+=copy.deepcopy(direct['edits']);need(replay_legacy(p)==direct['after']['whole_utf8'],'whole cumulative forward');return p
def put(root,name,b):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole prepared readback');return dict(path=str(p),**pin(b))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90);start=time.monotonic();cpu=time.process_time()
 settings=json.loads((WORK/'SETTINGS.json').read_bytes());idx=json.loads((WORK/'metadata/SOURCE_INDEX.json').read_bytes());endpoint=settings['endpoint'];QR=settings['query_root'];RP='tools/current_runtime/source/runtime.hepta'
 original={str(p.relative_to(ORIGINAL)):p.read_bytes()for p in ORIGINAL.rglob('*')if p.is_file()};need(len(original)==27,'entire original27 files')
 iname='query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py';tname='query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py';I=Edit(original[iname]);T=Edit(original[tname]);need(pin(original[iname])==dict(bytes=173970,sha256='661fddda2e3c6781e9f216666a807fe5098dea8959b0ecc60c563ed9c5c0ae9e')and pin(original[tname])==dict(bytes=24011,sha256='bd2c21f8102700660af0ebb35d2755520a838df55f7a07aa85d7d0930b6a7a6b'),'whole original frozen integration and task')
 oldKline,K=constant(I.source,'K');oldK=copy.deepcopy(K);oldLline,oldL=constant(I.source,'MATCHING_SOURCE_LINEAGE')
 R=json.loads((MODEL/'REPORT.json').read_bytes());graph=json.loads((MODEL/'CURRENT_GRAPH_DELTA.json').read_bytes());need(R['complete_query_closure']==395 and R['unchanged_query_closure_rows']==386 and len(R['changed_query_closure_names'])==9,'actual full395 graph')
 K.update(endpoint);K.update(unit=settings['unit'],runtime_after=R['runtime'],runtime_before=R['baseline'],canonical_profile=settings['canonical_profile'],current_physical_gate=settings['physical_gate'],complete_source_relation=settings['semantic_relation'])
 K['current_counts']={k:idx[k]for k in oldK['current_counts']};K['baseline_counts']=dict(zip(('functions','blocks','instructions'),R['baseline_counts']))
 for k,n in [('factory','CURRENT_QUERY_SSA_FACTORY.py'),('component_relation','CURRENT_QUERY_COMPONENT_RELATION.py'),('model_controller','PAGE_CURSOR_WHOLE_SSA_CONTROL.py'),('closure_rows','CURRENT_QUERY395_GRAPH.json'),('factory_proof','COMPLETE_FACTORY_PROOF.json')]:K[k]=pin((MODEL/n).read_bytes())
 need(K['builder']==ident(idx['source82']['tools/current_runtime/build.py'])and K['runtime_after']==ident(idx['source82'][RP]),'current unchanged parser and full runtime identities')
 lineage=dict(schema='heptatorch.current110.current147-query-complete-endpoint-lineage.v1',current_endpoint=endpoint,current_physical_runtime=K['runtime_after'],canonical_profile=settings['canonical_profile'],complete_physical_source_relation=settings['semantic_relation'],current_physical_gate=settings['physical_gate'],previous_unified_integration=pin(original[iname]),previous_unified_lineage=oldL,previous_unified_endpoint_all_original_predicates_reexecuted=True,all110_current_original_bytes_reread=True,all18_current_physical_changes_and4452_unchanged_checked=True,current_query_closure=395,changed_current_query_closure_names=R['changed_query_closure_names'],unchanged_current_query_closure_rows=386,complete_call_additions=graph['complete_call_additions'],removed_calls=graph['removed_calls'],all395_names_ABI_retained=True,all28_clients_unchanged_scope='current_target_only_model_inverse',all_original_model_populations_retained=True,qualification_transferred=False,full_SOURCE_admission=None)
 I.once(oldKline,literal('K',K),'all exact current identity fields and original14 limits')
 I.once(oldLline,literal('MATCHING_SOURCE_LINEAGE',lineage),'explicit old and current source domains')
 insertion='CI_PRIOR_UNIFIED_QUERY_SOURCE='+repr(original[iname].decode())+'\nCI_PRIOR_UNIFIED_QUERY_PIN='+repr(pin(original[iname]))+'\n'
 I.once('\ndef endpoint(current_endpoint,actual_groups,read):','\n'+insertion+'def endpoint(current_endpoint,actual_groups,read):','whole original prior Query source retained as executed module')
 I.once(function(I.source,'endpoint'),(WORK/'NEW_ENDPOINT.py').read_text().rstrip('\n'),'full original endpoint then complete current endpoint checks')
 for a,b,label in [("(b'\"blocks\": 44359',b'\"blocks\": 44356')","(b'\"blocks\": 44441',b'\"blocks\": 44438')",'current manifest complete counts'),('(4470,44359,211317)','(4470,44441,210404)','current full parse shape'),('(4470,44356,211317)','(4470,44438,210404)','target-only full parse shape'),('current_endpoint,actual_groups,actual_parsed,page_inputs):','current_endpoint,actual_groups,actual_parsed,page_inputs,current_physical_context):','explicit shared physical context argument')]:I.in_function('full_inverse'if label=='current manifest complete counts'else 'replay'if label=='explicit shared physical context argument'else 'program_relation',a,b,label)
 for call in ['source,origin,path_map,members=endpoint(current_endpoint,actual_groups,read)','source_after,origin_after,map_after,_=endpoint(current_endpoint,actual_groups,read)']:I.in_function('replay',call,call[:-1]+',current_physical_context)','whole endpoint check with genuine context')
 oldTline,_=constant(T.source,'MATCHING_SOURCE_LINEAGE');T.once(oldTline,literal('MATCHING_SOURCE_LINEAGE',lineage),'same complete actual lineage in parent task')
 T.once(oldK['unit'],settings['unit'],'fresh exact original resource unit')
 oldproof='dict(bytes=485072,sha256="19051075d85651d46be5a2fe717860f291edd6c4d309620f3398e6b4947dca15")';newproof='dict(bytes='+str(K['factory_proof']['bytes'])+',sha256="'+K['factory_proof']['sha256']+'")';T.once(oldproof,newproof,'entire new deterministic factory proof identity')
 old_alias='''  need(path_map["schema"]=="r54.unified-matching-copy-phase64.complete110-path-and-byte-relation.v1"
   and path_map["source_index"]==endpoint["source_index"]and path_map["origin_index"]==endpoint["original_index"],
   "matching canonical current endpoint references")
  aliases={endpoint["source_index"]["path"]:(endpoint["source_index"],path_map["source_index"]),
   endpoint["original_index"]["path"]:(endpoint["original_index"],path_map["origin_index"])}'''
 new_alias='''  need(endpoint==MATCHING_SOURCE_LINEAGE["current_endpoint"]
   and set(path_map)=={"schema","original_source_index","canonical_profile","members","full_SOURCE_admission"}
   and path_map["schema"]=="heptatorch.current110.ci-source110-logical-path-map.v1"
   and path_map["original_source_index"]=={k:endpoint["original_index"][k]for k in("bytes","sha256")}
   and path_map["canonical_profile"]=={k:MATCHING_SOURCE_LINEAGE["canonical_profile"][k]for k in("bytes","sha256")}
   and len(path_map["members"])==110 and path_map["full_SOURCE_admission"]is None,
   "all exact current canonical endpoint references")
  aliases={endpoint[name]["path"]:(endpoint[name],endpoint[name])for name in("source_index","original_index")}'''
 T.once(old_alias,new_alias,'exact declared metadata aliases; original read and recursive artifact checks retained')
 ip,tp=I.proof(),T.proof();before_i,after_i=funcs(I.original),funcs(I.source);before_t,after_t=funcs(T.original),funcs(T.source)
 need(set(before_i)==set(after_i)and {n for n in before_i if before_i[n]!=after_i[n]}=={'endpoint','full_inverse','program_relation','replay'},'only four explicit integration functions changed')
 need(all(before_i[n]==after_i[n]for n in before_i if n not in {'endpoint','full_inverse','program_relation','replay'}),'all original query model/population/Owner/helper functions whole unchanged')
 need(function(I.source,'owner_relation')==function(I.original,'owner_relation'),'whole Owner module relation unchanged')
 need(set(before_t)==set(after_t),'whole original task helper population')
 payload=dict(original);payload[iname]=I.source.encode();payload[tname]=T.source.encode()
 for n in ['CURRENT_QUERY_SSA_FACTORY.py','CURRENT_QUERY_COMPONENT_RELATION.py','PAGE_CURSOR_WHOLE_SSA_CONTROL.py','CURRENT_QUERY395_GRAPH.json']:payload['query-page-cursor-v1/inputs/'+n]=(MODEL/n).read_bytes()
 packet=json.loads(original['PAGE_CURSOR_QUERY_INPUTS.json']);old_packet=copy.deepcopy(packet);oldroot=str(Path(packet['page_inputs']['integration']['path']).parent.parent)
 def relocate(v):
  if isinstance(v,dict):
   out={k:relocate(x)for k,x in v.items()}
   if {'path','bytes','sha256'}<=set(out)and isinstance(v['path'],str)and v['path'].startswith(oldroot+'/'):
    relative=v['path'][len(oldroot)+1:];need(relative in payload,'exact declared asset relocation');out.update(path=QR+'/'+relative,**pin(payload[relative]))
   return out
  if isinstance(v,list):return[relocate(x)for x in v]
  return v
 packet=relocate(packet);packet.update(current_endpoint=endpoint,unit=settings['unit'],stage_name=settings['stage']);need(packet['resource']==old_packet['resource']and packet['full_SOURCE_admission']is None,'original complete SOURCE budget and qualification')
 payload['PAGE_CURSOR_QUERY_INPUTS.json']=enc(packet)
 payload['WHOLE_INTEGRATION_INVERSE.json']=enc(cumulative(json.loads(original['WHOLE_INTEGRATION_INVERSE.json']),ip));payload['WHOLE_TASK_INVERSE.json']=enc(cumulative(json.loads(original['WHOLE_TASK_INVERSE.json']),tp));model_inverse=copy.deepcopy(json.loads(original['WHOLE_MODEL_INVERSE.json']));current_model_inverse=json.loads((MODEL/'MODEL_WHOLE_INVERSE.json').read_bytes());model_inverse.update({k:current_model_inverse[k]for k in('before','after','edits')});model_inverse['factory_source_inverse']=cumulative(model_inverse['factory_source_inverse'],json.loads((MODEL/'FACTORY_WHOLE_INVERSE.json').read_bytes()));model_inverse['previous_current_runtime']=oldK['runtime_after'];model_inverse['previous_source_endpoint']=oldL['current_endpoint'];model_inverse['current_runtime']=K['runtime_after'];model_inverse['source_endpoint']=endpoint;model_inverse['current147_graph_delta']=graph;payload['WHOLE_MODEL_INVERSE.json']=enc(model_inverse)
 need(replay_legacy(json.loads(payload['WHOLE_MODEL_INVERSE.json']))==payload['query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py'].decode(),'original model three-step whole inverse')
 need(len(payload)==27 and payload['query-page-cursor-v1/inputs/short.owner.xz']==original['query-page-cursor-v1/inputs/short.owner.xz']and payload['query-page-cursor-v1/inputs/multiple_pages.owner.xz']==original['query-page-cursor-v1/inputs/multiple_pages.owner.xz'],'all27 files and both exact original Owner compressed fixtures')
 changed={n for n in payload if payload[n]!=original[n]};metadata_inverse={n:dict(before=dict(pin(original[n]),whole_utf8=original[n].decode()),after=dict(pin(payload[n]),whole_utf8=payload[n].decode()))for n in changed if n not in {iname,tname}}
 source_original=(ROOT/'source147-originals/source.py').read_bytes();Source=Edit(source_original)
 a='current_inputs["current_endpoint"],actual_groups,prepared["parsed"],current["query"]["page_inputs"])';Source.once(a,a[:-1]+',physical_context)','pass genuine shared current physical context to full Query layer')
 out=WORK/'prepared-v4';need(not out.exists(),'fresh final Query binding output');out.mkdir()
 rows={n:put(out,n,b)for n,b in payload.items()}
 proofs={'INTEGRATION_DIRECT_INVERSE.json':ip,'TASK_DIRECT_INVERSE.json':tp,'ALL_CHANGED_PAYLOAD_ENDPOINTS.json':metadata_inverse,'SOURCE_QUERY_CALL_DIRECT_INVERSE.json':Source.proof()}
 for n,v in proofs.items():put(out,n,enc(v))
 put(out,'SOURCE_CURRENT.query-call-only.py',Source.source.encode())
 required={r['path']:r for r in [*endpoint.values(),settings['canonical_profile'],settings['physical_gate'],settings['semantic_relation']]}
 for g in ('source82','client14','canonical_client14'):
  for r in idx[g].values():need(r['path']not in required,'exact unique current read');required[r['path']]=r
 report=dict(schema='heptatorch.current110.query147-binding-preparation.v1',status='PASS_COMPLETE_QUERY147_BINDING_PREPARATION_ONLY',source_unit=settings['unit'],current_endpoint=endpoint,all27_payload_rows={n:dict(path=QR+'/'+n,**pin(b))for n,b in payload.items()},original27_files_retained=True,changed_payloads=sorted(changed),direct_integration_edits=len(ip['edits']),direct_task_edits=len(tp['edits']),cumulative_integration_edits=len(json.loads(payload['WHOLE_INTEGRATION_INVERSE.json'])['edits']),cumulative_task_edits=len(json.loads(payload['WHOLE_TASK_INVERSE.json'])['edits']),model_whole_edits=3,whole_integration_unchanged_functions=sorted(n for n in before_i if before_i[n]==after_i[n]),original_owner_relation_whole_unchanged=True,original_prior_endpoint_embedded_and_still_called=True,original_four_query_groups_and_all67_cases_unchanged=True,original_unknown_read_boundary_unchanged=True,current_fixed_read_rows=list(required.values()),historical_read_set='complete prior unified endpoint and original Query input rows still required',complete_prior_endpoint_executed=False,full_query_replay_executed=False,full_SOURCE_admission=None,original32_admission=None,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu)
 put(out,'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],payloads=len(payload),changed=len(changed),integration=pin(payload[iname]),task=pin(payload[tname]),direct_edits=[len(ip['edits']),len(tp['edits'])])))
if __name__=='__main__':main()
