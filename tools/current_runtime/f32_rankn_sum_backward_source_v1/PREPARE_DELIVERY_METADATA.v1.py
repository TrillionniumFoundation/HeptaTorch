#!/usr/bin/env python3
"""Read the completed backward preparation and record exact portable content roles."""
import hashlib,json,re
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def load(p):return json.loads(p.read_bytes())
out=R/'source-delivery-v1';out.mkdir(exist_ok=False)
package=R/'complete113-v1/package';files={p.relative_to(package).as_posix():pin(p.read_bytes())for p in sorted(package.rglob('*'))if p.is_file()}
assert len(files)==113 and not any(p.is_symlink()for p in package.rglob('*'))
profile=load(package/'PROFILE.json');expected=dict(profile['files'])
expected[profile['builder']['path']]={k:profile['builder'][k]for k in('bytes','sha256')}
expected[profile['stack_inspector']['path']]={k:profile['stack_inspector'][k]for k in('bytes','sha256')}
assert set(files)==set(expected)|{'PROFILE.json'}
for name,want in expected.items():assert all(files[name][k]==v for k,v in want.items())
raw=(package/'source82/tools/current_runtime/source/runtime.hepta').read_bytes()
assert pin(raw)['sha256']=='e98548aedfe3927bd9b73bf2ae0345b318ada89ee1103a4cb5570f1c2f47ba3c'
assert profile['source_counts']==dict(functions=4706,blocks=45602,instructions=216571,units_planned=64)
assert len(re.findall(rb'^fn ',raw,re.M))==4706
patch=load(R/'generated-v1/COMPLETE_PATCH.json');relation=load(R/'complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json')
assert len(patch['changed'])==2 and len(patch['new_functions'])==13
assert len(relation['exact_changed_members'])==6 and len(relation['unchanged_complete_members'])==107
terms={n:load(R/n/'TERMINAL.json')for n in('static-process-v1','static-process-v2','source-process-v1','client-process-v1')}
assert terms['static-process-v1']['exit_code']==1
assert all(terms[n]['exit_code']==0 for n in('static-process-v2','source-process-v1','client-process-v1'))
manifest=load(R/'client-v1/CLIENT16_MANIFEST.json')
assert len(manifest)==16
for n,w in manifest.items():assert pin((R/'client-v1/client/heptatorch'/n).read_bytes())==w
put(out/'SOURCE_PACKAGE_CONTENTS.json',enc({'schema':'heptatorch.rankn-sum-backward.complete113-content.v1','files':files,'count':113,'complete_read':True,'physical_identity_not_transferred':True}))
review=dict(schema='heptatorch.rankn-sum-backward.source-delivery-review.v1',
    status='PASS_COMPLETED_SOURCE_AND_CLIENT_PREPARATION_ONLY',
    runtime=pin(raw),profile=pin((package/'PROFILE.json').read_bytes()),entry=pin((R/'complete113-v1/ENTRY.py').read_bytes()),
    source_counts=profile['source_counts'],original14_limits=profile['original14_limits'],
    changed_original_functions=[x['name']for x in patch['changed']],new_private_functions=[x['name']for x in patch['new_functions']],
    unchanged_original_complete_functions=4691,unchanged_original_ABI=4693,
    old_forward_v1_all11_complete_bodies_unchanged=True,complete113_changed=relation['exact_changed_members'],
    complete113_unchanged=107,client_manifest=pin((R/'client-v1/CLIENT16_MANIFEST.json').read_bytes()),
    client_unchanged_complete_files=15,client_only_changed_file='_tensor.py',
    client_scope='F32 rank5..64 requiring gradient; default sum only, through opcode63328/version2. Explicit dim=None tracked sum remains outside this new branch.',
    HIA_scope='Existing original scalar seed/retain/capture/cleanup, exact six-body private leaf accumulation clone, existing view backward. Existing original view count/finite admission remains.',
    historical_static_v1_failure='The old static checker conflated private rng03/core names and substring-matched entry in a callee name. Original exit1, report and terminal remain unchanged.',
    corrected_static_v2='Whole exported-provider ABI and full64 dependency DAG; core62 aggregate partition and unchanged rng03/owners. Original parser used for typed static checks only.',
    bounded_original_outcomes={n:{'terminal':pin((R/n/'TERMINAL.json').read_bytes()),'exit_code':v['exit_code']}for n,v in terms.items()},
    reference_dependency={'ledger_git_blob_sha':'806de85b132ac24a46ef523e9eb7b9aa39c9978f','cases':12,'stages':48,'execution':18338,'status':'PASS_FIXED_TORCH_REFERENCE_ONLY'},
    parent_source_dependency={'ledger_git_blob_sha':'50f656518442d9e0cc06097bd87381be92f5acbd','runtime':patch['parent_runtime'],'full113_original_parent_required':True},
    backward_VM_executed=False,backward_native_executed=False,backward_application_qualified=False,
    native_or_machine_qualification_inherited=False,full_PyTorch_qualification=False,
    complete_runtime_delivery='Reconstruct exact runtime from complete published a79 parent and the whole patch using the frozen constructor. This delivery includes all changed units, full patch and whole inverses; it does not label an unuploaded standalone runtime blob as transported.')
put(out/'SOURCE_DELIVERY_REVIEW.json',enc(review))
readme='''# F32 rank-N sum backward source candidate\n\nThis is an independently prepared source/client candidate. No backward VM or native application qualification is claimed.\n\nParent: the complete a79 113-file source package in ledger 50f656518442d9e0cc06097bd87381be92f5acbd. All 11 a79 forward function bodies stay byte-for-byte unchanged. The two changed original bodies and all 13 new private bodies are in generated-v1/COMPLETE_PATCH.json, with complete original/new bodies and exact edits.\n\nThe frozen constructor accepts --package PARENT_PACKAGE --entry PARENT_ENTRY --patch generated-v1/COMPLETE_PATCH.json --assembler CHECK_AND_ASSEMBLE_BACKWARD.v2.py --assembly-relation pinned-static-v2/COMPLETE_ASSEMBLY_RELATION.json --output NEW_DIRECTORY. It constructs all 113 files, checks the original parent and candidate ENTRY gates and records complete unit/runtime/profile/manifest/ENTRY inverses. The published constructor and assembler bytes must be used intact. The observed original 10 CPU / 15 wall / 256 MiB source gate passed; future executions require their own bounded identity.\n\nThe optional earlier static checker main additionally reads the original CHECK_AND_ASSEMBLE.v2.py and its fixed 7092-byte original parser at its historical path. This path dependency is not used by the constructor's assemble function. The static v1 failure and the exact v1-to-v2 checker relation are retained separately.\n\nThe candidate client is client-v1/client/heptatorch. Only _tensor.py adds the default tracked sum branch using opcode 63328 version 2. All other 15 files are unchanged. The full before/after client relation includes all original and new text; Polynomial composition should preserve the new tensor file and independently retain its scheduler file.\n\nSOURCE_PACKAGE_CONTENTS.json records exact content for all 113 generated package files; physical identity is not inherited. Full source and client inverses, original bounded requests, terminal records and stdout/stderr are included. The original successful fixed Torch reference is a separate 12-case / 48-stage ledger, not a native result.\n'''
put(out/'README.md',readme.encode())
print(json.dumps({'status':review['status'],'files':{p.name:pin(p.read_bytes())for p in sorted(out.iterdir())}}))
