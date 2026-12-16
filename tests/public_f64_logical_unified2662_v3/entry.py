"""Execute original public192 on one completely rechecked unified2662 image."""
import argparse,contextlib,hashlib,importlib,importlib.util,io,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive,io_bridge,port,join
need,identity,encoded=derive.need,derive.identity,derive.encoded
def module(raw,path,name,scope=None):
    m=types.ModuleType(name);m.__file__=str(path);m.__dict__.update(scope or {});sys.modules[name]=m
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def install(config_path,replay=False,replay_inputs=None):
    port.configure(HERE);port.replay_source(HERE);join.replay_predecessor(HERE);join.replay_immediate(HERE)
    profile=admission.Profile(config_path);cfg=profile.config;repo=profile.repository
    need(cfg['family']=='public_f64_logical192' and cfg['cases']==192 and cfg['sessions']==196,
         'entire original public population on exact current image')
    original=(HERE/'basis-admission.py').read_bytes()
    adapted,inverse=derive.apply(original,[('heptatorch.f64-view-unified2629.admission.v1',
         'heptatorch.public-f64-logical192-unified2629.admission.v1',1)])
    adapted=port.admission(adapted,HERE)
    need(adapted==(HERE/'admission.py').read_bytes(),'whole original2629 and current2662 paired-image admission inversions')
    for rel,pin in cfg['repository_source_pins'].items():
        p=repo/rel;need(not p.is_symlink() and identity(p.read_bytes())=={k:pin[k] for k in ('bytes','sha256')}
            and stat.S_IMODE(p.stat().st_mode)==pin['mode'],'all frozen public source bytes/modes: '+rel)
    sys.path.insert(0,str(repo/'tests'));old=repo/'tests/public_f64_logical'
    sys.path.insert(0,str(old))
    cases=module((old/'cases.py').read_bytes(),old/'cases.py','cases')
    common=module((old/'common.py').read_bytes(),old/'common.py','common')
    helper_path=repo/'tests/current_runtime_public_f64_logical192.py'
    helper=module(helper_path.read_bytes(),helper_path,'original_public192_package')
    source_inputs=common.Inputs()
    with helper.frozen_reader(repo,source_inputs):pass
    cooked,proof=derive.derive()
    for role,raw in cooked.items():profile.retain(role+'.py',raw)
    profile.retain('source-inverse.json',encoded(proof))
    native=module(cooked['native'],Path(cfg['executed_derivations']['native.py']['path']),'native')
    view_package=importlib.import_module('f64_view')
    view_native=importlib.import_module('f64_view.native')
    legacy=module(cooked['legacy_successors'],Path(cfg['executed_derivations']['legacy_successors.py']['path']),
                  'f64_view.legacy_successors',dict(__package__='f64_view'))
    view_package.legacy_successors=legacy
    inputs_for_io=replay_inputs if replay_inputs is not None else common.Inputs()
    io_proof=io_bridge.install(native,view_native,inputs_for_io,replay=replay)
    def fresh_view(args,inputs):
        need(args.f64_view_reference==Path(cfg['view_reference']).resolve(strict=True)
             and args.f64_view_reference_execution==Path(cfg['view_reference_execution']).resolve(strict=True),
             'exact separately observed original188 source and execution')
        directory=Path(getattr(args,'reference_read_directory',args.output/'strict-view-reader'))
        directory.mkdir(parents=True,exist_ok=False)
        output=directory/'complete-reference-read.json'
        argv=[sys.executable,'-I','-S','-B',str(HERE/'view_reference.py'),
            '--admission-config',cfg['view_admission_config'],'--reference',str(args.f64_view_reference),
            '--execution',str(args.f64_view_reference_execution),'--output',str(output)]
        supervisor_path=repo/'tests/current_runtime_process.py'
        supervisor=module(inputs.bind(supervisor_path,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),
            supervisor_path,'public192_strict_view_process')
        with contextlib.redirect_stdout(io.StringIO()):
            receipt=supervisor.execute(argv,directory,3600,cwd=repo,mirror_stderr=False)
        need(receipt['argv']==argv and receipt['timeout_seconds']==3600 and not receipt.get('error') and not receipt.get('terminated_process_groups')
            and receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
            and receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt.get('forced_cleanup')
            and not receipt.get('execution_error') and not receipt.get('cleanup_errors')
            and not receipt.get('running_descendants_after_cleanup'),'complete independent strict-reference process')
        inputs.bind(directory/'runner.json')
        for s in ('stdout','stderr'):
            raw=inputs.bind(directory/('runner.'+s),receipt[s+'_sha256'])
            need(len(raw)==receipt[s+'_bytes'],'whole original188 reader process stream')
        data=json.loads(inputs.bind(output))
        need(data['status']=='PASS_COMPLETE_ORIGINAL188_ACTUAL_PARENT_READ' and data['all_inputs_unchanged']
            and data['strict_reference_qualified'] and data['native_executed'] is False
            and data['Torch_executed'] is False and data['same_common2662_actual188_join']['mandatory_original35_same_build1124_reexecuted']
            and data['report_sha256']==join.REFERENCE_SHA,'complete actual-parent188 and same-build1124 reader output')
        for path,pin in data['inputs'].items():
            raw=inputs.bind(path,pin['sha256']);need(len(raw)==pin['bytes']
                and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'all complete strict original188 inputs')
        def blob(item):
            need(set(item)=={'path','bytes','sha256'} and item['path']=='blobs/'+item['sha256']+'.bin',
                 'original188 complete canonical blob')
            raw=inputs.bind(args.f64_view_reference/item['path'],item['sha256'])
            need(len(raw)==item['bytes'],'complete original188 value bytes');return raw
        return dict(report=data['report'],blob=blob,report_sha256=data['report_sha256'],
            strict_reference_qualified=True,custody=data['custody'],root=args.f64_view_reference,
            execution=args.f64_view_reference_execution)
    def admit(args,inputs):
        need(args.repository==repo and args.build_directory==profile.build_directory,'exact repository and current build')
        inputs.bind(Path(sys.executable).resolve());profile.bind_producers(inputs.bind)
        for path,pin in source_inputs.records.items():inputs.bind(path,pin['sha256'])
        for rel,pin in cfg['repository_source_pins'].items():inputs.bind(repo/rel,pin['sha256'])
        cold=common.Inputs();built=profile.admit_build(args.build_directory,cold.bind,args.expected_build_sha256)
        for path,pin in cold.records.items():
            inputs.bind(path,pin['sha256']);need(inputs.records[path]==pin,'entire paired2662 physical input')
        reference_entities=helper.bind_reference(repo,Path(cfg['reference_directory']),inputs)
        need(args.reference==reference_entities['report'] and args.reference_execution==reference_entities['execution']
             and args.expected_reference_sha256==helper.REFERENCE_SHA and args.expected_execution_sha256==helper.EXECUTION_SHA,
             'entire original sixteen-file public reference')
        reference,execution=run.admit_reference(args,inputs)
        view=fresh_view(args,inputs)
        args.f64_view_successor=legacy.Successor(view,built,inputs,
            Path(cfg['executed_derivations']['legacy_successors.py']['path']))
        args.f64_view_successor.proof.update(actual_build_sha256=args.expected_build_sha256,
            reference_directory=str(args.f64_view_reference),reference_execution=str(args.f64_view_reference_execution),
            reference_reused_from_actual_view_parent=True,public192_Torch_reexecuted=False,
            complete_strict_parent_reader_reexecuted=True)
        return built,reference,execution,cold.records
    run=module(cooked['run736'],Path(cfg['executed_derivations']['run736.py']['path']),'public192_current_run',
        dict(EXACT_ORIGINAL_HERE=old,EXACT_REPOSITORY=repo,EXACT_ADMIT=admit,EXACT_SCOPE=legacy.scope_controls))
    qual=module(cooked['qualify736'],Path(cfg['executed_derivations']['qualify736.py']['path']),'public192_current_qualification',
        dict(EXACT_ORIGINAL_HERE=old,EXACT_RUN=run,EXACT_ENTRY=HERE/'entry.py',EXACT_CONFIG=profile.config_path))
    return profile,run,qual,native,common,helper,proof
def main():
    p=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    p.add_argument('--admission-config',type=Path,required=True);p.add_argument('--mode',choices=('native','qualify'),required=True)
    a,rest=p.parse_known_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated full public predicates')
    _,run,qual,_,_,_,_=install(a.admission_config)
    sys.argv=[str(HERE/'entry.py')]+rest
    return (run if a.mode=='native' else qual).main()
if __name__=='__main__':raise SystemExit(main())
