#!/usr/bin/env python3
"""Entire original56 run.py; candidate3147 admission only."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.BASE/"run.py"
raw=binding.read(ORIGINAL,"7d3ca531d78d1d071de667ae1b1b8d2664346b972aac1ad6714c1f1fc4dbe5ca")
edits=json.loads("[]")
source,DERIVATION=binding.derive.apply(raw,edits,"whole original56 run.py with3147 admission")
binding.need(binding.derive.pin(source.encode())=={"bytes":9897,"sha256":"7d3ca531d78d1d071de667ae1b1b8d2664346b972aac1ad6714c1f1fc4dbe5ca"},"entire actual effective entry")
scope=dict(__name__="current3147_complete_original_run",__file__=str(ORIGINAL))
exec(compile(source,str(ORIGINAL)+":whole3147-admission","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
