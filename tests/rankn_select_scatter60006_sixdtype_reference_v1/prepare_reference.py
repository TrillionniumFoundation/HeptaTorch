#!/usr/bin/env python3
"""Create a separate exact-source repository for the private Torch collector only."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
TARGET='tests/rankn_select_scatter60006_sixdtype_reference_v1'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repository',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--source-lock-sha256',required=True)
    a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    spec=importlib.util.spec_from_file_location('narrow_reference_staging_io',HERE/'support.py')
    s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
    inp=s.Inputs();lock_raw=inp.read(HERE/'reference-source-lock.json')
    s.need(s.sha(lock_raw)==a.source_lock_sha256,'explicit complete reference source lock')
    lock=json.loads(lock_raw)
    s.need(lock['schema']=='heptatorch.select-scatter60006.sixdtype.reference-sources.v1'
           and lock['package_path']==TARGET,'exact independent reference namespace')
    root=a.repository.resolve(strict=True);contents={}
    for group,base,prefix in [('local',HERE,TARGET),('repository',root,'')]:
        for rel,fact in lock[group].items():
            key=str(Path(prefix)/rel)
            s.need(key not in contents and not Path(key).is_absolute() and '..' not in Path(key).parts,
                   'unique contained declared source')
            contents[key]=inp.read(base/rel,fact)
    contents[TARGET+'/reference-source-lock.json']=lock_raw
    out=a.output.absolute()
    s.need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'new canonical staging repository')
    out.mkdir(mode=0o755);installed={}
    for rel,raw in sorted(contents.items()):
        path=out/rel;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream:
            os.fchmod(stream.fileno(),0o644);stream.write(raw);stream.flush();os.fsync(stream.fileno())
        got=inp.read(path)
        s.need(got==raw and stat.S_IMODE(path.stat().st_mode)==0o644,'entire independently copied file')
        installed[rel]=inp.rows[str(path)]
    inp.recheck()
    report=dict(schema='heptatorch.select-scatter60006.sixdtype.reference-staging.v1',status='PASS_EXACT_REFERENCE_SOURCES_ONLY',
        argv=sys.argv,orig_argv=sys.orig_argv,repository=str(out),source_lock_sha256=a.source_lock_sha256,
        source_inputs={k:v for k,v in inp.rows.items() if not Path(k).is_relative_to(out)},
        installed=installed,collector=str(out/TARGET/'collect_reference.py'),
        native_executed=False,Torch_executed=False,private_installation_created=False,
        actual_reference=None,actual_comparison=None)
    s.save(out/'prepared-reference.json',report)
    print(json.dumps(dict(status=report['status'],files=len(installed),repository=str(out),
        source_lock_sha256=a.source_lock_sha256),sort_keys=True))

if __name__=='__main__':main()
