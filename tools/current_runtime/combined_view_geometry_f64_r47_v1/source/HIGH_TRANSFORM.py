"""Exact reversible saved-axis storage overlay; no compilation or native execution."""
import copy,hashlib,json,re
PREFIX="tools/current_runtime/source/"
RUNTIME=PREFIX+"runtime.hepta"
MANIFEST=PREFIX+"manifest.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
def one(raw,b,a,label):
 need(b and raw.count(b)==1,"one full preimage: "+label)
 return raw.replace(b,a,1)
def apply(source82,spec,builder,inverse=False):
 need(len(source82)==82,"complete 82-source input")
 out=dict(source82);r=out[RUNTIME]
 for name,row in spec["functions"].items():
  old=row["after" if inverse else "before"].encode()
  new=row["before" if inverse else "after"].encode()
  need(pin(old)==row["after_pin" if inverse else "before_pin"],"function preimage pin "+name)
  need(pin(new)==row["before_pin" if inverse else "after_pin"],"function output pin "+name)
  r=one(r,old,new,name+" runtime")
  owner=row["owner"];out[owner]=one(out[owner],old,new,name+" owner")
 h=spec["helper"];body=h["whole_utf8"].encode();need(pin(body)==h["pin"],"helper full bytes")
 owner=h["owner"];name=h["name"]
 if inverse:
  need(r.endswith(body) and r.count(body)==1,"complete runtime helper tail")
  need(out[owner].endswith(body) and out[owner].count(body)==1,"complete owner helper tail")
  r=r[:-len(body)];out[owner]=out[owner][:-len(body)]
 else:
  need((b"fn "+name.encode()+b"(")not in r,"new helper absent")
  r+=body;out[owner]+=body
 for unit,row in spec["unit_envelopes"].items():
  b=row["after" if inverse else "before"].encode()
  a=row["before" if inverse else "after"].encode()
  need(out[unit].startswith(b),"complete exports/imports prefix "+unit)
  out[unit]=a+out[unit][len(b):]
 out[RUNTIME]=r
 man=json.loads(source82[MANIFEST]);parsed=builder.parse_source(r)
 man["runtime"].update(sha256=pin(r)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
 for row in man["units"]:
  logical=PREFIX+row["path"]
  if logical in spec["unit_envelopes"]:
   row["sha256"]=pin(out[logical])["sha256"]
 out[MANIFEST]=builder.json_bytes(man)
 expected={RUNTIME,MANIFEST}|set(spec["unit_envelopes"])
 need({k for k in out if out[k]!=source82[k]}==expected,"only four owners/runtime/manifest")
 return out
