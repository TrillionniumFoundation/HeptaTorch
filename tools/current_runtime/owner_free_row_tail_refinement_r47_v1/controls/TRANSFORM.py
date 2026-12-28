"""Exact whole-body three-guard transform. No model or native execution."""
import hashlib,re
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def index(raw):
 out={}
 for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n",raw,re.M):
  name=m[1].decode();z=raw.index(b"\nend\n",m.end())+5
  need(name not in out,"unique complete definition");out[name]=(m.start(),z,raw[m.start():z])
 return out
def apply_container(raw,S,owner=None,reverse=False):
 need(type(raw)is bytes and type(reverse)is bool,"explicit whole bytes and direction")
 names=[n for n,e in S["functions"].items()if owner is None or e["owner"]==owner]
 if not names:return raw,dict(before=pin(raw),after=pin(raw),owner=owner,spans=[])
 idx=index(raw);spans=[]
 for name in names:
  e=S["functions"][name];before=e["after"if reverse else"before"];after=e["before"if reverse else"after"]
  a,z,whole=idx[name];aa=before["whole_utf8"].encode();bb=after["whole_utf8"].encode()
  need(whole==aa and pin(aa)=={k:before[k]for k in("bytes","sha256")}and pin(bb)=={k:after[k]for k in("bytes","sha256")},"exact full source endpoints "+name)
  need(aa.splitlines()[0]==bb.splitlines()[0],"whole ABI unchanged")
  spans.append(dict(name=name,start=a,stop=z,before=pin(aa),after=pin(bb),whole_before_utf8=aa.decode(),whole_after_utf8=bb.decode()))
 pieces=[];cursor=0
 for e in sorted(spans,key=lambda x:x["start"]):
  need(cursor<=e["start"],"nonoverlapping complete bodies")
  pieces.extend((raw[cursor:e["start"]],e["whole_after_utf8"].encode()));cursor=e["stop"]
 pieces.append(raw[cursor:]);result=b"".join(pieces)
 proof=dict(schema="r47.owner-guards.complete-container-inverse.v1",before=pin(raw),after=pin(result),owner=owner,reverse=reverse,spans=spans)
 return result,proof
def restore(result,S,proof):
 need(pin(result)==proof["after"],"exact complete after container")
 original,_=apply_container(result,S,proof["owner"],not proof.get("reverse",False))
 need(pin(original)==proof["before"],"exact complete before container")
 return original
