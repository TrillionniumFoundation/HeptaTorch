"""Bind exact six original inputs to all resource cases before first Core entry."""
import argparse,gzip,hashlib,importlib.abc,itertools,json,pathlib,struct,subprocess,sys,traceback
import entry_exclusion as e
import resource_model_derivation as derivation
import resource_prefix as r
if not __debug__:raise RuntimeError('assertion-enabled conditional source execution required')
PRIOR=dict(bytes=6353905,sha256='b300fd4b32eb17599f48abe6a0507a977076e7d255b52071b1b6971f41e90cf9')
DOMAIN=dict(bytes=34017,sha256='7ab0218030fef880dbdd9875301e1e573cfcae2706b4f76c4f3b5722ae5ec0dd')
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(raw,pin):assert identity(raw)=={k:pin[k] for k in ('bytes','sha256')}
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def negatives(c,body,owner,previous):
 cases=[]
 def reject(name,call):
  try:call()
  except (ValueError,AssertionError) as error:cases.append(dict(control=name,rejected=True,error_type=type(error).__name__,message=str(error)));return
  raise AssertionError('unrejected negative control: '+name)
 reject('whole previous model extra source byte',lambda:derivation.derive(previous+b'\n'))
 reject('capacity interval outside u64',lambda:r.CapacityInterval(0,1<<64))
 reject('capacity interval crossing source branch 32',lambda:r.evaluate(c,body,owner,r.CapacityInterval(31,32),(True,True)))
 reject('missing allocation conditions',lambda:r.Prefix(c,None))
 reject('integer masquerading as allocation Boolean',lambda:r.Prefix(c,(True,1)))
 node=dict(op='buffer.store',meta={},outputs=[('_',None)],line=0)
 reject('store exceeds minimum capacity of interval',lambda:r.Prefix(c,(True,True)).operation(node,(e.Ref(0),32,7),{0:(None,r.CapacityInterval(32,63))}))
 node_load=dict(op='buffer.load',meta={},outputs=[('value','u8')],line=0)
 reject('unknown pre-entry buffer load',lambda:r.Prefix(c,(True,True)).operation(node_load,(e.Ref(0),0),{0:(None,8)}))
 reject('unknown admitted reader cannot prove entry',lambda:r.Prefix(c,(True,True)).walk('retain800v1_00/getr',(e.Ref(0),0),{0:(None,8)},0,False))
 copy=dict(op='buffer.copy_range',meta={},outputs=[('_',None)],line=0)
 reject('copy source shorter than complete original range',lambda:r.Prefix(c,(True,True)).operation(copy,(e.Ref(0),e.Ref(1),0,0,9),{0:(None,16),1:(b'12345678',8)}))
 fill=dict(op='buffer.fill_range',meta={},outputs=[('_',None)],line=0)
 reject('fill exceeds target',lambda:r.Prefix(c,(True,True)).operation(fill,(e.Ref(0),0,9,0),{0:(None,8)}))
 return cases
def main(argv=None):
 p=argparse.ArgumentParser();p.add_argument('--source-dir',type=pathlib.Path,required=True);p.add_argument('--source-manifest',type=pathlib.Path,required=True);p.add_argument('--input-domain',type=pathlib.Path,required=True);p.add_argument('--prior-analysis',type=pathlib.Path,required=True);p.add_argument('--previous-model',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);args=p.parse_args(argv)
 args.output.mkdir(parents=True,exist_ok=False)
 blocked=[]
 def forbid(*a,**k):blocked.append(dict(kind='subprocess',argument_types=[type(x).__name__ for x in a]));raise RuntimeError('native replay is forbidden in conditional source evaluation')
 subprocess.Popen=forbid;subprocess.run=forbid;subprocess.call=forbid;subprocess.check_call=forbid;subprocess.check_output=forbid
 class NoTorch(importlib.abc.MetaPathFinder):
  def find_spec(self,fullname,path=None,target=None):
   if fullname=='torch' or fullname.startswith('torch.'):blocked.append(dict(kind='Torch import',name=fullname));raise RuntimeError('Torch execution is forbidden')
 sys.meta_path.insert(0,NoTorch())
 old,old_physical=e.read_stable(args.previous_model.absolute());assert derivation.verify(old,pathlib.Path(e.__file__).read_bytes())
 prior_raw,prior_physical=e.read_stable(args.prior_analysis.absolute());need(prior_raw,PRIOR);prior=json.loads(prior_raw);assert prior['counts']=={'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':6}
 domain_raw,domain_physical=e.read_stable((args.input_domain/'input-domain.json').absolute());need(domain_raw,DOMAIN);domain=json.loads(domain_raw);assert len(domain['records'])==6
 c=e.Classifier(args.source_dir,args.source_manifest);records=[];all_functions=set();physical_inputs=[]
 for row in domain['records']:
  data={}
  for key in ('request_blob','owner_blob','original_request','original_owner_gzip','original_owner_control','original_frame_transport'):
   path=(args.input_domain/row[key]['path']).absolute();raw,physical=e.read_stable(path);need(raw,row[key]);data[key]=raw;physical_inputs.append(dict(path=str(path),identity=identity(raw),physical=physical))
  body=data['request_blob'];owner=data['owner_blob'];framed=data['original_request'];assert framed[:8]==b'HTOWNR01' and struct.unpack_from('<Q',framed,8)[0]==len(body) and framed[16:]==body
  assert gzip.decompress(data['original_owner_gzip'])==owner and len(data['original_owner_control'])==264 and struct.unpack_from('<Q',data['original_owner_control'],40)[0]==len(owner)
  transport=json.loads(data['original_frame_transport']);assert transport['index']==row['frame'] and transport['request_sha256']==identity(framed)['sha256'] and transport['owner_before']['length']==len(owner)
  assert row['output_capacity'] is None and row['response_used_for_expected_classification'] is False
  match=[x for x in prior['records'] if (x['pid'],x['frame'])==(row['pid'],row['frame'])];assert len(match)==1;match=match[0]
  assert match['request']==identity(body) and match['owner']==identity(owner) and match['output_capacity'] is None
  default=c.analyze(body,owner,None);assert default==match['analysis'] and default['reached_entry'] is None
  rejected=False
  try:c.classify(body,owner,None)
  except e.Hold:rejected=True
  assert rejected
  worlds=[]
  for interval in r.CAPACITY_PARTITION:
   for flags in itertools.product((False,True),repeat=2):
    result=r.evaluate(c,body,owner,interval,flags)
    assert result['hypothetical_reached_core_entry']==(interval.minimum>=32 and all(flags)) and result['actual_reached_entry'] is None and result['opaque_callee_count']==0
    assert len(result['allocation_conditions'])==(0 if interval.maximum<32 else (1 if not flags[0] else 2))
    if result['hypothetical_reached_core_entry']:
     a=result['allocation_conditions'];assert a[0]['amount']==5056 and a[1]['amount']==(305808 if not owner else len(owner))
     byref={x['reference']:x for x in result['terminal_buffers']};assert byref[2]['whole_bytes']==identity(owner) and byref[5]['whole_bytes']['bytes']==a[1]['amount']
     if owner:assert byref[5]['whole_bytes']==identity(owner)
    all_functions.update(result['functions_interpreted']);worlds.append(result)
  records.append(dict(pid=row['pid'],frame=row['frame'],case=row['case'],request=identity(body),owner_before=identity(owner),original_output_capacity=None,default_analysis_unchanged=default,default_strict_classifier_rejected=True,capacity_partition_exhaustive_for_u64=True,allocation_condition_worlds_complete=True,entry_condition='capacity >= 32 and scratch allocation succeeds and first trial allocation succeeds',scratch_allocation_bytes=5056,trial_allocation_bytes=305808 if not owner else len(owner),resource_worlds=worlds,actual_reached_entry=None,classification_pending=True))
 controls=negatives(c,body,owner,old)
 for item in physical_inputs:
  raw,physical=e.read_stable(pathlib.Path(item['path']));assert identity(raw)==item['identity'] and physical==tuple(item['physical'])
 assert e.read_stable(args.prior_analysis.absolute())==(prior_raw,prior_physical) and e.read_stable((args.input_domain/'input-domain.json').absolute())==(domain_raw,domain_physical) and e.read_stable(args.previous_model.absolute())==(old,old_physical)
 assert not blocked and not any(n=='torch' or n.startswith('torch.') for n in sys.modules)
 sources=[]
 for path in sorted(pathlib.Path(__file__).parent.glob('*.py')):sources.append(dict(path=path.name,**identity(path.read_bytes())))
 definitions=[{k:c.program['definitions'][name][k] for k in ('id','file','line','bytes','sha256','signature')} for name in sorted(all_functions)]
 result=dict(schema='heptatorch.generator131.complete-six-original-input-resource-conditions.v1',status='PASS_ALL72_SOURCE_CONDITION_WORLDS_ACTUAL_CLASSIFICATION_PENDING',source=c.source_summary,model_sources=sources,whole_model_inverse_verified=True,original_analysis=PRIOR,original_analysis_physical=prior_physical,original_input_domain=DOMAIN,original_input_domain_physical=domain_physical,complete_original_input_reads=physical_inputs,source_cases=len(records),conditional_worlds=sum(len(x['resource_worlds']) for x in records),records=records,interpreted_full_definitions=definitions,negative_controls=controls,all_original_default_analyses_unchanged=True,all_six_strict_boolean_classifications_rejected=True,allocation_success_assumed_for_original_population=False,historical_output_capacity_supplied=False,historical_allocation_results_supplied=False,observer_or_response_used_for_expectations=False,blocked_execution_attempts=blocked,no_native_application_or_Torch_executed=True,classification_pending=True,general_classifier_complete=False,whole35_qualified=False,full_pytorch_rewrite_complete=False)
 save(args.output/'report.json',result)
 summary={k:v for k,v in result.items() if k not in ('source','model_sources','complete_original_input_reads','records','interpreted_full_definitions','negative_controls')};summary['negative_controls']=len(controls);summary['full_source_functions_interpreted']=len(definitions);summary['report']=identity((args.output/'report.json').read_bytes());save(args.output/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':main()
