#!/usr/bin/env python3
"""Run one complete fixed reader with external execution denied by audit hooks."""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--script',type=Path,required=True);p.add_argument('--bytes',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('arguments',nargs=argparse.REMAINDER);a=p.parse_args();raw=a.script.read_bytes();assert len(raw)==a.bytes and hashlib.sha256(raw).hexdigest()==a.sha256;args=a.arguments[1:]if a.arguments[:1]==['--']else a.arguments
 def audit(event,values):
  if event in('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.exec','os.system','socket.connect'):raise RuntimeError('complete pure readback cannot execute native/process/network action: '+event)
 sys.addaudithook(audit);sys.argv=[str(a.script),*args];runpy.run_path(str(a.script),run_name='__main__')
if __name__=='__main__':main()
