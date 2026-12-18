"""Exact original structural checker with the strictly admitted ScalarType router."""
import hashlib
from pathlib import Path
_root=Path(__file__).resolve().parents[3]
_path=_root/'tools/current_runtime/common2764_bool_bitwise_v1/compose.py'
_raw=_path.read_bytes()
if len(_raw)!=17145 or hashlib.sha256(_raw).hexdigest()!='f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194':raise ValueError('whole original structural checker')
_before='ROUTES = "tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py"'
_after='ROUTES = "tools/current_runtime/scalartype_u64_routes_v1/routes.py"'
_source=_raw.decode()
if _source.count(_before)!=1:raise ValueError('single whole route checker binding')
_derived=_source.replace(_before,_after,1)
if _derived.replace(_after,_before,1)!=_source:raise ValueError('entire original structural checker inverse')
exec(compile(_derived,str(_path)+':strict-scalar-router', 'exec',dont_inherit=True,optimize=0),globals())
if _path.read_bytes()!=_raw:raise ValueError('whole original structural checker changed')
