"""Exact whole-function HIA increment. No compiler or native execution."""
import hashlib
def pin(text):
 b=text.encode("utf-8") if isinstance(text,str) else text
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def check(spec):
 assert spec["schema"]=="r47.half-cast-global-audit-source-candidate.v1"
 assert [f["name"]for f in spec["functions"]]==["halfclone2806_global_dtype_audit","half_dtype_audit"]
 for f in spec["functions"]:
  assert pin(f["before"])==f["before_pin"] and pin(f["after"])==f["after_pin"]
  t=f["before"]
  for e in f["edits"]:
   assert t.count(e["before"])==1;t=t.replace(e["before"],e["after"],1)
  assert t==f["after"]
  for e in reversed(f["edits"]):
   assert t.count(e["after"])==1;t=t.replace(e["after"],e["before"],1)
  assert t==f["before"]
 a=spec["added_function"]
 assert a["name"]=="native_half_cast_fill_audit_r47_v1"
 assert pin(a["whole_utf8"])=={k:a[k]for k in ("bytes","sha256")}
def forward(runtime,spec):
 check(spec);t=runtime
 for f in spec["functions"]:
  assert t.count(f["before"])==1;t=t.replace(f["before"],f["after"],1)
 a=spec["added_function"];assert ("fn "+a["name"]+"(")not in t
 return t+a["whole_utf8"]
def inverse(runtime,spec):
 check(spec);a=spec["added_function"];assert runtime.endswith(a["whole_utf8"]);t=runtime[:-len(a["whole_utf8"])]
 for f in reversed(spec["functions"]):
  assert t.count(f["after"])==1;t=t.replace(f["after"],f["before"],1)
 return t
