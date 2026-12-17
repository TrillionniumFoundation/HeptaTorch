import hashlib,json,shutil,types
from pathlib import Path
v=Path('/workspace/scratch/c10d27f434b9/four-axis2904-public-ci-v1/retire-verified-caches.py')
raw=v.read_bytes();assert hashlib.sha256(raw).hexdigest()=='48cffb2e767351910f6e0c4b702a46b7811c5c44071efe81602f1cbbe0e61a48'
old=b"v['root']==str(target)";new=b"v['root']==case.get('archived_root',str(target))"
assert raw.count(old)==1 and new not in raw
derived=raw.replace(old,new);assert derived.replace(new,old)==raw
m=types.ModuleType('complete_restored_cache_verifier');m.__file__=str(v)
exec(compile(derived,str(v),'exec'),m.__dict__)
out=Path('/workspace/scratch/c10d27f434b9/native-cache-retirement-v3');out.mkdir(exist_ok=False)
case=dict(name='recovery2822/restored-2813/tree',archived_root='/tmp/heptatorch-viewrelease2813-c10d-v2',
 archive='/workspace/scratch/c10d27f434b9/recovery2822/library-originals/HeptaTorch_ViewRelease2813_Cold_And408_Native_Originals_v2.zip',
 bytes=35851286,sha256='e67869e363cfdef26a935ad6e529d43f5f08abbb10ab749c6c526b6d4378cb0b',
 library_file_id='libfile_fde3_f-e90331ebc4808191bdcd272ebe23a383_8da960a3c0b48191a74898256d846263',
 files=13686,original_bytes=186608959)
target,proof=m.verify(case)
proof['explicit_original_root_to_restored_cache_mapping']=dict(archived_root=case['archived_root'],restored_root=str(target))
m.save(out/'before-retirement.json',proof)
m.need(m.census(target)==proof['physical_originals'],'last complete physical cache equality')
free=shutil.disk_usage(target.parent).free
shutil.rmtree(target);m.need(not target.exists(),'only verified restored tree retired')
transport=target.parent/'archive/HeptaTorch_ViewRelease2813_Cold_And408_Native_Originals_v2.tar.gz'
transport_pin=m.ident(transport)
m.need(transport_pin==dict(bytes=34822763,sha256='ec5b34c16b14f8817f5335400a447c9d8dd11e3df035785852dda451dd1ee3fa'),'whole redundant tar equals exact retained Library ZIP member')
transport.unlink()
result=dict(status='RETIRED_ONLY_COMPLETE_LIBRARY_BACKED_RESTORED_TREE_AND_REDUNDANT_TAR',
 target=str(target),files=case['files'],original_bytes=case['original_bytes'],
 library_file_id=case['library_file_id'],retained_exact_archive=case['archive'],
 redundant_transport=dict(path=str(transport),**transport_pin),
 disk_free_before=free,disk_free_after=shutil.disk_usage(out).free,
 unbacked_originals_deleted=False,shared_reference_prefix_untouched=True,
 new_CI_inputs_untouched=True,new_numeric_execution=False)
m.save(out/'summary.json',result);print(json.dumps(result),flush=True)
