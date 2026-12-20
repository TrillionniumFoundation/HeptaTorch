"""Read all original inputs through a separately identified analysis reader."""
from collections import Counter
import hashlib,importlib.abc,json,pathlib,subprocess,sys,traceback
from analysis_derivation import derive,verify_derived_reader
from entry_exclusion import Classifier,read_stable
import new_analysis_reader

BASE=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-zero-pair-analysis-v4')
ORIGINAL=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-current3632-all131-v3/actual-v1')
SOURCE=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-current31-probe-preparation-v1/actual-v1/current-source')
MANIFEST=pathlib.Path('/var/tmp/HeptaTorch-generator131-current31-and-admission-preserved-v1/manifest.json')
def identity(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 if not __debug__:raise RuntimeError('assertion-enabled exact source analysis required')
 previous_path=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-entry-exclusion-v1/analysis.json')
 previous_raw,previous_physical=read_stable(previous_path)
 previous_identity={'bytes':5454463,'sha256':'04dff8e68353f8c3cb62ab3c8fa03d9abb2d8f85782d1ee1c42167e6133a21de'}
 assert identity(previous_raw)==previous_identity
 assert json.loads(previous_raw)['counts']=={'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':3,'HOLD_SOURCE_INTERPRETATION':3}
 del previous_raw
 blocked=[]
 def forbid(*args,**kwargs):
  blocked.append({'kind':'subprocess','argument_types':[type(x).__name__ for x in args]});raise RuntimeError('native applications are forbidden in this pure readback')
 subprocess.Popen=forbid;subprocess.run=forbid;subprocess.call=forbid;subprocess.check_call=forbid;subprocess.check_output=forbid
 class NoTorch(importlib.abc.MetaPathFinder):
  def find_spec(self,fullname,path=None,target=None):
   if fullname=='torch' or fullname.startswith('torch.'):
    blocked.append({'kind':'Torch import','name':fullname});raise RuntimeError('Torch imports are forbidden in this pure readback')
   return None
 sys.meta_path.insert(0,NoTorch())
 index_raw,index_physical=read_stable(ORIGINAL/'independent-population.json')
 assert identity(index_raw)=={'bytes':12966734,'sha256':'c7871184f9995e835c87c1731096bed87349febb31c825ce9f16d28ff6782741'}
 package=pathlib.Path(json.loads(index_raw)['package_directory']);del index_raw
 original_reader,original_reader_physical=read_stable(package/'process_population.py')
 derived_reader,derived_reader_physical=read_stable(pathlib.Path(new_analysis_reader.__file__).absolute())
 assert verify_derived_reader(original_reader,derived_reader)
 report_raw,report_physical=read_stable(ORIGINAL/'report.json')
 assert identity(report_raw)=={'bytes':14082978,'sha256':'047455cc9acc727e5aee2507ca65a3f25cfa8ee247e5504158acf0307536131f'}
 original_report=json.loads(report_raw);del report_raw
 assert original_report['cases']==131 and original_report['status']=='PASS_CURRENT3632_GENERATOR131'
 assert original_report['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
 assert original_report['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
 classifier=Classifier(SOURCE,MANIFEST);records=[]
 def collect(body,owner,capacity,pid,frame):
  result=classifier.analyze(body,owner,capacity)
  assert result['classification_complete'] is False and result['allocation_success_assumed'] is False
  assert (result['reached_entry'] is False)==(result['status']=='PROVED_NO_CORE_ENTRY')
  records.append({'pid':pid,'frame':frame,'request':identity(body),'owner':identity(owner),'output_capacity':capacity,'analysis':result})
 raw_readback=new_analysis_reader.readback_population(ORIGINAL,classify=None,analysis=collect)
 assert raw_readback['status']=='PASS_NEW_ANALYSIS_RAW_REVALIDATION_CLASSIFICATION_PENDING'
 assert raw_readback['expected_population_classified'] is False and raw_readback['expected_native_processes'] is None and raw_readback['source_derived_entry_calls'] is None
 assert raw_readback['independent_births']==139 and len(raw_readback['original_sessions'])==37 and len(raw_readback['original_ABI_probes'])==78
 assert len(records)==4113 and not blocked and not any(n=='torch' or n.startswith('torch.') for n in sys.modules)
 previous_raw,previous_after=read_stable(previous_path)
 assert previous_after==previous_physical and identity(previous_raw)==previous_identity
 del previous_raw
 assert read_stable(ORIGINAL/'independent-population.json')[1]==index_physical
 assert read_stable(ORIGINAL/'report.json')[1]==report_physical
 assert read_stable(package/'process_population.py')==(original_reader,original_reader_physical)
 assert read_stable(pathlib.Path(new_analysis_reader.__file__).absolute())==(derived_reader,derived_reader_physical)
 counts=dict(sorted(Counter(r['analysis']['status'] for r in records).items()))
 analysis={'schema':'heptatorch.generator131.complete-original-input-entry-exclusion-analysis.v3','status':'PASS_RAW_REVALIDATION_PARTIAL_ENTRY_EXCLUSION_CLASSIFICATION_PENDING','source':classifier.source_summary,'previous_v1_analysis':previous_identity,'previous_v1_holds_preserved':True,'source_read_summaries_admitted':True,'original_report':{'bytes':14082978,'sha256':'047455cc9acc727e5aee2507ca65a3f25cfa8ee247e5504158acf0307536131f'},'original_population_index':{'bytes':12966734,'sha256':'c7871184f9995e835c87c1731096bed87349febb31c825ce9f16d28ff6782741'},'original_reader':identity(original_reader),'new_analysis_reader':identity(derived_reader),'original_reader_qualification_transferred':False,'whole_reader_inverse_verified':True,'all_original_inputs_analyzed':len(records),'counts':counts,'records':records,'classification_pending':True,'general_classifier_complete':False,'expected_population_classified':False,'source_derived_entry_calls':None,'hardware_observer_used_for_expectations':False,'allocation_success_assumed':False,'blocked_execution_attempts':blocked,'no_native_application_or_Torch_executed':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
 save(BASE/'analysis.json',analysis);save(BASE/'raw-readback.json',raw_readback)
 summary={k:v for k,v in analysis.items() if k not in ('source','records')};summary['source_files']=31;summary['source_definitions']=3660;summary['read_summary_admission']=classifier.read_primitives.receipt;summary['zero_pair_admission']=classifier.zero_pair_runs.receipt
 summary['analysis_file']=identity((BASE/'analysis.json').read_bytes());summary['raw_readback_file']=identity((BASE/'raw-readback.json').read_bytes());summary['complete_input_reads']=len(raw_readback['complete_input_reads'])
 save(BASE/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':
 try:main()
 except BaseException:
  save(BASE/'failure.json',{'status':'FAIL_NEW_SOURCE_ENTRY_EXCLUSION_ANALYSIS','traceback':traceback.format_exc(),'classification_pending':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False});raise
