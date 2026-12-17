#!/usr/bin/env python3
"""Execute the explicit bounded-range derivative at its real physical source path."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
if hashlib.sha256((HERE/'common.py').read_bytes()).hexdigest()!='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471':
    raise AssertionError('entire original common source')
spec=importlib.util.spec_from_file_location('bounded006_entry_common',HERE/'common.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
def main():
    p=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    p.add_argument('--source-manifest-sha256',required=True)
    a,_=p.parse_known_args()
    C.need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
           'real isolated unoptimized final006 entry')
    inputs=C.source_manifest(HERE,a.source_manifest_sha256)
    derive=C.module(HERE/'derive.py','bounded006_complete_inverse')
    body,proof=derive.derive(C.read(HERE/'basis-finish-stage-v6.py'))
    C.need(C.read(HERE/'finish-derived.py')==body
           and json.loads(C.read(HERE/'source-inverse.json'))==proof,
           'whole original v6 inverse and explicitly executed successor source')
    child=C.module(HERE/'finish-derived.py','bounded006_actual_physical_stage')
    result=child.main()
    C.unchanged(inputs)
    return result
if __name__=='__main__':raise SystemExit(main())
