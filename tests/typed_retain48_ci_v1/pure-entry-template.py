#!/usr/bin/env python3
"""Read the complete original48 numerical corpus with no Torch or child execution."""
import sys
ATTEMPTS = []
def audit(event, args):
    if event == 'import' and args and (args[0] == 'torch' or str(args[0]).startswith('torch.')):
        ATTEMPTS.append(event)
        raise RuntimeError('complete pure reference reader cannot import Torch')
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        ATTEMPTS.append(event)
        raise RuntimeError('complete pure reference reader cannot start a process')
sys.addaudithook(audit)
import hashlib
import importlib.util
from pathlib import Path
READER_PATH = '__READER_PATH__'
READER_SHA = '__READER_SHA__'
if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
    raise ValueError('pure reader requires actual -I -S -B')
path = Path(READER_PATH).resolve(strict=True)
raw = path.read_bytes()
if hashlib.sha256(raw).hexdigest() != READER_SHA:
    raise ValueError('whole unchanged original reader with only a declared source path edit')
spec = importlib.util.spec_from_file_location('retained48_complete_original_reference_reader', path)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
if Path(reader.__file__).resolve(strict=True) != path:
    raise ValueError('reader keeps its real physical source')
reader.main()
if ATTEMPTS or 'torch' in sys.modules or path.read_bytes() != raw:
    raise ValueError('complete original pure reference readback audit')
