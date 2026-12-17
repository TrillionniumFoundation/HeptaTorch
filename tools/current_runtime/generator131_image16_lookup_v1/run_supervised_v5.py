#!/usr/bin/env python3
"""Run original entry96 with registered-PID hardware observation and raw wait replay."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
import traceback

OBSERVER='74f283f6854f4ec54a7c73173c9ba316519cd8aac925dfbf372190048444331c'
CONSUMER='f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6'
PROFILES='5639671b0622b236e5826cd931b1cc735487d132814358b8515584b1846d0b2e'

def need(ok,message):
    if not ok:raise ValueError(message)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('prepared','runner','observer','consumer','profiles','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--expected-runner-sha256',required=True)
    ap.add_argument('--expected-preparation-sha256',required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B')
    out=args.output.absolute();need(out.resolve()==out,'canonical output')
    out.mkdir(parents=True,exist_ok=False)
    inputs={}
    def bind(path,pin=None):
        path=Path(path).resolve(strict=True);before=path.lstat();raw=path.read_bytes();after=path.lstat()
        need(stat.S_ISREG(before.st_mode) and all(getattr(before,k)==getattr(after,k) for k in
             ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'whole stable original')
        row=dict(**ident(raw),mode=stat.S_IMODE(after.st_mode))
        need(pin is None or row['sha256']==pin,'fixed original source: '+str(path))
        need(inputs.setdefault(str(path),row)==row,'complete source unchanged')
        return raw
    bind(Path(__file__));bind(args.runner,args.expected_runner_sha256);bind(args.runner.with_name('births.py'),'1ee2500fff0c8071bd5ddfdf89d5f95ebbcd56b123aefcc33e07d0e8085f7185')
    bind(args.observer,OBSERVER);consumer_raw=bind(args.consumer,CONSUMER);bind(args.profiles,PROFILES)
    prep=bind(args.prepared/'source-admission.json',args.expected_preparation_sha256)
    python=Path(sys.executable).resolve(strict=True);bind(python)
    original=[str(python),'-I','-S','-B',str(args.runner.resolve()),'--prepared',str(args.prepared.resolve()),
              '--expected-preparation-sha256',args.expected_preparation_sha256,'--output',str(out/'original')]
    command=[str(python),'-I','-S','-B',str(args.observer.resolve()),'--profile',str(args.profiles.resolve()),
             '--output',str(out/'family-trace'),'--cwd',str(args.prepared.resolve()),'--']+original
    report=dict(schema='heptatorch.generator131-image16.original-entry96-supervision.v1',status='FAIL',
                argv=command,original_argv=original,original_cwd=str(args.prepared.resolve()),inputs=inputs,
                stdout_EOF=False,stderr_EOF=False,exit_code=None,deadline_seconds=900,
                original131_qualification=False,original35_qualification=False,Torch_executed=False,
                numerical_qualification_transferred=False,error=None)
    save(out/'request.json',report);started=time.monotonic();process=None;code=1
    try:
        with (out/'stdout.bin').open('xb') as stdout,(out/'stderr.bin').open('xb') as stderr:
            process=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
                                     cwd=str(args.prepared.resolve()),env=dict(os.environ),start_new_session=True)
            report['pid']=process.pid
            birth=Path('/proc/%d/stat'%process.pid).read_bytes();fields=birth[birth.rfind(b')')+2:].split()
            need(int(birth.split(b' ',1)[0])==process.pid and int(fields[1])==os.getpid(),'actual observer process birth')
            (out/'birth.proc-stat.bin').write_bytes(birth);report.update(start_ticks=int(fields[19]),birth=ident(birth))
            actual=Path('/proc/%d/exe'%process.pid).read_bytes();need(actual==python.read_bytes(),'actual observer Python executable')
            (out/'actual-python.bin').write_bytes(actual);report['actual_python']=ident(actual)
            try:
                exit_code=process.wait(timeout=900)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid,9);process.wait();report.update(timed_out=True,forced_cleanup=True)
                raise
        report.update(exit_code=exit_code,stdout_EOF=True,stderr_EOF=True)
        need(exit_code==0 and (out/'stderr.bin').read_bytes()==b'','actual original entry96 and observer completed normally')
        original_report=json.loads((out/'original/report.json').read_bytes())
        need(original_report['status']=='PASS_ORIGINAL_ENTRY59_AND_DISPATCH37'
             and original_report['cases']==96 and original_report['all_inputs_unchanged']
             and original_report['actual_native_processes']==110,'complete original numerical/control execution')
        expected=json.loads((out/'original/expected-native-processes.json').read_bytes())
        need(len(expected)==86,'complete independently captured original fixed-image processes')
        spec=importlib.util.spec_from_file_location('entry96_independent_family_consumer',args.consumer)
        module=importlib.util.module_from_spec(spec);exec(compile(consumer_raw,str(args.consumer),'exec'),module.__dict__)
        verified=module.verify_trace(out/'family-trace',profile_path=args.profiles.resolve(),
            observer_source_path=args.observer.resolve(),expected_root_argv=original,
            expected_root_cwd=str(args.prepared.resolve()),expected_native_processes=expected)
        need(verified['original_kernel_statuses_independently_replayed'] is True
             and verified['registered_pid_collection_verified'] is True
             and verified['kernel_terminal_drain']=='ECHILD','complete independent original kernel wait replay')
        save(out/'independent-family-observation.json',verified)
        report.update(status='PASS_ACTUAL_ORIGINAL_ENTRY59_DISPATCH37_AND_COMPLETE_FAMILY_OBSERVATION',
                      original_result=ident((out/'original/report.json').read_bytes()),
                      independent_family_consumer=ident((out/'independent-family-observation.json').read_bytes()),
                      cases=96,original_native_processes=110,independent_native_image_population=86)
        code=0
    except BaseException:
        report['error']=traceback.format_exc()
        if process is not None and process.poll() is None:
            os.killpg(process.pid,9);process.wait();report['forced_cleanup']=True
        if process is not None:report['exit_code']=process.returncode
    finally:
        report['stdout']=ident((out/'stdout.bin').read_bytes()) if (out/'stdout.bin').exists() else None
        report['stderr']=ident((out/'stderr.bin').read_bytes()) if (out/'stderr.bin').exists() else None
        try:
            for path,row in list(inputs.items()):bind(path,row['sha256'])
            report['all_original_sources_unchanged']=True
        except BaseException:report['input_error']=traceback.format_exc();report['status']='FAIL';code=1
        report['elapsed_seconds']=time.monotonic()-started;save(out/'terminal.json',report)
        print(json.dumps({k:report.get(k) for k in ['status','exit_code','cases','original_native_processes','error']},sort_keys=True))
    return code

if __name__=='__main__':raise SystemExit(main())
