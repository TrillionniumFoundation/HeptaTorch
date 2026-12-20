"""Whole-source worklist of designated constructor kind-argument contracts.

This is an additive conditional source theorem. Unresolved scan callers remain
explicitly recorded. Descriptor initialization, other writes, copies, live
pointer validity and memory separation are independent mandatory obligations.
"""
import collections
from _heptatorch_original_command_v1_common import need,sha

BASE=('record_body','f64mmad2806_record_body','halfmmad2962_record_body','ranknmmad3128_record_body')
SCAN_CALLERS={'publiccumprod3844_float_tensor','publiccumsum3595_float_tensor'}

def prove(aggregate,projected,G,projection,error_module,link_module):
 need(sha(aggregate)==link_module.FULL and sha(projected)==link_module.ACTUAL,'complete fixed actual source inputs')
 a,imports,_,_=link_module.parse(aggregate);native,ni,_,_=link_module.parse(projected)
 need(not imports and not ni and len(a)==3951 and len(native)==3747,'complete actual and conservative aggregate source')
 need(set(native)<=a.keys()and all(a[n]==b for n,b in native.items()),'full projected-source subset checked')
 integer=error_module.prove(a,G)
 callers=collections.defaultdict(set);callees={}
 for name,body in a.items():
  callees[name]={row['callee']for row in link_module.callsites(body)}
  for called in callees[name]:callers[called].add(name)
 contracts={};proofs={};failures={};pending=collections.deque();attempt_count=0;attempted={}
 for root in BASE:
  r=projection.prove_calls(a,G,root,2,{'putw':dict(argument=2,descriptor_offset=40)},domain=projection.NONSCAN)
  need(r['status'].startswith('PASS')and len(r['sink_observations'])==1,'one complete designated descriptor kind store')
  proofs[root]=dict(kind='PARAMETER_CONTRACT',parameter=2,proof=r);contracts[root]=2;pending.extend(sorted(callers[root]))
 shrink=projection.prove_calls(a,G,'native_f32_shrink',2,{'record':2},domain=((0,1),))
 need(shrink['status'].startswith('PASS')and len(shrink['sink_observations'])==1,'exact shrink internal kind range')
 contracts['native_f32_shrink']={'argument':2,'allowed':[[0,1]]}
 proofs['native_f32_shrink']=dict(kind='BOUNDED_PARAMETER_CONTRACT',parameter=2,domain=[[0,1]],proof=shrink)
 pending.extend(sorted(callers['native_f32_shrink']))
 while pending:
  root=pending.popleft();needed={n:contracts[n]for n in sorted(callees[root]&contracts.keys())};key=(root,repr(needed))
  if attempted.get(root)==key:continue
  attempted[root]=key;attempts=[];winner=None
  parameters=link_module.signature(a[root].splitlines(keepends=True)[0])['arguments'];choices=[i for i,p in enumerate(parameters)if p=='u64']
  domains=[(((0,1),),[2])]if root=='native_f32_shrink'else[(projection.ALL,[-1]+choices),(projection.NONSCAN,choices)]
  for domain,indices in domains:
   for parameter in indices:
    attempt_count+=1;need(attempt_count<=3000,'bounded complete contract worklist; no proof on exhaustion')
    try:r=projection.prove_calls(a,G,root,parameter,needed,domain=domain,state_limit=3000,integer_error=integer)
    except Exception as e:r=dict(status='UNRESOLVED',root=root,error=repr(e))
    attempts.append(dict(parameter=parameter,domain=list(domain),status=r['status'],failures=r.get('failures',[]),error=r.get('error')))
    if r['status'].startswith('PASS'):winner=(parameter,domain,r);break
   if winner:break
  if winner:
   parameter,domain,r=winner;r['attempts_before_final_proof']=attempts
   if root=='native_f32_shrink':
    need(domain==((0,1),)and parameter==2,'preserve exact bounded internal shrink contract')
    proofs[root]=dict(kind='BOUNDED_PARAMETER_CONTRACT',parameter=2,domain=[[0,1]],proof=r)
   elif domain==projection.ALL:proofs[root]=dict(kind='ALL_INPUTS',proof=r)
   else:
    if root in contracts:need(contracts[root]==parameter,'one stable input contract per function')
    else:contracts[root]=parameter;pending.extend(sorted(callers[root]))
    proofs[root]=dict(kind='PARAMETER_CONTRACT',parameter=parameter,proof=r)
   failures.pop(root,None)
  else:failures[root]=dict(status='HOLD',root=root,needed=needed,attempts=attempts,actual_sha256=sha(a[root]))
 need(set(failures)==SCAN_CALLERS,'no other constructor is silently omitted or unresolved')
 need(callers['native_f32_shrink']=={'native_parameterized_threshold_unary'},'all bounded shrink callers included')
 coverage=[]
 for root in sorted(set().union(*(callers[n]for n in contracts))):
  needed={n:contracts[n]for n in sorted(callees[root]&contracts.keys())}
  need(root in proofs or root in failures,'every contract caller accounted for')
  if root in proofs:
   need(proofs[root]['proof']['contracts']==needed,'final proof covers every final call contract')
   status=proofs[root]['kind']
  else:need(failures[root]['needed']==needed,'final unresolved obligation complete');status='HOLD_SCAN_CONSTRUCTOR_CALLER'
  coverage.append(dict(function=root,actual_sha256=sha(a[root]),callees=needed,status=status,compiled_in_projected_runtime=root in native))
 induction=[dict(function=root,read=row)for root,proof in proofs.items()for row in proof['proof']['descriptor_kind_induction_reads']]
 return dict(status='PASS_DESIGNATED_KIND_CONTRACTS_WITH_EXPLICIT_MEMORY_AND_REQUEST_HOLD',aggregate_sha256=sha(aggregate),projected_sha256=sha(projected),base_kind_writers=list(BASE),contracts=contracts,proofs=proofs,all_contract_callers=coverage,unresolved_scan_callers=failures,attempt_count=attempt_count,integer_error_postcondition=integer,descriptor_read_induction_premises=induction,descriptor_memory_isolation_proved=False,other_dynamic_kind_writes_excluded=False,request_population_proved_here=False,full_source33_admission='HOLD',native_executed=False)
