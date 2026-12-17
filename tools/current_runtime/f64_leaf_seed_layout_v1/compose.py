#!/usr/bin/env python3
"""Fixed common2712 -> common2713, retaining every original body and dispatcher."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = '5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026'
OWN = ('compose.py', 'emit.py', 'kernels.hepta', 'emission.json', 'source-lock.json')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat(); need(stat.S_ISREG(before.st_mode), 'ordinary complete source input')
    raw = path.read_bytes(); after = path.lstat()
    fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
    need(all(getattr(before,k)==getattr(after,k) for k in fields) and len(raw)==before.st_size
         and (expected is None or sha(raw)==expected), 'stable whole source identity: '+str(path))
    return raw


def module(path, name):
    spec=importlib.util.spec_from_file_location(name,path); result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result);return result


def functions(raw):
    matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
    result={m[1].decode():m[0] for m in matches}
    need(len(result)==len(matches)==len(re.findall(rb'^fn ',raw,re.M)), 'all complete unique HIA definitions')
    return result


def closure(bodies, roots):
    pending=list(roots);result={}
    while pending:
        name=pending.pop()
        if name in result:continue
        need(name in bodies,'every actual transitive callee defined: '+name)
        result[name]=sha(bodies[name]);pending.extend(x.decode() for x in re.findall(rb'"function":"([^"]+)"',bodies[name]))
    return dict(sorted(result.items()))


def source_paths():
    lock=json.loads(read(HERE/'source-lock.json'))
    return sorted([*(HERE/n for n in OWN),*(ROOT/n for n in lock['producer_files'])])


def inverse(source, lock=None):
    lock=json.loads(read(HERE/'source-lock.json')) if lock is None else lock
    emit=module(HERE/'emit.py','f64_seed_layout_inverse_emitter');bodies=functions(source)
    alias=bodies[emit.ALIAS];need(source.endswith(alias),'entire original seed alias suffix')
    original=emit.rename(alias,emit.ALIAS,emit.ORIGINAL)
    need(sha(original)==lock['original_seed_sha256'] and sha(bodies[emit.ORIGINAL])==lock['wrapper_sha256'],
         'full original seed and exact new wrapper')
    prefix=source[:-len(alias)]
    need(prefix.count(bodies[emit.ORIGINAL])==1,'one complete replacement')
    recovered=prefix.replace(bodies[emit.ORIGINAL],original,1)
    need(identity(recovered)==lock['parent_source'] and sha(recovered)==PARENT,
         'every original common2712 byte restored, including separators/order')
    return recovered


def check(parent, source, lock, emitter, routing, readonly, contract):
    old,new=functions(parent),functions(source)
    need(len(old)==2712 and len(new)==2713 and set(new)==set(old)|{emitter.ALIAS},'complete only-one-addition census')
    need(identity(source)==lock['source'],'complete fixed candidate source')
    for name,body in old.items():
        actual=emitter.rename(new[emitter.ALIAS],emitter.ALIAS,name) if name==emitter.ORIGINAL else new[name]
        need(actual==body,'every original full function body or declaration-only alias: '+name)
    need(new[emitter.ORIGINAL]==emitter.WRAPPER.encode(),'exact fixed new wrapper source')
    need(inverse(source,lock)==parent,'whole candidate to fixed parent inverse')
    actual_closure=closure(new,[emitter.ORIGINAL,emitter.ALIAS])
    need(actual_closure==lock['actual_dependency_closure'],'entire actual native dependency closure')
    arity={name:len(re.match(rb'^fn [^(]+\(([^)]*)\)',body)[1].split(b',')) for name,body in new.items()}
    for name in [emitter.ORIGINAL,emitter.ALIAS]:
        for args,callee in re.findall(rb' = call\(([^)]*)\) \{"function":"([^"]+)"\}',new[name]):
            need((len(args.split(b',')) if args else 0)==arity[callee.decode()], 'complete new call ABI')
    old_routes,new_routes=routing.partition(old),routing.partition(new)
    need(old_routes==new_routes,'complete original u64 command partition and all dispatcher routes')
    commands={name:sha(body) for name,body in old.items() if name=='command' or name.endswith('_command')}
    need(all(new[name]==old[name] for name in commands),'every old command body/error ordering unchanged')
    u=types.SimpleNamespace(need=need)
    old_readonly=readonly.readonly_closures(old,contract,u);new_readonly=readonly.readonly_closures(new,contract,u)
    need(old_readonly==new_readonly,'all complete original read-only closures identical')
    for name,pin in lock['whole_assignment_path'].items():
        need(sha(old[name])==pin and new[name]==old[name],'complete original first-assignment path: '+name)
    callers=sorted(name for name,body in old.items() if b'"function":"f64ad_seed"' in body)
    need(callers==['f64ad_backward'],'sole original seed callsite is the fully admitted F64 backward')
    return dict(complete_parent_inverse=True,unchanged_parent_function_count=2711,
        changed_original_functions=[emitter.ORIGINAL],complete_original_alias=emitter.ALIAS,
        added_functions=[emitter.ALIAS],actual_dependency_closure=actual_closure,
        entire_command_routing=new_routes,unchanged_command_bodies=commands,
        all_original_readonly_closures=new_readonly,original_readonly_allowlists_unchanged=True,
        original_f64_seed_callers=callers,all_old_f64_validators_and_accumulators_unchanged=True,
        emitted_call_signatures_checked=True, whole_first_assignment_path=lock['whole_assignment_path'],
        existing_gradient_layouts_unchanged=True, full_nontrivial_axis_validation_before_stride_writes=True)


def compose(parent_path, expected_parent_sha256=PARENT):
    need(expected_parent_sha256==PARENT,'explicit exact2712 parent')
    contents={};inputs={}
    def capture(path,expected=None):
        path=Path(path).absolute();raw=read(path,expected);contents[str(path)]=raw;inputs[str(path)]=identity(raw);return raw
    lock=json.loads(capture(HERE/'source-lock.json'))
    need(lock['schema']=='heptatorch.f64-leaf-seed-layout.source-lock.v1','complete fixed source-lock schema')
    parent=capture(parent_path,PARENT)
    for name in OWN:
        if name!='source-lock.json':capture(HERE/name)
    for name,pin in lock['producer_files'].items():capture(ROOT/name,pin['sha256'])
    emitter=module(HERE/'emit.py','f64_seed_layout_exact_emitter')
    need(sha(contents[str(HERE/'emit.py')])==lock['generator_sha256'],'entire fixed emitter source')
    kernels,emission=emitter.generate(parent)
    need(kernels==contents[str(HERE/'kernels.hepta')]
         and emission==json.loads(contents[str(HERE/'emission.json')])
         and sha(contents[str(HERE/'emission.json')])==lock['emission_sha256'],
         'complete actual regenerated kernels and derivation')
    old,new=functions(parent),functions(kernels)
    source=parent.replace(old[emitter.ORIGINAL],new[emitter.ORIGINAL],1)+new[emitter.ALIAS]
    routing=module(ROOT/'tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py','f64_layout_old_routes')
    readonly=module(ROOT/'tools/current_runtime/rankn_readonly_validation_v1/compose.py','f64_layout_old_readonly')
    contract=json.loads(contents[str(ROOT/'tests/common2019_original35_v1/source-contract.json')])
    proof=check(parent,source,lock,emitter,routing,readonly,contract)
    controls=[];bodies=functions(source)
    variants=[
        ('new-layout-mutation',source.replace(bodies[emitter.ORIGINAL],bodies[emitter.ORIGINAL].replace(b'"function":"putw"',b'"function":"getw"',1),1)),
        ('old-seed-alias',source[:-len(bodies[emitter.ALIAS])]+bodies[emitter.ALIAS].replace(b'"value":40}',b'"value":48}',1)),
        ('remove-alias',source[:-len(bodies[emitter.ALIAS])]),
        ('old-dense-classifier',source.replace(bodies['is_dense'],bodies['is_dense'].replace(b'"value":1}',b'"value":2}',1),1)),
        ('retain60025-command',source.replace(bodies['stridedretain60025_command'],bodies['stridedretain60025_command'].replace(b'"value":1}',b'"value":2}',1),1)),
    ]
    for name,candidate in variants:
        need(candidate!=source,'real source corruption control: '+name)
        changed=dict(lock,source=identity(candidate))
        try:check(parent,candidate,changed,emitter,routing,readonly,contract)
        except (ValueError,KeyError) as exc:controls.append(dict(name=name,status='EXPECTED_REJECTION',error=str(exc),candidate_identity_rebound=True))
        else:raise ValueError('corrupt source accepted: '+name)
    need(all(read(path)==raw for path,raw in contents.items()),'all complete original/current source inputs unchanged')
    return source,dict(schema='heptatorch.f64-leaf-seed-layout.source-admission.v1',
        status='PASS_COMPLETE_PARENT_INVERSE_NEW_DIRECT_DENSE_LAYOUT_SOURCE_ONLY',
        parent_source_sha256=PARENT,parent_functions=2712,functions=2713,
        source_sha256=sha(source),source_bytes=len(source),inputs=inputs,proof=proof,corruption_controls=controls,
        behavior='after the entire original seed, restore exact dense direct-leaf strides only for a freshly allocated contribution with absent prior gradient',
        explicit_and_implicit_seed_paths=True,no_new_dtype_rank_or_graph_admission=True,
        no_new_opcode=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,
        nonleaf_F64_clone_semantics_qualification_pending=True, existing_gradient_layouts_unchanged=True,full_pytorch_rewrite_complete=False)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parent',type=Path,required=True)
    p.add_argument('--expected-parent-sha256',default=PARENT);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();source,report=compose(a.parent,a.expected_parent_sha256);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(source)
    (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','functions','source_sha256','source_bytes')}))


if __name__=='__main__':main()
