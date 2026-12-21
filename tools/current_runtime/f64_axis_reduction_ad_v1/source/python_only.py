"""Run one reader with process-execution and Torch-import audit barriers."""
import runpy, sys
from pathlib import Path

assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
script=Path(sys.argv[1]).resolve();args=sys.argv[2:]
def audit(event, arguments):
    if event in {'subprocess.Popen','os.system','os.posix_spawn','os.exec','os.fork','os.forkpty','pty.spawn'}:
        raise RuntimeError('offline reader attempted process execution: '+event)
    if event=='import' and arguments and str(arguments[0]).split('.')[0]=='torch':
        raise RuntimeError('offline reader attempted to import Torch')
sys.addaudithook(audit)
sys.argv=[str(script),*args]
sys.path.insert(0,str(script.parent))
runpy.run_path(str(script),run_name='__main__')
