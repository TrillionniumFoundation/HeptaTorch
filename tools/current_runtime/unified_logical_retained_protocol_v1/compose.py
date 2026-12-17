#!/usr/bin/env python3
"""Merge exact logical2544 with explicit retained60025 and complete inverses."""
import argparse,ast,hashlib,importlib.util,json,re,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT='4c790476a4562a7a364e239584898328598a0eb6f194180b3d94deb7f4d1d5c3'
LOGICAL_PARENT='a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a'
LOGICAL='7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e'
OLD='stridedretain60024_';NEW='stridedretain60025_'
ALIAS='rankn_logical_binary_previous_command'
KEYS={'parent-source','predecessor-package','predecessor-configuration','logical-parent-source',
      'logical-package','registry-repository','native-parser','base-package','projection-package','reconstruction-repository'}
def need(v,message):
    if not v:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def once(raw,old,new,label):
    need(old!=new and raw.count(old)==1 and new not in raw,'one whole edit: '+label)
    out=raw.replace(old,new,1);need(out.replace(new,old,1)==raw,'whole edit inverse: '+label);return out
def rename(body,old,new):
    return body if old==new else once(body,('fn '+old+'(').encode(),('fn '+new+'(').encode(),'header')
def migration(name,body,reverse=False):
    a,b=(NEW,OLD) if reverse else (OLD,NEW);out=body.replace(a.encode(),b.encode())
    if name in {'command',OLD+'response'}:
        x,y=(60025,60024) if reverse else (60024,60025)
        out=once(out,('{"value":%d}'%x).encode(),('{"value":%d}'%y).encode(),'retained wire opcode')
    if not reverse:need(migration(name,out,True)==body,'whole namespace and wire inverse: '+name)
    return out
def closure(bodies,roots,h):
    pending=list(roots);rows={};external=set()
    while pending:
        name=pending.pop()
        if name in rows or name in external:continue
        if name not in bodies:external.add(name);continue
        body=bodies[name];calls=sorted({x.decode() for x in h.CALL.findall(body)})
        rows[name]=dict(**identity(body),callees=calls);pending.extend(calls)
    return dict(functions=rows,external=sorted(external))

def compose(configuration,output):
    need(isinstance(configuration,dict) and set(configuration)==KEYS,'complete explicit versioned routing configuration')
    need(isinstance(configuration['predecessor-configuration'],dict),'complete nested predecessor configuration')
    paths={k:Path(v).resolve(strict=True) for k,v in configuration.items() if k!='predecessor-configuration'}
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False);inputs={}
    report=dict(schema='heptatorch.unified-logical-retained-protocol.source-admission.v1',status='FAIL_INCOMPLETE_COMPOSITION',
        native_executed=False,Torch_executed=False,runtime_qualified=False,default_runtime_changed=False,
        full_pytorch_rewrite_complete=False,previous_numerical_results_transferred=False,original_C2_and_failures_preserved=True,
        complete_configuration={**{k:str(v) for k,v in paths.items()},'predecessor-configuration':configuration['predecessor-configuration']})
    def capture(path,expected=None):
        path=Path(path).resolve(strict=True);before=path.stat();need(path.is_file() and not path.is_symlink(),'ordinary whole source input')
        raw=path.read_bytes();after=path.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
        need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),'stable complete input: '+str(path))
        pin=identity(raw);need(expected is None or pin==expected,'whole frozen source identity: '+str(path))
        need(inputs.setdefault(str(path),pin)==pin,'one stable complete input identity');return raw
    try:
        for p in sorted(HERE.iterdir()):
            if p.is_file():capture(p)
        lock=json.loads(capture(HERE/'source-lock.json'))
        for label in ('predecessor','logical','base','projection'):
            package=paths[label+'-package'];pins=lock['packages'][label]
            need({p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}==set(pins),'whole frozen package census: '+label)
            for name,pin in pins.items():
                raw=capture(package/name,pin)
                if name.endswith('.py'):ast.parse(raw);compile(raw,str(package/name),'exec')
        predecessor=module(paths['predecessor-package']/'compose.py','unified_logical_vml_predecessor')
        base=module(paths['base-package']/'compose.py','unified_logical_original_base')
        projection=module(paths['projection-package']/'compose.py','unified_logical_original_math_projection')
        h=module(paths['base-package']/'source-checker.py','unified_logical_source_checker')
        routes=module(HERE/'routes.py','unified_logical_complete_routes')
        registry=module(HERE/'registry.py','unified_logical_fixed_registry')
        parent=capture(paths['parent-source'],lock['parent_source'])
        logical_parent=capture(paths['logical-parent-source'],lock['logical_parent_source'])
        need(identity(parent)['sha256']==PARENT and identity(logical_parent)['sha256']==LOGICAL_PARENT,'exact whole source parents')
        rebuilt,prior=predecessor.compose(configuration['predecessor-configuration'],output/'predecessor-reconstruction')
        need(rebuilt==parent and prior['status']=='PASS_COMPLETE_UNIFIED_SHARED_VML_SOURCE_INVERSES'
             and prior['source_composition_stages']==16 and prior['complete_parent_inverse'] and prior['complete_donor_projection']
             and prior['all_complete_inputs_unchanged'],'complete sixteen-stage predecessor actually reconstructed')
        report['predecessor_reconstruction']=prior
        for path,pin in prior['inputs'].items():capture(path,pin)
        capture(output/'predecessor-reconstruction/source-admission.json')
        report['complete_fixed_opcode_rescan']=registry.check(paths['registry-repository'],capture)
        original=module(paths['logical-package']/'compose.py','unified_logical_original_donor')
        donor,logical_proof=original.compose(paths['logical-parent-source'])
        need(identity(donor)['sha256']==LOGICAL and logical_proof['status']=='PASS_COMPLETE_SOURCE_INVERSE'
             and logical_proof['complete_parent_inverse'] and logical_proof['functions']==2544,
             'entire fixed logical2544 producer and inverse actually executed')
        for path,pin in logical_proof['inputs'].items():capture(path,pin)
        report['original_logical_producer']=logical_proof
        (output/'reconstructed-logical2544.hepta').write_bytes(donor)
        (output/'original-logical-source-admission.json').write_bytes(encoded(logical_proof))
        before=h.functions(parent);logical=h.functions(donor)
        need(len(before)==2611 and len(logical)==2544,'complete source populations')
        need(not any(n.startswith('rankn_logical_binary_') for n in before),'logical namespace unassigned in predecessor')
        need(NEW.encode() not in parent,'new retained namespace unassigned')
        need('60025' not in base.router_census(before),'new retained slot absent in complete actual predecessor routers')
        migrated=parent;mapped={};edits={}
        for name,body in before.items():
            changed=migration(name,body);target=name.replace(OLD,NEW)
            need(target not in mapped,'one-to-one complete native namespace mapping');mapped[target]=changed
            if changed!=body:
                migrated=once(migrated,body,changed,'complete function migration: '+name)
                edits[name]=dict(name_after=target,before=body.decode(),after=changed.decode(),occurrences=1)
        need(h.functions(migrated)==mapped and len(mapped)==2611,'all complete migrated functions and order')
        addition_names=[n for n in logical_proof['added_functions'] if n!=ALIAS]
        need(len(addition_names)==6 and ALIAS not in mapped and not set(addition_names).intersection(mapped),'six disjoint logical bodies plus one dispatcher alias')
        aliased=rename(mapped['command'],'command',ALIAS)
        suffix=aliased+b''.join(logical[n] for n in addition_names)
        source=once(migrated,mapped['command'],logical['command'],'complete original logical public dispatcher')+suffix
        after=h.functions(source)
        need(set(after)==set(mapped)|set(addition_names)|{ALIAS} and len(after)==2618,'complete successor census')
        need(source.endswith(suffix),'complete appended logical implementation and alias')
        inverse=once(source[:-len(suffix)],logical['command'],mapped['command'],'whole public dispatcher inverse')
        for name,edit in reversed(list(edits.items())):inverse=once(inverse,edit['after'].encode(),edit['before'].encode(),'whole function migration inverse: '+name)
        need(inverse==parent,'every exact sixteen-stage parent byte recovered')
        function_map={}
        for name,body in before.items():
            target=name.replace(OLD,NEW);selected=ALIAS if name=='command' else target
            recovered=rename(after[selected],selected,target)
            need(recovered==migration(name,body),'every parent complete function retained')
            recovered=migration(name,recovered,True)
            need(recovered==body,'complete original function reverse mapping: '+name)
            function_map[name]=dict(candidate_function=selected,mapped_name=target,
                                   original=identity(body),candidate=identity(after[selected]),recovered=identity(recovered))
        for name in addition_names:need(after[name]==logical[name],'whole original logical algorithm: '+name)
        for name in [*addition_names,ALIAS,'command',*(n.replace(OLD,NEW) for n in edits if n!='command')]:
            base.check_ssa_and_calls(name,after[name],after,h)
        envelope_package=configuration['predecessor-configuration']['predecessor-package']
        envelope=module(Path(envelope_package)/'compose.py','unified_logical_original_native_envelope')
        capture(paths['native-parser'],lock['native_parser'])
        parsed,native_preflight=envelope.strict_envelope_preflight(source,paths['native-parser'])
        need(parsed['definitions']==after,'whole strict original partition parser and candidate functions agree')
        for path,pin in native_preflight['fixed_support_inputs'].items():capture(path,pin)
        need(h.external(before)==h.external(after)==h.external(logical),'no new external native dependency')
        route_proof=routes.check(before,after,logical)
        donor_projection=base.projection(donor,source,h)
        need(donor_projection['complete_source_projection'] and donor_projection['source']==identity(donor),
             'all2544 complete donor functions recovered from actual candidate bodies')
        logical_closure=closure(after,addition_names,h);old_closure=closure(logical,addition_names,h)
        changed_dependencies={}
        for name,pin in old_closure['functions'].items():
            candidate_name=name.replace(OLD,NEW)
            if name in addition_names:continue
            need(candidate_name in after,'complete logical native dependency')
            if after[candidate_name]!=logical[name]:
                need(name in before and after[candidate_name]==migration(name,before[name]),
                     'logical dependency difference is already present in exact predecessor')
                changed_dependencies[name]=dict(original=identity(logical[name]),candidate=identity(after[candidate_name]),
                    complete_original_projection=donor_projection['whole_functions'][name])
        readonly_path=paths['reconstruction-repository']/'tools/current_runtime/rankn_readonly_validation_v1/compose.py'
        readonly=module(readonly_path,'unified_logical_original_readonly');capture(readonly_path)
        contract=json.loads(capture(paths['reconstruction-repository']/'tests/common2019_original35_v1/source-contract.json'))
        original_roots=readonly.readonly_closures(after,contract,h)
        allowed=contract['readonly_closures']['rankn_adview_common_private_base']['opcodes']
        roots=['strided60015_node_valid',*[n.replace(OLD,NEW) for n in base.READONLY_HELPERS.values()]]
        projected_roots=readonly.readonly_closures(after,{'readonly_closures':{n:{'opcodes':allowed} for n in roots}},h)
        negative=[]
        bad=dict(after);bad[ALIAS]=once(after[ALIAS],b'{"value":60025}',b'{"value":60024}','private duplicate slot')
        variants=[('duplicate60024_slot',bad)]
        name=NEW+'command';line=re.search(rb'^  \w+:u64 = const\(\) \{"value":\d+\}$',after[name],re.M)
        need(line is not None,'retained command has an original numeric contract')
        changed=re.sub(rb'\d+(?=\})',lambda m:b'1' if m[0]!=b'1' else b'0',line[0])
        bad=dict(after);bad[name]=once(after[name],line[0],changed,'private retained contract mutation')
        variants.append(('retained_complete_command_contract_mutation',bad))
        call=re.search(rb'call\((\w+(?:,\w+){5})\)',after['command']);need(call is not None,'whole original six argument call')
        args=call[1].split(b',');args[0],args[1]=args[1],args[0]
        bad=dict(after);bad['command']=once(after['command'],call[0],b'call('+b','.join(args)+b')','private argument reorder')
        variants.append(('selected_argument_reorder',bad))
        for label,bad in variants:
            refusal=None
            try:routes.check(before,bad,logical)
            except ValueError as error:refusal=str(error)
            need(refusal is not None,'private incorrect routing control rejected: '+label)
            negative.append(dict(name=label,status='PASS_EXPECTED_REJECTION',error=refusal))
        report.update(status='PASS_COMPLETE_UNIFIED_LOGICAL_RETAINED_PROTOCOL_INVERSES',
            source=identity(source),source_sha256=identity(source)['sha256'],source_bytes=len(source),functions=len(after),
            source_composition_stages=17,parent=identity(parent),complete_parent_inverse=True,whole_parent_inverse=identity(inverse),
            complete_logical_donor_projection=True,logical_donor=identity(donor),logical_donor_projection=donor_projection,
            complete_function_mapping=function_map,complete_function_edits=edits,
            added_functions=[ALIAS,*addition_names],newly_authored_numerical_functions=[],
            all_original_logical_implementation_bodies_unchanged=True,
            retained_opcode=60025,retained_actions=list(range(1,10)),logical_opcode=60024,logical_actions=logical_proof['actions'],
            layout_opcode=60021,no_parameter_guessing=True,complete_opcode_partition=route_proof,
            logical_dependency_closure=logical_closure,original_logical_dependency_closure=old_closure,
            inherited_dependency_differences=changed_dependencies,
            readonly_closures=dict(original=original_roots,additional=projected_roots),
            original_partition_parser_full_source_admission=True,native_source_preflight=native_preflight,
            no_new_externals=True,private_source_negative_controls=negative,
            includes_all_frozen2544_logical_functions=True,includes_complete_original2611_parent_under_explicit_inverse=True,
            all_original_retained_semantics_preserved_except_explicit_wire_opcode=True,
            new_same_image_numerical_and_lifecycle_qualification_pending=True)
        (output/'aggregate.hepta').write_bytes(source)
        (output/'opcode-allocation.json').write_bytes(encoded(dict(profile='unified-logical-retained-v1',
            source=identity(source),allocations={k:v['handler'] for k,v in route_proof['candidate']['exact_routes'].items()},
            retained_actions=list(range(1,10)),all_other_u64_opcodes=route_proof['candidate']['all_other_u64_opcodes'])))
        for path,pin in list(inputs.items()):capture(path,pin)
        report['all_complete_inputs_unchanged']=True
    except BaseException as error:
        report.update(status='FAIL_UNIFIED_LOGICAL_RETAINED_PROTOCOL_COMPOSITION',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        report['inputs']=inputs;(output/'source-admission.json').write_bytes(encoded(report))
    return source,report

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--configuration',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete source composition')
    _,r=compose(json.loads(a.configuration.read_bytes()),a.output)
    print(json.dumps({k:r[k] for k in ('status','source','functions','source_composition_stages','complete_parent_inverse',
        'complete_logical_donor_projection','retained_opcode','logical_opcode','native_executed')},sort_keys=True))
if __name__=='__main__':main()
