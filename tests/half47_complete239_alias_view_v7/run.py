#!/usr/bin/env python3
"""Execute all unchanged Half47 children on a strictly admitted exact2662 ELF."""
import argparse,inspect,json,sys,traceback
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
    for name in ('repository','build-report','complete-build-recheck','reference-cohort','original-source','original-reference','alias-reference-execution','environment','output'):
        p.add_argument('--'+name,type=Path,required=True)
    for name in ('source-manifest-sha256','alias-reference-supervisor-sha256','environment-sha256'):
        p.add_argument('--'+name,required=True)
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
    source_inverse=entry.verify_successor.verify(a.source_manifest_sha256)
    cohort=entry.shared_reference.bind_actual(cohort_path,repo,entry.shared_reference.PREFIX,inputs)
    alias_reference=entry.reference8.prepare(base,process,a,out/"reference8-admission")
    derivations=entry.planned(repo);executed={}
    for name,raw in derivations.items():
        path=out/'derivations'/name
        with path.open('xb') as stream:stream.write(raw)
        executed[name]=dict(path=str(path),**base.identity(raw))
    sources=[path for path in sorted(HERE.iterdir()) if path.is_file()]
    sources += [path for path in sorted(entry.IMAGE_PATH.parent.iterdir()) if path.is_file()]
    sources += [binding_path,process_path,cohort_path]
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
        half47_contract='original800-47-141-refusals-90-math-and8-alias-view-successors',
        alias_view_source_manifest_sha256=a.source_manifest_sha256,alias_reference_contract=alias_reference)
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
    inspect.signature(process.execute).bind(command,out/'execution',10800,cwd=repo,mirror_stderr=False)
    receipt=process.execute(command,out/'execution',10800,cwd=repo,mirror_stderr=False)
    native=json.loads(base.read(out/'native/report.json'))
    categories=('numeric_groups','boundary_cases','entry_groups','allocation_controls')
    populations={key:len(native[key]) for key in categories}
    raw_original=pin(out/'native/report.json')
    pure_argv=[sys.executable,'-I','-S','-B',str(HERE/'read.py'),'--admission-config',str(config_path),
        '--native',str(out/'native'),'--reader-directory',str(original_source),'--reference-directory',str(reference),
        '--execution',str(out/'execution'),'--output',str(out/'pure')]
    save(out/'pure-intent.json',dict(argv=pure_argv,original_report=raw_original))
    inspect.signature(process.execute).bind(pure_argv,out/'pure-execution',10800,cwd=repo,mirror_stderr=False)
    pure_process=process.execute(pure_argv,out/'pure-execution',10800,cwd=repo,mirror_stderr=False)
    pure_path=out/'pure/report.json'
    pure=json.loads(base.read(pure_path)) if pure_path.is_file() else None
    base.need(pin(out/'native/report.json')==raw_original,'entire original worker result unchanged')
    for path,expected in producers.items():base.need(pin(Path(path))==expected,'whole new producer unchanged')
    inputs.recheck()
    passed=native['status']=='PASS' and receipt['exit_code']==0 and pure_process['exit_code']==0 \
        and pure is not None and pure['status']=='PASS_COMPLETE_ORIGINAL_HALF47_WITH_SQRT2_AND_ALIAS_VIEW8_PURE_GATE'
    result=dict(schema='heptatorch.exact2662.original-half47.supervised.v1',
        status='PASS_ALL_ORIGINAL_HALF47_AND_SQRT2_AND_ALIAS_VIEW8_NATIVE_AND_COMPLETE_PURE' if passed else
            ('OPEN_ORIGINAL_HALF47_WITH_EXPLICIT_ALIAS_VIEW8_ASSERTIONS' if native['native_executed'] else 'FAIL_ORIGINAL_HALF47_ADMISSION'),
        source_sha256=image.SOURCE,native_sha256=image.IMAGE,parent_mode=image.MODE,
        native_report=raw_original,native_status=native['status'],native_failures=native['failures'],
        native_executed=native['native_executed'],complete_original_populations=populations,
        expected_original_populations=dict(numeric_groups=26,boundary_cases=16,entry_groups=1,allocation_controls=4),
        full_original_population_attempted=populations==dict(numeric_groups=26,boundary_cases=16,entry_groups=1,allocation_controls=4),
        native_process=receipt,pure_process=pure_process,pure_report=pin(pure_path) if pure is not None else None,
        original_complete_pure_passed=bool(pure and pure['status']=='PASS_COMPLETE_ORIGINAL_HALF47_WITH_SQRT2_AND_ALIAS_VIEW8_PURE_GATE'),
        shared_actual_reference_cohort=pin(cohort_path),complete_shared_actual_reference_cases=2885,
        fresh_Torch_executed_here=False,three_reference_roots_preserved=True,reused_actual_negation_root_preserved=True,source_inverse=source_inverse,
        original_numeric_predicates_changed=False,original_complete_Owner_core_preserved=True,
        exact_lowrank_half_view_roles_added=True,original239_recipe_bytes_changed=False,
        explicit_original_sqrt_slots=2,explicit_new_alias_view_slots=8,
        original_v2_native_failure_preserved=True,original_v4_native_failure_preserved=True,
        exact_eight_reference_contract=alias_reference,new_reference_environment_kept_distinct=True,
        prior_PASS_transferred=False,default_parent_chain_qualified=False,full_pytorch_rewrite_complete=False,
        all_complete_bound_inputs_unchanged=True,inputs=inputs.records)
    save(out/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','native_status','complete_original_populations',
        'full_original_population_attempted','original_complete_pure_passed')}),flush=True)
    return 0 if passed else 2
if __name__=='__main__':raise SystemExit(main())
