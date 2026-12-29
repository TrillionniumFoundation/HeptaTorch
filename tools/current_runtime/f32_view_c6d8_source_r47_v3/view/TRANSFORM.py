"""Apply only the two complete fixed c310 graph-query functions; no files or refs are changed."""
import hashlib,json,re
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def identity(row):return {k:row[k] for k in ("bytes","sha256")}
def forward_function(name,body,spec,reverse=False):
 rows={r["name"]:r for r in spec["functions"]};need(name in rows,"declared changed function")
 row=rows[name];a=row["before"]["text"].encode();b=row["after"]["text"].encode()
 need(pin(a)==identity(row["before"])and pin(b)==identity(row["after"]),"complete function endpoint hashes")
 current=a
 for e in row["exact_edits"]:
  before=e["before"].encode();after=e["after"].encode();need(before and after,"nonempty exact component spans")
  need(current.count(before)==1 and current.find(before)==e["offset"],"unique forward span at declared position")
  current=current.replace(before,after,1)
 need(current==b,"complete function forward")
 for e in reversed(row["exact_edits"]):
  before=e["before"].encode();after=e["after"].encode();need(current.count(after)==1,"unique inverse span")
  current=current.replace(after,before,1)
 need(current==a,"complete function inverse")
 need(body==(b if reverse else a),"whole actual function endpoint")
 return a if reverse else b
def apply_owner(raw,spec,reverse=False):
 owner=spec["owner"];need(pin(raw)==owner["after" if reverse else "before"],"whole original owner pin")
 out=raw
 rows=list(reversed(spec["functions"])) if reverse else spec["functions"]
 for row in rows:
  old=row["after" if reverse else "before"]["text"].encode();new=forward_function(row["name"],old,spec,reverse)
  need(out.count(old)==1,"unique complete owner function");out=out.replace(old,new,1)
 need(pin(out)==owner["before" if reverse else "after"],"whole resulting owner pin")
 return out
def apply_runtime(raw,spec,reverse=False):
 out=raw
 rows=list(reversed(spec["functions"])) if reverse else spec["functions"]
 for row in rows:
  old=row["after" if reverse else "before"]["text"].encode();new=forward_function(row["name"],old,spec,reverse)
  need(out.count(old)==1,"unique complete aggregate function");out=out.replace(old,new,1)
 return out
