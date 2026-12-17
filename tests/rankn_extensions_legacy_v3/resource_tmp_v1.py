#!/usr/bin/env python3
"""Resource-guarded execution of an unchanged complete legacy successor group."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
APPLICATION = Path('/tmp/HeptaTorch-extensions2537-cli-build-v1')
HERE = Path(__file__).resolve().parent
TMP_FLOOR = 1_600_000_000
GLOBAL_TMP_FLOOR = 700 * 1024 * 1024
MEMORY_FLOOR = 2_000_000_000
RUNTIME_MEMORY_FLOOR = 512 * 1024 * 1024
BUDGET = 512 * 1024 * 1024
STOP_WRITING_AT = 480 * 1024 * 1024


def identity(path):
    with Path(path).open('rb') as stream:
        return dict(bytes=Path(path).stat().st_size, sha256=hashlib.file_digest(stream,'sha256').hexdigest())


def resources():
    fs = os.statvfs('/tmp')
    available = next(int(line.split()[1]) * 1024 for line in Path('/proc/meminfo').read_text().splitlines()
                     if line.startswith('MemAvailable:'))
    total = allocated = count = 0
    for root in Path('/tmp').glob('HeptaTorch-legacy2537-original76-*'):
        for path in root.rglob('*') if root.is_dir() else (root,):
            if path.is_symlink():
                raise ValueError('Unexpected symlink in owned evidence: '+str(path))
            if path.is_file():
                try:
                    row = path.stat()
                except FileNotFoundError:
                    continue
                total += row.st_size
                allocated += row.st_blocks * 512
                count += 1
    return dict(tmp_free_bytes=fs.f_bavail*fs.f_frsize, mem_available_bytes=available,
                total_new_logical_bytes=total,total_new_allocated_bytes=allocated,files=count)


def guard(row, initial=False):
    if row['tmp_free_bytes'] < (TMP_FLOOR if initial else GLOBAL_TMP_FLOOR):
        return 'TMP_FREE_BELOW_1_6GB_BEFORE_START' if initial else 'GLOBAL_TMP_FREE_BELOW_700MIB'
    if row['mem_available_bytes'] < (MEMORY_FLOOR if initial else RUNTIME_MEMORY_FLOOR):
        return 'MEMAVAILABLE_BELOW_2GB_BEFORE_START' if initial else 'RUNTIME_MEMAVAILABLE_BELOW_512MIB'
    if max(row['total_new_logical_bytes'],row['total_new_allocated_bytes']) >= STOP_WRITING_AT:
        return 'OUTPUT_GUARD_AT_480MIB_BEFORE_512MIB_LIMIT'
    return None


def write(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--suite',choices=('original76',),required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    output=a.output.absolute()
    if output.exists() or output.parent != Path('/tmp') or not output.name.startswith('HeptaTorch-legacy2537-original76-'):
        raise ValueError('Fresh owned /tmp output required')
    logs=HERE/a.suite
    logs.mkdir(exist_ok=False)
    before=resources()
    source_files={str(path):identity(path) for path in sorted((ROOT/'tests/rankn_extensions_legacy_v3').iterdir()) if path.is_file()}
    argv=[sys.executable,'-I','-S','-B',str(ROOT/'tests/rankn_extensions_legacy_v3/run.py'),
          '--repository',str(ROOT),'--original-repository',str(ROOT),
          '--build-report',str(APPLICATION/'build.json'),'--output',str(output)]
    report=dict(schema='heptatorch.legacy2537.original76-resource-supervisor.v3',status='RUNNING',suite=a.suite,
                argv=argv,cwd=str(ROOT),output=str(output),before=before,source_files=source_files,
                required_tmp_free_bytes=TMP_FLOOR,global_minimum_tmp_free_bytes=GLOBAL_TMP_FLOOR,
                required_memavailable_bytes=MEMORY_FLOOR,
                runtime_minimum_memavailable_bytes=RUNTIME_MEMORY_FLOOR,
                original_eager_input_custody_retained=True,
                output_accounting_prefix="HeptaTorch-legacy2537-original76-",
                maximum_cumulative_output_bytes=BUDGET,early_stop_bytes=STOP_WRITING_AT,
                cgroup_limit_available=False,unchanged_original_driver=True,
                native_predicates_modified=False,reference_expected_values_modified=False,
                phases=[],native_execution_result=None)
    write(logs/'request.json',report)
    violation=guard(before, initial=True)
    if violation:
        report.update(status='BLOCKED_BEFORE_GROUP',resource_violation=violation)
        write(logs/'report.json',report)
        print(json.dumps(report),flush=True)
        return 2
    started=time.monotonic();seen=set();samples=0
    minima=dict(tmp_free_bytes=before['tmp_free_bytes'],mem_available_bytes=before['mem_available_bytes'])
    peak=before['total_new_logical_bytes'];process=None;failure=None
    with (logs/'stdout.bin').open('xb') as stdout,(logs/'stderr.bin').open('xb') as stderr:
        process=subprocess.Popen(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
        report['pid']=process.pid
        spec=importlib.util.spec_from_file_location('owned_process_tree',ROOT/'tests/current_runtime_process.py')
        process_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(process_module)
        tree=process_module.ProcessTree(process.pid)
        try:
            while process.poll() is None:
                tree.track()
                row=resources();samples+=1
                for key in minima:minima[key]=min(minima[key],row[key])
                peak=max(peak,row['total_new_logical_bytes'])
                for request in sorted((output/'processes').glob('*/request.json')):
                    if str(request) not in seen:
                        seen.add(str(request))
                        phase=dict(name=request.parent.name,request=identity(request),resources=row,
                                   elapsed_seconds=time.monotonic()-started,
                                   observation='first observed original stage request under continuous resource monitoring')
                        report['phases'].append(phase)
                        print(json.dumps(dict(suite=a.suite,phase=phase['name'],resources=row)),flush=True)
                violation=guard(row)
                if time.monotonic()-started>4500:violation='GROUP_SUPERVISOR_DEADLINE'
                if violation:
                    failure=violation
                    tree.stop();process.wait(timeout=10)
                    break
                time.sleep(.25)
        except BaseException:
            failure=traceback.format_exc()
            if tree.running():tree.stop()
            process.wait(timeout=10)
        process.wait()
        remaining=tree.running()
        if remaining:
            failure=failure or 'RUNNING_DESCENDANTS_AFTER_DRIVER_EXIT'
            tree.stop()
        report['process_tree'] = dict(termination_method='exact-PID-starttime-and-pidfd-signals',
            tracked_processes=[dict(pid=pid,**row) for pid,row in sorted(tree.known.items())],
            cleanup_errors=tree.cleanup_errors,terminated_process_groups=sorted(tree.terminated_groups),
            running_descendants_after_cleanup=sorted(tree.running()))
    after=resources()
    source_after={name:identity(name) for name in source_files}
    report.update(exit_code=process.returncode,elapsed_seconds=time.monotonic()-started,after=after,
                  minima=minima,peak_logical_bytes=peak,resource_samples=samples,
                  resource_violation=failure,source_files_unchanged=source_files==source_after,
                  stdout=identity(logs/'stdout.bin'),stderr=identity(logs/'stderr.bin'),
                  terminal_streams_complete=True)
    top_path=output/'report.json'
    if top_path.exists():
        top=json.loads(top_path.read_bytes())
        report['native_execution_result']=dict(status=top.get('status'),report=identity(top_path),
            actual_cases=top.get('actual_cases'),original_final_qualification=top.get('original_final_qualification'),
            captured_owner_counts=top.get('captured_owner_counts'),error=top.get('error'))
    good=(failure is None and process.returncode==0 and source_files==source_after
          and report['native_execution_result'] is not None
          and report['native_execution_result']['status']=='PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2537'
          and max(after['total_new_logical_bytes'],after['total_new_allocated_bytes'])<=BUDGET)
    report['status']='PASS_UNCHANGED_COMPLETE_GROUP_AND_RESOURCE_GUARDS' if good else 'FAIL_UNCHANGED_GROUP_RETAINED'
    write(logs/'report.json',report)
    print(json.dumps(report,sort_keys=True),flush=True)
    return 0 if good else 1


if __name__=='__main__':
    raise SystemExit(main())
