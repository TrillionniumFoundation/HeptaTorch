#!/usr/bin/env python3
"""Entire original two-cold reader; writes observed identities only after all full checks."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,derive
raw=binding.read(binding.ROOT/"tests/unified3131_sgd_saved_v2/observe_build.py")
proof=json.loads(binding.read(HERE/"observe-derivation.json"))
binding.need(derive.pin(raw)==proof["original"],"whole original observed-profile coordinator")
source,DERIVATION=derive.apply(raw,[(x["before"],x["after"],x["count"]) for x in proof["edits"]],"whole actual3161 observed profile")
binding.need(derive.pin(source.encode())==proof["effective"],"entire actual observed-profile program")
scope=dict(__name__="f64_binary_complete_original_cold_observation",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-observe.py"),"exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
