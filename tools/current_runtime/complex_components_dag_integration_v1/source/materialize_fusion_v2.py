"""Compose two frozen functional deltas and verify both complete source inverses."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

DAG = '6a9fa2cef9f37c9fe5237e336c0d25cbccf36b232552c65223d7c7c71cca5cc5'
DAG_MANIFEST = '43b32a1e1b33cfcfddb78db667bee341e4ebe2be70bc8708071f4a4b829b7ccf'
COMPONENT = 'abee96a87d96cea1aac9063ae7c4084dda9a7099ffbc42b2a66095b815e83439'
COMPONENT_MANIFEST = 'a7d2094ee5e19577fd391e28e4e32cd3d818a63f0834a52af87d193f95ee8def'
COMMON = 'a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
LIMITS = {'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,
          'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,'objects':64,
          'link_bytes':33554432,'image_bytes':16777216,'stack_path_bytes':8384512,
          'stack_bytes':8388608,'stack_reserve_bytes':4096}
COMPONENT_CHANGED = {'command', 'complex_command_refusal_v1', 'to_view_base_node',
                     'to_view_root_retain', 'rankn_views_metadata_valid', 'to_view_audit',
                     'f64_dtype_audit', 'leaf_requires_grad', 'rankn_views_admit'}
PLACEMENT = {'complex_component_pair_v1':'scan3920v1_01',
             'complex_component_retain_v1':'scan3920v1_02',
             'complex_component_valid_v1':'scan3920v1_02',
             'complex_component_geometry_v1':'scan3920v1_20',
             'complex_component_carrier_v1':'scan3920v1_20',
             'complex_component_command_v1':'scan3920v1_28'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return {'bytes':len(raw), 'sha256':sha(raw)}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()


def physical(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return {k:getattr(s,k) for k in FIELDS}


def put(path, raw, mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:
        assert f.write(raw)==len(raw)
        f.flush();os.fsync(f.fileno())
    path.chmod(mode)
    assert path.read_bytes()==raw


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for k in ('dag','component','dag-delta','dag-request','toolchain','output'):
        p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False)
    ledger={}
    def read(path,expected=None):
        path=Path(path).resolve(strict=True);before=physical(path);raw=path.read_bytes()
        assert physical(path)==before
        if expected is not None:assert sha(raw)==expected,str(path)
        row={**pin(raw),'physical':before}
        assert str(path) not in ledger or ledger[str(path)]==row
        ledger[str(path)]=row
        return raw
    own=read(Path(__file__));put(a.output/'executed-materializer.py',own)
    builder_path=a.dag/'tools/current_runtime/build.py';builder=read(builder_path,BUILDER)
    assert read(a.component/'tools/current_runtime/build.py',BUILDER)==builder
    B=types.ModuleType('frozen_original_builder');B.__file__=str(builder_path)
    exec(compile(builder,str(builder_path),'exec'),B.__dict__);assert B.LIMITS==LIMITS
    ds=a.dag/'tools/current_runtime/source';cs=a.component/'tools/current_runtime/source'
    dmraw=read(ds/'manifest.json',DAG_MANIFEST);cmraw=read(cs/'manifest.json',COMPONENT_MANIFEST)
    dm=json.loads(dmraw);cm=json.loads(cmraw)
    assert enc(dm)==dmraw and enc(cm)==cmraw
    dr,du,dsummary=B.check_sources(dm,ds,read)
    cr,cu,csummary=B.check_sources(cm,cs,read)
    assert sha(dr)==DAG and sha(cr)==COMPONENT and len(du)==len(cu)==31
    dp=B.parse_source(dr);cp=B.parse_source(cr)
    assert dp['functions']==3798 and cp['functions']==3794
    reqraw=read(a.dag_request);request=json.loads(reqraw)
    assert request['basis_runtime_sha256']==COMMON
    assert set(request['modified'])=={'f64binary_broadcast_forward_v1','f64binaryad_node_valid','f64binaryad_backward'}
    assert len(request['added'])==10 and len(request['moves'])==2
    dag_before={};dag_after={};dag_added={}
    for name,row in request['modified'].items():
        dag_before[name]=read(a.dag_delta/'before'/(name+'.hepta'),row['before_sha256'])
        dag_after[name]=read(a.dag_delta/'after'/(name+'.hepta'),row['sha256'])
        assert dp['definitions'][name]==dag_after[name]
    for name,row in request['added'].items():
        dag_added[name]=read(a.dag_delta/'added'/(name+'.hepta'),row['sha256'])
        assert dp['definitions'][name]==dag_added[name]
    common=dr
    for body in reversed(list(dag_added.values())):
        assert common.endswith(body);common=common[:-len(body)]
    for name in reversed(list(dag_after)):
        assert common.count(dag_after[name])==1
        common=common.replace(dag_after[name],dag_before[name],1)
    assert sha(common)==COMMON
    commonp=B.parse_source(common);assert commonp['functions']==3788
    changed={n:b for n,b in cp['definitions'].items()
             if n in commonp['definitions'] and b!=commonp['definitions'][n]}
    added={n:b for n,b in cp['definitions'].items() if n not in commonp['definitions']}
    assert set(changed)==COMPONENT_CHANGED and set(added)==set(PLACEMENT)
    assert not (set(changed)|set(added)) & (set(dag_after)|set(dag_added))
    for name in changed:
        assert dp['definitions'][name]==commonp['definitions'][name]
        hnew=B.HEADER.match(changed[name]);hold=B.HEADER.match(commonp['definitions'][name])
        assert hnew[0].replace(hnew[5],b'external()')==hold[0].replace(hold[5],b'external()')
    reconstructed_component=common
    for name,body in changed.items():
        assert reconstructed_component.count(commonp['definitions'][name])==1
        reconstructed_component=reconstructed_component.replace(commonp['definitions'][name],body,1)
    reconstructed_component+=b''.join(added.values())
    assert reconstructed_component==cr
    merged=dr
    for name,body in changed.items():
        assert merged.count(dp['definitions'][name])==1
        merged=merged.replace(dp['definitions'][name],body,1)
    merged+=b''.join(added.values())
    mp=B.parse_source(merged)
    assert mp['functions']==3804 and set(mp['definitions'])==set(dp['definitions'])|set(added)
    assert all(mp['definitions'][n]==b for n,b in dp['definitions'].items() if n not in changed)
    inverse_dag=merged
    for body in reversed(list(added.values())):
        assert inverse_dag.endswith(body);inverse_dag=inverse_dag[:-len(body)]
    for name in reversed(list(changed)):
        assert inverse_dag.count(changed[name])==1
        inverse_dag=inverse_dag.replace(changed[name],dp['definitions'][name],1)
    assert inverse_dag==dr
    component_map=dict(mp['definitions'])
    for name,body in dag_added.items():assert component_map.pop(name)==body
    for name,body in dag_before.items():
        assert component_map[name]==dag_after[name];component_map[name]=body
    assert component_map==cp['definitions']
    component_bodies=b''.join(cp['definitions'].values());assert cr.endswith(component_bodies)
    assert cr[:-len(component_bodies)]+b''.join(component_map[n] for n in cp['definitions'])==cr
    common_map=dict(component_map)
    for name,body in added.items():assert common_map.pop(name)==body
    for name in changed:common_map[name]=commonp['definitions'][name]
    assert common_map==commonp['definitions']
    dproviders={n:e['name'] for e,_,u in du if e['name'] not in B.SUPPORT for n in u['definitions']}
    cproviders={n:e['name'] for e,_,u in cu if e['name'] not in B.SUPPORT for n in u['definitions']}
    assert set(dproviders)==set(dp['definitions']) and set(cproviders)==set(cp['definitions'])
    placement=dict(dproviders);placement.update(PLACEMENT)
    for row in request['moves']:assert dproviders[row['function']]==row['to']
    exports={n:u['definitions'][n] for _,_,u in du for n in u['exports']}
    exports.update(mp['definitions'])
    touched={dproviders[n] for n in changed}|set(PLACEMENT.values())
    results=[];inverses=[];stats=[]
    target=a.output/'candidate/tools/current_runtime/source'
    for e,raw,u in du:
        unit=e['name']
        if unit not in touched:
            new=raw
        else:
            order=list(u['definitions'])+[n for n in added if placement[n]==unit]
            bodies={n:mp['definitions'][n] for n in order}
            targets={n.decode() for b in bodies.values() for n in B.CALL.findall(b)}-set(bodies)
            imports=[n for n in u['imports'] if n in targets]+sorted(targets-set(u['imports']))
            headers=[]
            for n in imports:
                h=B.HEADER.match(exports[n]);assert h is not None
                headers.append(h[0].replace(h[5],b'external()'))
            newexports=list(u['exports'])+[n for n in added if placement[n]==unit]
            assert set(newexports)==set(bodies)
            prefix=raw.split(b'\n',1)[0]+b'\nexports('+','.join(newexports).encode()+b')\n'+b''.join(headers)
            new=prefix+b''.join(bodies.values())
            oldbody=b''.join(u['definitions'].values());assert raw.endswith(oldbody)
            oldprefix=raw[:-len(oldbody)]
            assert oldprefix+b''.join(dp['definitions'][n] for n in u['definitions'])==raw
            inverses.append({'unit':unit,'before':pin(raw),'after':pin(new),'old_prefix_hex':oldprefix.hex(),
                             'old_order':list(u['definitions']),'new_order':order,'old_imports':list(u['imports']),
                             'new_imports':imports,'complete_unit_inverse':True})
            put(a.output/'delta/unit-before'/(unit+'.hepta'),raw)
        B.parse_source(new,unit=True)
        put(target/e['path'],new,stat.S_IMODE((ds/e['path']).stat().st_mode))
        results.append((e,new))
    manifest=copy.deepcopy(dm);manifest['name']+='-complex-components-composition-v1'
    manifest.pop('expected_native_sha256',None)
    manifest['runtime']={'path':'runtime.hepta','sha256':sha(merged),**{k:mp[k] for k in ('functions','blocks','instructions')}}
    for e,(_,raw) in zip(manifest['units'],results):
        if e['name'] in touched:e['sha256']=sha(raw);e.pop('expected_object_sha256',None)
    reverse=copy.deepcopy(manifest);reverse['name']=dm['name'];reverse['runtime']=dm['runtime']
    for i,e in enumerate(reverse['units']):
        if e['name'] in touched:reverse['units'][i]=dm['units'][i]
    assert enc(reverse)==dmraw
    put(target/'runtime.hepta',merged);put(target/'manifest.json',enc(manifest))
    put(a.output/'candidate/tools/current_runtime/build.py',builder)
    put(a.output/'candidate/tools/stack_budget/inspect_stack.py',read(a.dag/'tools/stack_budget/inspect_stack.py',INSPECTOR))
    for name,expected in [('stack-module-compiler',B.COMPILER),('stack-linker-session',B.LINKER)]:
        put(a.output/'toolchain'/name,read(a.toolchain/name,expected),0o500)
    def local_read(path,expected=None):
        raw=Path(path).read_bytes()
        if expected is not None:assert sha(raw)==expected
        return raw
    again,newunits,newsummary=B.check_sources(manifest,target,local_read)
    assert again==merged
    combined={n:b for e,_,u in newunits if e['name'] not in B.SUPPORT for n,b in u['definitions'].items()}
    assert combined==mp['definitions']
    for label,oldunits,olddefs in [('dag',du,dp['definitions']),('component',cu,component_map)]:
        allunits=[]
        for e,raw,u in oldunits:
            if e['name'] in B.SUPPORT:
                assert next(nraw for ne,nraw,_ in newunits if ne['name']==e['name'])==raw
            else:
                oldbody=b''.join(u['definitions'].values());assert raw.endswith(oldbody)
                restored=raw[:-len(oldbody)]+b''.join(olddefs[n] for n in u['definitions'])
                assert restored==raw
            allunits.append({'name':e['name'],**pin(raw),'complete_reverse_from_function_map':True})
        put(a.output/'delta'/(label+'-all31-unit-inverse.json'),enc(allunits))
    global_exports={n:(e['name'],n) for e,_,u in newunits for n in u['exports']}
    graph={(e['name'],n):{(e['name'],c) if c in u['definitions'] else global_exports[c] for c in targets}
           for e,_,u in newunits for n,targets in u['calls'].items()}
    visiting=set();done=set()
    def visit(n):
        assert n not in visiting,('recursive call graph',n)
        if n in done:return
        visiting.add(n)
        for c in graph[n]:visit(c)
        visiting.remove(n);done.add(n)
    for n in graph:visit(n)
    for e,raw,u in newunits:
        stats.append({'unit':e['name'],**pin(raw),'functions':len(u['definitions']),
                      'signatures':len(u['signatures']),'instructions':u['instructions'],'blocks':u['blocks'],
                      'external_calls':sum(n.decode() not in u['definitions'] for n in B.CALL.findall(raw))})
    calls=sum(s['external_calls'] for s in stats);assert calls<=32768
    for label,defs in [('before',{n:dp['definitions'][n] for n in changed}),('after',changed),('added',added)]:
        for n,body in defs.items():put(a.output/'delta'/label/(n+'.hepta'),body)
    put(a.output/'delta/whole-unit-inverse.json',enc(inverses))
    put(a.output/'delta/dag-manifest-before.json',dmraw)
    put(a.output/'delta/component-manifest-before.json',cmraw)
    put(a.output/'delta/dag-request.json',reqraw)
    put(a.output/'delta/component-to-dag-placement.json',enc([{'function':n,'component_unit':cproviders[n],'dag_unit':dproviders[n]}
        for n in cp['definitions'] if n in dproviders and cproviders[n]!=dproviders[n]]))
    for path,row in ledger.items():
        assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    put(a.output/'inputs.json',enc(ledger))
    report={'status':'PASS_TWO_FROZEN_DELTAS_COMPOSED','runtime':pin(merged),'manifest':pin(enc(manifest)),
            'dag_runtime':pin(dr),'component_runtime':pin(cr),'common_runtime':pin(common),
            'functions':mp['functions'],'component_modified':list(changed),'component_added':list(added),
            'dag_modified':list(dag_after),'dag_added':list(dag_added),'preserved_dag_moves':request['moves'],
            'both_complete_runtime_inverses':True,'both_all31_unit_inverses':True,
            'dag_manifest_inverse':True,'full_component_manifest_preserved':True,
            'all_inputs_physical_and_bytes_unchanged':True,'input_count':len(ledger),
            'all_unmodified_common_bodies_unchanged':3788-len(changed)-len(dag_after),
            'units':stats,'external_calls':calls,'external_call_limit':32768,'limits':LIMITS,
            'source_summary':newsummary,'complete_call_graph_acyclic':True,
            'new_cold_compilation':False,'native_executed':False,'Torch_executed':False,
            'component_as_AD_constant_supported':False,'source33_qualified':False,
            'original35_qualified':False,'default_changed':False}
    put(a.output/'report.json',enc(report))
    print(json.dumps({k:report[k] for k in ('status','runtime','manifest','functions','external_calls','input_count')},sort_keys=True))


if __name__=='__main__':
    main()
