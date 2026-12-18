"""Run the explicitly derived isolated-pair E48 profile over two actual cold builds."""
import argparse,hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'
PROFILE='8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607'
INVERSE='46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9'
RUNNER='4dda72e64ea008a16e8c8929bbcf1bda71ae50c071bf29ad5c8ddb13b4eace8e'
SELECTOR='1df4d4beda6aa0c3d7757d4a35dbc3dce9d89ddb957f04503160b1145c94b09e'
MANIFEST='67dd15bf0a4912ae8b71ec99613e1d4f6f90cac18abdb82eba2b24a17d0c18ea'
DEPLOYMENT='3230b9d2f70803137a7edee36b5b142b0f164a229f56185206663edd355e7fe8'
PYTHON='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,message):
    if not ok:raise ValueError('E48 complete profile execution: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s):return {k:getattr(s,k) for k in FIELDS}
def read(path,expected=None):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1,'ordinary canonical whole input')
    with path.open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),'same opened input')
        raw=stream.read()
        need(physical(os.fstat(stream.fileno()))==physical(before),'same complete opened input')
    need(physical(path.lstat())==physical(before) and len(raw)==before.st_size,'whole input unchanged')
    need(expected is None or sha(raw)==expected,'entire explicit input digest: '+str(path))
    return raw,dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode),physical_identity=physical(before))
def snapshot(path):return read(path)[1]
def load(path,name,digest):
    raw,_=read(path,digest);module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    need(read(path,digest)[0]==raw,'whole loaded module unchanged');return module
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644);need(read(path)[0]==raw,'complete saved output')

def execute(args,out):
    lock_raw,_=read(HERE/'inputs.json',args.expected_consumer_lock_sha256)
    lock=json.loads(lock_raw)
    need(lock['schema']=='heptatorch.noalias3485.isolated-pair-profile-execution-inputs.v2'
         and set(lock['files'])=={'execute.py','preserve.py'},'entire explicit execution consumer')
    initial={str(HERE/'inputs.json'):snapshot(HERE/'inputs.json')}
    for name,row in lock['files'].items():
        raw,record=read(HERE/name,row['sha256']);need(len(raw)==row['bytes'],'whole consumer length')
        initial[str(HERE/name)]=record
    need(lock['source_sha256']==SOURCE,'fixed complete E48 source')
    repo=args.components_repository.resolve(strict=True)
    need(repo==Path('/tmp/heptatorch-noalias-original35-integration-c10d-v2/repository'),
         'the actual fresh fully deployed component repository')
    manifest_path=repo.parent/'components-manifest.json';deployment_path=repo.parent/'deployment.json'
    manifest_raw,manifest_record=read(manifest_path,MANIFEST)
    deployed_raw,deployed_record=read(deployment_path,DEPLOYMENT)
    manifest=json.loads(manifest_raw);deployed=json.loads(deployed_raw)
    need(deployed['schema']=='heptatorch.noalias3485.actual-complete-components-subset-deployment.v1'
         and deployed['status']=='PASS_COMPLETE_SOURCE_COMPONENT_SUBSET_DEPLOYMENT_ONLY'
         and deployed['exact_component_membership'] is True
         and 'exact_deployed_population' not in deployed,
         'explicit component subset of the complete independently checked integration tree')
    need(deployed['files_count']==manifest['files_count'] and deployed['files_bytes']==manifest['files_bytes']
         and deployed['complete_manifest_sha256']==MANIFEST
         and all(deployed[key] is True for key in ('every_whole_file_rechecked',
             'all_whole_git_blobs_matched','all_actual_physical_identities_rechecked')),
         'complete actual component file population and physical rechecks')
    integration_expected=deployed['integration_manifest']
    integration_path=Path(integration_expected['path'])
    need(integration_path==repo.parent/'integration-manifest.json','actual whole integration manifest location')
    integration_raw,integration_record=read(integration_path,integration_expected['sha256'])
    need(integration_record=={key:integration_expected[key] for key in integration_record}
         and hashlib.sha1(b'blob '+str(len(integration_raw)).encode()+b'\0'+integration_raw).hexdigest()
             ==integration_expected['git_blob_sha1'],'whole original integration manifest and physical identity')
    integration=json.loads(integration_raw)
    need(integration['schema']=='heptatorch.noalias3485.complete-integration-input-manifest.v1'
         and integration['repository']==str(repo) and integration['source_sha256']==SOURCE
         and type(integration['files']) is dict,
         'exact entire integration input manifest with its original source identity')
    need(integration['files_count']==len(integration['files'])==deployed['integration_repository_files']
         and integration['files_bytes']==sum(row['bytes'] for row in integration['files'].values())
             ==deployed['integration_repository_bytes']
         and integration['census']==deployed['complete_integration_census']
         and integration['census']['files']==integration['files_count'],
         'complete original integration file/byte counts and whole census')
    initial[str(integration_path)]=integration_record
    need(deployed['original_components']==manifest and manifest['files_count']==215
         and manifest['files_bytes']==6290082 and deployed['repository']==str(repo),
         'all actual explicit components and their full deployment receipt')
    initial[str(manifest_path)]=manifest_record;initial[str(deployment_path)]=deployed_record
    for row in manifest['files']:
        path=repo/row['path'];raw,record=read(path,row['sha256'])
        expected=deployed['deployed_components'][row['path']]
        need(expected=={key:integration['files'][row['path']][key] for key in expected},
             'same complete component record inside the full integration manifest')
        need(record=={k:expected[k] for k in record} and len(raw)==row['bytes']
             and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1'],
             'every complete deployed component and original physical identity')
        initial[str(path)]=record
    package=repo/'tools/current_runtime/f64_factory3485_noalias_profile_v1'
    profile_path=package/'profile.py'
    inverse_path=repo/'tools/current_runtime/f64_factory3485_noalias_original35_v1/source_inverse.py'
    P=load(profile_path,'actual_e48_complete_profile',PROFILE);inputs=P.Inputs()
    selector=P.load(package/'source_interpreter.py','actual_e48_source_interpreter',inputs,SELECTOR)
    first,second=args.first.resolve(strict=True),args.second.resolve(strict=True)
    need(first!=second and not first.is_relative_to(second) and not second.is_relative_to(first),
         'independent actual original cold roots')
    originals=[]
    for top,outer_sha,inner_sha in zip((first,second),
        (args.expected_first_top_sha256,args.expected_second_top_sha256),
        (args.expected_first_build_sha256,args.expected_second_build_sha256),strict=True):
        top_raw,top_record=read(top/'build.json',outer_sha)
        inner_raw,inner_record=read(top/'native/build.json',inner_sha)
        outer=P.parse(top_raw);inner=P.parse(inner_raw)
        need(outer['native_build']['path']==str(top/'native/build.json')
             and P.parse(inputs.record(top/'native/build.json',outer['native_build']))==inner,
             'original whole outer-to-inner actual build binding')
        need(inner['source_sha256']==SOURCE and inner['functions']==3485 and inner['units_planned']==30,
             'complete actual E48 native source population')
        initial[str(top/'build.json')]=top_record;initial[str(top/'native/build.json')]=inner_record
        originals.append(dict(top=top_record,inner=inner_record,native_sha256=inner['native_sha256']))
    python,selection=selector.select(inputs,first,second,
        source=dict(bytes=11598882,sha256=SOURCE),cold_profile=P.COLD_PROFILE,parse=P.parse)
    need(sha(read(Path(python))[0])==PYTHON and sha(read(inverse_path)[0])==INVERSE,
         'whole original plan interpreter and canonical callback')
    initial.update({p:dict(path=p,**row) for p,row in inputs.records.items()})
    runner=P.load(package/'basis/source_runner.py','actual_e48_original_profile_process',inputs,RUNNER)
    command=[python,'-I','-S','-B',str(profile_path),'--first',str(first/'native'),
        '--second',str(second/'native'),'--source-inverse',str(inverse_path),
        '--expected-first-build-sha256',args.expected_first_build_sha256,
        '--expected-second-build-sha256',args.expected_second_build_sha256,
        '--expected-source-inverse-sha256',INVERSE,'--output',str(out/'original-profile')]
    plan=dict(schema='heptatorch.noalias3485.isolated-pair-profile-command.v2',
        command=command,cwd=str(repo),original_build_receipts=originals,original_source_interpreter=selection,
        consumer_lock_sha256=args.expected_consumer_lock_sha256,components_manifest_sha256=MANIFEST,
        components_deployment_sha256=DEPLOYMENT,profile_implementation_sha256=PROFILE,
        original_profile_basis_sha256='882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597',
        original_process_sha256=RUNNER,timeout_seconds=1200,cleanup_seconds=15,
        address_space_bytes=4*(1<<30),original_single_cpu_selection=True,complete_inputs=initial)
    write(out/'execution-plan.json',encoded(plan))
    terminal=runner.process(command,repo,out/'process')
    stdout,_=read(out/'process/stdout');summary=P.parse(stdout)
    need(summary['status']=='PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY'
         and summary['source_sha256']==SOURCE and summary['functions']==3485 and summary['units']==30
         and summary['native_sha256']==originals[0]['native_sha256']==originals[1]['native_sha256'],
         'complete original profile CLI success for both actual builds')
    profile_raw,profile_record=read(out/'original-profile/profile.json');current=P.parse(profile_raw)
    need(current['source_sha256']==SOURCE and current['native_sha256']==summary['native_sha256']
         and current['numerical_qualification_granted'] is False
         and current['historical_native_PASS_transferred'] is False
         and current['original_receipt_bytes_modified'] is False,'unchanged original build/source profile scope')
    admission_record=snapshot(out/'original-profile/admission.json')
    after={path:snapshot(Path(path)) for path in initial}
    need(after==initial,'all complete wrapper inputs and original physical identities unchanged');inputs.recheck()
    return dict(schema='heptatorch.noalias3485.actual-isolated-pair-profile-execution.v2',
        status='PASS_ISOLATED_PAIR_E48_TWO_COLD_PROFILE_EXECUTION_ONLY',original_profile_summary=summary,
        original_profile=profile_record,original_admission=admission_record,original_process=terminal,
        original_execution_plan=snapshot(out/'execution-plan.json'),complete_inputs_before=initial,
        complete_inputs_after=after,all_wrapper_inputs_unchanged=True,original_cli_source_unchanged=False,
        explicit_isolated_pair_profile_routing=True,original_profile_basis_sha256='882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597',
        original_source_interpreter=selection,original_96_artifact_pair_required=True,
        original_build_receipts_modified=False,compiler_executed=False,native_execution_performed=False,
        Torch_executed=False,original35_numerically_qualified=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)

def main():
    ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('components-repository','first','second','output'):ap.add_argument('--'+name,type=Path,required=True)
    for name in ('expected-consumer-lock-sha256','expected-first-top-sha256','expected-second-top-sha256',
                 'expected-first-build-sha256','expected-second-build-sha256'):ap.add_argument('--'+name,required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16),
         'isolated asserted fixed CPython 3.12.16')
    for key,value in vars(args).items():
        if key.startswith('expected_'):need(re.fullmatch('[0-9a-f]{64}',value) is not None,'explicit whole digest: '+key)
    out=args.output
    need(out.is_absolute() and out.parent.resolve(strict=True)==out.parent and not out.exists()
         and all(not out.is_relative_to(p.resolve(strict=True)) for p in (args.components_repository,args.first,args.second)),
         'new independent complete profile execution output')
    out.mkdir(mode=0o755,exist_ok=False);os.umask(0o022);failed=False
    try:report=execute(args,out)
    except BaseException:
        failed=True;report=dict(schema='heptatorch.noalias3485.actual-isolated-pair-profile-execution.v2',
            status='FAIL_ISOLATED_PAIR_E48_PROFILE_EXECUTION',complete_traceback=traceback.format_exc(),
            compiler_executed=False,native_execution_performed=False,Torch_executed=False,
            original35_numerically_qualified=False,numerical_qualification_transferred=False)
    write(out/'report.json',encoded(report))
    print(json.dumps(dict(status=report['status'],report=snapshot(out/'report.json')),sort_keys=True))
    return int(failed)
if __name__=='__main__':raise SystemExit(main())
