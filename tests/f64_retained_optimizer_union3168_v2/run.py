#!/usr/bin/env python3
"""Execute every original96 native session or every original raw replay predicate."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.numeric()
ORIGINAL=adapter.BASE/"run.py"
raw=binding.read(ORIGINAL,'3a243953f2172116a893817808913d9df720ddeacfb3d24ee8a6b0bf990c0345')
scope=dict(__name__="retained96_successor_entire_original_run",__file__=str(ORIGINAL))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),scope)
binding.need(binding.read(ORIGINAL)==raw and binding.derive.pin(scope["source"].encode())=={'bytes': 7278, 'sha256': '07463afb4279269b353084744d90a6507548f941034f12b4838447a4fd05ae3e'},"entire original native and pure coordinator without edits")
DERIVATION=dict(scope["DERIVATION"],whole_original_run_wrapper_unchanged=True,whole_original_run_effective_unchanged=True,new_candidate_admission_only=True)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
