"""Exact complete frozen root build_cases; no HIA execution or expected-result oracle."""
from pathlib import Path
import ast,hashlib,itertools,json
HERE=Path(__file__).resolve().parent
MODEL_SHA="1d7060e19e6a76e36866a0d8bb6fe0f15c50a85bcb77928b1e3fee50c2f18cd9"
MASK=(1<<64)-1
def need(v,m):
 if not v:raise AssertionError(m)
def original_rows():
 raw=(HERE/"source_cases_model.py").read_bytes();need(hashlib.sha256(raw).hexdigest()==MODEL_SHA,"whole original shape case model")
 tree=ast.parse(raw);functions=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=="build_cases"];need(len(functions)==1,"exact single frozen build_cases")
 ns=dict(itertools=itertools,MASK=MASK,need=need)
 exec(compile(ast.Module(body=functions,type_ignores=[]),str(HERE/"source_cases_model.py")+"::build_cases","exec",dont_inherit=True,optimize=0),ns)
 return ns["build_cases"]()
def rows():
 original=original_rows()
 return [dict(index=i,left_shape=list(sa),right_shape=list(sb),left_rank_word=ar,right_rank_word=br)for i,(sa,sb,ar,br)in enumerate(original)]
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
