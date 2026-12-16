#!/usr/bin/env python3
"""Collect and wholly reread four unchanged actual Half reference populations."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path

EXPECTED={'half_mul':(312,'33fb836f2a1b556a3a4575f0f99d2e416b2c2ed1fdc525e9b7468001c766765b'),
 'half_neg':(371,'b6f7ee4cd1ec107800abb650ce0aabbd63fd7edbbbb642a2290c5ae4d178a2bf'),
 'half_addsub':(1006,'32e026c2447610afd1f5128d827c02f8f47ae85c3bad596c9f8969224bddfdf9'),
 'half_div':(1196,'d662b6146d7e4b5191a1130d3c567ec4ade0114ec2655f72864564e2f7e4eb66')}
SUPERVISOR='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
VALIDATOR='3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954'
PRIVATE_READER='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
MANIFEST='95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3'
def need(ok,reason):
    if not ok:raise ValueError(reason)
def pin(path):
    path=Path(path);before=path.stat();raw=path.read_bytes();after=path.stat()
    fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),'stable whole source')
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
    before=pin(path);spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    need(pin(path)==before,'whole source unchanged through import');return result
def dump(path,value):
    with Path(path).open('x') as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write('\n')
def complete(p):
    return p['started'] is True and p['exit_code']==0 and p['stdout_EOF'] is True and p['stderr_EOF'] is True \
        and not p['forced_cleanup'] and not p.get('timed_out') and not p.get('error') \
        and not p.get('execution_error') and not p['cleanup_errors'] \
        and not p['running_descendants_after_cleanup'] and not p['terminated_process_groups'] and p['stderr_bytes']==0
def main():
    path=Path(__file__).resolve().parent/'half_cohort_runtime.py'
    runtime=module(path,'actual_half_cohort_v2_runtime')
    return runtime.run(sys.modules[__name__])
if __name__=='__main__':raise SystemExit(main())
