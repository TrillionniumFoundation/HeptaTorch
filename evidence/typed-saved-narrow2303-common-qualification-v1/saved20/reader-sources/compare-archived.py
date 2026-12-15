#!/usr/bin/env python3
"""Compare existing own2303 Saved20 records with complete immutable235 records, without product or Torch execution."""
from pathlib import Path
import json, resource, runpy, sys, traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,sha,dump,module
EXPECTED={
 'reader_support.py':(2671,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191'),
 'pure.py':(11859,'de6127da9cefaf214acbe7317baa8bc159169534899e324492bc092a9db49001'),
 'compare.py':(28609,'83a03f722360aaf79eb2180f280c4f8dfdcd402c05e1056d670a56ea243116b0'),
 'reference_records.py':(31409,'4891829662ca9fadbb8dc4de097e390c1795f20f6b9c01badb9a9d475fcd66c0')}
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated read-only comparison')
 resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20));resource.setrlimit(resource.RLIMIT_CPU,(900,900))
 inputs=Inputs();out=ROOT/'saved20-full17-v1';need(not out.exists(),'new comparison output');out.mkdir()
 try:
  inputs.read(Path(__file__).resolve(strict=True))
  for name,(size,digest) in EXPECTED.items():inputs.read(HERE/name,dict(bytes=size,sha256=digest))
  adapter=ROOT/'reference235-restore-v1/replay-reference.py'
  inputs.read(adapter,dict(bytes=11205,sha256='ca6bacf5517a65c4e69906da3de1306c53c12021c15f89a5e2ea4c8275d8a135'))
  reference=runpy.run_path(str(adapter),run_name='independent_original235_archive_reader')
  native_root=ROOT/'saved20-execution-v1/native'
  native_reader=module(HERE/'pure.py','new2303_original20_pure',EXPECTED['pure.py'][1],inputs)
  comparison=module(HERE/'compare.py','new2303_original20_comparison',EXPECTED['compare.py'][1],inputs)
  native_proof=native_reader.read_all(native_root,inputs)
  need(native_proof['source_sha256']==comparison.SOURCE_SHA and native_proof['elf_sha256']==comparison.ELF_SHA
       and native_proof['native_executed']is False and native_proof['Torch_executed']is False,'own2303 complete original replay')
  need(tuple(reference['reader'].FIELDS)==comparison.FIELDS,'unchanged full17 reference definition')
  inputs.read(reference['reader_path'],dict(bytes=31409,sha256=EXPECTED['reference_records.py'][1]))
  plan=json.loads(inputs.read(native_root/'source/fixed-inputs.json',dict(bytes=comparison.PLAN[0],sha256=comparison.PLAN[1])))
  core=module(native_root/'source/native/adleaf_core.py','new2303_original_snapshot_projection',comparison.CORE[1],inputs)
  cases=[inputs.json(native_root/r['case_id']/'case.json')for r in plan['cases']]
  result,differences=comparison.compare_rows(plan,cases,reference['rows'],core,reference['reader'])
  for row in result['case_results']:
   raw=inputs.read(native_root/row['case_id']/'case.json');row['original_native_case']=dict(bytes=len(raw),sha256=sha(raw))
  result['complete_native_and_comparison_inputs']=inputs.recheck()
  result['complete_reference_archive_inputs']=reference['inputs'].recheck()
  result['local_reference_transport_scope']={
    'original_run':49524736400,'artifact':16877146291,'complete_compact_records':True,
    'original_reader_and_all_predicates_unchanged':True,'explicit_two_original_root_mapping':True,
    'original_physical_metadata_is_not_restored_inode':True,'private12567_bodies_in_compact':False,
    'same_run_formal_CI_qualification':False,'new_product_or_Torch_execution':False}
  dump(out/'native-proof.json',native_proof);dump(out/'reference-proof.json',reference['proof'])
  dump(out/'differences.json',differences);dump(out/'report.json',result)
  print(json.dumps({k:result[k]for k in ('status','counts','gradient_counts','difference_count')},sort_keys=True))
  return int(bool(differences))
 except BaseException:
  dump(out/'failure.json',dict(traceback=traceback.format_exc(),complete_inputs_so_far=inputs.rows,native_executed=False,Torch_executed=False))
  raise
if __name__=='__main__':raise SystemExit(main())
