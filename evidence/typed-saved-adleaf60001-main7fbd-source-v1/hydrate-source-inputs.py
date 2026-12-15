import json,hashlib,re,tarfile
from pathlib import Path
B=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
o=json.loads((B/'inputs/recovery.json').read_bytes());root=B/'repository';root.mkdir()
manifest={'fixed_main':o['fixed_main'],'files':{}}
for name,row in o['files'].items():
 raw=row['text'].encode();i=pin(raw);assert i['bytes']==row['bytes'] and i['git_blob_sha1']==row['git_blob_sha1'],name
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);manifest['files'][name]={k:v for k,v in row.items() if k!='text'}
support={'build_portable.py':'756e9c48354559a6409340f8c488c0372f64db6e','owners.hepta':'7b6681a65640bdf984fa0870c093929270ca3b47','partition_portable.py':'3c017e8d94bf7176293b85f3b6cede61ee9d26b7','rng03.hepta':'bd552c2a9b063d5b4f77b20571647cb2273adeb8'}
workspace=Path('/workspace/scratch/96be4b2d4f31/root_cold2073/extracted/workspace')
for name,sha in support.items():
 rel='tools/current_runtime/integrated_is_set_to1317_v1/'+name;raw=(workspace/rel).read_bytes();i=pin(raw);assert i['git_blob_sha1']==sha
 p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);manifest['files'][rel]={**i,'mode':'100644'}
(B/'main-input-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(B/'compose.py').write_text(o['composer'])
original=o['unexecuted_runner_draft'];runner=original
fixes=[('e6201a590870ef93e3f068f9694dab8d3e57abed7a6cd4d85830cdd609665c4e','2c2c6b157ecda6a5e051792fc69e6e5d62b96bbea7ea7344524eb308a1a3480e'),('c22670c7ab476ff060ff72b0ad2a51dfedb776a4331f09415272a096e0c90cdf','8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf')]
for a,b in fixes:assert runner.count(a)==1;runner=runner.replace(a,b,1)
inverse=runner
for a,b in reversed(fixes):assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
assert inverse==original
(B/'reconstruct-main.py').write_text(runner)
(B/'reconstruction-draft-corrections.json').write_text(json.dumps({'original_unexecuted_draft':original,'new_resumed_source_only_runner':runner,'exact_hash_edits':fixes,'reason':'Old drafting constants were corrected before the lost successful source execution. Resume now binds its observed exact full output hashes; no native or business job is repeated.','original_sdk_completion_body_lost':True},indent=2)+'\n')
archive=workspace/'evidence/combined2044-native-v1/combined2044-complete.tar.xz'
raw_archive=archive.read_bytes();assert len(raw_archive)==6960672
with tarfile.open(archive,'r:xz') as tar:
 ms=tar.getmembers();assert len(ms)==3545
 m=tar.getmember('source-inputs/parent2019.hepta');assert m.isfile();p2019=tar.extractfile(m).read()
assert pin(p2019)['sha256']=='0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'
(B/'inputs/parent2019.hepta').write_bytes(p2019)
p2115=(B/'inputs/parent2115.hepta').read_bytes();assert pin(p2115)['sha256']=='fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa'
def fs(raw):return {m[1].decode():m[0] for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M)}
f=fs(p2115);old=fs(p2019);remove={n for n in f if n.startswith(('typed_saved219_','typed_saved220_'))};assert len(remove)==38
replace={}
for target,alias in [('command','typed_saved219_previous_command'),('saved_release','typed_saved220_previous_release'),*[(n,'typed_saved220_previous_'+n) for n in ['rankn_views_geometry_valid','rankn_views_metadata_valid','rankn_views_base_private']]]:
 replace[target]=f[alias].replace(('fn '+alias+'(').encode(),('fn '+target+'(').encode(),1)
replace.update({n:old[n] for n in ['so_audit_records','optimizer_audit']})
header=b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n'
restored=header+b''.join(replace.get(n,b) for n,b in f.items() if n not in remove)
assert len(fs(restored))==2077
assert pin(restored)['sha256']=='faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8',pin(restored)
(B/'inputs/parent2077.hepta').write_bytes(restored)
receipt={'status':'PASS_FIXED_SOURCE_RECOVERY','files':len(manifest['files']),'input_capsule':pin((B/'inputs/recovery.json').read_bytes()),'archive':pin(raw_archive),'archive_members':len(ms),'parent2019':pin(p2019),'parent2115':pin(p2115),'parent2077':pin(restored),'removed':sorted(remove),'restored_functions':{n:pin(b) for n,b in replace.items()},'native_executed':False,'new_physical_paths':True}
(B/'inputs/recovery-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
