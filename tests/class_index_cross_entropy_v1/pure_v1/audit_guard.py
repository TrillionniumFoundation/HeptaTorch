"""Process creation and Torch imports are forbidden in the independent pure worker."""
import sys
COUNTS=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        COUNTS['process_attempts']+=1
        raise RuntimeError('pure complete replay cannot create any process: '+event)
    if event=='import' and args and isinstance(args[0],str) and args[0].split('.')[0]=='torch':
        COUNTS['Torch_import_attempts']+=1
        raise RuntimeError('pure complete replay cannot import Torch')
sys.addaudithook(audit)
