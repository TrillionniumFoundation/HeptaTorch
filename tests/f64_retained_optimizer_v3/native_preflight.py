#!/usr/bin/env python3
"""Import every original numerical predicate and every successor admission source."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.numeric()
ORIGINAL=adapter.BASE/"native_preflight.py"
raw=binding.read(ORIGINAL,'4839e824bda0f830ca0f44e6a2ca858cd73e94bed15f312d6441186f22ccc6c2')
edits=json.loads('[["modules[name]=binding.load(HERE/(name+\\".py\\"),\\"retained96_complete_source_\\"+name)", "modules[name]=binding.load((SUCCESSOR_HERE if name in (\\"run\\",\\"gate_stage\\") else HERE)/(name+\\".py\\"),\\"retained96_complete_source_\\"+name)", 1], ["heptatorch.retained96.complete-source-check.v1", "heptatorch.retained96.parameter-nan.complete-source-check.v1", 1]]')
source,DERIVATION=binding.derive.apply(raw,edits,"whole original retained96 source preflight")
binding.need(binding.derive.pin(source.encode())=={'bytes': 3440, 'sha256': 'cab5bcbf0c0c6f7ed6b9ea18389f13ed59161bd7a3e6e1854ffab4836a531a7e'},"entire preflight successor source")
scope=dict(__name__="retained96_successor_preflight",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)
exec(compile(source,str(ORIGINAL)+":successor","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
