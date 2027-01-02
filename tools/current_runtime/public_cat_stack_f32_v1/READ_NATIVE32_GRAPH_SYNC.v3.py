#!/usr/bin/env python3
"""Read completed 82964 originals. Never execute a client, VM, or native image."""
import argparse, ast, copy, hashlib, importlib.util, json, resource, signal, struct, time
from pathlib import Path
PINS = {
 'NATIVE_REQUEST.v2.json': (6526, '7e491af3953303e03b21073d4c3077920c2d9c26947625d13b1381517d6b75a0'),
 'actual-native32-v2/result/REPORT.json': (894979, '303800b12b559cba11f10c5530f7e0bb441df4f1a023c8d3f3f4e998b549113d'),
 'actual-native32-v2/process/TERMINAL.json': (16966, '293568ee911843ef20773c7dfd308bb7f56e67fad4222d7f56f6f54c87503de7'),
 'native-prepared-v2/CHECK_NATIVE_JOIN.v2.py': (14305, '277e7165d5ecea2132b6b44230e438d6a3741952ee7b2cced36f28194186ffd9')}
def need(ok,message):
 if not ok: raise AssertionError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
 with path.open('xb')as stream:need(stream.write(raw)==len(raw),'whole create-only output')
 need(path.read_bytes()==raw,'whole new output readback')
def load_module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def source_function(raw,owner,name):
 tree=ast.parse(raw);nodes=tree.body if owner is None else next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name==owner).body
 node=next(n for n in nodes if isinstance(n,ast.FunctionDef)and n.name==name);return ast.get_source_segment(raw.decode(),node)
def complete_single(request,response):
 need(len(request)==96 and request[:8]in(b'HTORCH03',b'HTINSP01'),'complete one-record request')
 need(struct.unpack_from('<3Q',request,8)==(1,96,1 if request[:8]==b'HTINSP01' else 0),'exact original header and extent')
 need(len(response)>=64 and struct.unpack_from('<8s3Q',response)==(b'HTORSP03',3,1,0),'complete successful response header')
 words=struct.unpack_from('<8Q',request,32);opcode,status,value,size=struct.unpack_from('<4Q',response,32)
 need(opcode==words[0]and status==0 and len(response)==64+size,'complete response record and EOF');return words,value,response[64:]
def associate(C,P,trace,row):
 requests=P.frames((trace/'requests.frames.bin').read_bytes(),b'HTOWNR01');responses=P.frames((trace/'responses.frames.bin').read_bytes(),b'HTOWNS01')
 need(len(requests)==len(responses),'whole paired streams');issued=[];audits=[]
 for index,((q,qw),(r,rw))in enumerate(zip(requests,responses),1):
  count=struct.unpack_from('<Q',q,8)[0]
  if count!=1:continue
  words=struct.unpack_from('<8Q',q,32)
  if words[0]==53:
   fields,value,payload=complete_single(q,r);need(fields==(53,0,0,0,0,0,0,0)and value==1 and payload==b'','exact successful public53');audits.append(index)
  if words==(96,row['output_handle'],7,0,0,0,0,0):
   fields,value,payload=complete_single(q,r);expected_class=51 if row['spec']['operation']=='stack'else 50;expected_kind=38 if row['spec']['operation']=='stack'else 37
   if value==0:
    need(payload==b'' and row['public_grad_fn_name']['name']is None,'complete absent Node response');continue
   need(value==expected_class and len(payload)==80,'actual Cat/Stack owned classification');values=struct.unpack('<10Q',payload);abi,lease,node,birth,logical,kind,provenance,arity,m0,m1=values
   need(abi==2 and lease>0 and lease>>32>0 and(lease>>24)&255==1,'original live lease ABI')
   need(node>0 and birth>0 and logical>0 and kind==provenance==expected_kind and arity==(1<<64)-1 and m0==m1==0,'original immutable Cat/Stack identity and explicitly unknown edge arity')
   issued.append(dict(frame=index,words=list(values),request=pin(qw),response=pin(rw)))
 named=row['public_grad_fn_name']['name']is not None;need(len(issued)==(1+int(row['spec']['backward'])if named else 0),'original explicit observation plus backward warning Node query')
 for item in issued[1:]:need(item['words'][:1]+item['words'][2:]==issued[0]['words'][:1]+issued[0]['words'][2:],'same immutable Node identity in later backward inspection')
 need(len(audits)==len(row['public53'])==len(row['stages']),'all actual public audits and stages');normalized=copy.deepcopy(row);mappings=[]
 for position,(actual,recorded)in enumerate(zip(audits,row['public53'])):
  need(recorded['label']==row['stages'][position]['label']and recorded['value']==1 and type(recorded['value'])is int and recorded['payload_hex']=='','recorded audit result and exact stage')
  end=recorded['frame'];expected_tail=int(named and position>0);need(type(end)is int and end==actual+expected_tail,'precise post-return completed counter interval');tails=[]
  if expected_tail:
   lease=issued[0]['words'][1];need(issued[0]['frame']<actual,'probed lease returned earlier by real class query');q,qw=requests[end-1];r,rw=responses[end-1];fields,value,payload=complete_single(q,r)
   need(q[:8]==b'HTINSP01'and fields==(96,lease,7,2,0,0,0,0)and value==1 and not payload,'sole intervening frame is actual read-only owner-sync probe of that lease')
   tails.append(dict(frame=end,words=list(fields),value=value,request=pin(qw),response=pin(rw)))
  need(position+1==len(audits)or end<audits[position+1],'audit intervals disjoint and ordered');normalized['public53'][position]['frame']=actual;q,qw=requests[actual-1];r,rw=responses[actual-1]
  mappings.append(dict(label=recorded['label'],original_completed_counter=end,actual_public53_frame=actual,public53_request=pin(qw),public53_response=pin(rw),exact_post_sync_frames=tails))
 return normalized,dict(owned_classification_queries=issued,complete_audit_mappings=mappings)

def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 start_wall,start_cpu=time.monotonic(),time.process_time();signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original readonly15 wall bound')));signal.setitimer(signal.ITIMER_REAL,15)
 root,output=args.root.resolve(),args.output.resolve();output.mkdir(parents=True,exist_ok=False);before=[]
 for relative,wanted in PINS.items():
  p=root/relative;raw=p.read_bytes();need((len(raw),pin(raw)['sha256'])==wanted,'fixed exact original '+relative);before.append(dict(path=str(p),content=pin(raw)))
 request=json.loads((root/'NATIVE_REQUEST.v2.json').read_bytes());old_report=json.loads((root/'actual-native32-v2/result/REPORT.json').read_bytes());terminal=json.loads((root/'actual-native32-v2/process/TERMINAL.json').read_bytes())
 for item in request['control_inputs']:need(pin(Path(item['path']).read_bytes())==item['content'],'whole original control before import')
 C=load_module(root/'native-prepared-v2/JOIN_COMMON.py','join_readback_common');P=load_module(root/'native-prepared-v2/PROC_EXIT_NATIVE_HELPERS.v2.py','join_readback_original_helpers');W=load_module(root/'native-prepared-v2/CHECK_NATIVE_JOIN.v2.py','join_readback_original_worker')
 for item in request['control_inputs']:C.binding(Path(item['path']),item['content'])
 for role in('plan','reference','client_manifest','image_binding','image'):C.binding(Path(request[role]['path']),request[role]['content'])
 need(old_report['status']=='FAIL_ACTUAL_NATIVE_PUBLIC_JOIN_CASES'and old_report['completed_cases']==32 and old_report['passed_cases']==2 and old_report['completed_stages']==94,'unaltered historical FAIL population')
 need(old_report['whole_inputs_before']==old_report['whole_inputs_after']and old_report['observed_original_resource_bounds']is True,'original complete input and resource observations')
 for item in old_report['whole_inputs_before']:
  fresh=C.binding(Path(item['path']),item['content']);need(fresh==item,'original input still same complete physical entity')
 need(terminal['status']=='FAIL'and terminal['exit_code']==1 and terminal['retry_count']==0 and terminal['timed_out']is False,'original nonzero execution is not relabelled')
 for key in('actual_child_CPU_within_original_bound','child_reaped','stdout_EOF','stderr_EOF','cleanup_complete','all_owned_process_identities_gone','process_group_gone','final_readback_within_original_outer_bound','whole_controls_after_equal','whole_request_after_equal','whole_supervisor_after_equal','whole_worker_after_equal'):
  need(terminal[key]is True,'original real terminal gate '+key)
 need(not terminal['remaining_owned_descendants']and not terminal['supervisor_errors']and not terminal['cleanup']and not old_report['final_direct_children'],'original complete successful cleanup')
 reference=json.loads(Path(request['reference']['path']).read_bytes());plan=json.loads(Path(request['plan']['path']).read_bytes())
 need(reference['status']=='PASS_ACTUAL_FIXED_TORCH_ALL32_PUBLIC_JOIN_CASES'and len(reference['cases'])==len(plan['cases'])==32,'same completed original fixed reference')
 client=Path(request['client'])/'heptatorch';client_raw=(client/'_tensor.py').read_bytes();helper_raw=(root/'native-prepared-v2/PROC_EXIT_NATIVE_HELPERS.v2.py').read_bytes();transport_raw=(client/'_native.py').read_bytes()
 context=dict(client=pin(client_raw),helper=pin(helper_raw),transport=pin(transport_raw),functions=[])
 for raw,owner,name in[(client_raw,'_OwnedGraphNativeSession','_observed'),(client_raw,'_OwnedGraphNativeSession','_graph_probe'),(client_raw,'TensorSession','_sync_native_graph_owners'),(client_raw,None,'_native_owned_grad_node'),(helper_raw,None,'owner_audit'),(transport_raw,'NativeSession','exchange'),(client_raw,None,'_complex32_backward_warning_count'),(client_raw,'Tensor','backward')]:
  body=source_function(raw,owner,name);context['functions'].append(dict(owner=owner,name=name,source=body,content=pin(body.encode())))
 need('owner._sync_native_graph_owners()'in context['functions'][0]['source']and context['functions'][0]['source'].rfind('owner._sync_native_graph_owners()')<context['functions'][0]['source'].rfind('return result'),'complete wrapper synchronizes before returning original result')
 need('self.native._graph_probe(node._lease, 2)'in context['functions'][2]['source']and 'frame=session.native._completed'in context['functions'][4]['source'],'exact action2 synchronization and original post-return counter source')
 put(output/'COMPLETE_OBSERVER_SOURCE_CONTEXT.json',enc(context));proof=[];frames=stages=public53=zero_differences=named=0
 for index,(row,expected,spec)in enumerate(zip(old_report['cases'],reference['cases'],plan['cases'])):
  need(row['case']==index and C.enc(row['spec'])==C.enc(spec)==C.enc(expected['spec']),'complete ordered fixed case identity')
  need(row['warnings']==expected['warnings']and row['output_has_independent_storage']==expected['output_has_independent_storage'],'original notification and copy observations')
  need(row['public_grad_fn_name']==dict(name=expected['reference_grad_fn'],type=expected['reference_grad_fn'],expected=expected['reference_grad_fn']),'all actual names/classes match fixed reference');named+=int(expected['reference_grad_fn']is not None)
  need(len(row['stages'])==len(expected['stages']),'all original stages')
  for stage,wanted in zip(row['stages'],expected['stages']):
   need(stage['label']==wanted['label']and not stage['differences']and not C.differences(stage['observation'],wanted['observation']),'whole original typed observation equals fixed Torch');zero_differences+=1
  trace=root/'actual-native32-v2/result'/('case-%02d'%index)
  need(C.pin(trace.with_name(trace.name+'.RESULT.json').read_bytes())==C.pin(C.enc(row)),'complete case report is original aggregate member')
  need(set(row['complete_saved_files'])=={p.name for p in trace.iterdir()if p.is_file()},'all original case files present')
  for name,wanted in row['complete_saved_files'].items():
   need(C.pin((trace/name).read_bytes())==wanted,'complete case stream original '+name);before.append(dict(path=str(trace/name),content=wanted))
  normalized,association=associate(C,P,trace,row);only_frames=copy.deepcopy(normalized)
  for a,b in zip(only_frames['public53'],row['public53']):a['frame']=b['frame']
  need(C.enc(only_frames)==C.enc(row),'only detached association view changes counter interpretation')
  wire=W.audit_join_trace(C,P,trace,normalized,request['image']['content'])
  if row['status']=='FAIL':
   need(row['phase']=='normal-close'and row['failure']['type']=='AssertionError'and row['failure']['message']=='actual join/backward/audit stage correspondence'and row['native_exit_after_cleanup']==0 and row['native_pid_after_cleanup']is None and row['remaining_direct_children']==[],'only historical observer assertion failed after actual native exit0')
  else:need(row['status']=='PASS_ACTUAL_NATIVE_PUBLIC_JOIN_FORWARD_BACKWARD_AND_CLOSE'and row['finish_ok']is True and row['terminal']['exit_code']==0 and row['terminal']['child_reaped']is True,'unchanged original fully passing case')
  proof.append(dict(case=index,original_status=row['status'],original_report=pin(C.enc(row)),association=association,unchanged_original_wire_checker=wire,compared_stages=len(row['stages']),public_grad_fn=row['public_grad_fn_name']))
  frames+=wire['frames'];stages+=len(row['stages']);public53+=len(wire['public53_frames'])
 need(len(proof)==32 and stages==public53==zero_differences==94 and named==30,'complete original32/94/name30 population');put(output/'COMPLETE_FRAME_ASSOCIATIONS.json',enc(proof))
 for item in before:need(pin(Path(item['path']).read_bytes())==item['content'],'whole originals unchanged after readback')
 wall,cpu=time.monotonic()-start_wall,time.process_time()-start_cpu;need(cpu<=10 and wall<=15,'original independent readonly resource limits')
 report=dict(schema='heptatorch.cat-stack.completed82964-independent-graph-sync-readback.v1',status='PASS_READONLY_ALL32_94_AND_EXACT_POST_SYNC_FRAME_ASSOCIATIONS',original_native_execution_status=old_report['status'],original_native_exit_code=terminal['exit_code'],original_native_report=pin((root/'actual-native32-v2/result/REPORT.json').read_bytes()),original_native_terminal=pin((root/'actual-native32-v2/process/TERMINAL.json').read_bytes()),cases=32,stages=stages,public53_successes=public53,named_nodes=named,actual_original_frames=frames,numeric_differences=0,original_helper_and_worker_audit_body_unchanged=True,source_context=pin((output/'COMPLETE_OBSERVER_SOURCE_CONTEXT.json').read_bytes()),complete_proof=pin((output/'COMPLETE_FRAME_ASSOCIATIONS.json').read_bytes()),CPU_seconds=cpu,wall_seconds=wall,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),full_checked_originals=before,native_executed=False,Torch_executed=False,source_VM_executed=False,original_FAIL_relabelled=False,grad_fn_next_functions_qualification=False,aggregate_cgroup_qualification=False,full_Owner_qualification=False,scope='Exact existing legitimate32 streams, fixed94 observations, names50/51 and actual public53 responses; no new application execution.')
 put(output/'REPORT.json',enc(report));signal.setitimer(signal.ITIMER_REAL,0);print(json.dumps({k:report[k]for k in('status','cases','stages','public53_successes','named_nodes','actual_original_frames','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()
