#!/usr/bin/env python3
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('source and derivation cannot start processes')
    if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['torch_import_attempts']+=1;raise RuntimeError('source and derivation cannot import Torch')
sys.addaudithook(audit)
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError('true -I -S -B source process')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    s=importlib.util.spec_from_file_location('complete2846_pure_gate',HERE/'source_gate.py');g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
    result,_=g.verify(a.source_index_sha256);g.need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),'earliest zero-process/Torch audit')
    result['audit']=dict(AUDIT)
    with a.output.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
