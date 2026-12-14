#!/usr/bin/env python3
"""Freeze the producer contract after the complete actual fixed48 reference.
This external preparation helper reads staged files and prints the contract.
It never runs Torch, HIA, a compiler, a native binary, subprocess or an old model.
"""
from pathlib import Path
import argparse, ast, hashlib, json, os, stat, sys
Q=Path('/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_native48_v1')
CANDIDATE={'bytes':5119652,'sha256':'7fcb99d05c0a9349a0208e5c8b83741a1347e23d0f39644b8e138cf55bf76d2d','functions':1565}
STATIC_FILES=json.loads("{\"gate.py\":{\"bytes\":27711,\"sha256\":\"016355beb94deb060c6753ded80b3a1644e38355bf96ffd41f54ae643cdccd94\",\"mode\":384},\"cases.py\":{\"bytes\":13271,\"sha256\":\"496910bdb3a98e58a9a9b5a476267c375aeaba76746e9b64d1a20fea9f3f955a\",\"mode\":384},\"adview_observer.py\":{\"bytes\":7308,\"sha256\":\"420296b67e21a1705085a453b96aed8e7adc3f4f68919882fbce833e1e464d06\",\"mode\":384},\"native.py\":{\"bytes\":11299,\"sha256\":\"42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883\",\"mode\":384},\"observer.py\":{\"bytes\":6156,\"sha256\":\"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547\",\"mode\":384},\"leaf_observer.py\":{\"bytes\":4183,\"sha256\":\"ed57aad108ce4f7b42e96ec54788c6244b31f24ee4cadc99cf7d0028c67d387d\",\"mode\":384},\"arena.py\":{\"bytes\":7010,\"sha256\":\"9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45\",\"mode\":384},\"wire/protocol.py\":{\"bytes\":4215,\"sha256\":\"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9\",\"mode\":384},\"wire/owner_client.py\":{\"bytes\":9780,\"sha256\":\"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b\",\"mode\":384},\"recipes.py\":{\"bytes\":5557,\"sha256\":\"027e42aa0a12d3db88d5c00cdea6455963722b80c343eea68d93ae7ecc913f9d\",\"mode\":384},\"recipes48.jsonl\":{\"bytes\":63722,\"sha256\":\"bc40ec075c52d5a7ee4cbdefa22bca1a6caf5d14439f4f9069e383ae9a79857a\",\"mode\":384},\"admit.py\":{\"bytes\":6230,\"sha256\":\"bad112f741db1b7e481921c03b4b13906b327a7ce3f08d5548ee25d4e24f64de\",\"mode\":384},\"source_binding.py\":{\"bytes\":17005,\"sha256\":\"c3745e8408387a508a0179aaa95c62f0e31816c213ab8db037a59dab22f5ab54\",\"mode\":384},\"qualify.py\":{\"bytes\":9163,\"sha256\":\"0502d13af110e8f0d8ea8c6d59e792966e68d164d256f8277109b025d4056041\",\"mode\":384}}")
REFERENCE_NAMES=('observations.jsonl','report.json','reference-root-review.json','custody-root-review.json')

def need(value,message):
    if not value:raise AssertionError(message)

def version(s):
    return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def whole(path,expected):
    path=Path(path).absolute()
    need(path.resolve(strict=True)==path,'canonical staged file without symlink components')
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==expected['mode'],
         'regular single-link file with exact reviewed mode')
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb') as stream:
        need(version(os.fstat(stream.fileno()))==version(a),'same staged input inode')
        raw=stream.read()
        need(version(os.fstat(stream.fileno()))==version(a),'entire stable read')
    need(version(path.lstat())==version(a) and len(raw)==a.st_size==expected['bytes'] and
         hashlib.sha256(raw).hexdigest()==expected['sha256'],'complete bytes and physical version')
    return raw,version(a)

def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,'duplicate JSON key');result[key]=value
    return result

def freeze(reference_binding_path,expected_reference_binding_sha256):
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and
         sys.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'source-only isolated Python3.12')
    path=Path(reference_binding_path).absolute();a=path.lstat()
    binding_raw,binding_version=whole(path,dict(bytes=a.st_size,sha256=expected_reference_binding_sha256,mode=0o600))
    binding=json.loads(binding_raw,object_pairs_hook=unique)
    need(set(binding)=={'schema','status','files'} and
         binding['schema']=='overlap-vjp167-actual-reference-copies-for-producer-v1' and
         binding['status']=='ACTUAL_REFERENCE_AND_CUSTODY_ROOT_REVIEWED' and
         set(binding['files'])==set(REFERENCE_NAMES),'actual reference and independent root/custody identities')
    manifest=dict(STATIC_FILES);reference={};reference_root=Q/'reference/fixed48'
    for name in REFERENCE_NAMES:
        pin=binding['files'][name]
        need(set(pin)=={'path','bytes','sha256','mode'} and pin['path']==str(reference_root/name)
             and pin['mode']==0o600,'new immutable reference copy; original oracle directory stays unchanged')
        manifest['reference/fixed48/'+name]={k:pin[k] for k in ('bytes','sha256','mode')}
        reference[name]=pin
    actual=set()
    for item in Q.rglob('*'):
        item_stat=item.lstat()
        if stat.S_ISREG(item_stat.st_mode):
            need(item_stat.st_nlink==1,'installed regular file must have exactly one link')
            actual.add(str(item.relative_to(Q)))
        else:
            need(stat.S_ISDIR(item_stat.st_mode),'installed entry must be a regular file or directory')
    need(actual==set(manifest),'all14 source files plus four actual reference copies, before contract creation')
    originals={}
    for name,pin in manifest.items():
        raw,seen=whole(Q/name,pin);originals[name]=(raw,seen)
        if name.endswith('.py'):ast.parse(raw,filename=name)
    # Actual original rows, not a predicted ledger, determine this entire plan.
    # Unexpected Torch errors, layouts or fields stop admission.
    sys.path.insert(0,str(Q))
    need('cases' not in sys.modules and 'recipes' not in sys.modules,'unshadowed pure projection modules')
    import cases
    rows=cases.source(reference_root,reference);plan=cases.plan(rows)
    need(plan['cases']==48 and plan['actual_counts_expected']['numerical_vjp_successes']==36 and
         plan['actual_counts_expected']['implementation_domain_refusals']==12 and
         plan['actual_native'] is None and plan['independent_pure_replay'] is None,
         'complete original rows retain the native-domain versus Torch-result distinction')
    for name,pin in manifest.items():
        need(whole(Q/name,pin)==originals[name],'all staged bytes and integer metadata unchanged after projection')
    need(whole(path,dict(bytes=len(binding_raw),sha256=expected_reference_binding_sha256,mode=0o600))==
         (binding_raw,binding_version),'external actual reference binding unchanged')
    need('torch' not in sys.modules,'no Torch import or reference rerun')
    return dict(schema='overlap-vjp167-fixed48-source-contract-v1',candidate=CANDIDATE,
        indices=list(range(48)),runtime_admission_bound=False,files=manifest,plan=plan,
        actual={key:None for key in ('candidate_SOURCE','candidate_owncold','producer_SOURCE',
            'reference','reference_custody','binary','object_files','native_result','pure_replay')},
        reference_projection_provenance=dict(binding_sha256=expected_reference_binding_sha256,
            observations_sha256=reference['observations.jsonl']['sha256'],
            raw_reference_statuses_required='all48 actual ok/complete; otherwise stop',
            numerical_comparisons_planned=36,implementation_domain_refusals_planned=12,
            these_twelve_are_not_Torch_refusals=True),
        identity_order=['frozen14code','actual48reference_and_custody','this_complete_contract',
            'producer_SOURCE_original_H_and_outputs','external_activation','native_exact_intent'],
        contract_excludes_own_hash=True,activation_outside_contract=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--reference-binding',required=True)
    parser.add_argument('--expected-reference-binding-sha256',required=True)
    args=parser.parse_args()
    print(json.dumps(freeze(args.reference_binding,args.expected_reference_binding_sha256),
                     sort_keys=True,indent=2,allow_nan=False))
