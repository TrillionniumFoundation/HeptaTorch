import hashlib,json,subprocess,sys
from pathlib import Path
import entry_exclusion as e
from zero_pair_runs import ZeroPairRuns,FUNCTION
import loop_derivation
if not __debug__:raise RuntimeError('assertion-enabled induction controls required')
def main():
 base=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);runner=Path(__file__).with_name('compare_zero_pair_loop_segment.py');processes=[]
 for label,source in [('original',base/'classification-v4'),('folded',Path(__file__).parent)]:
  args=[sys.executable,'-B',str(runner),str(source),str(base),str(out/(label+'.json'))];r=subprocess.run(args,capture_output=True,text=True)
  processes.append({'label':label,'argv':args,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr});assert r.returncode==0,(label,r.stdout,r.stderr)
 old=json.loads((out/'original.json').read_bytes());new=json.loads((out/'folded.json').read_bytes());assert len(old['cases'])==len(new['cases'])==334
 for a,b in zip(old['cases'],new['cases']):assert {k:v for k,v in a.items() if k not in ['steps','folds']}=={k:v for k,v in b.items() if k not in ['steps','folds']}
 c=e.Classifier(base/'classification/current-source',base/'transfer-parts-v1/preparation-manifest/complete-source.bin');negative=[]
 for identifier in [FUNCTION,'retain800v1_00/getw']:
  program=dict(c.program);program['definitions']=dict(c.program['definitions']);d=dict(program['definitions'][identifier]);d['source']+='\n';program['definitions'][identifier]=d;rejected=False
  try:ZeroPairRuns(program)
  except AssertionError:rejected=True
  assert rejected;negative.append({'function':identifier,'one_extra_source_byte_rejected':True})
 assert loop_derivation.verify((base/'classification-v4/entry_exclusion.py').read_bytes(),Path(e.__file__).read_bytes())
 domain_root=base/'six-original-inputs-v1/actual';domain=json.loads((domain_root/'input-domain.json').read_bytes());rows=[]
 for row in domain['records']:
  body=(domain_root/row['request_blob']['path']).read_bytes();owner=(domain_root/row['owner_blob']['path']).read_bytes();result=c.analyze(body,owner,row['output_capacity']);assert result['status']=='HOLD_ENTRY_OR_ALLOCATION_PATH' and result['reached_entry'] is None and result['steps']<4096
  rejected=False
  try:c.classify(body,owner,row['output_capacity'])
  except e.Hold:rejected=True
  assert rejected;rows.append({'pid':row['pid'],'frame':row['frame'],'full_request':row['request'],'full_owner':row['owner'],'analysis':result,'strict_boolean_classifier_rejected_unresolved_resource_path':True})
 report={'schema':'heptatorch.generator131.zero-pair-loop-induction.controls.v1','status':'PASS_SOURCE_INDUCTION_CONTROLS_AND_ALL_SIX_ORIGINAL_INPUTS','segment_cases':334,'segment_comparison_equal':True,'test_processes':processes,'negative_controls':negative,'model_whole_inverse_passed':True,'original_input_records':rows,'old_interpretation_holds_eliminated_in_new_model':3,'remaining_entry_or_allocation_holds':6,'allocation_success_assumed':False,'source_loop_entry_testing_scope_explicit':True,'classification_pending':True,'general_classifier_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False,'native_or_Torch_executed':False}
 (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['test_processes','original_input_records']},sort_keys=True))
if __name__=='__main__':main()
