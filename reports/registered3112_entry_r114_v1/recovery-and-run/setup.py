from pathlib import Path
import json,hashlib,ast,pprint,shutil,sys,importlib.util
r=Path('/tmp/heptatorch-root-registered3112-r114-v1');repo=r/'repository';here=repo/'tools/current_runtime/registered3112_v1'
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
files={str(p.relative_to(repo)):pin(p.read_bytes()) for p in sorted(repo.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
(here/'source-lock.json').write_text(json.dumps(dict(schema='heptatorch.registered3112.complete-checkout-inputs.v1',files=files),sort_keys=True,indent=2)+'\n')
pins={k:v['sha256'] for k,v in files.items()};pins[str((here/'source-lock.json').relative_to(repo))]=pin((here/'source-lock.json').read_bytes())['sha256']
profile=dict(schema='heptatorch.registered3112.profile.v1',profile_schema='heptatorch.registered3112.profile.v1',
 name='unified3112-v1',prefix='hiaunified3112',composer='tools/current_runtime/registered3112_v1/compose.py',
 composer_sha256=pin((here/'compose.py').read_bytes())['sha256'],source_sha256='2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17',
 native_sha256='af97fe1122590a6eed6361746e4ee9f55592bfbaca7a8104e3c7c46465721f4a',manifest_sha256='72a87cd2fbc7a91cf247f7d89c5d19660b14e13e7e22211c15a2435f86156892',
 functions=3112,units=59,builder='tools/current_runtime/linker_image16_v1/portable.py',profile_file='tools/current_runtime/registered3112_v1/profile.json',
 source_gate='complete_hia_snapshot_and_original_composer',snapshot_subject='complete2876_parent',snapshot_directory='tools/current_runtime/typed_training2908_v1',last_rankn_opcode=60028,
 tool_pins={'compiler':'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f','linker':'63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'},source_pins=pins,
 admission_required_fields={'all_original_source_stages_reexecuted':True,'source_from_complete_checkout_only':True,'complete_parent_inverse':True,'snapshot_source_rejoined_exactly':True,'snapshot_subject':'complete2876_parent','snapshot_parts':60,'all3112_function_SSA_blocks_checked':True,'all_complete_inputs_unchanged':True,'unchanged_base_functions':3059})
raw=(json.dumps(profile,sort_keys=True,indent=2)+'\n').encode();(here/'profile.json').write_bytes(raw);entry=dict(profile,profile_sha256=pin(raw)['sha256'])
original=(r/'basis-registry.py').read_text();before='PROFILES = {\n';need=original.count(before)==1;assert need
insert='    "unified3112": '+pprint.pformat(entry,width=120,sort_dicts=False).replace('\n','\n    ')+',\n'
derived=original.replace(before,before+insert,1);assert derived.count(insert)==1 and derived.replace(insert,'',1)==original
def prof(txt):
 for n in ast.parse(txt).body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PROFILES' for t in n.targets):return ast.literal_eval(n.value)
a,b=prof(original),prof(derived);assert set(b)==set(a)|{'unified3112'} and all(b[k]==v for k,v in a.items())
target=repo/'tools/current_runtime/rankn_current/build.py';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(derived)
(r/'registry-inverse.json').write_text(json.dumps(dict(schema='heptatorch.registered3112.registry-whole-inverse.v1',basis=pin(original.encode()),derived=pin(derived.encode()),insert=insert,all_previous_profiles_unchanged=True,default_profile_unchanged='integrated1409',only_added_profile='unified3112'),sort_keys=True,indent=2)+'\n')
assert pin((here/'source-lock.json').read_bytes())==dict(bytes=81317,sha256='fd65720f78fd79023dc5dc46b9075941dd02c054fbd140952a0a0a83a5a58f9e')
assert pin((here/'profile.json').read_bytes())==dict(bytes=63268,sha256='4979f3cf27a3e0f3792fcfbc8d8753d6b347276f9c4797d7a43d6d640e3f06c6')
print(json.dumps({'status':'EXACT_R112_V2_REGISTERED_PROFILE_RECONSTRUCTED','composer':pin((here/'compose.py').read_bytes()),'profile':pin((here/'profile.json').read_bytes()),'registry':pin(target.read_bytes()),'lock':pin((here/'source-lock.json').read_bytes())}),flush=True)
