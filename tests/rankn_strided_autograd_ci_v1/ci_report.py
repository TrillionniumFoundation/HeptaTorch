#!/usr/bin/env python3
"""Join fresh2088 actual references, both cold2394 builds and every original raw gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
POPULATION='0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a'
SOURCE='896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3'
NATIVE='7e9295ced3f48f46d6d7dcb6c18749dbc0b2904c9063403fac5d919aa3329b4c'
COUNTS=dict(cases=2088,forward_success=2088,backward_success=8352,gradient_clear=2088,
            prefix_rollbacks=12528,stale_refusals=10440,actual_mismatches=0)


def need(ok,message):
    if not ok:raise ValueError(message)


def identity(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode),'ordinary complete file: '+str(path))
    digest=hashlib.sha256();count=0
    with path.open('rb') as stream:
        while block:=stream.read(1<<20):digest.update(block);count+=len(block)
    after=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(count==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),
         'stable entire file: '+str(path))
    return dict(bytes=count,sha256=digest.hexdigest())


def load(path,name):
    before=identity(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(identity(path)==before,'whole imported source remained unchanged')
    return module


def inventory(root):
    root=Path(root).resolve(strict=True);result={}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(),'no symlink in complete raw evidence')
        if path.is_file():result[path.relative_to(root).as_posix()]=identity(path)
        else:need(path.is_dir(),'only regular files and directories in complete evidence')
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('application','evidence','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated assertion-enabled joint reader')
    application=args.application.resolve(strict=True);evidence=args.evidence.resolve(strict=True)
    inputs={};raw_trees={}

    def bind(path,expected=None):
        path=Path(path).resolve(strict=True);value=identity(path)
        if expected is not None:
            need(all(value[k]==expected[k] for k in ('bytes','sha256')),'whole bound original: '+str(path))
        need(inputs.setdefault(str(path),value)==value,'stable repeated complete input')
        return value

    def read(path):
        bind(path);return json.loads(Path(path).read_bytes())

    def raw_tree(path,expected):
        path=Path(path).resolve(strict=True);actual=inventory(path)
        need(actual==expected,'every complete original raw file and exact file census: '+str(path))
        raw_trees[str(path)]=actual
        return actual

    top=read(application/'report.json');runtime=application/'native-first/heptatorch'
    need(top['status']=='PASS_STRIDED_AUTOGRAD_PAIRED_COLD_BUILD_ONLY'
         and top['functions']==2394 and top['source']['sha256']==SOURCE and top['native_sha256']==NATIVE
         and top['parent_mode']=='reconstructed_and_cold_built_2350'
         and top['complete_products_identical'] is True and top['all_inputs_unchanged'] is True
         and top['complete_parent_inverse'] is True,'complete default historical parent and exact paired2394 image')
    execution=load(ROOT/'tests/rankn_strided_autograd_resources_v3/run.py','ci_exact_resource_execution')
    native=execution.native
    config=argparse.Namespace(source_sha256=SOURCE,native_sha256=NATIVE)
    execution.admission.configure(config)
    resource_build=execution.admission.bind(runtime,application/'report.json')
    build={key:resource_build[key] for key in
        ('functions','source_sha256','native_sha256','paired_build_report','complete_build_proof')}
    final=read(evidence/'strided-build-after.json')
    need(final==build['complete_build_proof'] and final['parent_mode']=='reconstructed_and_cold_built_2350'
         and final['status']=='PASS_COMPLETE_STRIDED_AUTOGRAD_BUILD_RECORD_RECHECK'
         and final['counts']==dict(native_products=272,native_processes=88,coordinator_processes=5)
         and final['parent_result'] is not None,'same freshly regenerated entire default ancestor and paired product proof')
    need(final['complete_files_rechecked']==len(final['inputs'])
         and final['complete_reports_rechecked']==len(final['reports'])
         and set(final['reports'])<=set(final['inputs']),'complete dynamic build input and report census')
    for path,pin in final['inputs'].items():bind(path,pin)
    for path,pin in final['reports'].items():need(final['inputs'][path]==pin,'each original build report fully bound')
    for label in ('native-first','native-second'):
        cold=read(application/label/'build.json')
        need(cold['units_planned']==len(cold['units'])==43 and len(cold['processes'])==44,
             'all43 cold translation units and the actual linker process')
    bind(runtime,dict(bytes=identity(runtime)['bytes'],sha256=NATIVE))
    bind(application/'native-first/runtime.hepta',top['source'])

    recipes=native.cases.cases();rows,reference=native.reader.read(evidence/'strided-reference',recipes)
    need(len(recipes)==len(rows)==2088 and native.cases.digest(recipes)==POPULATION
         and reference['population_sha256']==POPULATION
         and reference['counts']==dict(success=2088,error=0,backward_success=8352,backward_error=0),
         'entire fixed population and all literal actual backward outcomes')
    need(read(evidence/'strided-reference-read.json')==reference,'complete original actual reference reader reproduced')
    custody=read(evidence/'reference-custody.json')
    custody_module=load(HERE/'reference_custody.py','ci_complete_reference_custody')
    need(custody['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_STRIDED_AD2088_REFERENCE'
         and custody['source_derivation']==custody_module.derive()[1]
         and custody['reference']==reference and custody['population_sha256']==POPULATION
         and custody['cases']==2088 and custody['counts']==reference['counts']
         and custody['autograd']==dict(backward_calls=8352,gradient_clear_calls=2088,direct_view_constructions=2088)
         and custody['all_complete_inputs_unchanged'] is True
         and custody['native_strided_autograd_qualified'] is False,
         'same fresh actual reference, all15 complete custody inverse edits and bounded observation scope')
    need(custody['complete_files_bound']==len(custody['inputs']),'complete private custody input census')
    for path,pin in custody['inputs'].items():bind(path,pin)
    need(read(evidence/'private-environment-before.json')==read(evidence/'private-environment-after.json')
         and read(evidence/'private-dependencies-before.json')==read(evidence/'private-dependencies-after.json'),
         'entire actual private interpreter installation and dependency reports unchanged')

    record_root=evidence/'native2088';pure_root=evidence/'replay2088';negative_root=evidence/'integrity2088'
    record=read(record_root/'report.json');pure=read(pure_root/'report.json');negative=read(negative_root/'report.json')
    need(record['status']=='PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088'
         and pure['status']=='PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK'
         and negative['status']=='PASS_STRIDED_AUTOGRAD_CHANGED_CASE_AND_COUNT_REJECTED',
         'all three completed original functional and integrity gates')
    need(record['build']==record['post_execution_build']==pure['build']==negative['build']==build
         and record['reference']==pure['reference']==negative['reference']==reference,
         'all original gates bind exactly this cold image and the same fresh actual reference')
    need(record['counts']==pure['counts']==COUNTS and record['population_sha256']==pure['population_sha256']==POPULATION,
         'all seven2088 native and pure counters independently agree')
    for key,value in dict(frames=58635,owner_observations=85664,rollback_frames=22993).items():
        need(record[key]==pure[key]==value,'all original functional '+key)
    need(pure['complete_owner_bytes_read']==59881191936 and pure['complete_original_files']==113381,
         'whole fixed functional raw Owner byte and original file population')
    need(record['native_executed'] is True and record['actual_torch_differential'] is True
         and record['actual_torch_executed_this_run'] is False
         and pure['native_executed_by_reader'] is False and pure['torch_executed_by_reader'] is False
         and pure['original_evidence_modified'] is False
         and negative['native_executed'] is False and negative['torch_executed'] is False
         and negative['original_evidence_unchanged'] is True and negative['comparator_source_changed'] is False,
         'actual native execution and separate pure-reader semantics')
    need(record['dtype_ids']==[0] and record['ranks']==[5,64]
         and record['direct_contiguous_leaf_only'] is True and record['graph_backward'] is True
         and all(record[key] is False for key in ('chained_view_backward','create_graph',
             'retained_nonleaf_gradient','original_2350_regression_executed','parent_qualification_transferred')),
         'explicit finite native graph scope and no inherited parent numerical qualification')
    originals=raw_tree(record_root,pure['original_inventory'])
    need(originals==negative['original_inventory'] and len(originals)==pure['complete_original_files']
         and sum(v['bytes'] for v in originals.values())==pure['complete_original_bytes']
         and identity(record_root/'report.json')==pure['original_report']==negative['original_native_report'],
         'same complete native originals consumed by pure and both integrity controls')
    required={path.relative_to(ROOT).as_posix() for path in native.producer_paths()}
    need(set(record['sources'])==required,'entire original native producer census')
    for name,pin in record['sources'].items():
        bind(ROOT/name,pin);bind(record_root/'producer'/name,pin)
    replay=load(ROOT/'tests/rankn_strided_autograd_v1/replay.py','ci_original_raw_replay')
    need(pure['transport_derivation']==replay.TRANSPORT_DERIVATION,'all three whole original transport reader definitions')
    for result in (pure,negative):
        for path,pin in result['reader_sources'].items():bind(path,pin)
    bind(ROOT/'tests/differentiable_view_native_review/owner_client.py',pure['pinned_transitive_owner_transport'])
    control_expectations={
        'changed-case-observation':({'cases.jsonl.gz','report.json'},
            'every original full Owner graph, numerical and identity observation replays exactly'),
        'changed-report-count':({'report.json'},
            'complete fixed population and report counters before any raw replay')}
    need([x['control'] for x in negative['controls']]==list(control_expectations),'both complete original integrity controls')
    for item in negative['controls']:
        changed,reason=control_expectations[item['control']];directory=negative_root/item['control']
        copied=raw_tree(directory/'private-native-copy',item['private_inventory'])
        need(set(copied)==set(originals) and {name for name in originals if originals[name]!=copied[name]}==changed
             and set(item['changed_files'])==changed and item['unchanged_files']==len(originals)-len(changed),
             'every unchanged private-copy byte and only the declared isolated changes')
        need(item['status']=='PASS_CHANGED_EVIDENCE_REJECTED' and item['exit_code']==1
             and item['stdout_EOF'] is True and item['stderr_EOF'] is True and item['expected_reason']==reason,
             'actual unsuccessful reader process at the declared original predicate')
        for channel in ('stdout','stderr'):bind(directory/(channel+'.bin'),item[channel])
        need(reason in (directory/'stderr.bin').read_text()
             and not (directory/'rejected-reader-output/report.json').exists(),'exact original rejection with no successful replay report')
        argv=item['argv']
        def argument(flag):return argv[argv.index(flag)+1]
        need(argv[1:4]==['-I','-S','-B']
             and Path(argv[4]).resolve()==(ROOT/'tests/rankn_strided_autograd_v1/replay.py').resolve()
             and Path(argument('--native')).resolve()==(directory/'private-native-copy').resolve()
             and Path(argument('--runtime')).resolve()==runtime.resolve()
             and Path(argument('--build-report')).resolve()==(application/'report.json').resolve()
             and Path(argument('--reference')).resolve()==(evidence/'strided-reference').resolve()
             and argument('--source-sha256')==SOURCE and argument('--native-sha256')==NATIVE,
             'actual negative subprocess used this reader, image, complete build and fresh reference')

    resource_root=evidence/'resources2088';resource_native=resource_root/'native'
    resources=read(resource_native/'report.json');resource_pure=read(evidence/'resources-read.json')
    need(resources['status']=='PASS_NATIVE_STRIDED_AD_RESOURCE_AND_VERSION_BOUNDARIES'
         and resource_pure['status']=='PASS_COMPLETE_NATIVE_RESOURCE_VERSION_AND_KERNEL_LIMIT_READBACK'
         and resources['build']==resources['post_execution_build']==resource_pure['build']==resource_build
         and resources['reference']==resource_pure['reference']==reference,
         'same image and same fresh reference for all actual resource and Version boundaries')
    need(resources['resource_derivation']==execution.DERIVATION
         and resources['previous_derivation']==execution.PREVIOUS_DERIVATION
         and resources['allocation_contract']==execution.error_contract.verify(application/'report.json'),
         'entire original resource source inverses and actual HIA allocation contract')
    for key,value in dict(actual_oom_refusals=4,identical_request_recoveries=4,native_version_refusals=1,
                         version_reconstruction_recoveries=1,frames=177,owner_observations=159,rollback_frames=5).items():
        need(resources[key]==resource_pure[key]==value,'all original resource '+key)
    need(resource_pure['complete_owner_bytes_read']==111144816 and resource_pure['complete_process_files']==48
         and resource_pure['native_executed_by_reader'] is False and resource_pure['Torch_executed_by_reader'] is False
         and resource_pure['prlimit_executed_by_reader'] is False and resource_pure['original_evidence_modified'] is False,
         'complete raw resource Owner reconstruction and all own-child kernel records without execution')
    need(resources['native_executed'] is True and resources['fresh_Torch_executed'] is False
         and resources['upstream_mutation_refusal_equivalence_claimed'] is False
         and resources['noncanonical_contiguous_leaf_qualified'] is False,
         'explicit actual resource scope without an upstream mutation-error equivalence claim')
    resource_files=raw_tree(resource_root,resource_pure['original_inventory'])
    need(len(resource_files)==resource_pure['complete_original_files']
         and sum(v['bytes'] for v in resource_files.values())==resource_pure['complete_original_bytes']
         and identity(resource_native/'report.json')==resource_pure['original_report'],
         'whole portable supervisor and native evidence census with no local-only file-count constant')
    needed={path.relative_to(ROOT).as_posix() for path in execution.producer_paths()}
    need(set(resources['sources'])==needed,'entire actual resource harness source census')
    for name,pin in resources['sources'].items():bind(ROOT/name,pin);bind(resource_native/'producers'/name,pin)
    resource_reader=load(ROOT/'tests/rankn_strided_autograd_resources_v3/read.py','ci_resource_raw_reader')
    need(resource_pure['transport_derivation']==resource_reader.TRANSPORT,'all complete resource transport reader definitions')
    for path,pin in resource_pure['reader_sources'].items():bind(path,pin)
    supervisor=read(resource_root/'supervisor-report.json');process=read(resource_root/'process/runner.json')
    need(supervisor['status']=='PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION' and supervisor['process']==process
         and supervisor['initial_complete_build']==resource_build
         and supervisor['sources_before']==supervisor['sources_after']
         and supervisor['native_result']==identity(resource_native/'report.json')
         and process['exit_code']==0 and process['stdout_EOF'] is True and process['stderr_EOF'] is True
         and process['stderr_bytes']==0 and not process['forced_cleanup'] and not process['cleanup_errors']
         and not process['running_descendants_after_cleanup'],'whole actual outer execution with both terminal streams')
    for path,pin in supervisor['sources_before'].items():
        bind(path,pin);bind(resource_root/'supervisor-producers'/Path(path).relative_to(ROOT.parent),pin)
    portable=ROOT/'tests/rankn_strided_autograd_resources_v3/supervise_v2.py'
    need(str(portable.resolve()) in supervisor['sources_before']
         and identity(portable)['sha256']=='025fb206707695241abe10c8517d8485767fe3734ce2d32225280a5eae518603',
         'exact corrected portable supervisor admitted the complete image before producer census')
    for channel in ('stdout','stderr'):
        bind(resource_root/'process'/('runner.'+channel),
             dict(bytes=process[channel+'_bytes'],sha256=process[channel+'_sha256']))

    for path in (Path(__file__).resolve(),HERE/'reference_custody.py',HERE/'custody-edits.json',
                 ROOT/'.github/workflows/hia-strided-autograd.yml'):
        bind(path)
    need(native.reader.read(evidence/'strided-reference',recipes)[1]==reference,
         'every complete actual reference remains unchanged after all joint reads')
    for path,pin in inputs.items():need(identity(path)==pin,'complete bound input remained unchanged: '+path)
    for path,expected in raw_trees.items():need(inventory(path)==expected,'every original and private raw file remained unchanged')
    raw_summary={path:dict(files=len(value),bytes=sum(v['bytes'] for v in value.values()),
        inventory_sha256=hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest())
        for path,value in raw_trees.items()}
    result=dict(schema='heptatorch.strided-autograd2394.complete-independent-ci.v1',
        status='PASS_COMPLETE_DEFAULT2394_FRESH_ACTUAL2088_RAW_INTEGRITY_AND_RESOURCE_CI',
        build=build,resource_build=resource_build,population_sha256=POPULATION,counts=COUNTS,
        frames=58635,owner_observations=85664,rollback_frames=22993,complete_owner_bytes_read=59881191936,
        resource_counts=dict(actual_oom_refusals=4,identical_request_recoveries=4,native_version_refusals=1,
            version_reconstruction_recoveries=1,frames=177,owner_observations=159,rollback_frames=5,
            complete_owner_bytes_read=111144816,complete_process_files=48),
        reference=reference,reference_custody=identity(evidence/'reference-custody.json'),
        complete_raw_trees=raw_summary,complete_files_bound=len(inputs),inputs=inputs,
        all_complete_inputs_and_raw_files_unchanged=True,complete_private_copy_controls_verified=True,
        native_executed_by_binder=False,actual_Torch_executed_by_binder=False,
        original_numerical_and_Owner_predicates_modified=False,
        default_complete_historical_build_executed=True,same_image_functional_and_resource_gates=True,
        whole_original2350_numerical_regression_executed=False,
        dtype_ids=[0],ranks=[5,64],direct_contiguous_leaf_only=True,chained_view_backward=False,
        create_graph=False,retained_nonleaf_gradient=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps({key:result[key] for key in ('status','counts','resource_counts','complete_files_bound')}))

if __name__=='__main__':main()
