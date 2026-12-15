#!/usr/bin/env python3
"""Execution requires a separately reviewed actual2077 Add-layout binding, outside this source tree."""
from pathlib import Path,PurePosixPath
import hashlib,json,stat
from reader_support import Inputs,need,sha

SOURCE=dict(bytes=6533180,sha256='faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8',
            git_blob_sha1='d3b06766b3dcf30ec4715aa2063ec1ee7dc2fa38')
FUNCTIONS=2077;OBJECTS=38;ARTIFACTS=120

def identity(raw):
    return dict(bytes=len(raw),sha256=sha(raw),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def relative(root,name):
    p=PurePosixPath(name)
    need(not p.is_absolute() and '..'not in p.parts and str(p)==name,'canonical bounded relative file')
    path=root.joinpath(*p.parts)
    need(path.resolve(strict=True).is_relative_to(root.resolve(strict=True)),'no source escape')
    return path

def whole(inputs,row,root=None):
    need(type(row)is dict and set(row)=={'path','identity'},'complete explicit actual binding')
    path=Path(row['path'])if root is None else relative(root,row['path'])
    raw=inputs.read(path,row['identity'])
    need(identity(raw)==row['identity'],'whole size/SHA/Git binding')
    return raw

def source_tree(inputs,manifest_path):
    manifest=inputs.json(manifest_path)
    need(manifest['schema']=='heptatorch.typed-chain218.qualification-sources.v1','fixed package manifest')
    root=manifest_path.parent;expected=manifest['files'];seen=set()
    for path in root.rglob('*'):
        st=path.lstat()
        if stat.S_ISDIR(st.st_mode):continue
        need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,'ordinary single-link full source')
        seen.add(path.relative_to(root).as_posix())
    need(seen==set(expected)|{manifest_path.name},'entire source census; manifest is explicitly outside its own hash set')
    for name,pin in expected.items():
        need(identity(inputs.read(relative(root,name),pin))==pin,'every complete source '+name)
    return manifest

def bind(binding_path,build,manifest_path,repository,inputs):
    binding=inputs.json(binding_path)
    need(binding['schema']=='heptatorch.typed-chain218.execution-binding.v1'
         and binding['state']=='BOUND_FOR_EXECUTION'
         and binding['source']==SOURCE and binding['functions']==FUNCTIONS
         and binding['objects']==OBJECTS and binding['tool_processes']==39
         and binding['artifacts']==ARTIFACTS,'actual new2077 Add-layout binding, no parent credit')
    for name in ('source_actual','source_root','cold_actual','cold_root'):
        whole(inputs,binding[name])
    manifest=source_tree(inputs,manifest_path)
    need(identity(inputs.read(manifest_path))==binding['qualification_manifest'],'externally frozen complete source manifest')
    build=build.resolve(strict=True)
    rows=binding['artifact_inventory']
    need(type(rows)is list and len(rows)==ARTIFACTS
         and len({r['path']for r in rows})==ARTIFACTS,'all120 actual physical artifacts, not old117')
    native_root=build/'native'
    bodies={r['path']:whole(inputs,r,native_root)for r in rows}
    need({'runtime.hepta','heptatorch','link.request.bin','link.stderr',
          'toolchain/stack-module-compiler','toolchain/stack-linker-session'}<=set(bodies),
         'all six principal artifacts plus38 complete object/source/stderr triples')
    need(identity(bodies['runtime.hepta'])==SOURCE,'whole candidate source under this build')
    report=json.loads(whole(inputs,binding['build_report'],build))
    whole(inputs,binding['build_manifest'],build)
    cold_report=json.loads(whole(inputs,binding['cold_report'],build))
    elf=bodies['heptatorch']
    need(report['status']=='PASS_NATIVE_BUILD_ONLY' and report['functions']==FUNCTIONS
         and report['source_sha256']==SOURCE['sha256'] and report['native_sha256']==sha(elf)
         and report['objects_reused'] is False and report['all_inputs_unchanged'] is True,
         'successful own cold, all original inputs and no reused objects')
    need(identity(elf)==binding['elf'] and 0<len(elf)<=8<<20 and elf[:4]==b'\x7fELF'
         and stat.S_IMODE((native_root/'heptatorch').stat().st_mode)==0o500,'new actual ELF and original image limit/mode')
    need(sum(r['path'].endswith('.o')for r in rows)==OBJECTS,'all38 complete newly compiled objects')
    import artifacts38
    original_reader=inputs.read(Path(repository)/artifacts38.ORIGINAL)
    need(sha(original_reader)==artifacts38.ORIGINAL_SHA,'complete frozen original artifact reader')
    bound=artifacts38.bind(native_root,FUNCTIONS,'typed_chain2077_add_layout_v1',repository)
    need(bound==cold_report['full_native_binding']['all120_artifacts']
         and cold_report['functions']==FUNCTIONS and cold_report['units']==OBJECTS
         and cold_report['compile_link_processes']==39
         and cold_report['all_original120_artifacts_bound']is True
         and cold_report['all_complete_inputs_rechecked']is True,
         'all original compiler streams, objects, tools, inputs and120 full artifacts independently re-bound')
    return binding,manifest,native_root/'heptatorch'
