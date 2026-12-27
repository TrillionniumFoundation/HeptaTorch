import hashlib
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def transform(raw,spec):
 if pin(raw)!=spec["before"]:raise ValueError("exact original function identity")
 result=raw
 for e in spec["edits"]:
  b=e["before"].encode();a=e["after"].encode()
  if result.count(b)!=1:raise ValueError("unique exact forward edit")
  result=result.replace(b,a,1)
 if pin(result)!=spec["after"]:raise ValueError("exact candidate function identity")
 return result
def inverse(raw,spec):
 if pin(raw)!=spec["after"]:raise ValueError("exact candidate function identity")
 result=raw
 for e in reversed(spec["edits"]):
  b=e["before"].encode();a=e["after"].encode()
  if result.count(a)!=1:raise ValueError("unique exact reverse edit")
  result=result.replace(a,b,1)
 if pin(result)!=spec["before"]:raise ValueError("exact restored function identity")
 return result
