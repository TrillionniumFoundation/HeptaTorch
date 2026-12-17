#!/usr/bin/env python3
"""Execute every original816 predicate on fresh actual2876 with complete input/binder checks."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

BINDER_SHA='5fb45af4e58eae7fd4ac89b1d07f3a3b24ebaea751f186b043ea2cecf266f699'
BUILDER_SHA='c9060a045aa244aca9dbb40b354149607b6fb6c9193e94d2089db960f463de93'
SOURCE='66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95'
NATIVE='7aa92416175c82e04c621855e0eb8781fb8a65325446c0b3d086e0fb263c2a30'
PREPARER_SHA='16c301be351b1e9dee46d4c00779152acbfd723f3991ebcb17e972559162d2fe'
PREVIOUS_INVERSE_SHA='ce05ec806a963deb12cf206e46472df92383ef6b40ac7f1b32a788c7a91cafc9'

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb')as f:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def census(root):
    rows={}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'ordinary immutable input tree')
        if p.is_file():rows[str(p.relative_to(root))]=dict(**pin(p),mode=p.stat().st_mode&0o7777)
        else:need(p.is_dir(),'ordinary directories and files only')
    return rows
def save(path,value):
    with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def load(path,name,sha):
    before=pin(path);need(before['sha256']==sha,'whole fixed producer '+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module);need(pin(path)==before,'whole imported producer unchanged')
    return module
def reconstruct(admission,tree,basis):
    current=census(tree);original=Path(admission['original_root'])
    previous_path=tree.parent/'original2849-source-inverse.json'
    need(pin(previous_path)['sha256']==PREVIOUS_INVERSE_SHA,'whole fixed previous original158 source admission')
    previous=json.loads(previous_path.read_bytes())
    need(admission['original_tree']==previous['current_tree'],'all158 immutable original identities')
    preparer=load(tree.parent.parent/'prepare-inputs.py','fixed2876_input_inverse_selectors',PREPARER_SHA)
    need(set(admission['whole_original_wrapper_inverses'])==set(preparer.EDITS),'complete exact wrapper population')
    need(pin(tree/'binding.py')==dict(bytes=7764,sha256=BINDER_SHA),'whole current complete artifact reader')
    need(len(current)==158 and current==admission['current_tree'],'all158 current input bytes/modes')
    need(census(original)==admission['original_tree'],'whole exact original158 source tree')
    need(admission['unchanged_files']==154 and admission['changed_paths']==[
        'binding.py','population-manifest.json','run-all.py','run-population-once.py'],
        'only four explicit target adapters')
    for name,row in admission['whole_original_wrapper_inverses'].items():
        raw=(tree/name).read_bytes()
        need(row['substitutions']==[dict(before=old,after=new,count=1)for old,new in preparer.EDITS[name]],
             'all nine published explicit profile selectors, no numerical edits')
        for edit in reversed(row['substitutions']):
            before,after=edit['before'].encode(),edit['after'].encode()
            need(edit['count']==1 and raw.count(after)==1,'exact original wrapper inverse selector')
            raw=raw.replace(after,before,1)
        need(raw==(basis/name).read_bytes()==(original/name).read_bytes(),'whole original wrapper byte inverse')
    manifest=json.loads((tree/'population-manifest.json').read_bytes())
    original_manifest=json.loads((basis/'population-manifest.json').read_bytes())
    inverse=json.loads(json.dumps(manifest))
    for key in ['schema','source_sha256','native_sha256','binding']:inverse[key]=original_manifest[key]
    need(inverse==original_manifest,'entire original manifest value inverse')
    need(manifest['source_sha256']==SOURCE and manifest['native_sha256']==NATIVE
         and manifest['binding']==dict(bytes=7764,sha256=BINDER_SHA)
         and manifest['cases']==816 and len(manifest['populations'])==8
         and sum(r['cases']for r in manifest['populations'])==816,'whole fixed actual2876/all816 manifest')
    for name,expected in admission['original_tree'].items():
        path=basis/name if name in admission['changed_paths']else tree/name
        need(dict(**pin(path),mode=path.stat().st_mode&0o7777)==expected,'whole original inverse file identity')
        with path.open('rb')as a,(original/name).open('rb')as b:
            while True:
                left=a.read(1<<20);right=b.read(1<<20)
                need(left==right,'every complete original byte '+name)
                if not left:break
    return current

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--root',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run -I -S -B')
    root=a.root.resolve(strict=True);need(shutil.disk_usage(root).free>=5<<30,'five GiB free for complete original816 capture')
    inputs=root/'original816-inputs-v1';tree=inputs/'tree';basis=inputs/'basis';build=root/'cold-desktop-v1'
    admission=json.loads((inputs/'source-admission.json').read_bytes())
    need(admission['status']=='PASS_ALL816_COMPLETE_ORIGINAL_INPUTS_AND_WRAPPER_INVERSES_ONLY'
         and admission['complete_original158_file_byte_inverse']and admission['complete_original_manifest_inverse']
         and not admission['numerical_predicates_changed']and not admission['Owner_predicates_changed']
         and not admission['numerical_qualification_transferred'],'complete source-only original-input admission')
    output=root/'original816-actual-v1';output.mkdir(exist_ok=False)
    allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]})
    save(output/'cpu-limit.json',dict(original_allowed=allowed,selected=sorted(os.sched_getaffinity(0))))
    before=reconstruct(admission,tree,basis);save(output/'input-census-before.json',before)
    before_admission=pin(inputs/'source-admission.json')
    builder=load(root/'repo/tools/current_runtime/typed_leaf_version2873_v1/build.py','published2876_exact_process_capture',BUILDER_SHA)
    binder=load(root/'repo/tests/typed_leaf_version2873_v1/binding.py','published2876_complete_artifact_binding',BINDER_SHA)
    binding_before=binder.bind(build/'build.json',build/'native/heptatorch');save(output/'complete-binding-before.json',binding_before)
    terminal=None;failure=None
    try:
        terminal=builder.run([sys.executable,'-I','-S','-B',str(tree/'run-all.py'),'--build',str(build),
                              '--output',str(output/'populations')],output/'process',14400)
    except BaseException:
        failure=traceback.format_exc();save(output/'execution-failure.json',dict(status='FAIL_ORIGINAL816_ACTUAL2876_CHILD',traceback=failure))
    finally:
        after=reconstruct(admission,tree,basis);save(output/'input-census-after.json',after)
        binding_after=binder.bind(build/'build.json',build/'native/heptatorch');save(output/'complete-binding-after.json',binding_after)
        need(before==after and binding_before==binding_after and pin(inputs/'source-admission.json')==before_admission,
             'all original inputs/current cold artifacts and complete source-admission unchanged')
    need(failure is None and terminal is not None,'actual entire original816 child succeeded')
    summary=json.loads((output/'populations/summary.json').read_bytes())
    need(summary['status']=='PASS_ACTUAL2876_ALL816_UNCHANGED_NATIVE_REGRESSIONS' and summary['cases']==816
         and summary['source_sha256']==SOURCE and summary['native_sha256']==NATIVE
         and summary['all_original_numerical_and_owner_predicates_unchanged']
         and summary['complete_original_and2876_artifact_binding_before_after']
         and summary['actual_native_executed']and not summary['prior_native_PASS_transferred'],
         'all eight unchanged original native populations and every complete Owner passed')
    report=dict(schema='heptatorch.leaf2876.original816.native.v1',
        status='PASS_ACTUAL2876_ALL816_COMPLETE_ORIGINAL_PREDICATES',
        source_sha256=SOURCE,native_sha256=NATIVE,cases=816,populations=summary['populations'],
        frames=summary['frames'],owner_snapshots=summary['owner_snapshots'],owner_logical_bytes=summary['owner_logical_bytes'],
        complete_owner_readback=summary['complete_owner_readback'],terminal=terminal,
        original_summary=pin(output/'populations/summary.json'),source_admission=before_admission,
        complete_original158_file_inverse=True,all154_original_fixtures_references_and_helpers_unchanged=True,
        complete55_object_binding_before_after=True,original_numerical_and_owner_predicates_unchanged=True,
        actual_native_executed=True,Torch_executed=False,prior_native_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    save(output/'qualification.json',report)
    print(json.dumps({k:report[k]for k in ['status','cases','frames','owner_snapshots','owner_logical_bytes']}),flush=True)
if __name__=='__main__':main()
