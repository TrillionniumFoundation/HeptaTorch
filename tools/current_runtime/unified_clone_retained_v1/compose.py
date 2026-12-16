#!/usr/bin/env python3
"""Compose original clone retention after explicit logical/retained migration."""
import argparse,ast,hashlib,importlib.util,json,re,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT='d8aefc174e2141204db3b0a4f6522189cf975528cc9d9c17e053cfe71ec17481'
CLONE_PARENT='46ec791293fafe7e96aa8bc8894a1caec8e9d8ab70334d18c86633cee8bdc8c0'
CLONE='772c108c414f4a4af8cf5925a77630a407720661d9b108bea4e04b6adead934f'
KEYS={'parent-source','predecessor-package','predecessor-configuration','clone-parent-source',
      'clone-source','clone-package','base-package','native-parser','reconstruction-repository'}
def need(v,message):
    if not v:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s)
    sys.modules[name]=m;s.loader.exec_module(m);return m

def compose(configuration,output):
    need(isinstance(configuration,dict) and set(configuration)==KEYS,'complete explicit clone layer configuration')
    need(isinstance(configuration['predecessor-configuration'],dict),'complete nested seventeen-stage configuration')
    paths={k:Path(v).resolve(strict=True) for k,v in configuration.items() if k!='predecessor-configuration'}
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False);inputs={}
    report=dict(schema='heptatorch.unified-clone-retained.source-admission.v1',status='FAIL_INCOMPLETE_COMPOSITION',
        native_executed=False,Torch_executed=False,runtime_qualified=False,default_runtime_changed=False,
        full_pytorch_rewrite_complete=False,previous_numerical_results_transferred=False,original_failures_preserved=True,
        complete_configuration={**{k:str(v) for k,v in paths.items()},'predecessor-configuration':configuration['predecessor-configuration']})
    def capture(path,expected=None):
        path=Path(path).resolve(strict=True);a=path.stat();need(path.is_file() and not path.is_symlink(),'ordinary complete input')
        raw=path.read_bytes();b=path.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
        need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in fields),'stable whole input: '+str(path))
        pin=identity(raw);need(expected is None or pin==expected,'fixed complete input: '+str(path))
        need(inputs.setdefault(str(path),pin)==pin,'one stable input identity');return raw
    try:
        for p in sorted(HERE.iterdir()):
            if p.is_file():capture(p)
        lock=json.loads(capture(HERE/'source-lock.json'))
        for label in ('predecessor','clone','base'):
            package=paths[label+'-package'];pins=lock['packages'][label]
            need({p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}==set(pins),
                 'complete frozen producer census: '+label)
            for name,pin in pins.items():
                raw=capture(package/name,pin)
                if name.endswith('.py'):ast.parse(raw);compile(raw,str(package/name),'exec')
        parent=capture(paths['parent-source'],lock['parent_source'])
        clone_parent=capture(paths['clone-parent-source'],lock['clone_parent_source'])
        donor=capture(paths['clone-source'],lock['clone_source'])
        need(identity(parent)['sha256']==PARENT and identity(clone_parent)['sha256']==CLONE_PARENT
             and identity(donor)['sha256']==CLONE,'complete exact parent and donor sources')
        predecessor=module(paths['predecessor-package']/'compose.py','unified_clone_original_protocol')
        base=module(paths['base-package']/'compose.py','unified_clone_original_base')
        h=module(paths['base-package']/'source-checker.py','unified_clone_original_checker')
        contract=module(HERE/'contract.py','unified_clone_whole_contract')
        routes=module(paths['predecessor-package']/'routes.py','unified_clone_complete_public_routes')
        rebuilt,prior=predecessor.compose(configuration['predecessor-configuration'],output/'predecessor-reconstruction')
        need(rebuilt==parent and prior['status']=='PASS_COMPLETE_UNIFIED_LOGICAL_RETAINED_PROTOCOL_INVERSES'
             and prior['source_composition_stages']==17 and prior['complete_parent_inverse']
             and prior['complete_logical_donor_projection'] and prior['all_complete_inputs_unchanged'],
             'complete seventeen-stage predecessor actually reconstructed')
        report['predecessor_reconstruction']=prior
        for path,pin in prior['inputs'].items():capture(path,pin)
        capture(output/'predecessor-reconstruction/source-admission.json')
        original=module(paths['clone-package']/'compose.py','unified_clone_original_donor')
        capture(paths['clone-package'].parent/'rankn_strided_autograd_v1/emit.py',lock['clone_dsl'])
        reproduced,clone_proof=original.compose(paths['clone-parent-source'])
        need(reproduced==donor and clone_proof['status']=='PASS_COMPLETE_SOURCE_INVERSE'
             and clone_proof['complete_parent_inverse'] and clone_proof['complete_alias_inverses']
             and clone_proof['changed_parent_functions']==list(contract.WRAPPERS)
             and clone_proof['new_opcodes']==[] and clone_proof['functions']==2622,
             'entire original clone donor emission, composition and inverse actually executed')
        for path,pin in clone_proof['inputs'].items():capture(path,pin)
        report['original_clone_producer']=clone_proof
        (output/'reconstructed-clone2622.hepta').write_bytes(reproduced)
        (output/'original-clone-source-admission.json').write_bytes(encoded(clone_proof))
        before=h.functions(parent);clone=h.functions(donor);source=parent
        for name in contract.WRAPPERS:
            target=contract.mapped(name)
            source=predecessor.once(source,before[target],contract.migrate(clone[name]),'complete clone wrapper: '+name)
        added=clone_proof['added_functions'];source+=b''.join(contract.migrate(clone[n]) for n in added)
        admission=contract.admit(parent,source,clone_parent,donor,added,h,predecessor,prior)
        after=h.functions(source)
        for name in admission['changed_functions']+admission['added_functions']:
            base.check_ssa_and_calls(name,after[name],after,h)
        need(h.external(before)==h.external(after)==h.external(clone),'no new external native dependency')
        vml_configuration=configuration['predecessor-configuration']['predecessor-configuration']
        envelope=module(Path(vml_configuration['predecessor-package'])/'compose.py','unified_clone_original_native_envelope')
        capture(paths['native-parser'],lock['native_parser'])
        parsed,native_preflight=envelope.strict_envelope_preflight(source,paths['native-parser'])
        need(parsed['definitions']==after and parsed['functions']==len(after),'whole original native partition parser agrees')
        for path,pin in native_preflight['fixed_support_inputs'].items():capture(path,pin)
        route_proof=contract.routing(before,after,routes)
        readonly_path=paths['reconstruction-repository']/'tools/current_runtime/rankn_readonly_validation_v1/compose.py'
        readonly=module(readonly_path,'unified_clone_original_readonly');capture(readonly_path)
        old_contract=json.loads(capture(paths['reconstruction-repository']/'tests/common2019_original35_v1/source-contract.json'))
        old_roots=readonly.readonly_closures(after,old_contract,h)
        allowed=old_contract['readonly_closures']['rankn_adview_common_private_base']['opcodes']
        roots=['strided60015_node_valid',*[contract.mapped(n) for n in base.READONLY_HELPERS.values()],
               'rankn_clone_ad_copy_structure']
        projected=readonly.readonly_closures(after,{'readonly_closures':{n:{'opcodes':allowed} for n in roots}},h)
        structural=predecessor.closure(after,['rankn_clone_ad_copy_structure'],h)
        need(set(structural['functions'])=={contract.mapped(n) for n in clone_proof['readonly_structure_dependency_names']},
             'complete original clone structural dependency closure preserved')
        for name in clone_proof['readonly_structure_dependency_names']:
            need(after[contract.mapped(name)]==contract.migrate(clone[name]),
                 'every complete clone structural predicate dependency is exact: '+name)
        negative=[]
        one=admission['added_functions'][0]
        missing=source.replace(after[one],b'',1)
        target=contract.mapped(contract.WRAPPERS[0]);body=after[target]
        literal=re.search(rb'^  \w+:u64 = const\(\) \{"value":\d+\}$',body,re.M)
        need(literal is not None,'complete wrapper has an explicit contract literal for private corruption control')
        replacement=re.sub(rb'\d+(?=\})',lambda m:b'1' if m[0]!=b'1' else b'0',literal[0])
        wrong=predecessor.once(source,body,body.replace(literal[0],replacement,1),'private whole wrapper mutation')
        for label,private in [('missing_complete_clone_helper',missing),('changed_clone_wrapper_predicate',wrong)]:
            error=None
            try:contract.admit(parent,private,clone_parent,donor,added,h,predecessor,prior)
            except ValueError as e:error=str(e)
            need(error is not None,'private incorrect composition rejected: '+label)
            negative.append(dict(name=label,status='PASS_EXPECTED_REJECTION',error=error))
        report.update(admission)
        report.update(status='PASS_COMPLETE_UNIFIED_CLONE_RETAINED_SOURCE_INVERSES',source=identity(source),
            source_sha256=identity(source)['sha256'],source_bytes=len(source),functions=len(after),
            source_composition_stages=18,parent=identity(parent),clone_donor=identity(donor),
            original_clone_donor_producer_actually_reexecuted=True,all_six_wrappers_and_eleven_additions_exact=True,
            all_original_logical_functions_unchanged=True,shared_VML_kernel_unchanged=True,
            retained_opcode=60025,retained_actions=list(range(1,10)),logical_opcode=60024,layout_opcode=60021,
            clone_opcode=60020,new_wire_opcodes=[],no_parameter_guessing=True,
            complete_opcode_partition=route_proof,native_source_preflight=native_preflight,
            original_partition_parser_full_source_admission=True,no_new_externals=True,
            readonly_closures=dict(original=old_roots,additional=projected),
            clone_structural_dependency_closure=structural,private_source_negative_controls=negative,
            original_clone_scope={k:clone_proof[k] for k in ('direct_contiguous_leaf_parent','dtype_ids','ranks',
                'create_graph','native_retained_gradient_copy_and_out_of_place_sum','no_new_descriptor_words')},
            new_same_image_numerical_and_lifecycle_qualification_pending=True)
        (output/'aggregate.hepta').write_bytes(source)
        (output/'opcode-allocation.json').write_bytes(encoded(dict(profile='unified-clone-retained-v1',
            source=identity(source),allocations={k:v['handler'] for k,v in route_proof['candidate']['exact_routes'].items()},
            retained_actions=list(range(1,10)),all_other_u64_opcodes=route_proof['candidate']['all_other_u64_opcodes'])))
        for path,pin in list(inputs.items()):capture(path,pin)
        report['all_complete_inputs_unchanged']=True
    except BaseException as error:
        report.update(status='FAIL_UNIFIED_CLONE_RETAINED_COMPOSITION',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        report['inputs']=inputs;(output/'source-admission.json').write_bytes(encoded(report))
    return source,report

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--configuration',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                         'isolated complete source composition without producer cache writes')
    _,r=compose(json.loads(a.configuration.read_bytes()),a.output)
    print(json.dumps({k:r[k] for k in ('status','source','functions','source_composition_stages','complete_parent_inverse',
        'complete_clone_donor_reconstruction','retained_opcode','logical_opcode','native_executed')},sort_keys=True))
if __name__=='__main__':main()
