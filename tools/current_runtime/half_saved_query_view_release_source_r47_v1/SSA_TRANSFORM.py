#!/usr/bin/env python3
"""Exact whole-function projection for the frozen half saved-query SSA repair."""
import hashlib
def pin(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def need(ok,message):
 if not ok:raise ValueError(message)
def check(raw,spec,which):
 item=spec["whole_"+which]
 need(type(raw)is bytes and raw==item["text"].encode() and pin(raw)=={k:item[k]for k in("bytes","sha256")},"complete "+which+" function")
def forward(raw,spec):
 check(raw,spec,"before")
 out=raw
 for edit in spec["exact_edits"]:
  a,b=edit["before"].encode(),edit["after"].encode()
  need(out.count(a)==1,"unique old block "+edit["name"])
  out=out.replace(a,b,1)
 check(out,spec,"after")
 return out
def inverse(raw,spec):
 check(raw,spec,"after")
 out=raw
 for edit in reversed(spec["exact_edits"]):
  a,b=edit["after"].encode(),edit["before"].encode()
  need(out.count(a)==1,"unique new block "+edit["name"])
  out=out.replace(a,b,1)
 check(out,spec,"before")
 return out
