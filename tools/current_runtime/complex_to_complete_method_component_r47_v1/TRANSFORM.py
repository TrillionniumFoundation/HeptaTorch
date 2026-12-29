"""Exact whole-client and complete-method relation; no production file is written."""
import ast,hashlib
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def method(b):
 t=ast.parse(b);c=[x for x in t.body if isinstance(x,ast.ClassDef)and x.name=="Tensor"]
 need(len(c)==1,"one Tensor class")
 f=[x for x in c[0].body if isinstance(x,ast.FunctionDef)and x.name=="to"]
 need(len(f)==1,"one entire Tensor.to")
 ls=b.decode().splitlines(keepends=True);i=f[0].lineno-1;j=f[0].end_lineno
 while j<len(ls)and not ls[j].strip():j+=1
 return "".join(ls[i:j]).encode()
def apply(raw,row,reverse=False):
 b=row["whole_before_utf8"].encode();a=row["whole_after_utf8"].encode()
 need(pin(b)==row["before"]and pin(a)==row["after"],"whole stored client endpoints")
 need(raw==(a if reverse else b),"whole exact input endpoint")
 current=b;positions=[]
 for e in row["edits"]:
  x=e["before_utf8"].encode();y=e["after_utf8"].encode()
  need(x and y and current.count(x)==1,"unique nonempty forward span")
  at=current.index(x);positions.append(at);current=current[:at]+y+current[at+len(x):]
 need(current==a,"entire forward client equality")
 for e,at in reversed(list(zip(row["edits"],positions))):
  x=e["before_utf8"].encode();y=e["after_utf8"].encode()
  need(current[at:at+len(y)]==y,"exact stored reverse position")
  current=current[:at]+x+current[at+len(y):]
 need(current==b,"entire inverse client equality")
 return b if reverse else a
def verify(S,inverses):
 rows={}
 for role,item in S["clients"].items():
  r=inverses[role];b=r["whole_before_utf8"].encode();a=r["whole_after_utf8"].encode()
  need(pin(b)==item["before"]and pin(a)==item["after"],"role complete client pins")
  need(apply(b,r)==a and apply(a,r,True)==b,"both whole directions")
  mb,ma=method(b),method(a)
  need(mb==S["method"]["whole_before_utf8"].encode()and ma==S["method"]["whole_after_utf8"].encode(),"both entire methods exact")
  need(pin(mb)==S["method"]["before"]and pin(ma)==S["method"]["after"],"method identities")
  need(b.count(mb)==a.count(ma)==1 and b.replace(mb,ma,1)==a,"only complete Tensor.to differs")
  rows[role]=dict(before=pin(b),after=pin(a),entire_method_before=pin(mb),entire_method_after=pin(ma),
                  edits=len(r["edits"]),both_directions=True,all_other_client_text_unchanged=True)
 return dict(schema="r47.complex-to-route.full-transform-proof.v1",clients=rows,production_written=False)
