"""Exact isolated owner transform for the F32 history Saved-query correction."""
import hashlib
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def function_transform(raw,spec,forward=True):
 before=spec["whole_before"].encode();after=spec["whole_after"].encode()
 assert pin(before)==spec["before_function"] and pin(after)==spec["after_function"]
 a,b=(before,after) if forward else (after,before)
 assert raw.count(a)==1 and b not in raw
 return raw.replace(a,b,1)
def transform(raw,spec):
 assert pin(raw)=={k:spec["owner_before"][k] for k in ("bytes","sha256")}
 return function_transform(raw,spec)
def inverse(raw,spec):
 before=function_transform(raw,spec,False)
 assert pin(before)=={k:spec["owner_before"][k] for k in ("bytes","sha256")}
 return before
