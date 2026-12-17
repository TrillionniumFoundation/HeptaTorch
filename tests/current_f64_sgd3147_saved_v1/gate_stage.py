#!/usr/bin/env python3
"""Entire original56 gate_stage.py; candidate3147 admission only."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.BASE/"gate_stage.py"
raw=binding.read(ORIGINAL,"9153742599a2500ed25363654f8f7e15d171558372e6787e6ce03b2f5b768d56")
edits=json.loads("[]")
source,DERIVATION=binding.derive.apply(raw,edits,"whole original56 gate_stage.py with3147 admission")
binding.need(binding.derive.pin(source.encode())=={"bytes":2129,"sha256":"9153742599a2500ed25363654f8f7e15d171558372e6787e6ce03b2f5b768d56"},"entire actual effective entry")
scope=dict(__name__="current3147_complete_original_gate_stage",__file__=str(HERE/"gate_stage.py"))
exec(compile(source,str(ORIGINAL)+":whole3147-admission","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
