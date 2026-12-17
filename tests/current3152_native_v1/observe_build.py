#!/usr/bin/env python3
"""Observe complete3152 paired cold products without executing the application."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.BASE/"observe_build.py"
raw=binding.read(ORIGINAL,'329ce69a3c97c547c1fd9a152b3ed10400d423d87643be651cf1471a571ce622')
source,DERIVATION=binding.derive.apply(raw,[('heptatorch.unified3131.sgd-saved.observed-paired-cold.v1', 'heptatorch.current3152.complete-native.observed-paired-cold.v1', 1)],"whole original observed3152 profile entry")
binding.need(binding.derive.pin(source.encode())=={'bytes': 2899, 'sha256': 'b3214570746ad50ae0fffbcfaba0554fd7f860b5bdb40411846965e6a5a53594'},"whole actual observe entry")
scope=dict(__name__="complete3152_observe",__file__=str(HERE/"observe_build.py"))
exec(compile(source,str(ORIGINAL)+":complete3152","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
