"""Run one SHA-pinned Python reader with process creation and Torch disabled."""
import argparse,hashlib,runpy,sys
from pathlib import Path
p=argparse.ArgumentParser(allow_abbrev=False)
p.add_argument('--sha256',required=True);p.add_argument('script',type=Path);p.add_argument('args',nargs=argparse.REMAINDER)
a=p.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
script=a.script.resolve(strict=True)
assert hashlib.sha256(script.read_bytes()).hexdigest()==a.sha256
def deny(event,args):
    if event in {'subprocess.Popen','os.system','os.posix_spawn','os.exec','os.fork','os.forkpty','pty.spawn'}:
        raise RuntimeError('offline record reader cannot create a process: '+event)
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        raise RuntimeError('offline record reader cannot import Torch')
sys.addaudithook(deny)
sys.argv=[str(script),*a.args]
sys.path.insert(0,str(script.parent))
runpy.run_path(str(script),run_name='__main__')
