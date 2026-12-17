"""Read and restore only the immutable packet; original source trees are forbidden."""
import sys
ATTEMPTS=[]
FORBIDDEN=(
 '/data/heptatorch-half47-lowrank8-common2662-v5',
 '/data/heptatorch-half47-lowrank8-common2662-v6-recovery-v1',
 '/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2',
)
def audit(event,args):
    if event in ('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','os.system') or event.startswith(('os.exec','os.spawn')):
        ATTEMPTS.append(dict(event=event))
        raise RuntimeError('packet-only restoration forbids new processes')
    if event=='import' and args and (args[0]=='torch' or str(args[0]).startswith('torch.')):
        ATTEMPTS.append(dict(event=event))
        raise RuntimeError('packet-only restoration forbids Torch')
    if event=='open' and args and isinstance(args[0],(str,bytes)):
        name=args[0].decode() if isinstance(args[0],bytes) else args[0]
        if 'os' in globals():name=os.path.abspath(name)
        if any(name==root or name.startswith(root+'/') for root in FORBIDDEN):
            ATTEMPTS.append(dict(event=event,path=name))
            raise RuntimeError('packet-only restoration cannot read an original tree')
sys.addaudithook(audit)
import os
import argparse
import hashlib
import importlib.util
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--package',type=Path,required=True)
    p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if not (sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1):
        raise AssertionError('real isolated packet-only process')
    original=a.package.resolve(strict=True)/'unfreeze.py'
    if hashlib.sha256(original.read_bytes()).hexdigest()!='0e397bc702cf8a48dba4b6fbbd54dcd504e8e2555c647a0dc35a9e00130d254c':
        raise AssertionError('whole unchanged original packet restorer')
    spec=importlib.util.spec_from_file_location('complete_original_packet_restorer',original)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    # The actual command line and flags are retained. Both entry points accept
    # the same three arguments; no sys.argv or process-identity substitution.
    value=module.main()
    if value is not None or ATTEMPTS:
        raise AssertionError('complete original restorer return and earliest audit')
    module.common.save(a.output.absolute().parent/(a.output.name+'-no-original-access.json'),
        dict(status='PASS_COMPLETE_PACKET_RESTORE_WITH_ALL_THREE_ORIGINAL_TREES_FORBIDDEN',
             original_access_or_process_attempts=ATTEMPTS,forbidden_original_roots=list(FORBIDDEN),
             actual_argv=list(sys.orig_argv),native_executed=False,Torch_executed=False))
    return 0
if __name__=='__main__':
    raise SystemExit(main())
