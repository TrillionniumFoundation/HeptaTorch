"""Exact reversible Tensor.backward error-formatting change; no native execution."""
def apply(raw,spec):
 before=spec["before"]["whole_utf8"].encode();after=spec["after"]["whole_utf8"].encode()
 assert raw.count(before)==1 and raw.count(after)==0
 out=raw.replace(before,after,1)
 assert out.replace(after,before,1)==raw
 return out
def inverse(raw,spec):
 before=spec["before"]["whole_utf8"].encode();after=spec["after"]["whole_utf8"].encode()
 assert raw.count(after)==1 and raw.count(before)==0
 out=raw.replace(after,before,1)
 assert out.replace(before,after,1)==raw
 return out
