"""Exact canonical graph-interface overlay; matching and all HIA source remain unchanged."""
import hashlib
def ident(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def run(raw,edits,inverse=False):
 text=raw.decode()
 for e in(reversed(edits)if inverse else edits):
  a,b=(e["after"],e["before"])if inverse else(e["before"],e["after"])
  assert a and text.count(a)==1,e["label"]
  text=text.replace(a,b,1)
 return text.encode()
def forward(before,spec):
 assert set(before)=={"canonical_client14","client14"}
 out={g:dict(v)for g,v in before.items()}
 for g,v in before.items():
  assert set(v)==set(spec["before"][g])
  for n,b in v.items():assert ident(b)==spec["before"][g][n],(g,n)
 for n,es in spec["edits"].items():out["canonical_client14"][n]=run(before["canonical_client14"][n],es)
 for g,v in out.items():
  for n,b in v.items():assert ident(b)==spec["after"][g][n],(g,n)
 return out
def inverse(after,spec):
 out={g:dict(v)for g,v in after.items()}
 for g,v in after.items():
  assert set(v)==set(spec["after"][g])
  for n,b in v.items():assert ident(b)==spec["after"][g][n],(g,n)
 for n,es in spec["edits"].items():out["canonical_client14"][n]=run(after["canonical_client14"][n],es,True)
 for g,v in out.items():
  for n,b in v.items():assert ident(b)==spec["before"][g][n],(g,n)
 return out
