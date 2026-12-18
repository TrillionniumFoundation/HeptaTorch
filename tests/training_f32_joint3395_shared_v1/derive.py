"""Strict complete-file transformations shared by the new source-only adapters."""
import hashlib

def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def apply(raw,edits,label):
 text=raw.decode()
 for a,b,n in edits:
  need(text.count(a)==n and b not in text,label+": forward cardinality")
  text=text.replace(a,b)
 inverse=text
 for a,b,n in reversed(edits):
  need(inverse.count(b)==n,label+": inverse cardinality");inverse=inverse.replace(b,a)
 need(inverse.encode()==raw,label+": entire original bytes")
 return text,dict(original=pin(raw),effective=pin(text.encode()),whole_original_source_inverse=True,label=label,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
