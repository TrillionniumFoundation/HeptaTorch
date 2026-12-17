#!/usr/bin/env python3
"""Project the complete native clone seed repair after eighteen unified source stages."""
import argparse,ast,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT='f1ba50912c3c28fce27fbc88eaa1748b37e877623a4f36e8522d7a03cf4674b0'
SEED_PARENT='772c108c414f4a4af8cf5925a77630a407720661d9b108bea4e04b6adead934f'
SEED='4a1e3106ad1b8d2af2850f69b21826a9158c1d4ac8bd5157c84613bb93fac30d'
KEYS={'parent-source','predecessor-package','predecessor-configuration','seed-parent-source',
      'seed-source','seed-package','base-package','native-parser','reconstruction-repository'}
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value;spec.loader.exec_module(value);return value
def once(raw,before,after,label):
    need(raw.count(before)==1 and after not in raw,'one whole source replacement: '+label)
    return raw.replace(before,after,1)
def admit(parent,source,seed_parent,donor,additions,h,namespace,protocol,prior):
    before=h.functions(parent);after=h.functions(source);original=h.functions(seed_parent);seed=h.functions(donor)
    name='rankn_clone_ad_backward';mapped=namespace.mapped
    need(len(before)==2629 and len(original)==2622 and len(seed)==2625,'complete exact source populations')
    need(len(additions)==3 and len(set(additions))==3 and not {mapped(n) for n in additions}&set(before),
         'exact disjoint three-function seed extension')
    need(set(after)==set(before)|{mapped(n) for n in additions} and len(after)==2632,'entire2632 function census')
    need([n for n in before if before[n]!=after[n]]==[name],'only complete clone backward changes')
    need(before[name]==namespace.migrate(original[name]) and after[name]==namespace.migrate(seed[name]),
         'whole clone backward donor basis and namespace migration')
    for n in additions:
        need(after[mapped(n)]==namespace.migrate(seed[n]),'whole emitted seed helper/alias: '+n)
        need(namespace.OLD.encode() not in after[mapped(n)],'no old retained namespace in any projected addition')
    suffix=b''.join(namespace.migrate(seed[n]) for n in additions)
    need(source.endswith(suffix),'entire ordered emitted helper/alias suffix')
    inverse=once(source[:-len(suffix)],after[name],before[name],'whole seed inverse')
    need(inverse==parent,'every complete eighteen-stage parent byte recovered')
    # The prior layer already reconstructs every original2622 function through
    # the explicit60024/60025 protocol and the complete stage16 shared kernel.
    need(prior['complete_clone_donor_reconstruction'] and prior['clone_donor_inverse']==identity(seed_parent)
         and prior['shared_kernel_inverse_explicit'],'complete original donor reconstruction chain')
    recovered=[];mapping={};cursor=0
    for match in h.FUNCTION.finditer(donor):
        n=match[1].decode();target=protocol.ALIAS if n=='command' else mapped(n)
        need(target in after,'entire seed donor function represented: '+n)
        body=after[target]
        if n=='command':body=protocol.rename(body,target,'command')
        body=protocol.migration(n,body,True)
        route='candidate_with_complete_original_protocol_inverse'
        if n==namespace.VML:
            need(after[target]==before[target] and seed[n]==original[n]
                 and prior['complete_clone_function_mapping'][n]['recovered']==identity(original[n]),
                 'only complete prior shared-kernel inverse restores the original donor')
            body=original[n];route='complete_prior_stage16_shared_kernel_inverse'
        need(body==seed[n],'entire seed donor body recovered: '+n)
        recovered.extend((donor[cursor:match.start()],body));cursor=match.end()
        mapping[n]=dict(candidate_function=target,projection=route,candidate=identity(after[target]),recovered=identity(body))
    recovered.append(donor[cursor:]);restored=b''.join(recovered)
    need(restored==donor and len(mapping)==2625,'entire original2625 donor stream reconstructed')
    return dict(complete_parent_inverse=True,whole_parent_inverse=identity(inverse),
        complete_seed_donor_reconstruction=True,seed_donor_inverse=identity(restored),
        complete_seed_function_mapping=mapping,changed_functions=[name],added_functions=[mapped(n) for n in additions],
        unchanged_parent_functions=2628,complete_function_edits={name:dict(before=before[name].decode(),after=after[name].decode(),
            namespace_before=namespace.OLD,namespace_after=namespace.NEW,occurrences=1)})
def compose(configuration,output):
    need(isinstance(configuration,dict) and set(configuration)==KEYS,'complete explicit seed layer configuration')
    need(isinstance(configuration['predecessor-configuration'],dict),'complete nested eighteen-stage configuration')
    paths={k:Path(v).resolve(strict=True) for k,v in configuration.items() if k!='predecessor-configuration'}
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False);inputs={}
    report=dict(schema='heptatorch.unified-clone-seed.source-admission.v1',status='FAIL_INCOMPLETE_COMPOSITION',
        native_executed=False,Torch_executed=False,runtime_qualified=False,default_runtime_changed=False,
        full_pytorch_rewrite_complete=False,previous_numerical_results_transferred=False,original_failures_preserved=True,
        complete_configuration={**{k:str(v) for k,v in paths.items()},'predecessor-configuration':configuration['predecessor-configuration']})
    def capture(path,expected=None):
        path=Path(path).resolve(strict=True);a=path.stat();need(path.is_file() and not path.is_symlink(),'ordinary complete input')
        raw=path.read_bytes();b=path.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
        need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in fields),'stable whole source input')
        pin=identity(raw);need(expected is None or pin==expected,'fixed whole source identity: '+str(path))
        need(inputs.setdefault(str(path),pin)==pin,'one unchanged physical source identity');return raw
    try:
        for p in sorted(HERE.iterdir()):
            if p.is_file():capture(p)
        lock=json.loads(capture(HERE/'source-lock.json'))
        for label in ('predecessor','seed','base'):
            package=paths[label+'-package'];pins=lock['packages'][label]
            need({p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}==set(pins),
                 'entire frozen producer inventory: '+label)
            for name,pin in pins.items():
                raw=capture(package/name,pin)
                if name.endswith('.py'):ast.parse(raw);compile(raw,str(package/name),'exec')
        parent=capture(paths['parent-source'],lock['parent_source'])
        original=capture(paths['seed-parent-source'],lock['seed_parent_source'])
        donor=capture(paths['seed-source'],lock['seed_source'])
        need(identity(parent)['sha256']==PARENT and identity(original)['sha256']==SEED_PARENT
             and identity(donor)['sha256']==SEED,'all exact complete parent and donor source bytes')
        predecessor=module(paths['predecessor-package']/'compose.py','unified_seed_original_clone')
        namespace=module(paths['predecessor-package']/'contract.py','unified_seed_original_namespace')
        protocol_path=Path(configuration['predecessor-configuration']['predecessor-package'])
        protocol=module(protocol_path/'compose.py','unified_seed_original_protocol')
        routes=module(protocol_path/'routes.py','unified_seed_original_routes')
        base=module(paths['base-package']/'compose.py','unified_seed_original_base')
        h=module(paths['base-package']/'source-checker.py','unified_seed_original_checker')
        rebuilt,prior=predecessor.compose(configuration['predecessor-configuration'],output/'predecessor-reconstruction')
        need(rebuilt==parent and prior['status']=='PASS_COMPLETE_UNIFIED_CLONE_RETAINED_SOURCE_INVERSES'
             and prior['source_composition_stages']==18 and prior['complete_parent_inverse']
             and prior['complete_clone_donor_reconstruction'] and prior['all_complete_inputs_unchanged'],
             'every complete eighteen-stage predecessor actually reconstructed')
        report['predecessor_reconstruction']=prior
        for path,pin in prior['inputs'].items():capture(path,pin)
        capture(output/'predecessor-reconstruction/source-admission.json')
        original_producer=module(paths['seed-package']/'compose.py','unified_seed_original_donor')
        reproduced,seed_proof=original_producer.compose(paths['seed-parent-source'])
        need(reproduced==donor and seed_proof['status']=='PASS_COMPLETE_SOURCE_INVERSE'
             and seed_proof['complete_parent_inverse'] and seed_proof['complete_alias_inverses']
             and seed_proof['changed_parent_functions']==['rankn_clone_ad_backward']
             and seed_proof['functions']==2625 and seed_proof['new_opcodes']==[]
             and seed_proof['complete_original_seed_admission_inverse'],
             'complete original seed emitter/composer and all original guards reexecuted')
        for path,pin in seed_proof['inputs'].items():capture(path,pin)
        report['original_seed_producer']=seed_proof
        (output/'reconstructed-seed2625.hepta').write_bytes(reproduced)
        (output/'original-seed-source-admission.json').write_bytes(encoded(seed_proof))
        before=h.functions(parent);seed=h.functions(donor);name='rankn_clone_ad_backward'
        source=once(parent,before[name],namespace.migrate(seed[name]),'whole seed clone backward projection')
        additions=seed_proof['added_functions'];source+=b''.join(namespace.migrate(seed[n]) for n in additions)
        admitted=admit(parent,source,original,donor,additions,h,namespace,protocol,prior);after=h.functions(source)
        for name in admitted['changed_functions']+admitted['added_functions']:
            base.check_ssa_and_calls(name,after[name],after,h)
        need(h.external(before)==h.external(after)==h.external(seed),'all original external dependencies unchanged')
        vml=configuration['predecessor-configuration']['predecessor-configuration']['predecessor-configuration']
        envelope=module(Path(vml['predecessor-package'])/'compose.py','unified_seed_original_envelope')
        capture(paths['native-parser'],lock['native_parser'])
        parsed,native_preflight=envelope.strict_envelope_preflight(source,paths['native-parser'])
        need(parsed['definitions']==after and parsed['functions']==2632,'complete original native parser agrees')
        for path,pin in native_preflight['fixed_support_inputs'].items():capture(path,pin)
        route_proof=namespace.routing(before,after,routes)
        structural=protocol.closure(after,['rankn_clone_ad_copy_structure'],h)
        need(structural==prior['clone_structural_dependency_closure'],'entire read-only clone structural closure unchanged')
        for n in seed_proof['whole_original_functions_unchanged']:
            need(after[namespace.mapped(n)]==before[namespace.mapped(n)],'original arithmetic/lifetime body unchanged: '+n)
        negative=[]
        for label,private in [('missing_seed_helper',source.replace(after[admitted['added_functions'][0]],b'',1)),
                              ('old_contiguous_only_clone_backward',source.replace(after['rankn_clone_ad_backward'],before['rankn_clone_ad_backward'],1))]:
            error=None
            try:admit(parent,private,original,donor,additions,h,namespace,protocol,prior)
            except ValueError as e:error=str(e)
            need(error is not None,'incorrect whole seed composition rejected: '+label)
            negative.append(dict(name=label,status='PASS_EXPECTED_REJECTION',error=error))
        report.update(admitted)
        report.update(status='PASS_COMPLETE_UNIFIED_CLONE_SEED_SOURCE_INVERSES',source=identity(source),
            source_sha256=identity(source)['sha256'],source_bytes=len(source),functions=2632,source_composition_stages=19,
            parent=identity(parent),seed_donor=identity(donor),original_seed_producer_actually_reexecuted=True,
            all_three_seed_additions_exact=True,all_original_logical_functions_unchanged=True,shared_VML_kernel_unchanged=True,
            retained_opcode=60025,retained_actions=list(range(1,10)),logical_opcode=60024,layout_opcode=60021,
            clone_opcode=60020,new_wire_opcodes=[],no_parameter_guessing=True,complete_opcode_partition=route_proof,
            native_source_preflight=native_preflight,original_partition_parser_full_source_admission=True,
            no_new_externals=True,clone_structural_dependency_closure=structural,private_source_negative_controls=negative,
            source_scope={k:seed_proof[k] for k in ('direct_contiguous_leaf_parent','dtype_ids','ranks','create_graph',
                'native_retained_gradient_copy_and_out_of_place_sum','no_new_descriptor_words',
                'arbitrary_nonnegative_seed_strides','old_nonleaf_parent_seed_admission_preserved')},
            same_image_numerical_and_lifecycle_qualification_pending=True)
        (output/'aggregate.hepta').write_bytes(source)
        (output/'opcode-allocation.json').write_bytes(encoded(dict(profile='unified-clone-seed-v1',source=identity(source),
            allocations={k:v['handler'] for k,v in route_proof['candidate']['exact_routes'].items()},
            retained_actions=list(range(1,10)),all_other_u64_opcodes=route_proof['candidate']['all_other_u64_opcodes'])))
        for path,pin in list(inputs.items()):capture(path,pin)
        report['all_complete_inputs_unchanged']=True
    except BaseException as error:
        report.update(status='FAIL_UNIFIED_CLONE_SEED_COMPOSITION',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        report['inputs']=inputs;(output/'source-admission.json').write_bytes(encoded(report))
    return source,report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--configuration',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete source composition')
    _,report=compose(json.loads(a.configuration.read_bytes()),a.output)
    print(json.dumps({k:report[k] for k in ('status','source','functions','source_composition_stages','complete_parent_inverse',
        'complete_seed_donor_reconstruction','retained_opcode','logical_opcode','native_executed')},sort_keys=True))
if __name__=='__main__':main()
