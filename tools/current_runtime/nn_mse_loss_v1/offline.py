"""Execute one pinned Python reader with process and Torch execution forbidden."""
import argparse,hashlib,runpy,sys
from pathlib import Path
def deny(event,args):
    if event in {'subprocess.Popen','os.system','os.posix_spawn','os.exec','os.fork','os.forkpty','pty.spawn'}:
        raise RuntimeError('public MSE replay cannot launch a producer: '+event)
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        raise RuntimeError('public MSE replay cannot import Torch')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--sha256',required=True);p.add_argument('script',type=Path);p.add_argument('args',nargs=argparse.REMAINDER);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    raw=a.script.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.sha256
    if a.script.name in {'run.py','run_controls.py','session_boundary.py'}:assert '--replay'in a.args
    sys.addaudithook(deny);sys.argv=[str(a.script),*a.args];runpy.run_path(str(a.script),run_name='__main__')
if __name__=='__main__':main()
