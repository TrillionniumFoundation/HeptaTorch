#!/usr/bin/env python3
"""One new pinned Torch192 process between complete original before/after custody."""
import argparse
import fcntl
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
FIXED_MANIFEST='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON=dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
PROCESS=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
CUSTODY=dict(bytes=8581,sha256='80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189')
def need(value,message):
    if not value:raise AssertionError(message)
raw=(HERE/'common.py').read_bytes()
need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==COMMON,'whole original common')
_spec=importlib.util.spec_from_file_location('half192_supervisor_common',HERE/'common.py')
common=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(common)
def equal_files(a,b):
    with a.open('rb') as x,b.open('rb') as y:
        while True:
            p,q=x.read(common.CHUNK),y.read(common.CHUNK)
            need(p==q,'entire before and after custody byte-for-byte equal')
            if not p:return
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--fixed',type=Path,required=True)
    p.add_argument('--environment',type=Path,required=True)
    p.add_argument('--environment-sha256',required=True)
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real original isolated supervisor flags')
    fixed=a.fixed.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.half-matmul192.supervised-complete-reference.v1',status='RUNNING',
        processes={},previous_PASS_transferred=False,native_executed=False,mathematical_reference_executed=False,
        source_manifest_sha256=a.source_manifest_sha256)
    try:
        inputs=common.source_manifest(HERE,a.source_manifest_sha256)
        inputs.update(common.source_manifest(fixed,FIXED_MANIFEST))
        cfgpath=a.environment.resolve(strict=True);raw=common.read(cfgpath)
        need(common.bytes_pin(raw)['sha256']==a.environment_sha256,'entire fixed actual environment')
        cfg=json.loads(raw);prefix=Path(cfg['private_prefix']).resolve(strict=True)
        repository=Path(cfg['reference_repository']).resolve(strict=True)
        need(cfg['source_manifest_sha256']==FIXED_MANIFEST,'same full original environment producer')
        inputs[str(cfgpath)]=common.identity(cfgpath)
        pins=common.load_pins(fixed);python=prefix/pins['python']['path']
        need(common.simple(common.identity(python))==common.simple(pins['python']),'whole original private Python executable')
        process=common.module(HERE/'process.py','half192_original_process',PROCESS)
        custody=common.module(fixed/'custody.py','half192_original_custody',CUSTODY)
        source=out/'source';source.mkdir()
        entry=source/'entry.py';profile_path=source/'profile.json'
        profile=dict(schema='heptatorch.half-matmul192.generated-profile.v1',fixed=str(fixed),
            source_manifest_sha256=a.source_manifest_sha256,entry=str(entry),cases=common.bytes_pin(common.read(HERE/'cases.json')))
        common.save(profile_path,profile);profile_sha=common.identity(profile_path)['sha256']
        collector=HERE/'collect.py';collector_pin=common.simple(common.identity(collector))
        entry_raw=("import hashlib,importlib.util\nfrom pathlib import Path\n"
            "p=Path("+repr(str(collector))+")\nb=p.read_bytes()\n"
            "if dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())!="+repr(collector_pin)+":raise ValueError('whole collector')\n"
            "s=importlib.util.spec_from_file_location('halfmatmul192_actual',p)\nm=importlib.util.module_from_spec(s);s.loader.exec_module(m)\n"
            "raise SystemExit(m.main("+repr(str(profile_path))+","+repr(profile_sha)+"))\n").encode()
        compile(entry_raw,'<actual-half192-entry>','exec')
        with entry.open('xb') as f:f.write(entry_raw)
        common.save(source/'entry-provenance.json',dict(collector=collector_pin,entry=common.bytes_pin(entry_raw),
            actual_function_arguments=[str(profile_path),profile_sha],actual_orig_argv_modified=False))
        actual=out/'reference';proc=out/'actual-process';proc.mkdir()
        command=[str(python),'-B',str(entry),'--environment',str(cfgpath),
                 '--environment-sha256',a.environment_sha256,'--output',str(actual)]
        inspect.signature(process.execute).bind(command,proc,1800,cwd=repository,mirror_stderr=True)
        lock=prefix/'strict-oracle.lock'
        need(lock.is_file(),'original existing immutable prefix lock')
        with lock.open('rb') as held:
            fcntl.flock(held.fileno(),fcntl.LOCK_EX)
            common.save(out/'custody-before.json',custody.verify(cfgpath,a.environment_sha256))
            try:
                receipt=process.execute(command,proc,1800,cwd=repository,mirror_stderr=True)
                report['processes']['actual']=receipt
            finally:
                common.save(out/'custody-after.json',custody.verify(cfgpath,a.environment_sha256))
                equal_files(out/'custody-before.json',out/'custody-after.json')
            fcntl.flock(held.fileno(),fcntl.LOCK_UN)
        need(common.complete_receipt(receipt,command),'real numerical child complete success and dual EOF')
        original=json.loads(common.read(actual/'report.json'))
        numerical=json.loads(common.read(actual/'matmul192-report.json'))
        need(original['actual_process']['pid']==receipt['pid'] and original['actual_process']['argv']==command
             and numerical['actual_pid']==receipt['pid'] and numerical['actual_argv']==command
             and numerical['status']=='PASS_ACTUAL_FIXED_TORCH_HALF_MATMUL192' and numerical['errors']==[],
             'same actual child original11 and all192 normal observations')
        common.unchanged(inputs)
        report.update(status='PASS_COMPLETE_FIXED_HALF_MATMUL192_BEFORE_ACTUAL_AFTER',
            mathematical_reference_executed=True,source_inputs=inputs,
            environment=common.bytes_pin(raw),environment_path=str(cfgpath),
            original_eleven=common.simple(common.identity(actual/'report.json')),
            actual_reference=common.simple(common.identity(actual/'matmul192-report.json')),
            actual_reference_path=str(actual/'matmul192-report.json'),
            custody_before=common.simple(common.identity(out/'custody-before.json')),
            custody_after=common.simple(common.identity(out/'custody-after.json')),
            complete17467_and_official12567=True,all_complete_inputs_unchanged=True,
            private_lock_scope='complete before, one real numerical child, complete after; released before pure')
    except BaseException as e:
        report.update(status='FAIL_COMPLETE_FIXED_HALF_MATMUL192_BEFORE_ACTUAL_AFTER',
            error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
    common.save(out/'report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','error','actual_reference','custody_before','custody_after')}),flush=True)
    return int(report['status']!='PASS_COMPLETE_FIXED_HALF_MATMUL192_BEFORE_ACTUAL_AFTER')
if __name__=='__main__':raise SystemExit(main())
