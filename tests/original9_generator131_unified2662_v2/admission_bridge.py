"""Use the unchanged full20 reader in a real isolated child of the private Generator worker."""
import sys
ATTEMPTS=[]
def audit(event,args):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        ATTEMPTS.append(event);raise RuntimeError('isolated Generator source admission cannot start a process')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        ATTEMPTS.append('import:'+args[0]);raise RuntimeError('isolated Generator source admission cannot import Torch')
if sys.argv[1:2]==['--child']:sys.addaudithook(audit)
import argparse,hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREFIX=Path('/data/heptatorch-1b03-original35/private-v2')
CURRENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
IMAGE_READER=CURRENT/'source/tests/unified_sqrt_l9_original_groups_image_v1/image.py'
IMAGE_READER_SHA='259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13'
BINDING=CURRENT/'source/tests/unified_sqrt_l9_original35_successor_v3/binding.py'
BINDING_SHA='75b60dbabfe9f7c370d15d09e9860447950b691be6bf4c10a041177b3ea9bd78'
BUILD_SHA='c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b'
PYTHON_SHA='6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
SUPERVISOR_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def load(path,name,expected):
    path=Path(path);raw=path.read_bytes();need(pin(raw)['sha256']==expected,'complete fixed bridge dependency')
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m)
    need(path.read_bytes()==raw,'unchanged full bridge dependency')
    return m
def flags():return dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode,optimize=sys.flags.optimize)
def admit(image,profile,directory,bind,expected,paths):
    need(__debug__ and sys.flags.isolated==sys.flags.dont_write_bytecode==1 and sys.flags.optimize==0,'real assertion-enabled isolated Generator parent')
    directory=Path(directory).resolve(strict=True);need(directory==profile.build_directory==CURRENT/'paired-v1/native-first' and expected==BUILD_SHA,'one actual complete common2662 cold build')
    bind(Path(__file__).resolve());bind(IMAGE_READER,IMAGE_READER_SHA)
    if sys.flags.no_site==1:
        return profile.admit_build(directory,bind,expected)
    need(sys.flags.no_site==0 and Path(sys.executable)==PREFIX/'bin/python3.12'
         and Path(sys.prefix)==Path(sys.base_prefix)==PREFIX
         and all(Path(p).resolve().is_relative_to(PREFIX) for p in sys.path),
         'only the actual original private Torch interpreter uses delegated admission')
    root=profile.repository.parent;tool=root/'abi16-pair'
    output=Path(sys.argv[-1]).resolve(strict=True)
    need(output.is_dir() and output.is_relative_to(Path('/data'))
         and not output.is_relative_to(root) and not output.is_relative_to(CURRENT),
         'actual original native output outside all frozen source and build inputs')
    original_argv=[str(HERE/'worker.py'),'--package',paths['qualifier_package'],'--private-prefix',str(PREFIX),
        '--repository',str(profile.repository),'--candidate',str(root/'candidate712'),'--build-directory',str(directory),
        '--tool-build',str(tool),'--stack-build',paths['pair_first'],'--original-package-root',str(root/'original26'),
        '--expected-native-sha256',image.IMAGE,'--expected-build-sha256',expected,
        '--expected-tool-build-sha256',pin(bind(tool/'build.json'))['sha256'],'--output',str(output)]
    need(sys.argv==original_argv,'the entire real original Generator worker argv is preserved')
    interpreter=Path(sys.executable);bind(interpreter.resolve(strict=True),PYTHON_SHA)
    process_path=profile.repository/'tests/current_runtime_process.py';bind(process_path,SUPERVISOR_SHA)
    process=load(process_path,'generator2662_original_process_supervisor_for_source_child',SUPERVISOR_SHA)
    execution=output/'complete-isolated2662-admission';execution.mkdir(exist_ok=False);result_path=execution/'report.json'
    command=[str(interpreter),'-I','-S','-B',str(Path(__file__).resolve()),'--child','--config',str(profile.config_path),'--output',str(result_path)]
    request=dict(argv=command,cwd='/data',timeout_seconds=2400,parent_argv=list(sys.argv),parent_flags=flags(),physical_python=str(interpreter.resolve(strict=True)))
    (execution/'request.json').write_bytes(encoded(request));bind(execution/'request.json')
    receipt=process.execute(command,execution,2400,cwd=Path('/data'))
    need(receipt['argv']==command and receipt['started'] is True and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
         and receipt['stderr_bytes']==0 and not receipt.get('error') and not receipt.get('execution_error') and not receipt.get('timed_out')
         and not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
         and not receipt.get('terminated_process_groups'),'whole actual source child exit, argv, streams and cleanup')
    need(json.loads(bind(execution/'runner.json'))==receipt,'whole actual supervisor receipt')
    streams={}
    for stream in ('stdout','stderr'):
        raw=bind(execution/('runner.'+stream),receipt[stream+'_sha256']);need(len(raw)==receipt[stream+'_bytes'],'whole child stream byte count');streams[stream]=raw
    raw=bind(result_path);result=json.loads(raw)
    need(result['status']=='PASS_REAL_ISOLATED_GENERATOR_COMPLETE20_SOURCE_ADMISSION'
         and result['actual_flags']==dict(isolated=1,no_site=1,dont_write_bytecode=1,optimize=0)
         and result['actual_argv']==command[4:] and result['config']==str(profile.config_path)
         and result['physical_python']==str(interpreter.resolve(strict=True))
         and result['source_sha256']==image.SOURCE and result['native_sha256']==image.IMAGE
         and result['all_inputs_unchanged'] and result['process_launch_attempts']==[]
         and not result['native_executed'] and not result['Torch_executed'],'real complete child identity and no hidden execution')
    need(json.loads(streams['stdout'])==dict(status=result['status'],report=pin(raw)) and streams['stderr']==b'','exact stdout-to-complete-child-report join')
    for path,row in result['inputs'].items():
        value=bind(Path(path),row['sha256']);need(pin(value)=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(Path(path).stat().st_mode)==row['mode'],'every fresh child input fully rebound in real private parent')
    proof=result['complete20'];contract=image.validate(proof,profile.config['paired_build_report']['path'],bind)
    need(contract==result['complete20_contract'] and result['cold_report']==json.loads(bind(directory/'build.json',expected)),'complete actual51-unit cold report and unchanged full20 reader contract')
    profile.bind_producers(bind)
    return result['cold_report']
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--child',action='store_true',required=True);parser.add_argument('--config',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    need(__debug__ and flags()==dict(isolated=1,no_site=1,dont_write_bytecode=1,optimize=0),'real isolated child flags, never synthesized')
    need(not args.output.exists() and args.output.is_absolute() and args.output.is_relative_to(Path('/data')),'fresh durable complete child result')
    image=load(IMAGE_READER,'generator2662_unchanged_complete_image_child',IMAGE_READER_SHA)
    binding=load(BINDING,'generator2662_complete_original_input_reader_child',BINDING_SHA);inputs=binding.Inputs()
    inputs.bind(Path(__file__).resolve());inputs.bind(Path(sys.executable).resolve(strict=True),PYTHON_SHA)
    module=image.install(args.config);profile=module.Profile(args.config)
    built=profile.admit_build(profile.build_directory,inputs.bind,BUILD_SHA)
    proof=json.loads(inputs.bind(Path(profile.config['derivations_directory'])/'common2662-fresh-complete20-proof.json'))
    contract=image.validate(proof,profile.config['paired_build_report']['path'],inputs.bind)
    profile.bind_producers(inputs.bind);need(not inputs.recheck() and not ATTEMPTS and 'torch' not in sys.modules,'whole fresh admission input recheck and no process/Torch')
    result=dict(status='PASS_REAL_ISOLATED_GENERATOR_COMPLETE20_SOURCE_ADMISSION',actual_flags=flags(),actual_argv=list(sys.argv),config=str(profile.config_path),
        physical_python=str(Path(sys.executable).resolve(strict=True)),source_sha256=image.SOURCE,native_sha256=image.IMAGE,
        cold_report=built,complete20=proof,complete20_contract=contract,inputs=inputs.records,all_inputs_unchanged=True,
        process_launch_attempts=ATTEMPTS,native_executed=False,Torch_executed=False)
    raw=encoded(result)
    with args.output.open('xb') as f:f.write(raw)
    print(json.dumps(dict(status=result['status'],report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()

