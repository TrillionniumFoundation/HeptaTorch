#!/usr/bin/env python3
"""Finite source/custody controls. Synthetic reports never grant build status."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m
    exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('consumer','original_builder','original_a7_consumer','output'):ap.add_argument('--'+n.replace('_','-'),type=Path,required=True)
    a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert a.output.is_absolute() and not a.output.exists();a.output.mkdir()
    K=load(a.consumer/'custody.py','_controls_k');D=load(a.consumer/'derivation.py','_controls_d')
    B=load(a.consumer/'build.py','_controls_b');R=load(a.consumer/'binding.py','_controls_r')
    before=K.census(a.consumer);old=K.census(a.original_a7_consumer);builder=K.read(a.original_builder,D.ORIGINAL_BUILDER,0o644)
    lock=K.pin(K.read(a.consumer/'inputs.json')[0])['sha256'];cases=[]
    def accept(label,fn):
        result=fn();cases.append(dict(name=label,kind='positive',accepted=True));return result
    def reject(label,fn):
        try:fn()
        except (AssertionError,FileNotFoundError,KeyError,ValueError) as e:
            cases.append(dict(name=label,kind='negative',rejected=True,error_type=type(e).__name__,error=str(e)));return
        raise AssertionError('negative control accepted: '+label)
    accept('complete15-consumer-bootstrap',lambda:K.bootstrap(a.consumer,lock))
    ancestry=accept('complete-current-and-all-original-producer-inverses',lambda:D.verify_outer(K,a.consumer))
    derived,backend=accept('original16789-full-backend-derivation',lambda:D.derive_backend(builder[0],K.read(a.original_a7_consumer/'builder_adapter.py',D.PREVIOUS_ADAPTER,0o644)[0]))
    reader,artifact=accept('complete-original-artifact-reader-without-source-replay',lambda:R.original_reader(K,a.original_a7_consumer,lock))
    assert artifact==D.derive_artifact_reader(K.read(a.original_a7_consumer/'binding.py',D.PREVIOUS_BINDING,0o644)[0])[1]
    assert backend['unchanged_complete_original_helpers']==['need','parent_binding','pin','run','same','save']
    accept('unchanged-six-original-builder-helpers',lambda:K.need(all(D.basis().basis().definitions(builder[0])[n]==D.basis().basis().definitions(derived)[n] for n in backend['unchanged_complete_original_helpers']),'all original helpers'))
    profile='SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_ORDERED_CONTROLS_SOURCE_ONLY'
    value=dict(schema='heptatorch.final3485.complete-source-replay.v2',status='PASS_COMPLETE_FINAL3485_SOURCE_REPLAY_ONLY',profile=profile,
        source=K.SOURCE,fe_source=K.FE_SOURCE,factory_source=K.FACTORY_SOURCE,parent_source=K.E891_SOURCE,base_source=K.PARENT_SOURCE,
        all_original_fields_and_physical_identities_equal=True,complete_original_result={'synthetic':'final-report'},
        complete_original_factory_replay=dict(status='PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY',all_original_fields_and_physical_identities_equal=True,
            complete_original_result={'synthetic':'factory-report'},all_five_original_cli_readbacks={n:{'synthetic':True} for n in ('source','writer-routes','source-relations','writer-controls','dispatch-domain')}),
        all_final_source_cli_readbacks=dict(original_cli_readbacks={n:{'synthetic':True} for n in ('fe-source','fe-relations','fe-domain','fe-controls','argument-source','argument-controls','final-fe-domain')},complete_version_inverse={'status':'PASS_COMPLETE_ARGUMENT_VERSION_DERIVATION_REPLAY_ONLY'}))
    false=('compiler_executed','native_application_executed','Torch_executed','historical_parent_binding_executed','historical_qualification_transferred','runtime_qualified','full_argument_domain_qualification','full_pytorch_rewrite_complete')
    value.update({n:False for n in false})
    context={'successor_report':value['complete_original_result'],'complete_original_factory_report':value['complete_original_factory_replay']['complete_original_result']}
    accept('explicit-synthetic-report-interface-no-source-qualification',lambda:B.source_check(K,context,value))
    def changed(field,replacement):
        v=copy.deepcopy(value);v[field]=replacement;return lambda:B.source_check(K,context,v)
    for field in ('schema','status','profile'):reject('wrong-final-'+field,changed(field,'OLD_PROFILE_OR_STATUS'))
    for field in ('source','fe_source','factory_source','parent_source','base_source'):reject('wrong-complete-'+field,changed(field,dict(bytes=1,sha256='0'*64)))
    for field in false:reject('nonfalse-qualification-'+field,changed(field,0))
    reject('false-complete-physical-custody',changed('all_original_fields_and_physical_identities_equal',False))
    reject('partial-complete-final-report',changed('complete_original_result',{}))
    for name in value['complete_original_factory_replay']['all_five_original_cli_readbacks']:
        v=copy.deepcopy(value);v['complete_original_factory_replay']['all_five_original_cli_readbacks'].pop(name)
        reject('missing-original-factory-cli-'+name,lambda v=v:B.source_check(K,context,v))
    for name in value['all_final_source_cli_readbacks']['original_cli_readbacks']:
        v=copy.deepcopy(value);v['all_final_source_cli_readbacks']['original_cli_readbacks'].pop(name)
        reject('missing-final-original-cli-'+name,lambda v=v:B.source_check(K,context,v))
    v=copy.deepcopy(value);v['all_final_source_cli_readbacks']['complete_version_inverse']['status']='NOT_REPLAYED'
    reject('version-rewrite-without-full-replay',lambda:B.source_check(K,context,v))
    v=copy.deepcopy(value);v['complete_original_factory_replay']['complete_original_result']={}
    reject('partial-factory-ancestor-report',lambda:B.source_check(K,context,v))
    reject('wrong-whole-cold-lock',lambda:K.bootstrap(a.consumer,'0'*64))
    reject('previous-final-source-profile',changed('profile','SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_SOURCE_ONLY'))
    reject('previous-final-cold-lock',lambda:K.bootstrap(a.consumer,'1e55a8f510f6f09f2124fb134075b34c49f082549c459a832ef4f70cd2200d0c'))
    reject('changed-original-builder',lambda:D.derive_backend(builder[0]+b'\n',K.read(a.original_a7_consumer/'builder_adapter.py')[0]))
    reject('changed-original-artifact-reader',lambda:D.derive_artifact_reader(K.read(a.original_a7_consumer/'binding.py')[0]+b'\n'))
    reject('changed-original-custody',lambda:D.derive_custody(K.read(a.original_a7_consumer/'custody.py')[0]+b'\n'))
    accept('unchanged21GiB-initial-admission',lambda:K.need(B.disk_result(21*(1<<30),True)['passed'] is True,'21GiB accepted'))
    accept('unchanged20GiB-ending-admission',lambda:K.need(B.disk_result(20*(1<<30),False)['passed'] is True,'20GiB accepted'))
    reject('initial-floor-one-byte-short',lambda:K.need(B.disk_result(21*(1<<30)-1,True)['passed'],'initial floor'))
    reject('ending-floor-one-byte-short',lambda:K.need(B.disk_result(20*(1<<30)-1,False)['passed'],'ending floor'))
    reject('bool-disk-bytes',lambda:B.disk_result(True,True))
    receipt=dict(schema='heptatorch.e891.cold-creation-mode-receipt.v1',requested_umask=0o022,inherited_umask=0o077,mask_before_restore=0o022,observed_restored_umask=0o077,original_argv_restored=True,backend_returned_normally=True)
    accept('complete-original-creation-receipt',lambda:R.check_creation_receipt(K,receipt))
    for field in ('requested_umask','mask_before_restore','observed_restored_umask'):
        row=dict(receipt);row[field]=0
        reject('changed-original-creation-'+field,lambda row=row:R.check_creation_receipt(K,row))
    p=a.output/'physical.txt';K.save(p,b'complete original source custody\n')
    accept('whole-single-link-mode644-input',lambda:K.read(p,mode=0o644))
    p.chmod(0o600);reject('unchanged-mode644-refuses-mode600',lambda:K.read(p,mode=0o644));p.chmod(0o644)
    link=a.output/'linked.txt';os.link(p,link);reject('shared-inode-refusal',lambda:K.read(p));link.unlink()
    link.symlink_to(p);reject('symlink-refusal',lambda:K.read(link));link.unlink()
    row=K.read(p)[1];p.write_bytes(b'changed source\n');reject('complete-sha-mismatch',lambda:K.read(p,row))
    fake_paths={n:str(a.output/n) for n in ('parent_consumer','source_package','prepared','successor_consumer','successor_prepared','successor_module','e891_consumer','e891_prepared','e891_module','writer_basis','factory_consumer','fe_module','fe_basis','argument_module','argument_controls','compatibility_module')}
    command_context=dict(paths=fake_paths,parent_report_sha256='1'*64,e891_report_sha256='2'*64,successor_report_sha256='3'*64)
    argv=B.source_command(command_context,sys.executable,a.output/'source-child-result.json')
    accept('complete-isolated-source-cli-19-roles-and-locks',lambda:K.need(argv[:4]==[sys.executable,'-I','-S','-B'] and len(argv)==46 and argv.count('--verify')==1 and argv[argv.index('--expected-report-sha256')+1]=='3'*64 and argv[argv.index('--expected-inputs-sha256')+1]==K.SUCCESSOR_SOURCE_LOCK,'complete CLI'))
    # The caller used only artifact-reader construction above. No source replay
    # function, compiler, subprocess or numerical oracle was invoked.
    K.need(K.same(before,K.census(a.consumer)) and K.same(old,K.census(a.original_a7_consumer)) and K.same(builder[1],K.read(a.original_builder)[1]),'all complete source inputs unchanged')
    report=dict(schema='heptatorch.final3485.cold-source-controls.v1',status='PASS_COMPLETE_COLD_SOURCE_INVERSES_AND_FINITE_CONTROLS_ONLY',positive_controls=sum(c['kind']=='positive' for c in cases),negative_controls=sum(c['kind']=='negative' for c in cases),cases=cases,complete_backend_inverse=backend,complete_artifact_reader_inverse=artifact,complete_outer_inverse=ancestry,actual_source_inputs=before,original_a7_inputs=old,original_builder=builder[1],all_inputs_unchanged=True,complete_source_admission_executed=False,synthetic_reports_explicitly_not_source_qualification=True,compiler_executed=False,native_application_executed=False,Torch_executed=False)
    K.save(a.output/'report.json',report);print(json.dumps({'status':report['status'],'positive_controls':report['positive_controls'],'negative_controls':report['negative_controls'],'report':K.pin(K.read(a.output/'report.json')[0])},sort_keys=True))

if __name__=='__main__':main()
