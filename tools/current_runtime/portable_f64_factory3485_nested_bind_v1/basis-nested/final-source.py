#!/usr/bin/env python3
"""Complete original factory ancestry, corrected FE source, and rank source.

Every verify invocation belongs in its own isolated process. Original source
readers install permanent audit hooks; this module does not remove those hooks.
"""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import re
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
COMMON_SHA='c35c6604d64b7dba39ce801f806e9ff729179e43d610e8c02353243eb8cfc414'
ORIGINAL_ROLES=('parent_consumer','parent_source_package','parent_prepared','e891_consumer',
                'e891_prepared','e891_module','successor_module','writer_basis')
ADDED_ROLES=('factory_consumer','fe_module','fe_basis','argument_module','argument_controls','compatibility_module','entry_module','noalias_module')


def common():
    path=HERE/'common.py';raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise AssertionError('whole final source common')
    spec=importlib.util.spec_from_file_location('_final3485_complete_source_common',path)
    C=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),C.__dict__)
    return C


def source_paths():return common().source_paths()


def roles(args):return {name:str(getattr(args,name)) for name in ORIGINAL_ROLES+ADDED_ROLES}


def factory_args(C,args):
    return types.SimpleNamespace(**{n:getattr(args,n) for n in ORIGINAL_ROLES},
        output=args.output/'factory-original',expected_parent_report_sha256=args.expected_parent_report_sha256,
        expected_e891_report_sha256=args.expected_e891_report_sha256,expected_inputs_sha256=C.FACTORY_LOCK,
        verify=False,result_output=None)


def checked_roots(K,args):
    out=args.output
    K.need(out.is_absolute() and out.parent.resolve(strict=True)==out.parent,'canonical output parent')
    for name,value in dict(roles(args),consumer_package=str(HERE)).items():
        p=Path(value)
        K.need(p.is_absolute() and p.resolve(strict=True)==p,'canonical complete input '+name)
        K.need(p.is_file() if name=='argument_controls' else p.is_dir(),'actual source role '+name)
        K.need(not out.is_relative_to(p) and not p.is_relative_to(out),'separate source output '+name)


def snapshots(C,K,F,S,args,consumers):
    _,original=F.bootstrap(args.parent_consumer,C.FACTORY_LOCK)
    K.need(K.same(original,consumers['original_factory']),'all six original factory consumers')
    old,parent=S.snapshots(F,K,factory_args(C,args),original)
    return dict(consumers=consumers,original_factory=old,added_source_inputs=C.extra_inputs(K,args)),parent


def copied_inputs(C,K,F,out):
    return dict(added=C.copied_inputs(K,out),original_factory={
        'producer':F.files(K,out/'factory-original/producer','producer',True),
        'writers':F.files(K,out/'factory-original/writer-basis','writers',True)})


def support_module(K):
    L=K.load(HERE/'layers.py','_final3485_support_inverse')
    L.inverse(K,K.read(HERE/'basis-factory-support.py')[0],K.read(HERE/'support.py')[0],
              K.parse_json(K.read(HERE/'support-inverse.json')[0]))
    return K.load(HERE/'support.py','_final3485_complete_original_dense_support')


def partition_command(args,python):
    dense=args.parent_prepared/'source/dense-support/tools/current_runtime/integrated_is_set_to1317_v1'
    return [python,'-I','-S','-B',str(dense/'partition_portable.py'),'--runtime',str(args.output/'generated/aggregate.hepta'),
        '--rng',str(dense/'rng03.hepta'),'--owners',str(dense/'owners.hepta'),
        '--name','f64-autograd-factory3485-noalias-v1','--prefix','hiafactory3485noalias',
        '--output',str(args.output/'generated/partition')]


def plan(C,K,F,S,args,python):
    L=K.load(HERE/'layers.py','_final3485_exact_original_commands')
    old=factory_args(C,args)
    return dict(schema='heptatorch.noalias3485.complete-source-plan.v1',
        original_factory_prepare=dict(source=K.read(args.factory_consumer/'source.py',mode=0o644)[1],
            function='prepare',arguments={k:str(v) if isinstance(v,Path) else v for k,v in vars(old).items()},
            unchanged_original_seven_commands=S.plan(old,python)),
        final_original_cli_commands=L.specifications(C,K,args.output,python),
        partition=partition_command(args,python),cwd=str(args.parent_prepared/'source/repository'),
        python_argv0=python,python_executable=K.read(Path(python).resolve(strict=True))[1])


def original_result(C,K,F,S,args,returned=None):
    out=args.output/'factory-original';raw,row=K.read(out/'report.json',mode=0o644);report=K.parse_json(raw)
    K.need(report['schema']=='heptatorch.portable3485-factory.complete-source-admission.v1'
        and report['status']==F.STATUS and report['profile']==F.PROFILE
        and report['successor_cold_profile']==F.COLD_PROFILE,'original factory admission remains unchanged')
    for name,want in [('source',C.FACTORY),('parent_source',C.PARENT),('base_source',C.BASE)]:
        K.need(K.same(report[name],want),'all original source identities')
    for name,want in [('functions',3485),('units',30),('complete_base_source_input_count',77),
        ('original_direct_source_roles',33),('inherited_admission_callees',193),('complete_factory_source_gates',5),
        ('fixed_factory_producer_files',9),('original_writer_files',4)]:
        K.need(type(report[name]) is int and report[name]==want,'all original populations '+name)
    for name in F.FALSE_FLAGS:K.need(report[name] is False,'original factory source-only qualification')
    for name in ORIGINAL_ROLES:K.need(report[name]==str(getattr(args,name)),'original factory input role '+name)
    K.need(report['consumer_package']==str(args.factory_consumer) and report['consumer_lock_sha256']==C.FACTORY_LOCK
        and report['expected_parent_report_sha256']==args.expected_parent_report_sha256
        and report['expected_e891_report_sha256']==args.expected_e891_report_sha256,'original factory and caller locks')
    K.need(report['all_complete_inputs_and_outputs_unchanged'] is True,'original full source custody')
    if returned is not None:K.need(K.same(report,returned),'entire original prepare return and report')
    return report,row


def cold_recipe(C,K,S,args):
    value=S.cold_recipe(C,K,args)
    value.update(schema='heptatorch.noalias3485.fresh-cold-recipe-not-executed.v1',
        status='PENDING_INDEPENDENT_NOALIAS3485_COLD_CONSUMER_AND_TWO_ACTUAL_BUILDS',
        factory_source=C.FACTORY,fe_source=C.FE)
    return value


def preparation_report(C,args,before,after,copies,factory,factory_row,final,supported,partition,stages):
    return dict(schema=C.SCHEMA,status=C.STATUS,profile=C.PROFILE,successor_cold_profile=C.COLD_PROFILE,
        source=C.SOURCE,fe_source=C.FE,factory_source=C.FACTORY,argument_source=C.ARGUMENT,entry_source=C.ENTRY,parent_source=C.PARENT,base_source=C.BASE,
        functions=3485,units=30,complete_base_source_input_count=77,original_direct_source_roles=33,
        inherited_admission_callees=193,complete_factory_source_gates=5,fixed_factory_producer_files=9,
        original_writer_files=4,complete_final_source_stages=11,complete_final_cli_readbacks_required=10,
        fixed_added_source_files=88,**roles(args),consumer_package=str(HERE),
        consumer_lock_sha256=args.expected_inputs_sha256,expected_parent_report_sha256=args.expected_parent_report_sha256,
        expected_e891_report_sha256=args.expected_e891_report_sha256,inputs_before=before,inputs_after=after,
        copied_inputs=copies,complete_original_factory_result=factory,original_factory_report=factory_row,
        complete_final_layers=final,complete_support=supported,complete_partition=partition,
        source_processes=stages,all_complete_inputs_and_outputs_unchanged=True,
        **{n:False for n in C.FALSE_FLAGS})


def prepare(args):
    C=common();K,F,S,consumers=C.bootstrap(args.parent_consumer,args.factory_consumer,args.expected_inputs_sha256)
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'asserted isolated -I -S -B')
    L=K.load(HERE/'layers.py','_final3485_original_complete_layers');L.interpreter(K)
    checked_roots(K,args);out=args.output
    K.need(not out.exists() and not out.is_symlink(),'fresh final source output')
    before,parent=snapshots(C,K,F,S,args,consumers)
    out.mkdir();C.copy_inputs(K,args,before['added_source_inputs']);L.final_fe(C,K,out,prepare=True)
    L.control_order(C,K,out,prepare=True)
    commands=plan(C,K,F,S,args,sys.executable);K.save(out/'plan.json',commands)
    returned=S.prepare(factory_args(C,args))
    factory,factory_row=original_result(C,K,F,S,args,returned)
    stages=L.run(C,K,F,out,args.parent_prepared/'source/repository')
    final=L.complete(C,K,out,factory)
    (out/'generated').mkdir()
    K.save(out/'generated/aggregate.hepta',K.read(out/'source-output/aggregate.hepta',C.SOURCE,0o644)[0])
    K.save(out/'generated/parent-e891.hepta',K.read(args.e891_prepared/'generated/aggregate.hepta',C.PARENT,0o644)[0])
    support=support_module(K);support.prepare(K,args.parent_prepared,out/'support-producer')
    supported=support.verify(K,args.parent_prepared,out/'support-producer',
        args.parent_prepared/'generated/aggregate.hepta',out/'generated/aggregate.hepta')
    K.save(out/'support-result.json',supported)
    stages['partition']=F.stage(K,commands['partition'],args.parent_prepared/'source/repository',out/'processes/partition')
    partition=support.partition(K,args.parent_prepared,out/'generated/partition',supported,out/'generated/aggregate.hepta')
    K.save(out/'partition-binding.json',partition);K.save(out/'unexecuted-cold-recipe.json',cold_recipe(C,K,S,args))
    _,_,_,ending_consumers=C.bootstrap(args.parent_consumer,args.factory_consumer,args.expected_inputs_sha256)
    after,ending_parent=snapshots(C,K,F,S,args,ending_consumers)
    K.need(K.same(before,after) and K.same(parent,ending_parent),'all original and added physical source inputs unchanged')
    end_factory,end_row=original_result(C,K,F,S,args)
    K.need(K.same(factory,end_factory) and K.same(factory_row,end_row),'entire original factory report unchanged')
    report=preparation_report(C,args,before,after,copied_inputs(C,K,F,out),factory,factory_row,final,supported,partition,stages)
    report['output_census_before_report']=K.census(out);K.save(out/'report.json',report)
    return report


def verify(args):
    C=common();K,F,S,consumers=C.bootstrap(args.parent_consumer,args.factory_consumer,args.expected_inputs_sha256)
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated final source readback')
    L=K.load(HERE/'layers.py','_final3485_complete_final_readback');L.interpreter(K);checked_roots(K,args)
    out=args.output;before=K.census(out);raw,row=K.read(out/'report.json',mode=0o644)
    K.need(type(args.expected_report_sha256) is str and K.pin(raw)['sha256']==args.expected_report_sha256,
           'caller fixed complete final source report')
    report=K.parse_json(raw)
    K.need(report['schema']==C.SCHEMA and report['status']==C.STATUS and report['profile']==C.PROFILE
        and report['successor_cold_profile']==C.COLD_PROFILE,'independent final source admission profile')
    for name,want in [('source',C.SOURCE),('argument_source',C.ARGUMENT),('entry_source',C.ENTRY),('fe_source',C.FE),('factory_source',C.FACTORY),('parent_source',C.PARENT),('base_source',C.BASE)]:
        K.need(K.same(report[name],want),'every complete actual source identity '+name)
    for name,want in [('functions',3485),('units',30),('complete_base_source_input_count',77),
        ('original_direct_source_roles',33),('inherited_admission_callees',193),('complete_factory_source_gates',5),
        ('fixed_factory_producer_files',9),('original_writer_files',4),('complete_final_source_stages',11),
        ('complete_final_cli_readbacks_required',10),('fixed_added_source_files',88)]:
        K.need(type(report[name]) is int and report[name]==want,'complete source population '+name)
    for name in C.FALSE_FLAGS:K.need(report[name] is False,'source-only qualification '+name)
    for name,value in roles(args).items():K.need(report[name]==value,'all actual source role paths '+name)
    K.need(report['consumer_package']==str(HERE) and report['consumer_lock_sha256']==args.expected_inputs_sha256
        and report['expected_parent_report_sha256']==args.expected_parent_report_sha256
        and report['expected_e891_report_sha256']==args.expected_e891_report_sha256,'all caller source locks')
    K.need(report['all_complete_inputs_and_outputs_unchanged'] is True,'complete original source custody')
    K.need(set(before)==set(report['output_census_before_report'])|{'report.json'}
        and K.same({n:r for n,r in before.items() if n!='report.json'},report['output_census_before_report']),
        'entire output population, complete bytes, mode and physical identities')
    current,parent=snapshots(C,K,F,S,args,consumers)
    K.need(K.same(current,report['inputs_before']) and K.same(current,report['inputs_after']),
        'all complete original77,193 and added source inputs')
    copies=copied_inputs(C,K,F,out);K.need(K.same(copies,report['copied_inputs']),'all original source copies')
    saved_plan=K.parse_json(K.read(out/'plan.json')[0]);python=saved_plan['python_argv0']
    K.need(sys.executable==python and Path(python).resolve(strict=True)==Path(saved_plan['python_executable']['path']),
           'same original Python and actual executable alias')
    expected=plan(C,K,F,S,args,python)
    K.need(K.same(saved_plan,expected),'complete original command plan and Python physical identity')
    runner=L.supervisor(K);specs=expected['final_original_cli_commands'];cwd=args.parent_prepared/'source/repository'
    K.need(set(report['source_processes'])==set(specs)|{'partition'},'all twelve final source processes')
    receipts={name:runner.read_stage(K,out/'processes'/name,spec['argv'],cwd,report['source_processes'][name])
              for name,spec in specs.items()}
    receipts['partition']=F.read_stage(K,out/'processes/partition',expected['partition'],cwd,report['source_processes']['partition'])
    factory,factory_row=original_result(C,K,F,S,args)
    K.need(K.same(factory,report['complete_original_factory_result']) and K.same(factory_row,report['original_factory_report']),
           'every complete original factory result field and original physical report')
    # FE controls legitimately use a temporary directory. Replay those original
    # CLIs before the historical source reader installs its permanent audit hook.
    replayed=L.replay(C,K,out,python)
    final=L.complete(C,K,out,factory)
    K.need(K.same(final,report['complete_final_layers']),'all ten final original reports reproduced in full')
    K.need(K.read(out/'generated/aggregate.hepta',C.SOURCE,0o644)[0]==K.read(out/'source-output/aggregate.hepta',C.SOURCE,0o644)[0],
           'actual final source is the complete partition source')
    K.need(K.read(out/'generated/parent-e891.hepta',C.PARENT,0o644)[0]==K.read(args.e891_prepared/'generated/aggregate.hepta',C.PARENT,0o644)[0],
           'whole original e891 source retained')
    support=support_module(K)
    supported=support.verify(K,args.parent_prepared,out/'support-producer',args.parent_prepared/'generated/aggregate.hepta',out/'generated/aggregate.hepta')
    K.need(K.same(supported,report['complete_support']) and K.same(supported,K.parse_json(K.read(out/'support-result.json')[0])),
           'complete original and final dense support proofs')
    partition=support.partition(K,args.parent_prepared,out/'generated/partition',supported,out/'generated/aggregate.hepta')
    K.need(K.same(partition,report['complete_partition']) and K.same(partition,K.parse_json(K.read(out/'partition-binding.json')[0])),
           'all thirty original dense units and complete manifest')
    K.need(K.same(cold_recipe(C,K,S,args),K.parse_json(K.read(out/'unexecuted-cold-recipe.json')[0])),
           'all original unchanged cold budgets and no qualification transfer')
    old_replay=S.verify(factory_args(C,args))
    K.need(old_replay['status']=='PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY'
        and old_replay['all_original_fields_and_physical_identities_equal'] is True
        and K.same(old_replay['complete_original_result'],factory),'entire original factory and e891 independent replay')
    K.need(len(old_replay['all_five_original_cli_readbacks'])==5,'all five original factory CLI replays retained')
    _,_,_,ending_consumers=C.bootstrap(args.parent_consumer,args.factory_consumer,args.expected_inputs_sha256)
    ending,end_parent=snapshots(C,K,F,S,args,ending_consumers)
    K.need(K.same(current,ending) and K.same(parent,end_parent) and K.same(copies,copied_inputs(C,K,F,out))
        and K.same(before,K.census(out)),'all final source inputs and outputs unchanged after complete replay')
    return dict(schema='heptatorch.noalias3485.complete-source-replay.v1',status=C.VERIFY_STATUS,profile=C.PROFILE,
        source=C.SOURCE,parent_source=C.PARENT,base_source=C.BASE,factory_source=C.FACTORY,fe_source=C.FE,argument_source=C.ARGUMENT,entry_source=C.ENTRY,
        complete_original_result=report,complete_original_factory_replay=old_replay,
        all_final_source_cli_readbacks=replayed,complete_source_processes=receipts,entire_source_census=before,
        all_original_fields_and_physical_identities_equal=True,**{n:False for n in C.FALSE_FLAGS})


def arguments():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ORIGINAL_ROLES+ADDED_ROLES+('output',):p.add_argument('--'+name.replace('_','-'),type=Path,required=True)
    for name in ('expected-parent-report-sha256','expected-e891-report-sha256','expected-inputs-sha256'):
        p.add_argument('--'+name,required=True)
    p.add_argument('--expected-report-sha256');p.add_argument('--verify',action='store_true');p.add_argument('--result-output',type=Path)
    return p.parse_args()


def main():
    args=arguments();C=common();K,_,_,_=C.bootstrap(args.parent_consumer,args.factory_consumer,args.expected_inputs_sha256)
    for value in (args.expected_parent_report_sha256,args.expected_e891_report_sha256,args.expected_inputs_sha256):
        K.need(type(value) is str and re.fullmatch('[0-9a-f]{64}',value) is not None,'complete caller digest')
    if args.verify:
        K.need(args.expected_report_sha256 is not None and re.fullmatch('[0-9a-f]{64}',args.expected_report_sha256) is not None,
               'caller-fixed final report digest')
        p=args.result_output
        K.need(p is not None and p.is_absolute() and p.parent.resolve(strict=True)==p.parent
            and not p.is_relative_to(args.output) and not p.exists() and not p.is_symlink(),'fresh independent verification output')
        result=verify(args);K.save(p,result)
    else:
        K.need(args.result_output is None and args.expected_report_sha256 is None,'fixed preparation output only')
        try:result=prepare(args)
        except BaseException:
            if args.output.is_dir() and not (args.output/'report.json').exists() and not (args.output/'failure.json').exists():
                K.save(args.output/'failure.json',dict(status='FAIL_COMPLETE_NOALIAS3485_SOURCE_PREPARATION',
                    traceback=traceback.format_exc(),native_or_Torch_executed=False))
            raise
    print(result['status'],flush=True)


if __name__=='__main__':main()
