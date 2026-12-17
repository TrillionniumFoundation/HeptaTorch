"""Two whole native readers, six whole builder inverses and every original paired product."""
import json
from pathlib import Path
import derive
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PRIOR=ROOT/"tests/current_f64_sgd3147_saved_v1/paired_readback.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={'bytes': 3573, 'sha256': '5c0398a1f8bf9bda90bb8ce2446de2491f4373fde2de92600725c4124c8a5a9a'},"complete original3147 paired wrapper")
previous=dict(__name__="f64_binary_complete_previous_pair",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),previous)
proof=json.loads((HERE/"paired-derivation.json").read_bytes())
derive.need(derive.pin(previous["source"].encode())==proof["original"],"whole original3147 effective pair")
source,inverse=derive.apply(previous["source"].encode(),[(x["before"],x["after"],x["count"]) for x in proof["edits"]],"whole3147-to3161 paired reader")
derive.need(derive.pin(source.encode())==proof["effective"] and PRIOR.read_bytes()==raw,"whole new paired reader")
DERIVATION=dict(complete_original_inverse=previous["DERIVATION"],complete_current_inverse=inverse)
scope=dict(__name__="f64_binary_complete_pair",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-paired.py"),"exec",dont_inherit=True,optimize=0),scope)
source_paths=scope["source_paths"]
paired_readback=scope["paired_readback"]
