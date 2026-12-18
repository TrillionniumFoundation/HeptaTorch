#!/usr/bin/env python3
"""All original Session/Replay/Owner/EOF checks, with the complete fixed96 population."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,derive
ORIGINAL=binding.ROOT/"tests/f64_inplace_ad_saved_v1/run.py"
raw=binding.read(ORIGINAL);proof=json.loads(binding.read(HERE/"run-derivation.json"))
binding.need(derive.pin(raw)==proof["whole_original_wrapper"],"whole original105 coordinator")
previous=dict(__name__="binary96_previous_complete_coordinator",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),previous)
binding.need(derive.pin(previous["source"].encode())==proof["original"],"whole effective original105 coordinator")
source,DERIVATION=derive.apply(previous["source"].encode(),[(x["before"],x["after"],x["count"]) for x in proof["edits"]],"complete96 population and explicit scope counts")
binding.need(derive.pin(source.encode())==proof["effective"],"entire new96 coordinator")
scope=dict(__name__="binary96_complete_native_or_raw_replay",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-run.py"),"exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
