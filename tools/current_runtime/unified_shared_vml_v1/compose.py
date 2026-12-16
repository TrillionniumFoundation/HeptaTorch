#!/usr/bin/env python3
"""Project the complete public shared VML donor after the frozen native envelope."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
NAME='f64ad_precise_tanh_word'
PARENT='46ec791293fafe7e96aa8bc8894a1caec8e9d8ab70334d18c86633cee8bdc8c0'
DONOR_PARENT='ca7535e6fd73852217afca625a49c5dba183f2ddee771592d436b41eccb2f33f'
DONOR='13697c1c0314010b4b54f5db1616b3bc882e15026032212b662d6f61b31d0cbc'
KEYS={'parent-source','predecessor-package','predecessor-configuration',
      'donor-parent-source','donor-source','donor-package','projection-package',
      'base-package','native-parser','reconstruction-repository'}

def need(value,message):
    if not value:raise ValueError(message)

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result;spec.loader.exec_module(result)
    return result

def compose(configuration,output):
    need(isinstance(configuration,dict) and set(configuration)==KEYS,'complete explicit VML configuration')
    need(isinstance(configuration['predecessor-configuration'],dict),'complete nested fifteen-stage configuration')
    paths={key:Path(value).resolve(strict=True) for key,value in configuration.items() if key!='predecessor-configuration'}
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False)
    inputs={}
    report=dict(schema='heptatorch.unified-shared-vml.source-admission.v1',status='FAIL_INCOMPLETE_SOURCE_ONLY_COMPOSITION',
        native_executed=False,Torch_executed=False,native_qualified=False,numerical_qualification_transferred=False,
        default_runtime_changed=False,full_pytorch_rewrite_complete=False,original_failures_preserved=True,
        logical_binary2544_included=False,logical60024_retained60024_conflict_requires_successor=True,
        complete_configuration={**{key:str(value) for key,value in paths.items()},
                                'predecessor-configuration':configuration['predecessor-configuration']})
    def capture(path,expected=None):
        path=Path(path).resolve(strict=True);before=path.stat()
        need(path.is_file() and not path.is_symlink(),'ordinary whole input')
        raw=path.read_bytes();after=path.stat();fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
        need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),'whole stable input: '+str(path))
        pin=identity(raw);need(expected is None or pin==expected,'complete fixed input: '+str(path))
        need(inputs.setdefault(str(path),pin)==pin,'repeated whole input agrees')
        return raw
    try:
        for p in sorted(HERE.iterdir()):
            if p.is_file():capture(p)
        lock=json.loads(capture(HERE/'source-lock.json'))
        for label in ('predecessor','donor','projection','base'):
            package=paths[label+'-package'];pins=lock['packages'][label]
            actual={p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}
            need(actual==set(pins),'complete frozen producer package: '+label)
            for name,pin in pins.items():
                raw=capture(package/name,pin)
                if name.endswith('.py'):ast.parse(raw);compile(raw,str(package/name),'exec')
        parent=capture(paths['parent-source'],lock['parent_source'])
        donor_parent=capture(paths['donor-parent-source'],lock['donor_parent_source'])
        donor=capture(paths['donor-source'],lock['donor_source'])
        need(identity(parent)['sha256']==PARENT and identity(donor_parent)['sha256']==DONOR_PARENT
             and identity(donor)['sha256']==DONOR,'all exact complete source identities')
        predecessor=module(paths['predecessor-package']/'compose.py','unified_vml_original_envelope')
        projection=module(paths['projection-package']/'compose.py','unified_vml_original_projection')
        base=module(paths['base-package']/'compose.py','unified_vml_original_base')
        h=module(paths['base-package']/'source-checker.py','unified_vml_original_checker')
        rebuilt,prior=predecessor.compose(configuration['predecessor-configuration'],output/'predecessor-reconstruction')
        need(rebuilt==parent and prior['status']=='PASS_COMPLETE_UNIFIED_NATIVE_ENVELOPE_SOURCE_INVERSE'
             and prior['source_composition_stages']==15 and prior['complete_parent_inverse']
             and prior['all_complete_inputs_unchanged'],'entire fifteen-stage predecessor actually reconstructed')
        report['predecessor_reconstruction']=prior
        for path,pin in prior['inputs'].items():capture(path,pin)
        capture(output/'predecessor-reconstruction/source-admission.json')
        reproduced,kernels,original=projection.original_compose(paths['donor-package'],'shared_vml',paths['donor-parent-source'])
        need(reproduced==donor and original['status']=='PASS_COMPLETE_SOURCE_INVERSE'
             and original['complete_parent_inverse'] and original['changed_functions']==[NAME]
             and not original['added_functions'] and not original['removed_functions'],
             'entire frozen public VML donor producer and parent inverse executed')
        for path,pin in original['inputs'].items():capture(path,pin)
        report['original_donor_producer']=original
        (output/'original-vml-source-admission.json').write_bytes(encoded(original))
        (output/'reconstructed-vml2475.hepta').write_bytes(reproduced)
        before,old,new=h.functions(parent),h.functions(donor_parent),h.functions(donor)
        need((len(before),len(old),len(new))==(2611,2475,2475),'complete frozen populations')
        need(before[NAME]==old[NAME] and new[NAME]==kernels,'whole selected original and replacement kernel')
        need(identity(before[NAME])==original['original_kernel'] and identity(new[NAME])==original['shared_kernel'],
             'whole selected kernel identities')
        need(original['edits']==[dict(name=NAME,before=before[NAME].decode(),after=new[NAME].decode(),occurrences=1)],
             'complete original public kernel substitution')
        source=projection.once(parent,before[NAME],new[NAME],'complete shared public kernel replacement')
        inverse=projection.once(source,new[NAME],before[NAME],'entire unified envelope parent inverse')
        need(inverse==parent,'every parent byte recovered, including complete source envelope')
        after=h.functions(source);need(list(before)==list(after),'complete function order unchanged')
        changed=[name for name in before if before[name]!=after[name]]
        need(changed==[NAME],'only one complete shared kernel changes')
        base.check_ssa_and_calls(NAME,after[NAME],after,h)
        capture(paths['native-parser'],lock['native_parser'])
        parsed,envelope=predecessor.strict_envelope_preflight(source,paths['native-parser'])
        need(parsed['definitions']==after and parsed['functions']==2611,'full original native parser and whole functions agree')
        for path,pin in envelope['fixed_support_inputs'].items():capture(path,pin)
        need(h.external(before)==h.external(after)==h.external(new),'no new external dependency')
        need(base.router_census(before)==base.router_census(after),'complete original command routes unchanged')
        roots=(NAME,'trans64_2448_tanh','f64ad_compute','f64ad_vjp_word')
        closure=projection.scalar_closure(after,roots,h)
        need(closure==projection.scalar_closure(new,roots,h),'whole donor scalar dependency closure')
        for name in closure:need(after[name]==new[name],'whole donor dependency: '+name)
        donor_projection=projection.project_complete2475(donor,source,h)
        need(donor_projection['complete_source_projection'] and donor_projection['source']==identity(donor),
             'every complete donor function recovered from actual candidate functions')
        readonly_path=paths['reconstruction-repository']/'tools/current_runtime/rankn_readonly_validation_v1/compose.py'
        readonly=module(readonly_path,'unified_vml_original_readonly');capture(readonly_path)
        contract=json.loads(capture(paths['reconstruction-repository']/'tests/common2019_original35_v1/source-contract.json'))
        old_closures=readonly.readonly_closures(after,contract,h)
        allowed=contract['readonly_closures']['rankn_adview_common_private_base']['opcodes']
        extra=readonly.readonly_closures(after,{'readonly_closures':{
            name:{'opcodes':allowed} for name in ('strided60015_node_valid',*base.READONLY_HELPERS.values())}},h)
        need(prior['readonly_closures']==dict(original=old_closures,additional=extra),'all old and projected readonly closures unchanged')
        preserved=('tensor_row_release','gradient_assign','backward_execute','strided60015_node_valid',
                   'dtype_original_graph_node_release','u1542_rankn_adview_or_original_descriptor_valid','command',
                   'trans64_2448_tanh','trans64_2448_sigmoid','f64ad_compute','f64ad_vjp_word')
        for name in preserved:need(after[name]==before[name],'whole lifecycle, protocol or dispatch preserved: '+name)
        report.update(status='PASS_COMPLETE_UNIFIED_SHARED_VML_SOURCE_INVERSES',source=identity(source),
            source_sha256=identity(source)['sha256'],source_bytes=len(source),parent=identity(parent),functions=len(after),
            source_composition_stages=16,complete_parent_inverse=True,whole_parent_inverse=identity(inverse),
            complete_donor_projection=True,donor=identity(donor),donor_projection=donor_projection,
            changed_functions=changed,added_functions=[],removed_functions=[],unchanged_parent_functions=len(before)-1,
            native_source_preflight=envelope,original_parser_full_new_source_admission=True,no_new_externals=True,
            original_public_donor_producer_actually_reexecuted=True,scalar_dependency_closure=closure,
            readonly_closures=dict(original=old_closures,additional=extra),
            lifecycle_and_protocol_functions_unchanged=list(preserved),retained_opcode=60024,layout_opcode=60021,
            AD_and_noAD_reach_same_complete_kernel=True,new_same_image_numerical_and_lifecycle_gates_pending=True)
        (output/'aggregate.hepta').write_bytes(source)
        for path,pin in list(inputs.items()):capture(path,pin)
        report['all_complete_inputs_unchanged']=True
    except BaseException as error:
        report.update(status='FAIL_UNIFIED_SHARED_VML_SOURCE_INVERSES',
                      error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        report['inputs']=inputs;(output/'source-admission.json').write_bytes(encoded(report))
    return source,report

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--configuration',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                         'isolated complete source composition, assertions on, no producer cache writes')
    _,r=compose(json.loads(a.configuration.read_bytes()),a.output)
    print(json.dumps({k:r[k] for k in ('status','source','functions','source_composition_stages','complete_parent_inverse',
                                    'complete_donor_projection','native_executed')},sort_keys=True))
if __name__=='__main__':main()
