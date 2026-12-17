#!/usr/bin/env python3
"""Whole original resource guard, exact PID supervisor and complete native/pure stage."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding,derive
raw=binding.read(binding.ROOT/"tests/f64_inplace_ad_saved_v1/gate_stage.py")
proof=json.loads(binding.read(HERE/"gate-stage-derivation.json"))
binding.need(derive.pin(raw)==proof["original"],"whole original gate resource coordinator")
source,DERIVATION=derive.apply(raw,[(x["before"],x["after"],x["count"]) for x in proof["edits"]],"all original resource limits and process predicates with fixed96 scope")
binding.need(derive.pin(source.encode())==proof["effective"],"whole new source with unchanged original numeric resource values")
scope=dict(__name__="f64_binary_full_original_resource_stage",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-gate-stage.py"),"exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
