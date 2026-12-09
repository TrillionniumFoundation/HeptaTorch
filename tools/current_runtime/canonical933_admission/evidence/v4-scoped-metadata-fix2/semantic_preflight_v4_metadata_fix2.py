#!/usr/bin/env python3
"""Execute the original239 Half entry and the original two Half-neg control cases.

This is a scoped preflight of explicit successors on an admitted current image.
It retains the original239 code object, all46 Half-neg control positions, each
full mother reference, all owner predicates, raw frames and actual child EOFs.
It does not grant a 35-suite, Half47, or371-case native qualification.
"""
import argparse
import ast
import contextlib
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE=Path('/home/qq/heptatorch-cbbf7222-20261208/canonical933-original35-v4/candidate/tools/current_runtime/canonical927_integration')
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tests'))
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def require(value,message):
    if not value:raise ValueError(message)


def dump(path,value):
    with path.open('x') as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')


def ordinary(value):
    return json.loads(json.dumps(value,allow_nan=False))


def load(path,name,inputs):
    inputs.bind(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    require(Path(module.__file__).resolve()==path.resolve(),'actual bound preflight module')
    return module


def fragment(function):
    path=Path(function.__code__.co_filename).resolve(strict=True)
    raw=path.read_bytes()
    matches=[node for node in ast.walk(ast.parse(raw))
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))
        and node.name==function.__name__ and node.lineno==function.__code__.co_firstlineno]
    require(len(matches)==1,'one complete original function source')
    node=matches[0]
    return b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


class FrameCensus:
    """Count exact existing function calls without replacing any recipe function."""
    def __init__(self,functions,*,capture=None):
        self.functions={function.__code__:kind for function,kind in functions}
        self.capture_code=capture.__code__ if capture is not None else None
        self.active=None;self.rows=[];self.previous=None

    def profile(self,frame,event,arg):
        code=frame.f_code
        if event=='call' and code in self.functions:
            if self.active is not None:
                raise ValueError('no recursive or overlapping declared success scopes')
            kind=self.functions[code]
            if kind=='half_neg':
                observer=frame.f_locals['n'];session=observer.s
                label=frame.f_locals['reference']['controls'][
                    frame.f_locals['row']['index'],frame.f_locals['operation']]['mapping']['label']
                frames=lambda:session.s.frames
                reads=lambda:len(session.owners)
            else:
                driver=frame.f_locals['driver'];label=frame.f_locals['label']
                frames=lambda:driver.n.s.frames
                reads=None
                if kind=='view':
                    kind='FE_view' if frame.f_locals['row']['spec']['same_frame_factory'] else 'direct_view'
            self.active=dict(frame=frame,kind=kind,label=label,frames=frames,reads=reads,
                begin_frame=frames(),begin_reads=reads() if reads is not None else 0,captures=0)
        elif event=='call' and self.active is not None and code is self.capture_code:
            self.active['captures']+=1
        elif event=='return' and self.active is not None and frame is self.active['frame']:
            row=self.active;self.active=None
            self.rows.append(dict(kind=row['kind'],label=row['label'],
                first_frame=row['begin_frame']+1,last_frame=row['frames'](),
                frames=row['frames']()-row['begin_frame'],
                complete_owner_reads=(row['reads']()-row['begin_reads'])
                    if row['reads'] is not None else row['captures'],
                function_returned_value=arg is not None))

    def __enter__(self):
        self.previous=sys.getprofile()
        require(self.previous is None,'no displaced profiler or execution hook')
        sys.setprofile(self.profile)
        return self

    def __exit__(self,*unused):
        sys.setprofile(self.previous)


def verify_census(rows,plan,kind):
    if kind=='half47':
        require(len(rows)==6 and [row['kind'] for row in rows].count('unary')==2
            and [row['kind'] for row in rows].count('direct_view')==2
            and [row['kind'] for row in rows].count('FE_view')==2,
            'all six original Half47 semantic scopes executed once')
        keys={'unary':'unary2','direct_view':'direct_view2','FE_view':'FE_view2'}
        for row in rows:
            expected=plan['half47'][keys[row['kind']]]
            require(row['function_returned_value'] is True
                and row['frames']==expected['frames_per_slot']
                and row['complete_owner_reads']==expected['owner_captures_per_slot'],
                'actual Half47 success scope equals its predeclared exact frame and capture census')
        require(sum(row['frames']-1 for row in rows)==plan['half47']['additional_frames']==74
            and sum(row['complete_owner_reads']-2 for row in rows)==plan['half47']['additional_owner_captures']==178,
            'actual six-success frame and owner-capture increment')
    else:
        require(len(rows)==10 and all(row['kind']=='half_neg' for row in rows),
            'all ten Half-neg semantic scopes executed once')
        require(all(row['function_returned_value'] is True
            and row['frames']==plan['half_neg']['new_frames_per_slot']==20
            and row['complete_owner_reads']==plan['half_neg']['new_owner_reads_per_slot']==8 for row in rows),
            'actual Half-neg success scopes equal predeclared frames and owner reads')
        require(sum(row['frames']-1 for row in rows)==plan['half_neg']['additional_frames']==190
            and sum(row['complete_owner_reads']-2 for row in rows)==plan['half_neg']['additional_owner_reads']==60,
            'actual ten-success frame and owner-read increment')
    return dict(status='PASS_ACTUAL_SCOPE_CENSUS',rows=rows,
        complete_owner_capture_count_is_not_deduplicated_blob_count=True,
        original_recipe_functions_replaced=False,profile_counts_only=True)


def strict_reference(args,output,inputs,coordinator):
    reader=load(HERE/'semantic_reference_reader.py','preflight_semantic_reference_reader',inputs)
    locator=ROOT/reader.LOCATOR
    if not locator.exists():
        execution=output/'semantic-reference-runner-execution';execution.mkdir()
        runner=HERE/'semantic_reference_runner.py';inputs.bind(runner)
        argv=[str(Path(sys.executable).resolve()),'-I','-S','-B',str(runner),
              '--torch-python',str(args.torch_python.absolute()),'--output',str(output/'semantic-reference')]
        process=coordinator.execute_process(argv,execution,600,cwd=ROOT)
        dump(execution/'process.json',process)
        require(process['started'] is True and process['exit_code']==0
            and process['stdout_EOF'] is True and process['stderr_EOF'] is True
            and process['forced_cleanup'] is False and not process.get('timed_out')
            and not process.get('error') and not process.get('execution_error')
            and not process['cleanup_errors'] and not process['running_descendants_after_cleanup']
            and not process['terminated_process_groups'],'actual strict16 runner completed cleanly')
        require(inputs.bind(execution/'runner.stderr')==b'','strict16 runner stderr is empty')
        inputs.bind(execution/'runner.stdout',process['stdout_sha256'])
    reference=reader.read_locator(ROOT,inputs)
    require(Path(reference['report']['actual_process']['python']['path']).resolve(strict=True)
        ==args.torch_python.resolve(strict=True),'selected actual strict Torch interpreter')
    return dict(report_sha256=reference['report_sha256'],locator_sha256=reference['locator_sha256'],
        case_sha256=reference['case_sha256'],cases=16,admission=reference['admission'],
        same_physical_derived_repository=True,native_execution_performed=False)


def half47(args,output,inputs,coordinator,fixtures,plan):
    import current_runtime_half_readback as readback
    inputs.bind(Path(readback.__file__).resolve())
    references=dict(half47=str(fixtures.half47()['root']),half_source=str(fixtures.half_source()),
        half_mul=fixtures.half_mul(),half_neg=fixtures.half_neg(),
        half_addsub=fixtures.half_addsub(),half_div=fixtures.half_div())
    bridge=coordinator.half_fixtures.current_bridge(ROOT,Path(references['half_source']),
        references['half_mul'],references['half_neg'],references['half_addsub'],references['half_div'])
    require(bridge.SOURCE==readback.SOURCE==args.expected_source_sha256
        and bridge.IMAGE==readback.IMAGE==args.expected_native_sha256,
        'live and readback both name the actual admitted final image')
    directory=output/'half47-entry239';directory.mkdir()
    result=dict(status='FAIL',native_children=0,original_requests=239,
        new_successes=6,previous_successes=88,total_successes=94,retained_refusals=145,
        original_Half47_all47_native_children_executed=False,physical_replay=False)
    bound=readback.Bound(inputs)
    with bridge.original_modules() as (originals,old_run,startup):
        original=originals['common'].Inputs()
        adapter=bridge.Adapter(originals,old_run,startup)
        reader_digest=adapter.bind_package(original)
        require(reader_digest==readback.READER,'full unchanged historical Half reader package')
        source=adapter.candidate_admission(ROOT,original)
        cold=adapter.cold_admission(args.build_directory,args.expected_native_sha256,
            args.expected_build_sha256,ROOT,original)
        owner=adapter.make_owner(ROOT,args.expected_native_sha256,original)
        groups=adapter.groups(ROOT,original)
        compare,comparison=adapter.comparisons(ROOT,original)
        reference=old_run.Reference(Path(references['half47'])/'report.json',readback.REFERENCE,
            original,groups,bridge.PRODUCER_MANIFEST,comparison)
        entry=originals['controls'].entry_controls
        require(len(fragment(entry))==7497 and sha(fragment(entry))==
            '7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a',
            'complete original239 entry code is unchanged')
        require(sha(fragment(old_run.run_child))==
            '0acf283d8fd602b1c573270b984854154a5201ba392f2e6a6fd5186c20145cd8',
            'complete original child launcher, error retention and EOF finalization')
        bindings={name:readback.method_binding(function,bound) for name,function in (
            ('entry_controls',entry),('run_child',old_run.run_child),
            ('Driver.cleanup',old_run.Driver.cleanup),('Native.capture',originals['native'].Native.capture),
            ('Native.exchange',originals['native'].Native.exchange),
            ('Native.tensor',originals['native'].Native.tensor),
            ('transport.finish',originals['native'].CapturingSession.finish))}
        frozen_args=types.SimpleNamespace(build_directory=args.build_directory,
            expected_native_sha256=args.expected_native_sha256)
        successor=adapter.half_div_successor
        wrapped=successor.wrap_entry(entry)
        census=FrameCensus([(successor.unary,'unary'),(successor.view,'view')],
            capture=originals['native'].Native.capture)
        with census:
            child=old_run.run_child(frozen_args,owner,directory/'entry-00',reference,compare,
                'public5-6-private3-and-noAD-refusals',wrapped)
        child=ordinary(child)
        if child['status']=='PASS':
            require(child==json.loads(inputs.bind(directory/'entry-00/report.json')),
                'complete original saved child JSON equals the normalized live observation')
        result.update(child=child,native_children=int(child['native_started']),
            source_admission=ordinary(source),cold_admission=ordinary(cold),reader_manifest_sha256=reader_digest,
            original_comparison_inverse=comparison,original_method_bindings=bindings,
            actual_success_scope_census=census.rows)
        if child['status']!='PASS':
            readback.finish_inputs(original,bound)
            dump(directory/'preflight-report.json',result)
            return result
        details=child['details']
        require(details['original_entry_requests']==len(child['operations'])==239
            and details['actual_refusals']==145 and details['actual_successful_multiplications']==22
            and details['actual_successful_negations']==2 and details['actual_successful_addsub']==42
            and details['actual_successful_divisions']==22 and details['actual_successful_sqrts']==2
            and details['actual_successful_views']==4 and details['actual_new_semantic_successors']==6,
            'all original239 slots with explicit94 success and145 refusal partition')
        result['scope_census']=verify_census(census.rows,plan,'half47')
        readback.finish_inputs(original,bound)
        # Fresh successor logs and the complete original readback constructors.
        read_original,replay_adapter,replay_owner,replay_bindings,replay_cold=readback.prepare_originals(
            bridge,originals,old_run,startup,result,ROOT,args.build_directory,args.expected_build_sha256,bound)
        replay_groups=replay_adapter.groups(ROOT,read_original)
        replay_compare,replay_comparison=replay_adapter.comparisons(ROOT,read_original)
        require(replay_comparison==comparison,'same complete original numeric comparison inverse')
        replay_reference=old_run.Reference(Path(references['half47'])/'report.json',readback.REFERENCE,
            read_original,replay_groups,bridge.PRODUCER_MANIFEST,replay_comparison)
        case=readback.RecordedCase(directory/'entry-00',child,originals['native'],replay_owner,bound)
        driver=readback.driver_for(case,old_run,frozen_args,replay_reference,replay_compare)
        saved=readback.SavedIO(case,driver);controls=saved.controls(originals['controls'])
        replay_details=replay_adapter.half_div_successor.wrap_entry(controls['entry_controls'])(driver)
        cleanup=driver.cleanup();finish=driver.n.finish()
        require(ordinary(replay_details)==child['details'] and ordinary(cleanup)==child['cleanup_owner']
            and ordinary(driver.checks)==child['checks'] and ordinary(driver.marks)==child['observations']
            and ordinary(driver.operations)==child['operations'] and finish==child['transport'],
            'every exact original239 request, check, lifetime, owner rule and EOF physically replayed')
        readback.finish_inputs(read_original,bound)
        result.update(status='PASS_SCOPED_ORIGINAL239_WITH_SIX_SUCCESSORS',physical_replay=True,
            frames=case.s.frames,assertions=len(driver.checks),owner_blobs=len(case.blob_bytes),
            complete_snapshot_predicate_calls=case.snapshot_calls,
            tensor_public_storage_reconstructions=case.tensor_calls,frame_predicates=len(case.boundaries),
            native_child_EOFs=2,actual_pid=case.receipt['pid'],actual_start_ticks=case.receipt['start_ticks'],
            exact_original_replay_method_bindings=replay_bindings,strict_cold_physical_inputs=replay_cold['physical_inputs'],
            resource_readback=dict(reads=saved.reads,existing_output_comparisons=saved.writes,
                new_prlimit_or_proc_read_executed=False),physical_inputs=bound.rows)
    dump(directory/'preflight-report.json',result)
    return result


def half_neg(args,output,inputs,coordinator,fixtures,plan):
    from half_neg import run
    for parent in ('half_neg','numeric_predicates','half_logical'):
        for path in sorted((ROOT/'tests'/parent).glob('*.py')):inputs.bind(path)
    old=fixtures.half_neg();relu=fixtures.typed_relu()
    reference=run.read_reference(old['root'],old['execution'],inputs)
    relu_reference=run.relu_controls.read_reference(ROOT,relu['root'],relu['execution'],inputs)
    require(reference['report']['actual_process']['python']==relu_reference['report']['actual_process']['python'],
        'all371 negation and776 ReLU mother observations use the exact selected interpreter')
    require(len(reference['report']['rows'])==371
        and [row['index'] for row in reference['report']['rows'] if row['spec'].get('controls')]==[369,370],
        'complete371 mother reference and both exact original control recipes')
    directory=output/'half-neg-original-controls';directory.mkdir()
    report=dict(status='FAIL',original_reference_cases=371,original_ReLU_reference_cases=776,
        original_native_case_indices=[369,370],selected_original_native_cases=2,
        original_control_slots=46,new_semantic_successes=10,previous_relu_successes=2,
        original371_native_cases_all_executed=False,results=[],failures=[],physical_replay=False,
        reference_sha256=reference['report_sha256'],typed_relu_reference_sha256=relu_reference['report_sha256'],
        semantic_reference_sha256=reference['semantic_reference']['report_sha256'])
    wire=run.load_wire(ROOT,inputs.bind)
    census=FrameCensus([(reference['semantic_helper'].compare,'half_neg')])
    with census:
        for row in [reference['report']['rows'][i] for i in (369,370)]:
            name='case-%03d'%row['index'];saved=dict(name=name,status='FAIL');session=None;n=None
            try:
                session=run.Live(args.build_directory/'heptatorch',wire,directory/name,inputs.bind)
                n=run.Observer(session,wire,reference)
                saved['result']=run.compare(n,row,relu_reference);saved['status']='PASS'
            except BaseException as error:
                saved['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
            finally:
                if session is not None:
                    try:saved['finish']=session.finish()
                    except BaseException as error:
                        saved.update(status='FAIL',finish_error=dict(type=type(error).__name__,message=str(error)))
                saved['checks']=n.checks if n is not None else 0
                if (directory/name).exists():run.dump(directory/name/'observation.json',saved)
            report['results'].append(saved)
            if saved['status']!='PASS':report['failures'].append(name)
    report['actual_success_scope_census']=census.rows
    if report['failures']:
        dump(directory/'preflight-report.json',report)
        return report
    report['scope_census']=verify_census(census.rows,plan,'half_neg')
    semantic_records=[];relu_records=[];controls=frames=owners=checks=mappings=0
    for row,saved in zip([reference['report']['rows'][i] for i in (369,370)],report['results']):
        require(saved==json.loads(inputs.bind(directory/saved['name']/'observation.json')),
            'exact unchanged physical two-control-child report')
        session=run.Replay(args.build_directory/'heptatorch',wire,directory/saved['name'],inputs.bind)
        n=run.Observer(session,wire,reference);observed=run.compare(n,row,relu_reference);finish=session.finish()
        require(observed==saved['result'] and n.checks==saved['checks'] and finish==saved['finish'],
            'all46 control positions and complete original two recipes physically replay')
        semantic_records.extend(observed['semantic_unary_successors']);relu_records.extend(observed['typed_relu_successors'])
        controls+=observed['controls'];frames+=finish['frames'];owners+=finish['owner_reads'];checks+=n.checks
        mappings+=finish['mapping_reads']
    require(controls==46,'all original46 control slots retained')
    semantic=reference['semantic_helper'].qualify_successors(reference['semantic_reference'],semantic_records)
    relu_proof=run.relu_controls.qualify_successors(relu_reference,relu_records,'half_neg')
    report.update(status='PASS_SCOPED_ORIGINAL46_CONTROLS_WITH_TEN_SUCCESSORS',physical_replay=True,
        frames=frames,owner_reads=owners,assertions=checks,mapping_reads=mappings,native_child_EOFs=4,
        semantic_unary_control_successors=semantic,typed_relu_control_successors=relu_proof,
        original_numeric_expected_bytes_changed=False,original_input_recipe_bytes_changed=False,
        complete_original_control_bodies_executed=True)
    dump(directory/'preflight-report.json',report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-directory',type=Path,required=True)
    parser.add_argument('--expected-build-sha256',required=True)
    parser.add_argument('--expected-source-sha256',required=True)
    parser.add_argument('--expected-native-sha256',required=True)
    parser.add_argument('--torch-python',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--oracle-lock',type=Path)
    args=parser.parse_args();args.build_directory=args.build_directory.resolve(strict=True)
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();inputs=None
    report=dict(schema='heptatorch.canonical933.semantic-preflight.v1',status='FAIL',
        source_sha256=args.expected_source_sha256,native_sha256=args.expected_native_sha256,
        actual_build_sha256=args.expected_build_sha256,stages={},failures=[],
        full_project_status='HOLD',all35_suites_qualified=False,original_Half47_all47_qualified=False,
        original_Half_neg371_qualified=False,host_expected_values_computed=False,
        original_reference_matrices_trimmed=False,original_wire_requests_changed=False)
    try:
        require(not sys.flags.optimize,'all original assertions enabled')
        import qualify_current_runtime as coordinator
        inputs=coordinator.Inputs();inputs.bind(Path(__file__).resolve());inputs.bind(Path(sys.executable).resolve())
        launcher_proof=json.loads(inputs.bind(Path(__file__).with_suffix('.source-proof.json')))
        current_launcher=inputs.bind(Path(__file__).resolve())
        prior_launcher=inputs.bind(HERE/'canonical35_semantic_preflight.py',
            'd1c0c784a914145a9deeacd880dd97610b008375f5f6fe2332b1d26ad7ae9988')
        require(launcher_proof['schema']=='heptatorch.canonical933.scoped-launcher-fixture-path.v1'
            and launcher_proof['derived_sha256']==sha(current_launcher)
            and launcher_proof['original_sha256']==sha(prior_launcher)
            and launcher_proof['native_execution_performed'] is False,
            'explicit actual external launcher and unchanged frozen v4 predecessor')
        restored_launcher=current_launcher
        for site in reversed(launcher_proof['unique_replacements']):
            before,after=site['before'].encode(),site['after'].encode()
            require(site['expected_count']==restored_launcher.count(after)==1,
                'one exact launcher metadata inverse site')
            restored_launcher=restored_launcher.replace(after,before,1)
        require(restored_launcher==prior_launcher,'whole original scoped launcher restored byte for byte')
        report['scoped_launcher_source_derivation']=launcher_proof
        api=json.loads(inputs.bind(HERE/'semantic-api.json',
            '3e9b7d43b322669641e1a2d2de3882b270a1985771f236e5873771c8b758cc5d'))
        for row in api['source_files']:
            require(len(inputs.bind(HERE/row['name'],row['sha256']))==row['bytes'],
                'all seventeen frozen semantic helper input identities')
        plan=json.loads(inputs.bind(HERE/'semantic-wire-plan.json',
            '2a50188a1665bdf20d37cd6d2fd7c7c59e3cd9686c95798eaeae3947ce4a82ed'))
        for name,pin in plan['source_helper_sha256'].items():inputs.bind(HERE/name,pin)
        qualification=load(ROOT/'tools/current_runtime/qualification.py','semantic_preflight_current_build',inputs)
        built=qualification.admit_build(args.build_directory,inputs.bind,args.expected_build_sha256)
        require(built['source_sha256']==coordinator.SOURCE==args.expected_source_sha256
            and built['native_sha256']==coordinator.IMAGE==args.expected_native_sha256
            and coordinator.FUNCTIONS==933 and coordinator.UNITS==17,
            'explicit actual final933/17-object build, not a relabeled historical800')
        policy=load(HERE/'native_policy.py','semantic_preflight_native_policy',inputs)
        inputs.bind(HERE/'native-policy.json')
        report['actual_native_parameter_policy']=policy.verify_policy(
            inputs.bind(args.build_directory/'runtime.hepta',args.expected_source_sha256))
        report['actual_build_admission']=built
        # Bind the physical modules loaded by the unchanged coordinator and its
        # current admission; no report or expected tensor bytes are transformed.
        for value in list(sys.modules.values()):
            filename=getattr(value,'__file__',None)
            if filename:
                path=Path(filename)
                if path.is_file() and path.suffix=='.py' and path.resolve().is_relative_to(ROOT):
                    inputs.bind(path.resolve())
        lock_context=args.oracle_lock.open('a+b') if args.oracle_lock else contextlib.nullcontext()
        with lock_context as lock:
            if lock is not None:fcntl.flock(lock,fcntl.LOCK_EX)
            report['strict16_reference']=strict_reference(args,output,inputs,coordinator)
            fixtures=coordinator.Fixtures(output,inputs,args.torch_python)
            for name,function in (('half47_original239',half47),('half_neg_original46_controls',half_neg)):
                print(json.dumps(dict(stage=name,status='STARTED')),flush=True)
                try:
                    stage=function(args,output,inputs,coordinator,fixtures,plan)
                except BaseException as error:
                    stage=dict(status='FAIL',error=dict(type=type(error).__name__,message=str(error),
                        traceback=traceback.format_exc()))
                report['stages'][name]=stage
                if not stage['status'].startswith('PASS_SCOPED_'):report['failures'].append(name)
                print(json.dumps(dict(stage=name,status=stage['status'],error=stage.get('error'),
                    frames=stage.get('frames'),physical_replay=stage.get('physical_replay',False))),flush=True)
        changed=inputs.recheck();require(changed==[],'all bound actual source, build, reference and raw inputs unchanged')
        report['all_inputs_unchanged']=True
        if not report['failures'] and len(report['stages'])==2:
            report.update(status='PASS_SCOPED_SEMANTIC_PREFLIGHT',actual_original_native_children=3,
                original_entry_requests=239,original_neg_control_slots=46,new_explicit_successes=16,
                actual_added_native_frames=264,actual_native_child_EOFs=6,complete_physical_replay=True)
    except BaseException as error:
        report['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    report['inputs']=inputs.records if inputs is not None else {}
    report['elapsed_seconds']=time.monotonic()-started
    dump(output/'report.json',report)
    print(json.dumps(dict(status=report['status'],failures=report['failures'],error=report.get('error'),
        report_sha256=sha((output/'report.json').read_bytes())),sort_keys=True),flush=True)
    return 0 if report['status']=='PASS_SCOPED_SEMANTIC_PREFLIGHT' else 1


if __name__=='__main__':raise SystemExit(main())
