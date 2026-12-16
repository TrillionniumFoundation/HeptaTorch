"""Fresh complete twenty-layer admission for the original 270-case workload."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
CURRENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original35_successor_v3')
BUILD=CURRENT.parents[2]/'paired-v1/native-first'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
EXPECTED='c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b'
PYTHON='/data/heptatorch-1b03-original35/private-v2/bin/python3.12'
PROCESS=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository/tests/current_runtime_process.py')
READS=0
LIVE_OUTPUT=None

def need(ok,rule):
    if not ok:raise AssertionError(rule)

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def bind_inputs(inputs,records):
    for path,row in records.items():
        raw=inputs.bind(Path(path),row['sha256'])
        need(len(raw)==row['bytes'] and Path(path).stat().st_mode&0o7777==row['mode'],
             'all complete actual child inputs and modes rebound')

def isolated_child(directory,expected,inputs):
    global READS,LIVE_OUTPUT
    need(__debug__ and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         'real live Python retains assertions and disables bytecode writes')
    args=sys.argv
    if READS==0:
        need(len(args) in (7,8) and Path(args[0]).resolve(strict=True)==HERE/'run.py' and
             args[1:3]==['--build-directory',str(directory)] and
             args[3:5]==['--expected-build-sha256',expected] and args[5]=='--output' and
             (len(args)==7 or args[7]=='--prepare-only'),
             'the exact original270 live entry delegates its first complete build read')
        LIVE_OUTPUT=Path(args[6]).absolute()
    else:
        need(READS==1 and LIVE_OUTPUT is not None,'the original immutable runner makes the second read')
        package=LIVE_OUTPUT.with_name(LIVE_OUTPUT.name+'-source-package')
        expected_argv=[str(package/'run.py'),'--repository',str(PROCESS.parents[1]),
            '--binary',str(directory/'heptatorch'),'--source',str(directory/'runtime.hepta'),
            '--build-directory',str(directory),'--output',str(LIVE_OUTPUT),
            '--expected-source-sha256',SOURCE,'--expected-native-sha256',IMAGE,
            '--expected-build-sha256',expected]
        need(args==expected_argv or args==expected_argv+['--prepare-only'],
             'exact immutable270 runner performs its fresh second build read')
    output=LIVE_OUTPUT
    need(output.is_relative_to(Path('/data')) and output.parent.is_dir() and READS in (0,1),
         'two fresh original270 admission records on the data filesystem')
    execution=output.with_name(output.name+'-complete-isolated-admission-'+str(READS))
    READS+=1
    execution.mkdir(exist_ok=False)
    interpreter=Path(sys.executable).absolute()
    need(str(interpreter)==PYTHON,'same physical reference interpreter performs actual isolation')
    inputs.bind(interpreter,'6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410')
    target=CURRENT/'isolated_build.py'
    target_raw=inputs.bind(target)
    inputs.bind(PROCESS,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
    process=load(PROCESS,'original270_fixed_owned_process_supervisor')
    report_path=execution/'report.json'
    command=[str(interpreter),'-I','-S','-B',str(target),'--build-directory',str(directory),
        '--expected-build-sha256',expected,'--output',str(report_path)]
    intent=dict(argv=command,cwd='/data',timeout_seconds=1800,
        source_only_child=True,native_executed=False,Torch_executed=False)
    with (execution/'request.json').open('x') as stream:
        json.dump(intent,stream,sort_keys=True,indent=2);stream.write('\n')
    inputs.bind(execution/'request.json')
    receipt=process.execute(command,execution,1800,cwd=Path('/data'))
    need(receipt['argv']==command and receipt['started'] is True and receipt['exit_code']==0 and
         receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and
         receipt['stderr_bytes']==0 and not receipt.get('forced_cleanup') and
         not receipt.get('timed_out') and not receipt.get('cleanup_errors') and
         not receipt.get('running_descendants_after_cleanup') and not receipt.get('terminated_process_groups') and
         not receipt.get('execution_error') and not receipt.get('error'),
         'actual isolated child argv, exit, both EOFs and entire owned-process cleanup')
    if 'cwd' in receipt:need(receipt['cwd']=='/data','actual child working directory')
    need(json.loads(inputs.bind(execution/'runner.json'))==receipt,'complete persisted process receipt')
    streams={}
    for channel in ('stdout','stderr'):
        raw=inputs.bind(execution/('runner.'+channel),receipt[channel+'_sha256'])
        need(len(raw)==receipt[channel+'_bytes'],'complete actual admission child stream')
        streams[channel]=raw
    raw=inputs.bind(report_path);result=json.loads(raw)
    need(result['schema']=='heptatorch.unified2662.original35.actual-isolated-build-admission.v1' and
         result['status']=='PASS_ACTUAL_ISOLATED_COMPLETE20_BUILD_AND_ORIGINAL_GATE_INVERSE' and
         result['actual_flags']==dict(isolated=1,no_site=1,dont_write_bytecode=1,optimize=0) and
         result['source_sha256']==SOURCE and result['native_sha256']==IMAGE and
         result['expected_build_sha256']==expected and result['source_function_count']==2662 and
         result['all_inputs_unchanged'] is True and result['native_executed'] is False and
         result['Torch_executed'] is False and result['process_launch_attempts']==[],
         'whole newly executed isolated twenty-layer source and build result')
    need(json.loads(streams['stdout'])==dict(status=result['status'],report_bytes=len(raw),
         report_sha256=identity(raw)['sha256']) and streams['stderr']==b'',
         'whole stdout joins the complete actual child report')
    bind_inputs(inputs,result['inputs'])
    need(inputs.bind(target)==target_raw,'actual child source unchanged')
    return result['built']

def admit(directory,expected,inputs):
    directory=Path(directory).resolve(strict=True)
    need(directory==BUILD and expected==EXPECTED,'only the exact first common2662 cold image')
    verifier=load(HERE/'verify_successor.py','original270_whole_source_successor')
    proof=verifier.verify()
    for path,row in proof['inputs'].items():
        need(identity(inputs.bind(Path(path),row['sha256']))==row,'every source inverse input rebound')
    if sys.flags.isolated and sys.flags.no_site:
        inputs.bind(CURRENT/'binding.py','75b60dbabfe9f7c370d15d09e9860447950b691be6bf4c10a041177b3ea9bd78')
        binding=load(CURRENT/'binding.py','original270_fresh_complete20_original_binding')
        built,_=binding.bind_build(directory,expected,inputs)
    else:
        built=isolated_child(directory,expected,inputs)
    need(built['source_sha256']==SOURCE and built['native_sha256']==IMAGE and
         built['functions']==2662 and built['units_planned']==51 and built['actual_build_sha256']==EXPECTED and
         built['complete_build_proof']['status']=='PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK' and
         built['complete_build_proof']['complete_files_rechecked']==1891 and
         built['complete_build_proof']['complete_reports_rechecked']==9 and
         built['complete_build_proof']['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4),
         'complete selected cold pair, twenty layers, 51 units and 160 products per build')
    need(verifier.verify()==proof and not inputs.recheck(),'all source and build inputs unchanged')
    return built
