#!/usr/bin/env python3
"""New normal low-rank Half/BFloat16 matmul192 observations after the original eleven checks."""
import sys
AUDIT = dict(process_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('actual Half matmul192 collector cannot create a process: ' + event)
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
common=module(HERE/'common.py','halfmatmul192_common',COMMON)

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
    def owned(spec):
        return torch.tensor(spec['values'],dtype=dtype).reshape(spec['shape']).clone().requires_grad_(bool(spec['requires']))
    left=owned(recipe['a']);right=left if recipe['shared'] else owned(recipe['b'])
    value=torch.matmul(left,right)
    need(list(value.shape)==recipe['output_shape'],'actual matmul output shape matches explicit requested seed geometry')
    if recipe['retain']:value.retain_grad()
    nodes=[left,value] if recipe['shared'] else [left,right,value]
    roles=['shared','output'] if recipe['shared'] else ['a','b','output']
    row=dict(recipe=recipe,status='RUNNING',roles=roles,inputs=[snapshot(torch,left),snapshot(torch,right)],
        forward=[snapshot(torch,v) for v in nodes],rounds=[],after_clear=[],final={})
    del left,right,value
    seeds=[torch.tensor(words,dtype=dtype).reshape(recipe['output_shape']).clone() for words in recipe['seeds']]
    row['seeds']=[snapshot(torch,value) for value in seeds]
    selected=[i for i in range(len(nodes)-1) if nodes[i].requires_grad]+([len(nodes)-1] if recipe['retain'] else [])
    held={}
    def hold(value):
        if value is not None:held.setdefault(str(value._cdata),value)
    for index in range(3):
        retain_graph=index<2
        nodes[-1].backward(seeds[index],retain_graph=retain_graph)
        gradients=[]
        for position in selected:
            gradient=nodes[position].grad
            need(gradient is not None,'every selected real leaf or retained output receives its actual gradient')
            hold(gradient);gradients.append(dict(position=position,role=roles[position],tensor=snapshot(torch,gradient)))
        del gradient
        row['rounds'].append(dict(index=index,retain_graph=retain_graph,
            gradients=gradients,held=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()],
            nodes=[snapshot(torch,value) for value in nodes]))
        if index==1:
            for position in selected:nodes[position].grad=None
            row['after_clear'].append(dict(after_round=index,
                gradients=[dict(position=position,tensor=snapshot(torch,nodes[position].grad)) for position in selected],
                held=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()]))
    for position in selected:nodes[position].grad=None
    row['final']['held_before_public_release']=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()]
    weak_nodes=[weakref.ref(value) for value in nodes]
    order=list(range(len(nodes))) if recipe['dtype']==5 else list(reversed(range(len(nodes))))
    released=[]
    for position in order:
        nodes[position]=None
        gc.collect()
        released.append(dict(position=position,python_wrappers_alive=[ref() is not None for ref in weak_nodes],
            held=[dict(identity=key,tensor=snapshot(torch,value)) for key,value in held.items()]))
    row['final']['release_order']=order;row['final']['public_releases']=released
    need(not any(ref() is not None for ref in weak_nodes),'all explicitly released public wrappers end their real lifetime')
    weak_held=[weakref.ref(value) for value in held.values()]
    held.clear();seeds.clear();gc.collect()
    row['final']['held_wrappers_alive']=[ref() is not None for ref in weak_held]
    need(not any(row['final']['held_wrappers_alive']),'all held old gradient wrappers released after their final explicit owner')
    row['status']='PASS_NORMAL_ACTUAL_TORCH_HALF_MATMUL'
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
    need(len(plan['cases'])==192,'all explicit new cases')
    original_argv=list(sys.orig_argv)
    original_flags={name:getattr(sys.flags,name) for name in ('isolated','no_site','dont_write_bytecode','optimize')}
    observe=common.module(fixed/'observe.py','halfmatmul192_original_eleven',OBSERVE)
    code=observe.main()
    output=args.output.absolute()
    report=dict(schema='heptatorch.half-matmul192.actual-fixed215.v1',status='RUNNING',
        prior_reference_qualification_transferred=False,HeptaTorch_native_executed=False,
        numerical_expected_values_computed=False,profile=common.bytes_pin(profile_raw),cases=192,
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
        numerical=output/'matmul192';numerical.mkdir(exist_ok=False)
        maps=Path('/proc/self/maps').read_text()
        library=str(Path(sys.prefix)/'lib/python3.12/site-packages/torch/lib/libtorch_cpu.so')
        need(library in maps,'actual fixed original libtorch_cpu is mapped')
        (numerical/'maps-before.txt').write_text(maps)
        with torch.enable_grad():
            for index,recipe in enumerate(plan['cases']):
                try:row=observe_case(torch,recipe)
                except BaseException as error:
                    row=dict(recipe=recipe,status='FAIL_NORMAL_ACTUAL_TORCH_HALF_MATMUL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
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
        report.update(status='PASS_ACTUAL_FIXED_TORCH_HALF_MATMUL192' if not report['errors'] else 'FAIL_ACTUAL_FIXED_TORCH_HALF_MATMUL192',
            original_eleven=common.bytes_pin(original_raw),original_eleven_inputs=original['inputs'],
            source_inputs=inputs,actual_torch_module=original['actual_torch_module'],environment=original['environment'],
            environment_path=original['environment_path'],actual_sys_prefix=sys.prefix,
            audit=AUDIT,original_eleven_audit=observe.AUDIT,all_complete_inputs_unchanged=True,
            mathematical_cases=192,matmul_calls=192,backward_calls=576,
            selected_gradient_snapshots=sum(((1 if x['shared'] else x['a']['requires']+x['b']['requires'])+int(x['retain']))*3 for x in plan['cases']),
            case_files_complete=True)
    except BaseException as error:
        report.update(status='FAIL_ACTUAL_FIXED_TORCH_HALF_MATMUL192',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),audit=AUDIT)
    common.save(output/'matmul192-report.json',report)
    print(json.dumps({key:report.get(key) for key in ('status','cases','errors','audit','error')}),flush=True)
    return int(report['status']!='PASS_ACTUAL_FIXED_TORCH_HALF_MATMUL192')
