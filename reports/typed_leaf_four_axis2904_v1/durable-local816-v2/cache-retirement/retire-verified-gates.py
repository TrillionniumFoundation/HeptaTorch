import hashlib,json,shutil,types
from pathlib import Path
verifier=Path('/workspace/scratch/c10d27f434b9/four-axis2904-public-ci-v1/retire-verified-caches.py')
raw=verifier.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='48cffb2e767351910f6e0c4b702a46b7811c5c44071efe81602f1cbbe0e61a48'
m=types.ModuleType('complete_backed_cache_verifier');m.__file__=str(verifier)
exec(compile(raw,str(verifier),'exec'),m.__dict__)
out=Path('/workspace/scratch/c10d27f434b9/native-cache-retirement-v2');out.mkdir(exist_ok=False)
cases=[
 dict(label='2831-boundary40',name='native-frontier-2831-inherited-v1/boundary40-v1',
 archive='/workspace/scratch/c10d27f434b9/native-frontier-2831-preservation-v1/HeptaTorch_RanknStridedSum2831_Boundary40_Native_Originals_v1.zip',
 bytes=2119593,sha256='6c35d21f3b6709013b8855518a46ee9dd26ba88aa8239aaf6d41758e32040fb7',
 library_file_id='libfile_fde3_f-546258759558819181133022338f79bc_8da960a3c0b48191a74898256d846263',files=1461,original_bytes=129557985),
 dict(label='2831-limit4',name='native-frontier-2831-inherited-v1/limit4-v1',
 archive='/workspace/scratch/c10d27f434b9/native-frontier-2831-preservation-v1/HeptaTorch_RanknStridedSum2831_ExactLimit4_Native_Originals_v1.zip',
 bytes=417705,sha256='5fa58e9bfc57d5ff052373f6b6da14951bc7b8062d5471dba754c21291c91b61',
 library_file_id='libfile_fde3_f-2a5c2cfc42b0819190960e0541393c69_8da960a3c0b48191a74898256d846263',files=93,original_bytes=76556723),
 dict(label='2822-boundary40',name='native-frontier-2822-inherited-v2/boundary40-v1',
 archive='/workspace/scratch/c10d27f434b9/native-frontier-recovery-v2/HeptaTorch_StridedSeed2822_Boundary40_Originals_v1.zip',
 bytes=2105833,sha256='199bd91c9f7e02400febbb6d424de54900615e9fd0e98459216c75f966b97e27',
 library_file_id='libfile_fde3_f-e5f8e3cae81c819190bc3f411add21d8_8da960a3c0b48191a74898256d846263',files=1462,original_bytes=129483800),
 dict(label='2822-limit4',name='native-frontier-2822-inherited-v2/limit4-v1',
 archive='/workspace/scratch/c10d27f434b9/native-frontier-recovery-v2/HeptaTorch_StridedSeed2822_ExactLimit4_Originals_v1.zip',
 bytes=417530,sha256='415e207b758147a1bffde35db7331dbbc243bc494c18f35277da04f60bff8507',
 library_file_id='libfile_fde3_f-ba4eccb1286c8191a4aa9afdd232b0d3_8da960a3c0b48191a74898256d846263',files=94,original_bytes=76556667)]
outcomes=[]
for case in cases:
 target,proof=m.verify(case)
 m.save(out/(case['label']+'-before-retirement.json'),proof)
 m.need(m.census(target)==proof['physical_originals'],'last entire physical equality')
 free=shutil.disk_usage(target.parent).free
 shutil.rmtree(target);m.need(not target.exists(),'only verified exact old subtree retired')
 result=dict(status='RETIRED_ONLY_COMPLETE_LIBRARY_BACKED_GATE_CACHE',target=str(target),
  files=case['files'],original_bytes=case['original_bytes'],library_file_id=case['library_file_id'],
  retained_exact_archive=case['archive'],disk_free_before=free,disk_free_after=shutil.disk_usage(target.parent).free,
  complete_readback=case['label']+'-before-retirement.json',unbacked_originals_deleted=False,
  shared_reference_prefix_untouched=True,new_CI_inputs_untouched=True,new_numeric_execution=False)
 m.save(out/(case['label']+'-retirement.json'),result);outcomes.append(result)
 print(json.dumps({k:result[k]for k in ['status','target','original_bytes','disk_free_after']}),flush=True)
m.save(out/'summary.json',dict(status='PASS_FOUR_COMPLETE_LIBRARY_BACKED_GATE_RETIREMENTS',
 original_bytes=sum(c['original_bytes']for c in cases),retired=outcomes))
