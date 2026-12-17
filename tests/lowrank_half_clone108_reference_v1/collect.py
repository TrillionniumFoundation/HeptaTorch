#!/usr/bin/env python3
"""New normal low-rank Half/BFloat16 clone108 observations after the original eleven checks."""
import sys
AUDIT = dict(process_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('actual Half clone108 collector cannot create a process: ' + event)
sys.addaudithook(audit)

import argparse
import gc
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import traceback
import weakref

HERE=Path(__file__).resolve().parent
COMMON=dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
FIXED_MANIFEST='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
OBSERVE=dict(bytes=7112,sha256='c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd')
def need(value,message):
    if not value:raise AssertionError(message)
def module(path,name,expected):
    raw=Path(path).read_bytes()
    need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==expected,'whole exact source '+name)
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
common=module(HERE/'common.py','halfclone108_common',COMMON)

def snapshot(torch,value):
    if value is None:return None
    logical=bytes(value.detach().reshape(-1).contiguous().view(torch.uint8).tolist())
    physical=bytes(value.untyped_storage())
    dtype=5 if value.dtype==torch.float16 else 6 if value.dtype==torch.bfloat16 else -1
    need(dtype in (5,6) and len(logical)==value.numel()*2,'whole actual two-byte tensor')
    return dict(dtype=dtype,element_size=value.element_size(),shape=list(value.shape),
        strides=list(value.stride()),numel=value.numel(),storage_bytes=value.untyped_storage().nbytes(),
        storage_offset=value.storage_offset(),version=value._version,requires_grad=value.requires_grad,
        is_leaf=value.is_leaf,is_view=value._is_view(),retains_grad=value.retains_grad,
        logical_hex=logical.hex(),storage_hex=physical.hex(),
        tensor_impl=str(value._cdata),storage_impl=str(value.untyped_storage()._cdata))

def observe_case(torch,recipe):
    dtype={5:torch.float16,6:torch.bfloat16}[recipe['dtype']]
    shape=recipe['shape']
    leaf=torch.tensor(recipe['values'],dtype=dtype).reshape(shape).clone().requires_grad_(True)
    chain=[leaf]
    row=dict(recipe=recipe,status='RUNNING',forward=[],rounds=[],after_clear=[],final={})
    row['forward'].append(snapshot(torch,leaf))
    for _ in range(recipe['depth']):
        chain.append(chain[-1].clone())
        if recipe['retain']:chain[-1].retain_grad()
        row['forward'].append(snapshot(torch,chain[-1]))
    del leaf
    seed=torch.tensor(recipe['seed'],dtype=dtype).reshape(shape).clone()
    row['seed']=snapshot(torch,seed)
    selected=[0]+(list(range(1,len(chain))) if recipe['retain'] else [])
    held={}
    def hold(value):
        if value is not None:held.setdefault(str(value._cdata),value)
    for index in range(4):
        retain_graph=recipe['retain'] and index<3
        chain[-1].backward(seed,retain_graph=retain_graph)
        grads=[]
        for position in selected:
            gradient=chain[position].grad
            hold(gradient)
            grads.append(dict(position=position,tensor=snapshot(torch,gradient)))
        del gradient
        row['rounds'].append(dict(index=index,retain_graph=retain_graph,
            gradients=grads,held=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()],
            nodes=[snapshot(torch,value) for value in chain]))
        if index==1:
            for position in selected:chain[position].grad=None
            row['after_clear'].append(dict(after_round=index,
                gradients=[dict(position=position,tensor=snapshot(torch,chain[position].grad)) for position in selected],
                held=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()]))
    for position in selected:chain[position].grad=None
    row['final']['held_before_public_release']=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()]
    weak_nodes=[weakref.ref(value) for value in chain]
    release_order=list(range(len(chain))) if recipe['dtype']==5 else list(reversed(range(len(chain))))
    released=[]
    for position in release_order:
        chain[position]=None
        gc.collect()
        released.append(dict(position=position,python_wrappers_alive=[ref() is not None for ref in weak_nodes],
            held=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()]))
    row['final']['release_order']=release_order
    row['final']['public_releases']=released
    need(all(ref() is None for ref in weak_nodes),'all explicitly released public Python wrappers end their real lifetime')
    weak_held=[weakref.ref(value) for value in held.values()]
    held.clear()
    seed=None
    gc.collect()
    row['final']['held_wrappers_alive']=[ref() is not None for ref in weak_held]
    need(not any(row['final']['held_wrappers_alive']),'held old gradient Python wrappers end after their last explicit release')
    row['status']='PASS_NORMAL_ACTUAL_TORCH_HALF_CLONE'
    return row

def main(profile_path,profile_sha):
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--environment',type=Path,required=True)
    parser.add_argument('--environment-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    profile_path=Path(profile_path).resolve(strict=True)
    profile_raw=common.read(profile_path)
    need(common.bytes_pin(profile_raw)['sha256']==profile_sha,'whole generated profile pin')
    profile=json.loads(profile_raw)
    fixed=Path(profile['fixed']).resolve(strict=True)
    inputs=common.source_manifest(HERE,profile['source_manifest_sha256'])
    inputs.update(common.source_manifest(fixed,FIXED_MANIFEST))
    inputs[str(profile_path)]=common.identity(profile_path)
    entry=Path(sys.argv[0]).resolve(strict=True)
    need(str(entry)==profile['entry'],'actual generated entry path')
    inputs[str(entry)]=common.identity(entry)
    population_raw=common.read(HERE/'cases.json')
    need(common.bytes_pin(population_raw)==profile['cases'],'entire exact new normal108 literal population')
    plan=json.loads(population_raw)
    need(len(plan['cases'])==108,'all explicit new cases')
    original_argv=list(sys.orig_argv)
    original_flags={name:getattr(sys.flags,name) for name in ('isolated','no_site','dont_write_bytecode','optimize')}
    observe=common.module(fixed/'observe.py','halfclone108_original_eleven',OBSERVE)
    code=observe.main()
    output=args.output.absolute()
    report=dict(schema='heptatorch.half-clone108.actual-fixed215.v1',status='RUNNING',
        prior_reference_qualification_transferred=False,HeptaTorch_native_executed=False,
        numerical_expected_values_computed=False,profile=common.bytes_pin(profile_raw),cases=108,
        actual_pid=os.getpid(),actual_argv=original_argv,actual_flags=original_flags,
        rows=[],errors=[])
    try:
        need(code==0,'all original eleven fixed-Torch predicates actually passed')
        original_raw=common.read(output/'report.json');original=json.loads(original_raw)
        need(original['actual_process']['pid']==os.getpid() and original['actual_process']['argv']==original_argv
             and original['actual_process']['flags']==original_flags
             and original_flags==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),
             'original provenance belongs to this same real numerical process')
        torch=sys.modules['torch']
        need(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==1,
             'actual fixed CPU dispatch and original thread count')
        numerical=output/'clone108';numerical.mkdir(exist_ok=False)
        maps=Path('/proc/self/maps').read_text()
        library=str(Path(sys.prefix)/'lib/python3.12/site-packages/torch/lib/libtorch_cpu.so')
        need(library in maps,'actual fixed original libtorch_cpu is mapped')
        (numerical/'maps-before.txt').write_text(maps)
        with torch.enable_grad():
            for index,recipe in enumerate(plan['cases']):
                try:row=observe_case(torch,recipe)
                except BaseException as error:
                    row=dict(recipe=recipe,status='FAIL_NORMAL_ACTUAL_TORCH_HALF_CLONE',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
                    report['errors'].append(index)
                name='%03d-%s.json.gz'%(index,recipe['name'])
                raw=common.encode(row);path=numerical/name
                with path.open('xb') as f:f.write(gzip.compress(raw,compresslevel=9,mtime=0))
                report['rows'].append(dict(index=index,name=recipe['name'],path=str(path),
                    compressed=common.simple(common.identity(path)),decoded=common.bytes_pin(raw),status=row['status']))
                print(json.dumps(dict(index=index,name=recipe['name'],status=row['status'])),flush=True)
        maps_after=Path('/proc/self/maps').read_text()
        need(library in maps_after,'same fixed real libtorch_cpu remains mapped')
        (numerical/'maps-after.txt').write_text(maps_after)
        common.unchanged(inputs);common.unchanged(original['inputs'])
        need(common.read(output/'report.json')==original_raw and list(sys.orig_argv)==original_argv
             and AUDIT==observe.AUDIT==dict(process_attempts=0),'original11 bytes, real argv and both process audits preserved')
        report.update(status='PASS_ACTUAL_FIXED_TORCH_HALF_CLONE108' if not report['errors'] else 'FAIL_ACTUAL_FIXED_TORCH_HALF_CLONE108',
            original_eleven=common.bytes_pin(original_raw),original_eleven_inputs=original['inputs'],
            source_inputs=inputs,actual_torch_module=original['actual_torch_module'],environment=original['environment'],
            environment_path=original['environment_path'],actual_sys_prefix=sys.prefix,
            audit=AUDIT,original_eleven_audit=observe.AUDIT,all_complete_inputs_unchanged=True,
            mathematical_cases=108,clone_calls=sum(x['depth'] for x in plan['cases']),backward_calls=432,
            selected_gradient_snapshots=sum((1+(x['depth'] if x['retain'] else 0))*4 for x in plan['cases']),
            case_files_complete=True)
    except BaseException as error:
        report.update(status='FAIL_ACTUAL_FIXED_TORCH_HALF_CLONE108',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),audit=AUDIT)
    common.save(output/'clone108-report.json',report)
    print(json.dumps({key:report.get(key) for key in ('status','cases','errors','audit','error')}),flush=True)
    return int(report['status']!='PASS_ACTUAL_FIXED_TORCH_HALF_CLONE108')
