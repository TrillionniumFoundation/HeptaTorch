"""Read every published source/control byte and verify both whole inverses."""
import argparse,base64,hashlib,json,lzma,sys
from pathlib import Path,PurePosixPath
if not __debug__:raise RuntimeError('assertion-enabled complete verification required')
def identity(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--source-workdir',type=Path);parser.add_argument('--report',type=Path);a=parser.parse_args();base=Path(__file__).resolve().parent
 manifest=json.loads((base/'publication-manifest.json').read_bytes())
 for row in manifest['files']:
  name=PurePosixPath(row['path']);assert not name.is_absolute() and '..' not in name.parts
  assert identity((base/row['path']).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
 sys.path.insert(0,str(base/'source'));import model_derivation,driver_derivation,analysis_derivation
 assert model_derivation.verify((base/'basis/entry_exclusion_v1.py').read_bytes(),(base/'source/entry_exclusion.py').read_bytes())
 assert driver_derivation.verify((base/'basis/analysis_driver_v1.py').read_bytes(),(base/'source/analysis_driver.py').read_bytes())
 assert analysis_derivation.verify_derived_reader((base/'basis/process_population.py').read_bytes(),(base/'source/new_analysis_reader.py').read_bytes())
 compile((base/'launch/source.py').read_bytes(),'<preserved-actual-launch-source>','exec')
 transport=json.loads((base/'complete-control-reports.json').read_bytes());reports={};bindings=[]
 for row in transport['reports']:
  pieces=[];offset=0
  for part in row['parts']:
   text=(base/part['path']).read_bytes();assert identity(text)==part['base64'];raw=base64.b64decode(text,validate=True);assert identity(raw)==part['raw'] and part['offset']==offset;pieces.append(raw);offset+=len(raw)
  compressed=b''.join(pieces);assert identity(compressed)==row['compressed'];raw=lzma.decompress(compressed);assert identity(raw)==row['original'];reports[row['name']]=json.loads(raw);bindings.append({'name':row['name'],'complete_original':identity(raw)})
 controls=reports['read-summary-controls'];assert controls['status']=='PASS_FULL_PINNED_SOURCE_READ_SUMMARIES_AGAINST_RETAINED_SSA_INTERPRETER'
 assert controls['cases']==len(controls['records'])==4120 and len(controls['negative_controls'])==2 and all(r['rejected'] for r in controls['negative_controls'])
 assert sum(r['original_SSA_steps'] for r in controls['records'])==controls['original_SSA_steps']==518406
 assert sum(r['new_summary_steps'] for r in controls['records'])==controls['new_summary_steps']==4120
 assert all(r['new_summary_steps']==1 for r in controls['records'])
 entry=reports['entry-boundary-controls'];assert len(entry['cases'])==15 and len(entry['negative_controls'])==2 and entry['classification_pending'] is True
 source_admission=None
 if a.source_workdir:
  from entry_exclusion import Classifier
  c=Classifier(a.source_workdir/'classification/current-source',a.source_workdir/'transfer-parts-v1/preparation-manifest/complete-source.bin');source_admission=c.read_primitives.receipt
 report={'schema':'heptatorch.generator131.source-read-summaries.independent-public-readback.v2','status':'PASS_ALL_PUBLISHED_SOURCE_BYTES_WHOLE_INVERSES_AND_FULL_CONTROL_REPORTS','published_files':len(manifest['files']),'whole_model_inverse':True,'whole_driver_inverse':True,'whole_original_reader_inverse':True,'complete_control_reports':bindings,'read_summary_cases':4120,'source_mutation_rejections':2,'entry_boundary_cases':15,'entry_source_mutation_rejections':2,'actual_source_admission':source_admission,'numeric_interpretation_budget':4096,'numeric_depth_bound':128,'new_summary_budget_unit_explicit':True,'v1_interpretation_identity_transferred':False,'new_original4113_analysis_result_available':False,'classification_pending':True,'general_classifier_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False,'native_or_Torch_executed':False}
 text=json.dumps(report,sort_keys=True,indent=2)+'\n'
 if a.report:a.report.write_text(text)
 print(text,end='')
if __name__=='__main__':main()
