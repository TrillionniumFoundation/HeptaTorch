"""Run one explicit original1200 phase and preserve complete stream receipts."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--supervisor',required=True,type=Path);a.add_argument('--cwd',required=True,type=Path);a.add_argument('--output',required=True,type=Path);a.add_argument('command',nargs=argparse.REMAINDER);o=a.parse_args();os.umask(0o022)
 assert pin(o.supervisor.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('original1200_supervisor',o.supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 argv=o.command[1:]if o.command[:1]==['--']else o.command;assert argv
 o.output.mkdir(parents=True,exist_ok=False);(o.output/'request.json').write_bytes(enc(dict(argv=argv,cwd=str(o.cwd),timeout_seconds=1200,supervisor=pin(o.supervisor.read_bytes()))))
 receipt=P.execute(argv,o.output,1200,cwd=o.cwd,mirror_stderr=False);(o.output/'terminal.json').write_bytes(enc(receipt));print(json.dumps(receipt,sort_keys=True),flush=True)
 return 0 if receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup']and not receipt['cleanup_errors']and not receipt['running_descendants_after_cleanup']else 1
if __name__=='__main__':raise SystemExit(main())
