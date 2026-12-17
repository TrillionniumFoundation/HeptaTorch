#!/usr/bin/env python3
"""Actual typed shared-parent branch24, preserving complete original raw transport.

The finite integer map is independent of HIA. It is not an executed Torch oracle.
Only normal public API operations are used. No observed Owner is edited.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
SOURCE='2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8'
NATIVE='669f3b39b9f904d38fc01f445054775892145e9e2407433b692cb12270c73b73'
COMMON_SHA='8b3ee824af8c7a605697e91d5fa74f1985856f23cf9edb80ecc2c65cea369171'
BASIS_SHA='f1e1bece3691c64d389f9f19bce90da5948ef71f4155b488a11c328e25153155'
PROTOCOL_SHA='7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'

def need(value,message):
    if not value:raise AssertionError(message)

def load(path,name,sha):
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==sha,'complete fixed source before import')
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result
    spec.loader.exec_module(result)
    need(path.read_bytes()==raw,'every original producer unchanged during import')
    return result

def imported_sources(C,roots):
    rows={};seen=set();todo=list(roots)+list(sys.modules.values())
    while todo:
        module=todo.pop()
        if not isinstance(module,types.ModuleType) or id(module) in seen:continue
        seen.add(id(module));name=getattr(module,'__file__',None)
        if not name or not str(name).endswith('.py'):continue
        path=Path(name)
        if not path.is_file() or not (str(path).startswith('/data/') or path.parent==HERE or HERE in path.parents):continue
        rows[str(path.resolve(strict=True))]=C.identity(path)
        for value in vars(module).values():
            if isinstance(value,types.ModuleType):todo.append(value)
            elif isinstance(value,dict):
                todo.extend(item for item in value.values() if isinstance(item,types.ModuleType))
    return rows

def setup(source_manifest_sha):
    C=load(HERE/'common.py','branch24_common',COMMON_SHA)
    inputs=C.source_manifest(HERE,source_manifest_sha)
    basis=load(HERE/'numeric-basis.py','branch24_original_numeric_basis',BASIS_SHA)
    wire=load(HERE/'protocol.py','branch24_original_protocol',PROTOCOL_SHA)
    manifest=json.loads((HERE/'source-manifest.json').read_bytes())
    observer=load(HERE/'typed_observer.py','typed_observer',manifest['files']['typed_observer.py']['sha256'])
    recipes=load(HERE/'recipes.py','branch24_original_recipes',manifest['files']['recipes.py']['sha256'])
    inputs.update(imported_sources(C,(C,basis,wire,observer,recipes)))
    need(basis.SOURCE==SOURCE,'same full new HIA is the basis of this independent branch matrix')
    return C,basis,wire,observer,recipes,inputs

def full_build(C,build_root):
    root=build_root.resolve(strict=True)
    raw=C.read(root/'report.json')
    top=json.loads(raw)
    need(top['status']=='PASS_TYPED_CLONE_VIEW_CHAIN2774_PAIRED_COLD_BUILD_ONLY'
         and top['functions']==2774 and top['source']['sha256']==SOURCE
         and top['complete_products_identical'] and top['all_inputs_unchanged'],
         'exact new completed full double cold build')
    files={str(root/'report.json'):C.identity(root/'report.json')}
    products={}
    for label in ('native-first','native-second'):
        report=top['builds'][label];path=Path(report['path']).resolve(strict=True)
        need(path==root/label,'literal complete paired build directories')
        actual=C.physical_files(path)
        need(set(actual)==set(report['artifacts'])|{'build.json'},'all and only whole cold products')
        for name,expected in report['artifacts'].items():
            row=C.identity(actual[name])
            need(C.simple(row)==expected,'every whole independently built product matches its exact record')
            files[str(actual[name])]=row
        build_raw=C.read(path/'build.json');build=json.loads(build_raw)
        files[str(path/'build.json')]=C.identity(path/'build.json')
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and not build['objects_reused']
             and build['all_inputs_unchanged'] and build['native_sha256']==NATIVE
             and build['units_planned']==53 and len(build['processes'])==54
             and all(row['exit_code']==0 for row in build['processes']),
             'both complete actual native compiler and linker populations succeeded')
        products[label]=report['artifacts']
    need(products['native-first']==products['native-second'] and len(products['native-first'])==166,
         'all166 complete cold products are identical across independent builds')
    binary=root/'native-first/heptatorch'
    need(C.identity(binary)['sha256']==NATIVE and products['native-first']['runtime.hepta']['sha256']==SOURCE,
         'full exact current HIA and ELF identities')
    for name,expected in top['inputs'].items():
        row=C.identity(name);need(C.simple(row)==expected,'all original full source inputs remain fixed')
        files[name]=row
    for value in top['child_reports'].values():
        row=C.identity(value['path']);need(C.simple(row)=={k:value[k] for k in ('bytes','sha256')},
            'all whole child reports remain exact')
        files[value['path']]=row
    need(all(row['exit_code']==0 and row['stdout_EOF'] and row['stderr_EOF'] and not row['timed_out']
             for row in top['processes']),'every paired coordinator has both actual EOFs')
    return binary,dict(report=C.bytes_pin(raw),source_sha256=SOURCE,native_sha256=NATIVE,
                       complete_products=166,complete_units=53,files=files)

def execute(C,basis,wire,observer,recipes,binary,output,index,case):
    directory=output/('%03d-%s'%(index,case['id']))
    run=basis.Run(binary,directory,wire)
    C.save(directory/'independent-recipe.json',case)
    graph={};graph_public=set();seeds=[];seed_specs={};public={};held=[];bound={}
    identities={};observations=[];native_failures=[];gradient_cycles=[];result=error=None
    expected_nodes=case['nodes']
    def reachable():
        result=set(graph_public)
        for start in tuple(result):
            at=start
            while expected_nodes[at]['parent'] is not None:
                at=expected_nodes[at]['parent'];result.add(at)
        return result
    def physical_values(spec):
        result=[None]*spec['storage_elements']
        for value,at in zip(spec['values'],recipes.addresses(spec['shape'],spec['strides'],spec['offset'])):
            need(result[at] is None or result[at]==value,'independent original root values are coherent')
            result[at]=value
        need(all(value is not None for value in result),'declared root covers its complete physical Storage')
        return result
    def state(label):
        raw=run.owner(label);memory=observer.Memory(raw['bytes'])
        alive=reachable()
        owned=[graph[i] for i in sorted(alive)]+list(seeds)+list(dict.fromkeys(item['token'] for item in held))
        need(len(owned)==len(set(owned)),'every expected live original handle is unique')
        tensors=memory.population(owned,list(public),include_gradients=True)
        for token,value in tensors.items():
            need(value['public_count']==public.get(token,0),'every exact actual public reference count')
        for i in sorted(alive):
            spec=expected_nodes[i];value=tensors[graph[i]]
            root_spec=expected_nodes[spec['root']]
            need(value['dtype']==case['dtype'] and value['shape']==spec['shape']
                 and value['strides']==spec['strides'] and value['offset']==spec['offset']
                 and value['numel']==math.prod(spec['shape']) and value['width']==2
                 and value['storage_bytes']==2*spec['storage_elements']
                 and value['logical_hex']==basis.packed(case['dtype'],spec['values']).hex()
                 and value['physical_hex']==basis.packed(case['dtype'],physical_values(root_spec)).hex(),
                 'all graph logical and complete physical bytes and declared exact geometry')
            need(value['requires_grad'] and value['is_view']==(spec['kind']=='view')
                 and value['is_clone']==(spec['kind']=='clone'),
                 'each declared actual leaf, view and clone has the exact role')
            stable={key:value[key] for key in ('node','incarnation','storage','version_handle',
                'geometry_hold','geometry_storage','geometry_bytes')}
            if i in identities:need(stable==identities[i],'all live Tensor/Storage/Version/geometry identities and incarnations persist')
            else:identities[i]=stable
            if spec['parent'] is None:
                need(value['graph_parent_node']==value['base_node']==0,'leaf has no hidden graph or base edge')
            else:
                parent=tensors[graph[spec['parent']]]
                need(value['graph_parent_node']==parent['node'] and parent['incarnation']<value['incarnation'],
                     'every actual immediate edge exactly matches this finite older-node DAG')
                if spec['kind']=='view':
                    need(value['base_node']==parent['node'] and value['base_incarnation']==parent['incarnation'],
                         'each direct view owns its exact selected leaf or clone base')
            wanted=bound.get(i)
            if wanted is None:
                need(value['bound_gradient_node']==0,'every declared absent gradient has no hidden binding')
            else:
                node=memory.node(value['bound_gradient_node'])
                gradient=tensors[node[24]]
                need(gradient['dtype']==case['dtype'] and gradient['shape']==spec['shape']
                     and gradient['logical_hex']==basis.packed(case['dtype'],wanted).hex()
                     and not gradient['requires_grad'] and not gradient['is_clone'] and not gradient['is_view'],
                     'each complete observed private or public gradient equals the finite independent branch sum')
        for i in sorted(alive):
            for j in sorted(alive):
                left,right=tensors[graph[i]],tensors[graph[j]]
                shared=expected_nodes[i]['root']==expected_nodes[j]['root']
                need((left['storage']==right['storage'])==shared
                     and (left['version_handle']==right['version_handle'])==shared,
                     'all and only declared graph Storage/Version aliases')
        for token in seeds:
            value=tensors[token];literal=seed_specs[token]
            need(value['public_count']==1 and not value['requires_grad']
                 and value['dtype']==case['dtype'] and value['shape']==literal['shape']
                 and value['strides']==recipes.dense(literal['shape']) and value['offset']==0
                 and value['logical_hex']==value['physical_hex']==literal['hex']
                 and value['version']==0 and not value['is_clone'] and not value['is_view'],
                 'every original seed retains exact complete bytes, geometry, Version and ordinary public role')
            seed_identity={key:value[key] for key in ('node','incarnation','storage','version_handle',
                'geometry_hold','geometry_storage','geometry_bytes')}
            if 'identity' in literal:need(literal['identity']==seed_identity,'all original seed identities remain stable')
            else:literal['identity']=seed_identity
        for item in held:
            value=tensors[item['token']]
            need(value['shape']==item['shape'] and value['logical_hex']==item['logical_hex'],
                 'every still-held old or new gradient retains all logical bits')
        observations.append(dict(label=label,frame=len(run.frames),owner=C.bytes_pin(raw['bytes']),
            alive_graph_nodes=sorted(alive),public={str(k):v for k,v in public.items()},
            complete_tensors={str(k):v for k,v in tensors.items()}))
        return memory,tensors
    def call(commands,label):
        before=run.owner(label+':whole-before')
        try:return run.call(commands,label)
        except BaseException as caught:
            after=run.owner(label+':whole-failed-after')
            native_failures.append(dict(label=label,error=repr(caught),before=C.bytes_pin(before['bytes']),
                after=C.bytes_pin(after['bytes']),whole_owner_unchanged=before==after))
            raise
    try:
        call([],'initialize')
        leaf=run.create(case['dtype'],expected_nodes[0]['shape'],expected_nodes[0]['values'],'leaf-create')
        graph[0]=leaf;graph_public.add(0);public[leaf]=1
        # Full differentiated role checks start once the normal requires-grad API succeeds.
        call([(202,1,1,leaf)],'leaf-requires-grad');state('leaf-admitted')
        for i,spec in enumerate(expected_nodes[1:],1):
            parent=graph[spec['parent']]
            if spec['kind']=='clone':
                token=call([(60020,1,1,parent)],'create-clone-%d'%i)[0]['value']
            else:
                g=basis.geometry(case['dtype'],spec['shape'],spec['strides'],spec['offset'],spec['storage_elements'])
                token=call([(211,1,1,parent,wire.Payload(g),len(g))],'create-view-%d'%i)[0]['value']
            need(token and token not in graph.values(),'fresh original public branch graph handle')
            graph[i]=token;graph_public.add(i);public[token]=1
            state('after-create-%d'%i)
            for repeat in range(2):
                reply=call([(60025,1,8,token)],'retain-%d-%d'%(i,repeat))[0]
                need(reply['value']==1 and not reply['payload'],'normal retain_grad succeeds')
                reply=call([(60025,1,9,token)],'query-retain-%d-%d'%(i,repeat))[0]
                need(reply['value']==1 and not reply['payload'],'exact retained flag after repeated normal retain_grad')
                state('after-retain-%d-%d'%(i,repeat))
        for branch,terminal in enumerate(case['terminals']):
            token=run.create(case['dtype'],expected_nodes[terminal]['shape'],case['seeds'][branch],
                             'seed-create-%d'%branch)
            need(token not in public,'distinct ordinary seed handle')
            seeds.append(token);seed_specs[token]=dict(shape=expected_nodes[terminal]['shape'],hex=basis.packed(case['dtype'],case['seeds'][branch]).hex())
            public[token]=1;state('after-seed-%d'%branch)
        for cycle in range(2):
            for branch,terminal in enumerate(case['terminals']):
                reply=call([(60025,1,2,graph[terminal],seeds[branch],1)],
                           'backward-%d-%d'%(cycle,branch))[0]
                need(reply['value']==1 and not reply['payload'],'normal retained terminal backward')
                for i,values in case['contributions'][branch].items():
                    old=bound.get(i)
                    bound[i]=list(values) if old is None else [a+b for a,b in zip(old,values)]
                state('after-backward-%d-%d'%(cycle,branch))
            group=[]
            for i in sorted(graph):
                need(i in bound,'the union of both terminal paths covers every declared graph node')
                family=60020 if i==0 else 60025
                token=call([(family,1,3,graph[i])],'hold-gradient-%d-%d'%(cycle,i))[0]['value']
                need(token and token not in graph.values() and token not in seeds,'actual bound gradient is publicly accessible')
                if cycle:
                    need(token not in {item['token'] for item in held},'rebound gradients are distinct from all still-held old gradients')
                public[token]=public.get(token,0)+1
                item=dict(token=token,source_node=i,cycle=cycle,shape=expected_nodes[i]['shape'],
                          logical_hex=basis.packed(case['dtype'],bound[i]).hex())
                held.append(item);group.append(item)
                run.inspect(case['dtype'],item['shape'],token,bound[i],'gradient-values-%d-%d'%(cycle,i))
                state('after-hold-%d-%d'%(cycle,i))
            gradient_cycles.append(group)
            if cycle==0:
                for i in sorted(graph):
                    family=60020 if i==0 else 60025
                    reply=call([(family,1,4,graph[i])],'clear-gradient-%d'%i)[0]
                    need(reply['value']==1 and not reply['payload'],'normal complete binding clear')
                    bound.pop(i)
                    reply=call([(family,1,3,graph[i])],'empty-gradient-%d'%i)[0]
                    need(reply['value']==0 and not reply['payload'],'cleared binding is actually null')
                    state('after-clear-%d'%i)
        release_proofs=[]
        for i in case['release_order']:
            old_alive=reachable()
            opcode=60025 if expected_nodes[i]['kind']=='clone' else 211
            command=(opcode,1,7 if opcode==60025 else 4,graph[i])
            call([command],'drop-graph-%d'%i)
            graph_public.remove(i);del public[graph[i]]
            now_alive=reachable()
            for node in old_alive-now_alive:bound.pop(node,None)
            _,tensors=state('after-drop-graph-%d'%i)
            release_proofs.append(dict(released_public=i,alive_graph_nodes=sorted(now_alive),
                                      held_gradients=len(held),complete_live_tensors=len(tensors)))
        need(not reachable() and not bound,'all graph nodes and their gradient bindings are reclaimed while old gradients are still held')
        held_before_release=list(held)
        for j,item in enumerate(held_before_release):
            # All held values are checked from complete Owner bytes after every graph drop.
            call([(147,1,5,item['token'])],'drop-held-%d'%j)
            public[item['token']]-=1
            if public[item['token']]==0:del public[item['token']]
            held.remove(item);state('after-drop-held-%d'%j)
        for j,token in enumerate(list(seeds)):
            call([(147,1,5,token)],'drop-seed-%d'%j)
            seeds.remove(token);del public[token];state('after-drop-seed-%d'%j)
        need(not graph_public and not seeds and not public and not held and not bound,'no declared public or private Tensor ownership remains')
        reclaimed=basis.no_live_descriptors(run.owner('complete-descriptor-reclamation')['bytes'])
        result=dict(status='PASS_ACTUAL_NATIVE_TYPED_BRANCH24_CASE',case=case,
            native_backward_calls=4,gradient_cycles=gradient_cycles,release_proofs=release_proofs,
            complete_owner_observations=len(observations),reclaimed=reclaimed,
            two_terminal_integer_sums_checked=True,all_original_row_pointer_generation_predicates=True,
            original_population_storage_version_and_graph_census_byte_identical=True,
            complete_allocator_rows_reclaimed_except_permanent_descriptor_pages=True,
            actual_PyTorch_reference_executed=False,native_owner_never_modified_by_observer=True)
        return result
    except BaseException as caught:
        error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
        raise
    finally:
        C.save(directory/'complete-owner-observations.json',observations)
        C.save(directory/'original-normal-api-failures.json',native_failures)
        run.finish(result,error)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated assertions-enabled Python')
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--build',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    C,basis,wire,observer,recipes,inputs=setup(args.source_manifest_sha256)
    binary,build=full_build(C,args.build)
    inputs.update(build['files'])
    cases=recipes.matrix()
    args.output.mkdir(parents=True,exist_ok=False)
    C.save(args.output/'complete-inputs-before.json',inputs)
    results=[];failures=[]
    for i,case in enumerate(cases):
        try:
            row=execute(C,basis,wire,observer,recipes,binary,args.output,i,case)
            results.append(row);error=None
        except BaseException as caught:
            error=dict(type=type(caught).__name__,message=str(caught))
            failures.append(dict(index=i,id=case['id'],error=error))
        print(json.dumps(dict(index=i,id=case['id'],passed=error is None,error=error),sort_keys=True),flush=True)
    C.unchanged(inputs)
    report=dict(schema='heptatorch.normal-typed-branch24.native.v1',
        status='PASS_ACTUAL_NATIVE_TYPED_BRANCH24' if not failures and len(results)==24 else 'FAIL_ACTUAL_NATIVE_TYPED_BRANCH24',
        cases=24,results=results,failures=failures,source_sha256=SOURCE,native_sha256=NATIVE,
        source_manifest_sha256=args.source_manifest_sha256,build=build,inputs=inputs,
        actual_pid=os.getpid(),actual_argv=sys.orig_argv,all_complete_inputs_unchanged=True,
        actual_PyTorch_reference_executed=False,prior_qualification_transferred=False,
        native_executed=True,new_memory_tampering_tests=False,full_PyTorch_rewrite_complete=False)
    C.save(args.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','failures')},sort_keys=True),flush=True)
    return 0 if report['status']=='PASS_ACTUAL_NATIVE_TYPED_BRANCH24' else 1

if __name__=='__main__':raise SystemExit(main())
