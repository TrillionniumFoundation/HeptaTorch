"""Complete original retained96 source plus explicit successor derivation."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/'tests/f64_retained_optimizer_v2/engine.py'
import binding
_need=binding.need
_pin=binding.derive.pin
_derive=binding.derive
raw=ORIGINAL.read_bytes()
_need(_pin(raw)=={'bytes': 1906, 'sha256': 'a248a2114ebe905fce36bcd86df08d27bbd7acfdbd9ebea448895df0f8d267d4'},"entire immutable original retained96 wrapper")
prior=dict(__name__="retained96_successor_previous_engine",__file__=str(ORIGINAL))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),prior)
basis=prior["source"].encode()
_need(_pin(basis)=={'bytes': 13035, 'sha256': '39fb2c1095e01297084702fa1d376c81a6e5b63774a5d304d0885c5e09de54e2'},"whole original effective retained96 source")
edits=json.loads('[["genuine_saved_errors=sample[\\"error_events\\"],events=records,controls=controls,", "genuine_saved_errors=sum(v[\\"status\\"]==\\"error\\" and v[\\"action\\"].startswith(\\"backward\\") for v in records),genuine_expected_errors=sample[\\"error_events\\"],events=records,controls=controls,", 1]]')
source,complete_inverse=_derive.apply(basis,edits,"whole retained96 successor engine")
_need(_pin(source.encode())=={'bytes': 13141, 'sha256': 'f66c58c674d4a7a356984f995423c3628a346f860f9fed6330438951bc5c368c'} and ORIGINAL.read_bytes()==raw,"entire original source inverse and unchanged physical source")
scope=dict(__name__="retained96_successor_complete_engine",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)
exec(compile(source,str(ORIGINAL)+":explicit-successor","exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(prior["DERIVATION"],complete_successor_inverse=complete_inverse,complete_original_wrapper=_pin(raw),reference_physical_path_unchanged=True)
execute=scope["execute"]
