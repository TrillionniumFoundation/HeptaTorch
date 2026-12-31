import base64,collections,copy,hashlib,json,sys,zlib
from pathlib import Path
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=Path(sys.argv[1]).read_bytes()
need(pin(raw)==dict(bytes=1076093,sha256='5d2d25d9d601f7e1c400fe3db1c062b558b4bacc54641b48a795e202d72db522'),'complete original envelope')
envelope=json.loads(raw);packed=base64.b64decode(envelope['complete_original_bytes_base64'],validate=True)
need(pin(packed)==envelope['compressed'],'entire original compressed stream')
z=zlib.decompressobj();body=z.decompress(packed,64251353)
need(z.eof and not z.unused_data and not z.unconsumed_tail and not z.flush(),'one bounded complete zlib stream')
need(pin(body)==envelope['decoded']==dict(bytes=64251352,sha256='e063ff48c040023662a507f7570e3a2f8fb3e3a3009c18d74a795fe029429d79'),'all original decoded bytes')
p=json.loads(body);whole_records=0
def walk(v):
 global whole_records
 if isinstance(v,dict):
  if {'whole_utf8','bytes','sha256'}<=set(v):
   need(pin(v['whole_utf8'].encode())==dict(bytes=v['bytes'],sha256=v['sha256']),'every complete embedded source/result identity');whole_records+=1
  for x in v.values():walk(x)
 elif isinstance(v,list):
  for x in v:walk(x)
walk(p)
for k in ('full_SOURCE_admission','original32_admission','native_admission'):need(p[k]is None,'qualification remains scoped')
need(p['whole_getter_readonly_claimed']is False and p['actual_Owner_heap_equivalence_claimed']is False,'explicit getter and opaque-heap boundaries')
prior=p['previous_complete_relation'];orig=prior['original_complete_result'];old=prior['current_complete_result'];cur=p['current_complete_result']
for name,v in (('original',orig),('previous',old),('current',cur)):
 need(len(v['states'])==4640 and len(v['mutations'])==3,name+' complete populations')
 need(len({json.dumps(x[0],sort_keys=True)for x in v['states']})==4640,name+' unique full states')
 need(all(m['rejected'] is True for m in v['mutations']),name+' all three mutation rejections')
 need(v['Owner_execution_claimed']is False,name+' opaque-model scope')
trace=p['complete_fallback_trace_relation'];changes=trace['complete_trace_changes']
need(len(changes)==6387,'all trace changes present')
def edit_at(obj,path,before,after):
 for key in path[:-1]:obj=obj[key]
 need(obj[path[-1]]==before,'exact full trace preimage')
 obj[path[-1]]=copy.deepcopy(after)
f=copy.deepcopy(old);r=copy.deepcopy(cur)
for e in changes:
 edit_at(f,e['path'],e['before'],e['after'])
 edit_at(r,e['path'],e['after'],e['before'])
need(f==cur and r==old,'all current and previous result fields reconstruct both directions')
need(pin(enc(old))==trace['previous_result']==trace['normalized_previous'],'complete previous result binding')
need(pin(enc(cur))==trace['current_result'],'complete current result binding')
need(pin(enc(orig))==prior['original_result_pin']==prior['normalized_original_pin'],'complete original result binding')
need(pin(enc(old))==prior['current_result_pin'],'same previous model endpoint')
source=p['complete_source_and_contract']
def whole_step(e):
 a=e['before']['whole_utf8'].encode();b=e['after']['whole_utf8'].encode()
 old=e['edit']['before'].encode();new=e['edit']['after'].encode()
 need(a.count(old)==1 and b.count(new)==1,'unique complete source edit')
 need(a.replace(old,new,1)==b and b.replace(new,old,1)==a,'whole source forward and inverse')
 return a,b
steps=source['whole_getter_forward_inverse'];need(len(steps)==2,'two exact getter edits')
a,b=whole_step(steps[0]);c,d=whole_step(steps[1])
need(b==c and a==source['previous_source_contract']['complete_current_getter']['whole_utf8'].encode()and d==source['complete_getter']['whole_utf8'].encode(),'whole previous to current getter')
whole_step(source['whole_model_forward_inverse'])
closures={}
for domain,size in (('physical',161893),('semantic',162534)):
 q=source['current_readonly_closures'][domain];a={x['function']:x for x in source['previous_source_contract'][domain+'_additional_readonly_closure']['functions']};b={x['function']:x for x in q['functions']}
 need(set(a)==set(b)and len(b)==q['function_count']==36,'entire same readonly closure')
 need(sum(x['bytes']for x in b.values())==q['total_function_bytes']==size,'entire closure bytes')
 need(sorted(k for k in b if a[k]['whole_utf8']!=b[k]['whole_utf8'])==['ranknf64suffix_geometry','scanad3845_basic'],'exact changed readonly bodies')
 need(q['write_intrinsics']==q['unknown_intrinsics']==0 and q['function_callgraph_acyclic']is True,'explicit closed readonly proof')
 need(q['all_operations']['int.add.checked']==q['all_operations']['int.mul.checked']==1,'both checked arithmetic sites')
 closures[domain]=dict(functions=36,bytes=size)
helper=prior['current_helper_contract_controls']
need(helper['normal_state_count']==659 and helper['failure_prefix_count']==11 and len(helper['negative_controls'])==12,'complete original helper controls')
copyq=p['complete_copy54_bounded_controls'];counts=collections.Counter()
need(len(copyq['states'])==2640 and len(copyq['negative_controls'])==15,'complete copy54 population')
need(len({json.dumps(x['state'],sort_keys=True)for x in copyq['states']})==2640,'unique copy54 states')
for row in copyq['states']:
 a=row['actual'];e=row['expected'];counts[e['route']]+=1
 need(a['result']['value']==e['value']and a['memory_after']['0']==e['error'],'recorded branch result and error word')
 need({k:v for k,v in a['memory_before'].items()if k!='0'}=={k:v for k,v in a['memory_after'].items()if k!='0'},'all bounded descriptor cells')
 relevant={'normalization_cast_graph_r46_v1','putw','ranknmmad3128_gradient','native_softmin_protocol_public_count','ranknmmad3128_publish','native_softmin_protocol_public_acquire'}
 need([x[0]for x in a['result']['calls']if x[0]in relevant]==e['copy_calls'],'complete copy-effect call order')
need(dict(counts)==copyq['counts']==dict(legacy=2624,acquire=8,publish=4,empty=4),'all branch populations')
need(all(x['rejection']for x in copyq['negative_controls']),'all copy54 refusals present')
arith=p['complete_checked_intrinsic_controls'];need(len(arith['checked_arithmetic'])==20 and len(arith['typed_boolean_literals'])==2 and len(arith['negative_controls'])==5,'complete intrinsic controls')
for x in arith['checked_arithmetic']:
 a,b=x['arguments'];v=a+b if x['operation']=='int.add.checked'else a*b
 need(v==x['expected_unbounded_integer'] and x['overflow']==(v>2**64-1),'unbounded integer arithmetic check')
 if x['overflow']:need(x['failure']is not None,'overflow rejection retained')
 else:need(x['failure']is None and x['result']==dict(value=v,calls=[]),'complete checked result')
print(json.dumps(dict(schema='heptatorch.root.getter147-complete-proof-readback.v1',compressed=pin(packed),decoded=pin(body),complete_embedded_text_identities=whole_records,original_previous_current_states_each=4640,original_previous_current_mutants_each=3,all6387_trace_changes_bidirectional=True,all_original_result_pins_verified=True,complete_getter_and_model_source_inverses=True,complete_readonly_closures=closures,original_helper_states=659,original_helper_failure_prefixes=11,original_helper_refusals=12,copy54_states=2640,copy54_counts=dict(counts),copy54_refusals=15,checked_arithmetic_cases=20,typed_bool_cases=2,intrinsic_refusals=5,original_json_reserialized=False,full_SOURCE_admission=None,original32_admission=None,native_admission=None,Owner_heap_equivalence_claimed=False,whole_getter_readonly_claimed=False),sort_keys=True))
