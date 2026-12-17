#!/usr/bin/env python3
"""Deliver exact published sources and independently cold-build actual2876 on desktop."""
import ast
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

ROOT=Path('/tmp/heptatorch-leafversion2876-inherited816-c10d-v1')
ORIGINAL_PARENT=Path('/data/heptatorch-typed-leaf-capacity2849-c10d-v1/cold-v2/aggregate.hepta')
ORIGINAL_SUPPORT=Path('/data/heptatorch-zero-overlap2841-c10d-v1/repo')
ORIGINAL_TOOLS=Path('/data/heptatorch-zero-overlap2841-c10d-v1/toolchain')
PARENT=dict(bytes=9302597,sha256='80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07')
SOURCE=dict(bytes=9389554,sha256='66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95')
NATIVE=dict(bytes=10813440,sha256='7aa92416175c82e04c621855e0eb8781fb8a65325446c0b3d086e0fb263c2a30')
SUPPORT={
 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py':(6372,'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de'),
 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py':(18770,'6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'),
 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta':(23515,'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'),
 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta':(19708,'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'),
 'tools/current_runtime/linker_image16_v1/portable.py':(3844,'2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d'),
 'tools/current_runtime/linker_image16_v1/native-lock.json':(1029,'90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38'),
 'tools/current_runtime/linker_input32_v1/portable.py':(18771,'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a'),
 'tools/stack_budget/inspect_stack.py':(4962,'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')}
TOOLS={
 'stack-module-compiler':(729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
 'stack-linker-session':(450560,'63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')}

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb') as stream:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(stream,'sha256').hexdigest())
def save(path,value):
    with path.open('x') as f:json.dump(value,f,indent=2,sort_keys=True);f.write('\n')
def load(path,name):
    before=pin(path)
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    need(pin(path)==before,'entire imported producer unchanged')
    return mod
def copy(source,destination,expected):
    need(source.is_file() and not source.is_symlink() and pin(source)==expected,'whole fixed source '+str(source))
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('xb') as output,source.open('rb') as source_stream:
        shutil.copyfileobj(source_stream,output,1<<20)
    os.chmod(destination,source.stat().st_mode&0o7777)
    need(pin(destination)==expected and pin(source)==expected,'whole independent source copy')
    need((source.stat().st_dev,source.stat().st_ino)!=(destination.stat().st_dev,destination.stat().st_ino),'independent inode')

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run -I -S -B')
    need(shutil.disk_usage(ROOT.parent).free>=5<<30,'five GiB free before isolated cold and original816 preparation')
    payload=json.load(sys.stdin)
    ROOT.mkdir(parents=True,exist_ok=False)
    request=dict(schema='heptatorch.leaf2876.desktop-cold.delivery.v1',files=[{k:r[k] for k in ['path','bytes','sha256','git_sha1']}for r in payload['files']],
                 parent_original=str(ORIGINAL_PARENT),support_original=str(ORIGINAL_SUPPORT),tools_original=str(ORIGINAL_TOOLS),
                 previous_native_qualification_transferred=False)
    save(ROOT/'source-delivery.json',request)
    try:
        repo=ROOT/'repo'
        for row in payload['files']:
            relative=Path(row['path']);need(not relative.is_absolute()and'..'not in relative.parts,'relative source path')
            raw=base64.b64decode(row['base64'],validate=True)
            need(len(raw)==row['bytes']and hashlib.sha256(raw).hexdigest()==row['sha256'],'entire exact delivered source')
            need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_sha1'],'exact published Git bytes')
            target=repo/relative;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb')as f:f.write(raw)
            os.chmod(target,0o644)
            if target.suffix=='.py':ast.parse(raw,filename=str(target))
        source_before={str(ORIGINAL_PARENT):pin(ORIGINAL_PARENT)}
        parent=ROOT/'parents/actual2849.hepta';copy(ORIGINAL_PARENT,parent,PARENT)
        for name,(size,sha)in SUPPORT.items():
            source=ORIGINAL_SUPPORT/name;expected=dict(bytes=size,sha256=sha)
            copy(source,repo/name,expected);source_before[str(source)]=expected
        for name,(size,sha)in TOOLS.items():
            source=ORIGINAL_TOOLS/name;expected=dict(bytes=size,sha256=sha)
            copy(source,ROOT/'toolchain'/name,expected);source_before[str(source)]=expected
        save(ROOT/'original-inputs-before.json',source_before)
        builder_path=repo/'tools/current_runtime/typed_leaf_version2873_v1/build.py'
        builder=load(builder_path,'actual2876_published_cold_builder')
        flags=[sys.executable,'-I','-S','-B']
        compose=repo/'tools/current_runtime/typed_leaf_layout2849_v1/compose.py'
        source_terminal=builder.run([*flags,str(compose),'--parent',str(parent),'--output',str(ROOT/'parent2873-source')],ROOT/'outer/parent2873-source')
        need(pin(ROOT/'parent2873-source/aggregate.hepta')==dict(bytes=9381699,sha256='0b778db8ef648ec5c0335d8dd7e1ab46c37f0ca26c4f6b1c847a2ca32eab68f3'),'whole exact source-only2873 parent')
        cold_terminal=builder.run([*flags,str(builder_path),'--parent',str(ROOT/'parent2873-source/aggregate.hepta'),
            '--compiler',str(ROOT/'toolchain/stack-module-compiler'),'--linker-image16',str(ROOT/'toolchain/stack-linker-session'),
            '--repo-root',str(repo),'--output',str(ROOT/'cold-desktop-v1')],ROOT/'outer/cold2876',2400)
        cold=ROOT/'cold-desktop-v1'
        need(pin(cold/'aggregate.hepta')==SOURCE and pin(cold/'native/heptatorch')==NATIVE,'exact same source and newly linked actual2876 ELF')
        binding=load(repo/'tests/typed_leaf_version2873_v1/binding.py','published2876_complete_binding')
        bound=binding.bind(cold/'build.json',cold/'native/heptatorch')
        save(ROOT/'cold-complete-binding.json',bound)
        source_after={p:pin(p)for p in source_before};save(ROOT/'original-inputs-after.json',source_after)
        need(source_before==source_after,'entire original desktop sources and tools unchanged')
        report=dict(schema='heptatorch.leaf2876.desktop-cold.v1',status='PASS_ACTUAL2876_FRESH_DESKTOP_COLD_COMPLETE_BINDING',
            source=SOURCE,native=NATIVE,functions=2876,objects=bound['objects'],native_processes=bound['native_processes'],
            binding=pin(ROOT/'cold-complete-binding.json'),source_terminal=source_terminal,cold_terminal=cold_terminal,
            exact_frozen2873_parent_composed_from_complete2849=True,original_sources_unchanged=True,
            actual_runtime_executed=False,Torch_executed=False,original816_executed=False,previous_native_qualification_transferred=False,
            full_pytorch_rewrite_complete=False)
        save(ROOT/'cold-report.json',report)
        print(json.dumps({k:report[k]for k in ['status','source','native','objects','native_processes']}),flush=True)
    except BaseException:
        save(ROOT/'preparation-failure.json',dict(status='FAIL_ACTUAL2876_DESKTOP_COLD_PREPARATION',traceback=traceback.format_exc()))
        raise
if __name__=='__main__':main()
