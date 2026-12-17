#!/usr/bin/env python3
"""Bind all 158 original816 inputs to actual2876 with complete source inverses."""
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

ROOT=Path('/tmp/heptatorch-leafversion2876-inherited816-c10d-v1')
ORIGINAL=Path('/data/heptatorch-typed-leaf-capacity2849-c10d-v1/root-original816-inputs-v3/tree')
ORIGINAL_INVERSE=ORIGINAL.parent/'source-inverse.json'
INVERSE_SHA='ce05ec806a963deb12cf206e46472df92383ef6b40ac7f1b32a788c7a91cafc9'
BINDING_SHA='5fb45af4e58eae7fd4ac89b1d07f3a3b24ebaea751f186b043ea2cecf266f699'
SOURCE='66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95'
NATIVE='7aa92416175c82e04c621855e0eb8781fb8a65325446c0b3d086e0fb263c2a30'
CHANGED=['binding.py','population-manifest.json','run-all.py','run-population-once.py']
EDITS={
 'run-all.py':[
  ("status='PASS_ACTUAL2849_ALL816_UNCHANGED_NATIVE_REGRESSIONS'","status='PASS_ACTUAL2876_ALL816_UNCHANGED_NATIVE_REGRESSIONS'"),
  ('complete_original_and2849_artifact_binding_before_after=True','complete_original_and2876_artifact_binding_before_after=True')],
 'run-population-once.py':[
  ('against the actual 2849 image.','against the actual 2876 image.'),
  ("'entire_actual2849_binding'","'entire_actual2876_binding'"),
  ("functions=2849,units=54,prefix='hiatypedleaf2849'","functions=2876,units=55,prefix='hialeafversion2876'"),
  ("module.PROFILES['actual2849']=profile","module.PROFILES['actual2876']=profile"),
  ("'--profile','actual2849'","'--profile','actual2876'"),
  ("status='PASS_ACTUAL2849_UNCHANGED_ORIGINAL_POPULATION'","status='PASS_ACTUAL2876_UNCHANGED_ORIGINAL_POPULATION'"),
  ('complete2849_binding_before_after=True','complete2876_binding_before_after=True')]}

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb')as f:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def census(root):
    rows={}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(),'ordinary source tree, no symlinks')
        if path.is_file():rows[str(path.relative_to(root))]=dict(**pin(path),mode=path.stat().st_mode&0o7777)
        else:need(path.is_dir(),'ordinary directories and files only')
    return rows
def save(path,value):
    with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True);f.write('\n')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run -I -S -B')
    need(shutil.disk_usage(ROOT).free>=5<<30,'five GiB free for original816 complete raw results')
    need(pin(ORIGINAL_INVERSE)['sha256']==INVERSE_SHA,'complete exact original2849 source admission')
    previous=json.loads(ORIGINAL_INVERSE.read_bytes());before=census(ORIGINAL)
    need(len(before)==158 and before==previous['current_tree'],'all158 complete original bytes and modes')
    need(previous['status']=='PASS_ALL816_COMPLETE_ORIGINAL_SOURCE_AND_REFERENCE_INVERSES_ONLY'
         and previous['unchanged_file_count']==154 and previous['changed_paths']==CHANGED,
         'complete previous explicit target source inverse')
    output=ROOT/'original816-inputs-v1';output.mkdir(exist_ok=False)
    tree=output/'tree';shutil.copytree(ORIGINAL,tree,copy_function=shutil.copy2)
    need(census(tree)==before,'all158 new independent source copies')
    for name in before:
        a=(ORIGINAL/name).stat();b=(tree/name).stat()
        need((a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino),'independent original source inode')
    basis=output/'basis';basis.mkdir()
    for name in CHANGED:shutil.copy2(ORIGINAL/name,basis/name)
    shutil.copy2(ORIGINAL_INVERSE,output/'original2849-source-inverse.json')
    wrapper_proofs={}
    for name,edits in EDITS.items():
        raw=(tree/name).read_bytes();changed=raw
        for old,new in edits:
            need(changed.count(old.encode())==1,'one exact full wrapper selector: '+old)
            changed=changed.replace(old.encode(),new.encode(),1)
        inverse=changed
        for old,new in reversed(edits):
            need(inverse.count(new.encode())==1,'one exact inverse selector: '+new)
            inverse=inverse.replace(new.encode(),old.encode(),1)
        need(inverse==raw==(basis/name).read_bytes(),'whole original wrapper inverse')
        (tree/name).write_bytes(changed)
        wrapper_proofs[name]=dict(original=pin(basis/name),current=pin(tree/name),
            substitutions=[dict(before=old,after=new,count=1)for old,new in edits],
            independent_complete_original_byte_inverse=True)
    binding=ROOT/'repo/tests/typed_leaf_version2873_v1/binding.py'
    need(pin(binding)==dict(bytes=7764,sha256=BINDING_SHA),'whole exact published actual2876 complete binder')
    (tree/'binding.py').write_bytes(binding.read_bytes())
    manifest_path=tree/'population-manifest.json'
    original_manifest=json.loads(manifest_path.read_bytes())
    manifest=json.loads(manifest_path.read_bytes())
    need(manifest['cases']==816 and len(manifest['populations'])==8 and sum(r['cases']for r in manifest['populations'])==816,'entire original816 population')
    for key,value in dict(schema='heptatorch.typed-leaf-version2876.regression-inputs.v1',
                          source_sha256=SOURCE,native_sha256=NATIVE,binding=pin(binding)).items():manifest[key]=value
    inverse=json.loads(json.dumps(manifest))
    for key in ['schema','source_sha256','native_sha256','binding']:inverse[key]=original_manifest[key]
    need(inverse==original_manifest,'whole original manifest value inverse')
    need(manifest['populations']==original_manifest['populations'] and manifest['process']==original_manifest['process']
         and manifest['owner_reader']==original_manifest['owner_reader'],'every original population/reference/process/Owner identity unchanged')
    manifest_path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    compiled=[]
    for path in sorted(tree.rglob('*.py')):ast.parse(path.read_bytes(),filename=str(path));compiled.append(str(path.relative_to(tree)))
    current=census(tree)
    changed=[p for p in before if before[p]!=current[p]]
    need(changed==CHANGED and len(current)==158,'only the four explicit target adapters changed')
    rebuilt={}
    for name in current:
        path=basis/name if name in CHANGED else tree/name
        rebuilt[name]=dict(**pin(path),mode=path.stat().st_mode&0o7777)
        with path.open('rb')as a,(ORIGINAL/name).open('rb')as b:
            while True:
                left=a.read(1<<20);right=b.read(1<<20)
                need(left==right,'complete byte-for-byte original tree inverse: '+name)
                if not left:break
    need(rebuilt==before==census(ORIGINAL),'complete158-file independent whole original inverse and unchanged source')
    need(pin(ORIGINAL_INVERSE)['sha256']==INVERSE_SHA,'whole previous inverse unchanged')
    proof=dict(schema='heptatorch.leaf2876.original816.source-inverse.v1',
        status='PASS_ALL816_COMPLETE_ORIGINAL_INPUTS_AND_WRAPPER_INVERSES_ONLY',
        original_root=str(ORIGINAL),output_root=str(tree),original_files=158,
        original_file_bytes=sum(r['bytes']for r in before.values()),unchanged_files=154,changed_paths=CHANGED,
        original_tree=before,current_tree=current,whole_original_wrapper_inverses=wrapper_proofs,
        previous_source_inverse=dict(path=str(ORIGINAL_INVERSE),**pin(ORIGINAL_INVERSE)),
        previous_source_inverse_copy=pin(output/'original2849-source-inverse.json'),
        complete_original_manifest_inverse=True,complete_original158_file_byte_inverse=True,
        all_eight_original_populations_and_references_unchanged=True,
        original_fixture_or_supervisor_source_modified=False,numerical_predicates_changed=False,Owner_predicates_changed=False,
        binding=dict(original=pin(basis/'binding.py'),current=pin(tree/'binding.py')),
        python_units_parsed=compiled,source_sha256=SOURCE,native_sha256=NATIVE,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(output/'source-admission.json',proof)
    print(json.dumps({k:proof[k]for k in ['status','original_files','unchanged_files','changed_paths','source_sha256','native_sha256']}),flush=True)
if __name__=='__main__':main()
