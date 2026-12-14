#!/usr/bin/env python3
"""Fresh own2044 build preserving both whole source inverses and the actually rebuilt common2019 parent."""
import argparse,hashlib,json,os,resource,sys,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE_SHA='2280f308744eca43f5901f0143dbdd088b1c30b016bd49705a7fbdb2c5a1cf08'
PARENT_SHA='0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'
BINARY_SHA='1b57d050cdac42c4269357bafed662062467c5c4c474b88e5dbfc7634c635824'
PARENT_READER='tests/typed_view_vjp_combined_v1/build_binding.py'
PARENT_READER_SHA='14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5'
QUALIFY='tests/transpose_copy168_common2044_v1/qualify.py'
QUALIFY_SHA='8057f0843d515b9cdf7a1313bc601bb0825abf3615784891d1b1466a6e0adad8'
ARTIFACT_READER_SHA='60325fbd36b940f922c4e349aa0fd815c8561ab747936780910cca69f279728b'
PINNED={
 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py':'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de',
 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py':'6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead',
 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta':'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865',
 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta':'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e',
 'tools/current_runtime/linker_input32_v1/portable.py':'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a',
 'tools/stack_budget/inspect_stack.py':'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92',
 'tests/current_runtime_process.py':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
 PARENT_READER:PARENT_READER_SHA,QUALIFY:QUALIFY_SHA}

TRANSPOSE_PRODUCT='tools/current_runtime/transpose_copy168_common2019_v1'
AUTOGRAD_PRODUCT='tools/current_runtime/typed_autograd217_v1'
TRANSPOSE_SOURCE_SHA='1c397db2248bdaa0ad0520dd4081dae5dd6e687f53581610553e4eac01aaab11'
AUTOGRAD_SOURCE_SHA='9c6e8f14272484bba69dbb8c4a3b414d387399892e7081b5b165f0bef26bef7d'
PINNED.update({
 'tools/current_runtime/combined_transpose_autograd2044_v1/compose.py':'6ed143f0e914aab815b372d706f392a0b633fae432f70fef5a87d72933ef34c5',
 TRANSPOSE_PRODUCT+'/compose.py':'a1e2707536a10d626dcdb86ce8ff0883e2028a5131eaf4d9524ca291eddc9e5d',
 TRANSPOSE_PRODUCT+'/transpose-copy.hepta':'6c038bdefe6e2fb007c96eb8c3e1710403b6600f29fa6d28abd131bc0f8f1612',
 TRANSPOSE_PRODUCT+'/command.hepta':'8d56ee9493b83d2b46fb97c120afa8f47a4ff157f5debcfa10b858d32a8361d7',
 TRANSPOSE_PRODUCT+'/lineage/original-copy-helper.hepta':'8524fd52ddaad5863a93943ea2d7fab39f814eef483bc67c96db318a0d5ea3e9',
 TRANSPOSE_PRODUCT+'/aggregate.hepta':TRANSPOSE_SOURCE_SHA,
 AUTOGRAD_PRODUCT+'/generate217.py':'1a6b9865135ff41c526df07b914cc25c14c67dfe004ac50e458213bd4d0a4c07',
 AUTOGRAD_PRODUCT+'/candidate217.hepta':AUTOGRAD_SOURCE_SHA})
TOOLS={'compiler':'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f',
       'linker':'8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417'}

def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
    path=Path(path);before=path.stat();raw=path.read_bytes();after=path.stat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(path.is_file()and not path.is_symlink()and fields(before)==fields(after)and len(raw)==before.st_size,
         ('whole stable regular input',str(path)))
    need(pin is None or sha(raw)==pin,('complete exact input identity',str(path)))
    return raw
def identity(path):
    raw=read(path);return dict(bytes=len(raw),sha256=sha(raw))
def load(path,pin,name):
    raw=read(path,pin);module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def dump(path,value):
    with Path(path).open('x')as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('parent','compiler','linker','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--repository',type=Path,default=ROOT)
    a=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'unchanged isolated Python execution mode')
    repository=a.repository.resolve(strict=True);parent=a.parent.resolve(strict=True)
    need(parent.name=='runtime.hepta'and parent.parent.name=='native','complete actual common2019 build path')
    for name,pin in PINNED.items():read(repository/name,pin)
    native_tools={name:getattr(a,name).resolve(strict=True)for name in TOOLS}
    for name,path in native_tools.items():read(path,TOOLS[name])
    original=repository/'tools/current_runtime/tensor_rankn_transpose_copy168_source_v2/runtime.hepta'
    original_raw=read(original,'50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102')
    need(len(original_raw)==5143093,'complete unqualified historical1572 v2 source')
    published=read(HERE/'aggregate.hepta',SOURCE_SHA)
    need(len(published)==6410456,'whole published exact2044 source')
    read(parent,PARENT_SHA)
    parent_reader=load(repository/PARENT_READER,PARENT_READER_SHA,'transpose_complete_common2019_parent')
    parent_binding=parent_reader.bind_current(parent.parent/'build.json',parent.parent/'heptatorch')
    need(parent_binding['source_sha256']==PARENT_SHA and parent_binding['functions']==2019,
         'complete actual common2019 source/build/ancestor binding')
    files=[p for p in HERE.rglob('*')if p.is_file()and p.suffix in('.py','.hepta','.json')]
    files+=list(repository/name for name in PINNED)+[original,parent,*native_tools.values()]
    inventory={str(p):identity(p)for p in sorted(set(files))}
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    fs=os.statvfs(output);need(fs.f_bavail*fs.f_frsize>=512*(1<<20),'independent own build minimum512MiB free')
    limits=dict(address_space_bytes=1536*(1<<20),cpu_seconds_per_process=900,individual_file_bytes=64*(1<<20))
    resource.setrlimit(resource.RLIMIT_AS,(limits['address_space_bytes'],)*2)
    resource.setrlimit(resource.RLIMIT_CPU,(limits['cpu_seconds_per_process'],)*2)
    resource.setrlimit(resource.RLIMIT_FSIZE,(limits['individual_file_bytes'],)*2)
    process=load(repository/'tests/current_runtime_process.py',PINNED['tests/current_runtime_process.py'],
                 'transpose_original_process_supervision')
    stages=[]
    def run(label,path,arguments,timeout):
        destination=output/'processes'/label;destination.mkdir(parents=True,exist_ok=False)
        result=process.execute([sys.executable,'-I','-S','-B',str(path),*map(str,arguments)],destination,
                               timeout,cwd=repository)
        stages.append(dict(label=label,receipt=str(destination/'runner.json'),result=result))
        need(result['started']and result['exit_code']==0 and result['stdout_EOF']and result['stderr_EOF']
             and not result.get('timed_out')and not result.get('execution_error')
             and not result['forced_cleanup']and not result['cleanup_errors']
             and not result['running_descendants_after_cleanup'],('actual complete stage',label,result))
    run('compose-transpose2026',repository/TRANSPOSE_PRODUCT/'compose.py',[
        '--parent',parent,'--original1572',original,'--output',output/'transpose-source'],120)
    transpose_source=output/'transpose-source/aggregate.hepta'
    need(read(transpose_source,TRANSPOSE_SOURCE_SHA)==read(repository/TRANSPOSE_PRODUCT/'aggregate.hepta'),
         'complete newly composed transpose source equals its frozen published source')
    transpose_admission=json.loads((output/'transpose-source/source-admission.json').read_bytes())
    need(transpose_admission['functions']==2026 and transpose_admission['unchanged_parent_functions']==2018
         and transpose_admission['full_parent_inverse']and transpose_admission['full_historical_six_body_inverse']
         and transpose_admission['full_parent_command_inverse'],'all original transpose composer inverses')
    autograd_directory=output/'autograd-source';autograd_directory.mkdir(exist_ok=False)
    # The published generator body is run unchanged beside a complete copy of
    # the actual common2019 parent; no historical executable is accepted.
    staged_generator=autograd_directory/'generate217.py'
    staged_parent=autograd_directory/'parent2019.hepta'
    for destination,data in ((staged_generator,read(repository/AUTOGRAD_PRODUCT/'generate217.py')),
                             (staged_parent,read(parent,PARENT_SHA))):
        with destination.open('xb')as stream:stream.write(data)
        need(read(destination)==data,'complete new source-generator staging readback')
    staged_inventory={str(p):identity(p)for p in (staged_generator,staged_parent)}
    run('compose-autograd2037',staged_generator,[],120)
    autograd_source=autograd_directory/'candidate217.hepta'
    need(read(autograd_source,AUTOGRAD_SOURCE_SHA)==read(repository/AUTOGRAD_PRODUCT/'candidate217.hepta'),
         'complete newly generated autograd source equals its frozen published source')
    autograd_admission=json.loads((autograd_directory/'whole-derivation.json').read_bytes())
    need(autograd_admission['candidate_functions']==2037
         and autograd_admission['parent_functions']==2019
         and len(autograd_admission['changed'])==6 and len(autograd_admission['added'])==18
         and len(autograd_admission['unchanged_functions'])==2013
         and autograd_admission['whole_inverse']is True,
         'all original complete autograd source inverses and exact populations')
    need({name:identity(Path(name))for name in staged_inventory}==staged_inventory,
         'unchanged exact staged generator and its full actual parent')
    run('compose-unified2044',HERE/'compose.py',['--base',parent,'--autograd',autograd_source,
        '--transpose',transpose_source,'--output',output/'composed'],120)
    source=output/'composed/aggregate.hepta'
    need(read(source,SOURCE_SHA)==published,'whole newly composed candidate equals the published exact2044 source')
    admission=json.loads((output/'composed/source-admission.json').read_bytes())
    need(admission['functions']==2044 and admission['unchanged_autograd_non_dispatch_functions']==2036
         and len(admission['unchanged_transpose_kernels'])==6
         and admission['complete_autograd_inverse']and admission['complete_transpose_inverse']
         and admission['dispatcher_order']==['wire168','wire217','complete2019_dispatcher']
         and admission['all_direct_HIA_calls_resolved'],'all complete unified source inverses and call bindings')
    composition_files=[transpose_source,autograd_source,staged_generator,staged_parent,
        output/'transpose-source/source-admission.json',output/'transpose-source/whole-inverse.json',
        autograd_directory/'whole-derivation.json',output/'composed/source-admission.json',
        output/'composed/whole-inverse.json',source]
    composition_inventory={str(p):identity(p)for p in composition_files}
    fixed=repository/'tools/current_runtime/integrated_is_set_to1317_v1'
    run('partition',fixed/'partition_portable.py',['--runtime',source,'--rng',fixed/'rng03.hepta',
        '--owners',fixed/'owners.hepta','--name','combined2044_v1','--prefix','combined2044_v1',
        '--output',output/'partition'],60)
    run('cold',repository/'tools/current_runtime/linker_input32_v1/portable.py',[
        '--manifest',output/'partition/manifest.json','--source-root',output/'partition',
        '--compiler',native_tools['compiler'],'--linker',native_tools['linker'],'--output',output/'native'],1800)
    reader=load(repository/QUALIFY,QUALIFY_SHA,'transpose_frozen_complete_own_build_reader')
    binding=reader.bind_build(output/'native',output/'native/heptatorch')
    need(binding['source_sha256']==SOURCE_SHA and binding['native_sha256']==BINARY_SHA
         and binding['objects']==37 and binding['processes']==38,'complete own37+1 artifacts')
    artifacts=load(HERE/'artifacts37.py',ARTIFACT_READER_SHA,'transpose_original_all_artifacts')
    artifact_binding=artifacts.bind(output/'native',2044,'combined2044_v1',repository)
    need(len(artifact_binding['artifacts'])==117,'complete original117 native artifact population')
    need({name:identity(Path(name))for name in inventory}==inventory,'all whole build inputs unchanged')
    need({name:identity(Path(name))for name in composition_inventory}==composition_inventory,
         'all complete intermediate sources and inverse reports unchanged')
    need(parent_reader.bind_current(parent.parent/'build.json',parent.parent/'heptatorch')==parent_binding,
         'complete actual common2019 ancestry unchanged')
    result=dict(schema='heptatorch.combined2044.cold-ci.v1',status='PASS_FRESH_OWN_NATIVE_BUILD_ONLY',
        source_sha256=SOURCE_SHA,native_sha256=BINARY_SHA,functions=2044,units=37,processes=38,
        source_inventory=inventory,parent=str(parent),repository=str(repository),
        parent_binding=parent_binding,source_admission=admission,
        transpose_source_admission=transpose_admission,autograd_source_admission=autograd_admission,
        composition_inventory=composition_inventory,
        native_binding=binding,artifact_binding=artifact_binding,stages=stages,limits=limits,
        Tensor_executed=False,Torch_executed=False,
        historical_numeric_qualification_transferred=False)
    dump(output/'candidate.json',result)
    print(json.dumps({k:result[k]for k in('status','source_sha256','native_sha256','functions','units','processes')},sort_keys=True))
if __name__=='__main__':main()
