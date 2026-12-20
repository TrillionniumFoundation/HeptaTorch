"""Whole-invertible v2 driver with explicit retention of the actual v1 holds."""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled driver derivation required')
ORIGINAL_BYTES=6213
ORIGINAL_SHA='0857eaebd520e97c1e0b2ebd604844b8f478c139716f33a201d631c4f81e898f'
EDITS=(
 ("BASE=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-entry-exclusion-v1')",
  "BASE=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-zero-pair-analysis-v4')"),
 (" blocked=[]\n",
  " previous_path=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-entry-exclusion-v1/analysis.json')\n previous_raw,previous_physical=read_stable(previous_path)\n previous_identity={'bytes':5454463,'sha256':'04dff8e68353f8c3cb62ab3c8fa03d9abb2d8f85782d1ee1c42167e6133a21de'}\n assert identity(previous_raw)==previous_identity\n assert json.loads(previous_raw)['counts']=={'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':3,'HOLD_SOURCE_INTERPRETATION':3}\n del previous_raw\n blocked=[]\n"),
 (" assert read_stable(ORIGINAL/'independent-population.json')[1]==index_physical\n",
  " previous_raw,previous_after=read_stable(previous_path)\n assert previous_after==previous_physical and identity(previous_raw)==previous_identity\n del previous_raw\n assert read_stable(ORIGINAL/'independent-population.json')[1]==index_physical\n"),
 ("'schema':'heptatorch.generator131.complete-original-input-entry-exclusion-analysis.v1'",
  "'schema':'heptatorch.generator131.complete-original-input-entry-exclusion-analysis.v3'"),
 ("'source':classifier.source_summary,'original_report'",
  "'source':classifier.source_summary,'previous_v1_analysis':previous_identity,'previous_v1_holds_preserved':True,'source_read_summaries_admitted':True,'original_report'"),
 ("summary['source_files']=31;summary['source_definitions']=3660\n",
  "summary['source_files']=31;summary['source_definitions']=3660;summary['read_summary_admission']=classifier.read_primitives.receipt;summary['zero_pair_admission']=classifier.zero_pair_runs.receipt\n"),
)
def derive(original):
 assert type(original) is bytes and len(original)==ORIGINAL_BYTES and hashlib.sha256(original).hexdigest()==ORIGINAL_SHA
 text=original.decode('utf-8')
 for old,new in EDITS:
  assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new,1)
 result=text.encode();inverse=text
 for old,new in reversed(EDITS):
  assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse.encode()==original
 return result
def verify(original,actual):return type(actual) is bytes and derive(original)==actual
