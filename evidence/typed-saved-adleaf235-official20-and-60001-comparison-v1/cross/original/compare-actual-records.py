#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,resource,sys,traceback
ROOT=Path('/dev/shm/heptatorch_scope_saved60001_integration_v1')
sys.path.insert(0,str(ROOT/'recovered-sources/pure'))
from reader_support import Inputs,need,sha,module,dump
resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
resource.setrlimit(resource.RLIMIT_CPU,(900,900))
OUT=ROOT/'actual-native20-reference20-readonly-v1'
need(not OUT.exists(),'fresh independent read-only comparison')
OUT.mkdir()
inputs=Inputs()
try:
 comp=module(ROOT/'local-comparison/compare_saved_adleaf20.py','saved60001_full_comparator',"86312931e11114f0ba7441cbd5c40fcab0d023dd416d3a1b8d231b1655411470",inputs)
 native_reader=module(ROOT/'recovered-sources/pure/replay.py','saved60001_original_native20_reader','58945eaa80b00bdbcd916c69984bcea429fb2e1bfeb2d19b54163db5b590c4e2',inputs)
 official_reader=module(ROOT/'recovered-sources/official/reader/reference_records.py','saved60001_original_official20_reader','4891829662ca9fadbb8dc4de097e390c1795f20f6b9c01badb9a9d475fcd66c0',inputs)
 native_root=ROOT/'original-native20/native'
 native_proof=native_reader.read_all(native_root,inputs)
 dump(OUT/'native-proof.json',native_proof)
 raw=inputs.read(ROOT/'inputs/official20-observations.jsonl',dict(bytes=2621637,sha256='d1079eeed12281c769a86b70a4c45b26843518e4f8080935ce5437f4023b5c99'))
 need(raw.endswith(b'\n')and len(raw.splitlines())==20,'complete actual official20 JSONL')
 refs=[json.loads(line)for line in raw.splitlines()]
 plan=inputs.json(native_root/'source/fixed-inputs.json',dict(bytes=14316,sha256='77d2d102d32ce405b85bbe2998c5aee6e6b1756237239b96ddb898fa9720cd30'))
 for recipe,row in zip(plan['cases'],refs):official_reader.validate_observation(row,recipe,plan['release_order'][recipe['case_id']])
 core=module(native_root/'source/native/adleaf_core.py','saved60001_frozen_complete_owner_projection','59325b1c425680d6d1f35c71780fab021c59773309833b1fabb3e2e2a2ce6ec8',inputs)
 cases=[inputs.json(native_root/recipe['case_id']/'case.json')for recipe in plan['cases']]
 result,differences=comp.compare_rows(plan,cases,refs,core,official_reader)
 result['reference_record_replayed']=False
 result['actual_reference_JSONL_all20_validated']=True
 result['complete_reference_custody_replayed_here']=False
 result['official_actual_run']='49524736400'
 result['official_actual_job']='152473214004'
 result['official_actual_head']='e003318a37ae98edb2ff3b70a00e0931d3bd7b3a'
 result['reference_JSONL']=dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
 result['formal_SOURCE_or_same_run_pair_admission']=False
 result['independent_own60001_native20_not_formal_qualification']=True
 result['new_products_executed']=False
 result['all_original_inputs']=inputs.recheck()
 dump(OUT/'differences.json',differences);dump(OUT/'report.json',result)
 print(json.dumps({k:result[k]for k in ('status','counts','gradient_counts','difference_count')},sort_keys=True))
 raise SystemExit(int(bool(differences)))
except BaseException as error:
 if not isinstance(error,SystemExit):
  dump(OUT/'failure.json',dict(traceback=traceback.format_exc(),complete_inputs_so_far=inputs.rows,product_executed=False))
 raise
