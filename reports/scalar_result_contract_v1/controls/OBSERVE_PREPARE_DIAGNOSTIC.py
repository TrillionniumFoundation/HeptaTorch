#!/usr/bin/env python3
"""Observe one complete bounded preparation; this is not formal memory admission."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('canonical','prepare','extension','supervisor','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();os.nice(19)
 assert pin(a.prepare)=={'bytes':18636,'sha256':'af899feede62a8d35027a0786c6773ab4080509899f4fb60ce08805e7bb305a7'}
 assert pin(a.extension)=={'bytes':11906,'sha256':'e7ab752810e00ca0aeaa862397a42092c9cdd42e4e0c7e68fb2caa74f82c1dd0'}
 assert pin(a.supervisor)=={'bytes':9586,'sha256':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}
 a.output.mkdir(parents=True,exist_ok=False);process=a.output/'process';process.mkdir()
 spec=importlib.util.spec_from_file_location('_original_prepare_observer',a.supervisor);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 argv=[sys.executable,'-I','-S','-B',str(a.prepare),'--canonical',str(a.canonical),'--extension',str(a.extension),'--extension-sha256',pin(a.extension)['sha256'],'--output',str(a.output/'candidate')]
 observed=m.execute(argv,process,300,cwd=a.output,mirror_stderr=True)
 report={'schema':'heptatorch.scalar-result.complete-prepare-diagnostic.v1','prepare':pin(a.prepare),'extension':pin(a.extension),'original_supervisor':pin(a.supervisor),'observed':observed,'nice':os.getpriority(os.PRIO_PROCESS,0),'formal_aggregate_memory_admission_claimed':False,'Torch_executed':False,'native_executed':False,'runtime_qualified':False}
 if (a.output/'candidate/SOURCE_RELATION.json').is_file():report['source_relation']=pin(a.output/'candidate/SOURCE_RELATION.json')
 raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(a.output/'REPORT.json').write_bytes(raw)
 print(json.dumps({'exit_code':observed.get('exit_code'),'elapsed_seconds':observed.get('elapsed_seconds'),'report':pin(a.output/'REPORT.json')}),flush=True)
 raise SystemExit(observed.get('exit_code',1))
if __name__=='__main__':main()
