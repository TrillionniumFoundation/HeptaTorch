#!/usr/bin/env python3
"""Execute all unchanged Half47 children on a strictly admitted exact2350 ELF."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry
base,image=entry.base,entry.image
PROCESS_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
BINDING_SHA='29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a'
def pin(path):return base.identity(base.read(path))
def save(path,value):
    with Path(path).open('xb') as stream:stream.write(image.json_bytes(value))
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('repository','build-report','complete-build-recheck','reference-cohort','successor-reference-cohort','successor-repository','original-open-report','original-source','original-reference','output'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        'whole unchanged assertions in isolated native supervision')
    repo=a.repository.resolve(strict=True);paired=a.build_report.resolve(strict=True)
    check=a.complete_build_recheck.resolve(strict=True);cohort_path=a.reference_cohort.resolve(strict=True)
    original_source=a.original_source.resolve(strict=True);reference=a.original_reference.resolve(strict=True)
    build=paired.parent/'native-first';out=a.output.absolute()
    base.need(all(not out.is_relative_to(path) and not path.is_relative_to(out)
        for path in (repo,build,original_source,reference)),'fresh evidence outside complete frozen input trees')
    out.mkdir(parents=True,exist_ok=False)
    for name in ('derivations','producers','execution','pure-execution'):(out/name).mkdir()
    binding_path=repo/'tests/current_runtime_original35/binding.py'
    fixed=base.module(base.read(binding_path,BINDING_SHA),binding_path,'half47_supervisor_original_inputs')
    inputs=fixed.Inputs()
    process_path=repo/'tests/current_runtime_process.py'
    process=base.module(inputs.bind(process_path,PROCESS_SHA),process_path,'half47_original_process_supervisor')
    cohort=json.loads(inputs.bind(cohort_path))
    base.need(cohort['status']=='PASS_ALL_FOUR_ORIGINAL_FRESH_REFERENCE_POPULATIONS_AND_COMPLETE_PRIVATE_CUSTODY'
        and cohort['complete_cases']==2885 and cohort['private_environment_whole_before_after_equal'] is True
        and cohort['sources_before']==cohort['sources_after'] and cohort['failures']==[]
        and cohort['original_reference_producers_modified'] is False
        and cohort['original_reference_readers_modified'] is False,'all four complete fresh actual reference populations')
    for path,expected in cohort['sources_before'].items():
        base.need(pin(Path(path))==expected,'whole original reference producer unchanged')
        inputs.bind(Path(path),expected['sha256'])
    for family,item in cohort['cohorts'].items():
        base.need(item['status']=='PASS_COMPLETE_FRESH_REFERENCE_AND_UNCHANGED_READER'
            and pin(Path(item['reference'])/'report.json')==item['report'],'each whole original actual reference')
    base.need((cohort_path.parent/'private-before.json').read_bytes()==
        (cohort_path.parent/'private-after.json').read_bytes(),'complete private custody raw files agree')
    for phase in ('before','after'):
        inputs.bind(cohort_path.parent/('private-'+phase+'.json'),cohort['private_'+phase]['sha256'])
    derivations=entry.planned(repo);executed={}
    for name,raw in derivations.items():
        path=out/'derivations'/name
        with path.open('xb') as stream:stream.write(raw)
        executed[name]=dict(path=str(path),**base.identity(raw))
    sources=[HERE/'entry.py',HERE/'run.py',HERE/'read.py',HERE/'reference_cohort.py',
        entry.IMAGE_PATH,image.BASE_PATH,binding_path,process_path,cohort_path]
    producers={str(path.resolve(strict=True)):pin(path) for path in sources}
    for path,expected in producers.items():
        source=Path(path);target=out/'producers'/('%03d-%s'%(len(list((out/'producers').iterdir())),source.name))
        with target.open('xb') as stream:stream.write(base.read(source,expected['sha256']))
        base.need(pin(target)==expected,'whole supervisor source snapshot')
    config=dict(schema=image.CONFIG_SCHEMA,image_admission=image.KIND,
        original_repository=str(repo),build_directory=str(build),
        derivations_directory=str(out/'derivations'),producers=producers,
        complete_build_recheck=dict(path=str(check),**pin(check)),
        paired_build_report=dict(path=str(paired),**pin(paired)),
        executed_derivations=executed,
        half47_contract='original800-47-151-refusals-88-arithmetic-successors')
    entry.extend_config(config,out,a.successor_reference_cohort,a.successor_repository,a.original_open_report)
    config_path=out/'admission-config.json';save(config_path,config)
    context=entry.install(config_path)
    context.wrapper.bind_reference(repo,reference,original_source,inputs)
    build_sha=pin(build/'build.json')['sha256']
    context.profile.admit_build(build,inputs.bind,build_sha)
    refs={family:dict(root=Path(item['reference']),execution=Path(item['execution']))
        for family,item in cohort['cohorts'].items()}
    command=[sys.executable,'-I','-S','-B',str(HERE/'entry.py'),'--admission-config',str(config_path),
        *context.wrapper.reader_cli(repo,build,build_sha,dict(source=original_source,report=reference/'report.json'),
            refs['half_mul'],refs['half_neg'],refs['half_addsub'],refs['half_div']),
        '--output',str(out/'native')]
    save(out/'execution-intent.json',dict(argv=command,source_sha256=image.SOURCE,native_sha256=image.IMAGE))
    receipt=process.execute(command,out/'execution',1200,cwd=repo,mirror_stderr=False)
    native=json.loads(base.read(out/'native/report.json'))
    categories=('numeric_groups','boundary_cases','entry_groups','allocation_controls')
    populations={key:len(native[key]) for key in categories}
    raw_original=pin(out/'native/report.json')
    pure_argv=[sys.executable,'-I','-S','-B',str(HERE/'read.py'),'--admission-config',str(config_path),
        '--native',str(out/'native'),'--reader-directory',str(original_source),'--reference-directory',str(reference),
        '--execution',str(out/'execution'),'--output',str(out/'pure')]
    save(out/'pure-intent.json',dict(argv=pure_argv,original_report=raw_original))
    pure_process=process.execute(pure_argv,out/'pure-execution',1800,cwd=repo,mirror_stderr=False)
    pure_path=out/'pure/report.json'
    pure=json.loads(base.read(pure_path)) if pure_path.is_file() else None
    base.need(pin(out/'native/report.json')==raw_original,'entire original worker result unchanged')
    for path,expected in producers.items():base.need(pin(Path(path))==expected,'whole new producer unchanged')
    inputs.recheck()
    passed=native['status']=='PASS' and receipt['exit_code']==0 and pure_process['exit_code']==0 \
        and pure is not None and pure['status']=='PASS_COMPLETE_EXPLICIT_TEN_SUCCESSOR_HALF47_PURE_GATE'
    result=dict(schema='heptatorch.exact2350.explicit-ten-successor-half47.supervised.v1',
        status='PASS_EXPLICIT_HALF47_TEN_SUCCESSORS_AND_COMPLETE_PURE' if passed else
            ('OPEN_EXPLICIT_TEN_SUCCESSOR_HALF47_WITH_COMPLETE_ASSERTIONS' if native['native_executed'] else 'FAIL_EXPLICIT_TEN_SUCCESSOR_HALF47_ADMISSION'),
        source_sha256=image.SOURCE,native_sha256=image.IMAGE,parent_mode=image.MODE,
        native_report=raw_original,native_status=native['status'],native_failures=native['failures'],
        native_executed=native['native_executed'],complete_original_populations=populations,
        expected_original_populations=dict(numeric_groups=26,boundary_cases=16,entry_groups=1,allocation_controls=4),
        full_original_population_attempted=populations==dict(numeric_groups=26,boundary_cases=16,entry_groups=1,allocation_controls=4),
        native_process=receipt,pure_process=pure_process,pure_report=pin(pure_path) if pure is not None else None,
        explicit_successor_complete_pure_passed=bool(pure and pure['status']=='PASS_COMPLETE_EXPLICIT_TEN_SUCCESSOR_HALF47_PURE_GATE'),
        fresh_reference_cohort=pin(cohort_path),reused_current_session_reference_cases=2885,additional_fresh_successor_reference_cases=10,
        original_numeric_boundary_resource_predicates_changed=False,
        original_entry_refusal_contract_changed_at_exactly_ten_named_requests=True,original47_OPEN_result_retained=True,
        ten_successor_contract=config['ten_successor'],all_explicit_derivations=config['ten_successor']['executed_derivations'],
        prior_PASS_transferred=False,default_parent_chain_qualified=False,full_pytorch_rewrite_complete=False,
        all_complete_bound_inputs_unchanged=True,inputs=inputs.records)
    save(out/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','native_status','complete_original_populations',
        'full_original_population_attempted','explicit_successor_complete_pure_passed')}),flush=True)
    return 0 if passed else 2
if __name__=='__main__':raise SystemExit(main())
