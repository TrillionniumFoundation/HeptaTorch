"""Exact whole-function forward/inverse overlay for frozen owner01 const reuse."""
import copy,hashlib,json
PREFIX="tools/current_runtime/source/"
RUNTIME=PREFIX+"runtime.hepta"
MANIFEST=PREFIX+"manifest.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
def replace_functions(raw,spec,inverse=False):
 out=raw
 for name,row in spec["functions"].items():
  before=row["after" if inverse else "before"].encode()
  after=row["before" if inverse else "after"].encode()
  need(pin(before)==row["after_pin" if inverse else "before_pin"],"complete input function "+name)
  need(pin(after)==row["before_pin" if inverse else "after_pin"],"complete output function "+name)
  need(out.count(before)==1,"unique complete function preimage "+name)
  out=out.replace(before,after,1)
 return out
def apply(source82,spec,builder,inverse=False):
 need(len(source82)==82 and spec["owner"]=="scan3920v1_01","fixed complete source/owner")
 out=dict(source82);owner=spec["owner_logical"]
 for name in(RUNTIME,owner):out[name]=replace_functions(source82[name],spec,inverse)
 man=json.loads(source82[MANIFEST]);runtime=builder.parse_source(out[RUNTIME])
 man["runtime"].update(sha256=pin(out[RUNTIME])["sha256"],
  **{k:runtime[k]for k in("functions","blocks","instructions")})
 rows=[r for r in man["units"]if r["name"]==spec["owner"]]
 need(len(rows)==1 and PREFIX+rows[0]["path"]==owner,"one owner manifest record")
 rows[0]["sha256"]=pin(out[owner])["sha256"]
 out[MANIFEST]=builder.json_bytes(man)
 need(set(k for k in source82 if source82[k]!=out[k])=={RUNTIME,owner,MANIFEST},"three source files only")
 return out
