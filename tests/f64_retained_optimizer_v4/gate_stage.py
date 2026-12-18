"""Complete original retained96 source plus explicit successor derivation."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/'tests/f64_retained_optimizer_v2/gate_stage.py'
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
_need=binding.need
_pin=binding.derive.pin
_derive=binding.derive
raw=ORIGINAL.read_bytes()
_need(_pin(raw)=={'bytes': 1948, 'sha256': '031d1105508882bc377e2f865e06550bb05bf16f5a1ca952713dc677593f8565'},"entire immutable original retained96 wrapper")
prior=dict(__name__="retained96_successor_previous_gate_stage",__file__=str(ORIGINAL))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),prior)
basis=prior["source"].encode()
_need(_pin(basis)=={'bytes': 4703, 'sha256': '4d1c20311dc994a8c106892612feacd828913128c6cba84e68dc48d38eff6235'},"whole original effective retained96 source")
edits=json.loads('[["str(HERE/\\"run.py\\")", "str(SUCCESSOR_HERE/\\"run.py\\")", 1]]')
source,complete_inverse=_derive.apply(basis,edits,"whole retained96 successor gate_stage")
_need(_pin(source.encode())=={'bytes': 4713, 'sha256': '99e7516c493ee4863e9631761022a2092638b0362de1432aa1ae34c8d73aca37'} and ORIGINAL.read_bytes()==raw,"entire original source inverse and unchanged physical source")
scope=dict(__name__="retained96_successor_complete_gate_stage",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)
exec(compile(source,str(ORIGINAL)+":explicit-successor","exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(prior["DERIVATION"],complete_successor_inverse=complete_inverse,complete_original_wrapper=_pin(raw),reference_physical_path_unchanged=True)
main=scope["main"]
if __name__=="__main__":main()
