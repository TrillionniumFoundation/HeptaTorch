#!/usr/bin/env python3
"""Observe both complete parameter-NaN cold builds without native/Torch execution."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.BASE/"observe_build.py"
raw=binding.read(ORIGINAL,"329ce69a3c97c547c1fd9a152b3ed10400d423d87643be651cf1471a571ce622")
edits=json.loads('[["heptatorch.unified3131.sgd-saved.observed-paired-cold.v1", "heptatorch.current-sgd-parameter-nan.complete-native.observed-paired-cold.v1", 1]]')
source,DERIVATION=binding.derive.apply(raw,edits,"whole original observed parameter-NaN profile entry")
binding.need(binding.derive.pin(source.encode())=={'bytes': 2913, 'sha256': 'c28e3acfa359f2d2b8a0d1da6f978cb77c19deeb63fc704ff1741e8e16cbdafd'},"whole actual observe entry")
scope=dict(__name__="parameter_nan_complete_observe",__file__=str(HERE/"observe_build.py"))
exec(compile(source,str(ORIGINAL)+":complete-parameter-nan","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
