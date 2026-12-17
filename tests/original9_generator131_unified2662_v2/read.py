#!/usr/bin/env python3
"""Independently execute the entire original131 pure reader without native or Torch."""
import sys
_EARLY_ATTEMPTS=[]
def _early_audit(event,args):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        _EARLY_ATTEMPTS.append(event);raise RuntimeError('no process during entire original Generator pure replay')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        _EARLY_ATTEMPTS.append('import:'+args[0]);raise RuntimeError('no Torch during entire original Generator pure replay')
sys.addaudithook(_early_audit)
import argparse
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
import importlib.util as _guard_importlib
import hashlib as _guard_hashlib
_guard_path=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_raw=_guard_path.read_bytes()
if _guard_hashlib.sha256(_guard_raw).hexdigest()!='7ad257e4d45362a212bc05f70eae345b52331191638c5f05b8fdab8a7fd256e7':raise ValueError('complete unchanged source-inverse guard')
_guard_spec=_guard_importlib.spec_from_file_location('generator2662_complete_source_guard',_guard_path)
_guard=_guard_importlib.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(_guard)
_SOURCE_INVERSE=_guard.verify(HERE)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source-root", "build", "stack-build", "records", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    path = HERE / "coordinator.py"
    raw = path.read_bytes()
    helper = types.ModuleType("generator2662_independent_original_pure_derivation")
    helper.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    helper.need(path.read_bytes() == raw, "whole independent coordinator source unchanged during load")
    return helper.read_existing(args)

if __name__ == "__main__":
    raise SystemExit(main())
