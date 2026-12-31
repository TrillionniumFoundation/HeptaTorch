#!/usr/bin/env python3
"""Diagnostic full cold build; formal aggregate-resource admission remains separate."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--candidate',type=Path,required=True)
    p.add_argument('--tools',type=Path,required=True)
    p.add_argument('--supervisor',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();os.nice(19)
    need=lambda c,m:None if c else (_ for _ in ()).throw(ValueError(m))
    need(pin(a.supervisor)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process supervisor')
    package=a.candidate/'package';profile=json.loads((package/'PROFILE.json').read_bytes())
    for name,wanted in profile['files'].items():need(pin(package/name)==wanted,'whole candidate '+name)
    for role,name in [('compiler','stack-module-compiler'),('linker','stack-linker-session')]:
        need(pin(a.tools/name)==profile['toolchain'][role],'whole original native '+role)
    builder=package/profile['builder']['path']
    need(pin(builder)=={k:profile['builder'][k] for k in ('bytes','sha256')},'whole unchanged builder')
    a.output.mkdir(parents=True,exist_ok=False);process=a.output/'process';process.mkdir()
    spec=importlib.util.spec_from_file_location('scalar_result_original_process',a.supervisor)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    argv=[sys.executable,'-I','-S','-B',str(builder),'--manifest',str(package/profile['source_manifest']),
        '--source-root',str((package/profile['source_manifest']).parent),'--compiler',str(a.tools/'stack-module-compiler'),
        '--linker',str(a.tools/'stack-linker-session'),'--output',str(a.output/'cold')]
    receipt=module.execute(argv,process,600,cwd=a.output,mirror_stderr=True)
    report=dict(schema='heptatorch.scalar-result.local-complete65-diagnostic.v1',
        source_profile=pin(package/'PROFILE.json'),source_relation=pin(a.candidate/'SOURCE_RELATION.json'),
        original_supervisor=pin(a.supervisor),control=pin(Path(__file__)),receipt=receipt,
        nice=os.getpriority(os.PRIO_PROCESS,0),formal_aggregate_memory_admission_claimed=False,
        Torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    (a.output/'LOCAL_REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(exit_code=receipt.get('exit_code'),elapsed_seconds=receipt.get('elapsed_seconds'),
        stdout_EOF=receipt.get('stdout_EOF'),stderr_EOF=receipt.get('stderr_EOF'),report=pin(a.output/'LOCAL_REPORT.json'))),flush=True)
    raise SystemExit(receipt.get('exit_code',1))

if __name__=='__main__':main()
