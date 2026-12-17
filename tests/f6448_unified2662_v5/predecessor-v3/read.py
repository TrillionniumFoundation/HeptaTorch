"""Execute the whole original physical F64_48 reader over current2662 raw evidence."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,reference_read,physical_aliases
def main():
    entry.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original physical predicates enabled')
    attempts=[]
    def audit(event,args):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'} or event.startswith(('os.exec','os.spawn')):
            attempts.append(event);raise ValueError('pure physical reader must not launch a process')
        if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
            attempts.append(event);raise ValueError('pure physical reader must not import Torch')
    sys.addaudithook(audit);profile,cooked,proof=entry.prepared();path=Path(profile.config['executed_derivations']['readback.py']['path'])
    reader=entry.module(path,'complete_original48_physical_reader_current2662',raw=cooked['readback'],
        scope=dict(EXACT_ENTRY=str(HERE/'entry.py'),EXACT_SHARED_WHEEL_ALIAS=physical_aliases.shared_alias))
    code=reader.main();entry.need(not attempts and 'torch' not in sys.modules,'no native, Torch or process execution in complete pure reader');return code
if __name__=='__main__':raise SystemExit(main())
