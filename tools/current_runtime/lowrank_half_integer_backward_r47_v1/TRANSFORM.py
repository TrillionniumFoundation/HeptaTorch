import hashlib
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def transform(raw,spec):
 assert raw==spec["before_utf8"].encode() and pin(raw)==spec["before"]
 out=raw
 for e in spec["exact_edits"]:
  a=e["before"].encode();b=e["after"].encode();assert out.count(a)==1;out=out.replace(a,b,1)
 assert out==spec["after_utf8"].encode() and pin(out)==spec["after"]
 return out
def inverse(raw,spec):
 assert raw==spec["after_utf8"].encode() and pin(raw)==spec["after"]
 out=raw
 for e in reversed(spec["exact_edits"]):
  a=e["before"].encode();b=e["after"].encode();assert out.count(b)==1;out=out.replace(b,a,1)
 assert out==spec["before_utf8"].encode() and pin(out)==spec["before"]
 return out
