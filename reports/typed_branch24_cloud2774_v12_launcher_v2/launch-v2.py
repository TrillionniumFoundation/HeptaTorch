#!/usr/bin/env python3
"""Single explicit cloud-v12 branch24 execution under the unchanged supervisor."""
import hashlib,importlib.util,inspect,json,os,sys,traceback
from pathlib import Path

SOURCE=Path("/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-v1/source")
BUILD=Path('/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/native2774-paired-v3')
OUTPUT=SOURCE.parent/'actual-native24-v2'
MANIFEST="25b76f97f4836d6917480449d639e0e3dd1a57f76025956b455a83d47de7cc31"
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"

def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,obj):
    with Path(path).open('x') as target:target.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def good(receipt):
    return receipt.get('started') is True and receipt.get('exit_code')==0 and receipt.get('stdout_EOF') is True and receipt.get('stderr_EOF') is True and receipt.get('stderr_bytes')==0 and receipt.get('forced_cleanup') is False and not any(receipt.get(k) for k in ('timed_out','execution_error','error','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I -S -B')
    need(pin(SOURCE/'source-manifest.json')['sha256']==MANIFEST,'entire source before execution')
    need(pin(SOURCE/'process.py')['sha256']==SUPERVISOR,'unchanged original process supervisor')
    spec=importlib.util.spec_from_file_location('branch24_exact_original_supervisor',SOURCE/'process.py')
    process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
    preflight=[sys.executable,'-I','-S','-B',str(SOURCE/'preflight.py'),'--source-manifest-sha256',MANIFEST]
    native=[sys.executable,'-I','-S','-B',str(SOURCE/'native.py'),'--source-manifest-sha256',MANIFEST,'--build',str(BUILD),'--output',str(OUTPUT/'native24')]
    for name,command,timeout in (('preflight',preflight,120),('native',native,1200)):
        inspect.signature(process.execute).bind(command,OUTPUT/(name+'-process'),timeout,cwd=SOURCE,mirror_stderr=True)
    OUTPUT.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.branch24.cloud-v12.actual-supervisor.v1',status='RUNNING',actual_pid=os.getpid(),actual_argv=sys.orig_argv,
        source_manifest_sha256=MANIFEST,source_hia_sha256='2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8',
        native_elf_sha256='669f3b39b9f904d38fc01f445054775892145e9e2407433b692cb12270c73b73',
        launcher=pin(__file__),supervisor=pin(SOURCE/'process.py'),processes=[],original_desktop_v11_execution='UNKNOWN',
        original_desktop_unknown_not_replayed=True,actual_Torch_executed=False,previous_qualification_transferred=False)
    save(OUTPUT/'launch.json',report)
    result=1
    try:
        for name,command,timeout in (('preflight',preflight,120),('native',native,1200)):
            (OUTPUT/(name+'-process')).mkdir(parents=True,exist_ok=False)
            receipt=process.execute(command,OUTPUT/(name+'-process'),timeout,cwd=SOURCE,mirror_stderr=True)
            report['processes'].append(dict(stage=name,receipt=receipt))
            need(receipt.get('argv')==command and good(receipt),'complete actual child '+name)
        native_report=json.loads((OUTPUT/'native24/report.json').read_bytes())
        need(native_report['status']=='PASS_ACTUAL_NATIVE_TYPED_BRANCH24' and len(native_report['results'])==24 and not native_report['failures'],'all24 complete actual normal branch cases')
        report.update(status='PASS_ACTUAL_CLOUD_V12_BRANCH24',native_report=pin(OUTPUT/'native24/report.json'),cases=24)
        result=0
    except BaseException as error:
        report.update(status='FAIL_ACTUAL_CLOUD_V12_BRANCH24',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        save(OUTPUT/'report.json',report)
        print(json.dumps(dict(status=report['status'],actual_pid=report['actual_pid'],output=str(OUTPUT),processes=[dict(stage=x['stage'],pid=x['receipt'].get('pid'),exit_code=x['receipt'].get('exit_code'),stdout_EOF=x['receipt'].get('stdout_EOF'),stderr_EOF=x['receipt'].get('stderr_EOF')) for x in report['processes']]),sort_keys=True),flush=True)
    return result
if __name__=='__main__':raise SystemExit(main())
