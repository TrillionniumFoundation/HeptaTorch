"""Restore the original lifetime objects in the complete effective engine scope."""
import json
from pathlib import Path
import binding
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parents[1]/"tests/f64_retained_optimizer_v3/engine.py"
_raw=binding.read(ORIGINAL,'67741dd7a1db2850c00f5f62d253e9a449106b809cbefc2bc0271834d6142440')
_edits=json.loads('[["scope=dict(__name__=\\"retained96_successor_complete_engine\\",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)\\n", "scope=dict(__name__=\\"retained96_successor_complete_engine\\",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)\\n_original_lifetime_names=(\\"_REFERENCE_LIVE_GENERATIONS\\",\\"_EXISTING_REFERENCE_GENERATION\\",\\"_FINISH_REFERENCE_GENERATIONS\\")\\n_need(all(name in prior[\\"scope\\"] and callable(prior[\\"scope\\"][name]) for name in _original_lifetime_names),\\"all three complete original lifetime entry objects\\")\\nscope.update({name:prior[\\"scope\\"][name] for name in _original_lifetime_names})\\n_need(all(scope[name] is prior[\\"scope\\"][name] for name in _original_lifetime_names),\\"same actual original lifetime entry objects in effective exec scope\\")\\n", 1]]')
_text,_scope_inverse=binding.derive.apply(_raw,_edits,"complete v3 wrapper and its original lifetime scope")
binding.need(binding.derive.pin(_text.encode())=={'bytes': 2374, 'sha256': '90ecc235884d53784ccf9fb80afa28216e9abccd628389ab8d8df3341cb0e5bc'},"whole scope-restored engine wrapper")
_module=dict(__name__="retained96_complete_scope_successor",__file__=str(HERE/"engine.py"))
exec(compile(_text,str(ORIGINAL)+":explicit-lifetime-scope-successor","exec",dont_inherit=True,optimize=0),_module)
scope=_module["scope"]
source=_module["source"]
execute=_module["execute"]
prior=_module["prior"]
binding.need(binding.derive.pin(source.encode())=={'bytes': 13141, 'sha256': 'f66c58c674d4a7a356984f995423c3628a346f860f9fed6330438951bc5c368c'} and execute.__globals__ is scope,"same whole numeric engine and actual effective execution dictionary")
DERIVATION=dict(_module["DERIVATION"],complete_v3_wrapper_inverse=_scope_inverse,original_lifetime_entries_restored=True)
