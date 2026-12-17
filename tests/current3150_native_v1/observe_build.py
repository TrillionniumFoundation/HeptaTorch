#!/usr/bin/env python3
"""Observe both complete3150 cold builds; no native or Torch execution."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.BASE/"observe_build.py"
raw=binding.read(ORIGINAL,"329ce69a3c97c547c1fd9a152b3ed10400d423d87643be651cf1471a571ce622")
edits=json.loads('[["heptatorch.unified3131.sgd-saved.observed-paired-cold.v1", "heptatorch.current3150.complete-native.observed-paired-cold.v1", 1]]')
source,DERIVATION=binding.derive.apply(raw,edits,"whole original observed3150 profile entry")
binding.need(binding.derive.pin(source.encode())=={'bytes': 2899, 'sha256': '7e741a0db5844e7fdcab5a2fc57bb377f0db9c0fafe1f1847bb20073995dd5e1'},"whole actual observe entry")
scope=dict(__name__="shared3150_complete_observe",__file__=str(HERE/"observe_build.py"))
exec(compile(source,str(ORIGINAL)+":complete3150","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
