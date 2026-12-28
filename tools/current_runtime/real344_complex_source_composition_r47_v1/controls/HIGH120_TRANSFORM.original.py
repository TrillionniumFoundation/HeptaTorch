"""Exact three-function source increment; no compiler/native side effects."""
import hashlib,json,re
NAMES=("rankn_to_copy_tensor","rankn_cast_ad_header_r46_v1","normalization_cast_real_gradient_layout_r47_v1")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def forward(text,spec):
 for name in NAMES:
  r=spec["functions"][name];before=r["before"]["text"];after=r["after"]["text"]
  need(text.count(before)==1,"whole preimage "+name);text=text.replace(before,after,1)
 return text
def inverse(text,spec):
 for name in reversed(NAMES):
  r=spec["functions"][name];before=r["before"]["text"];after=r["after"]["text"]
  need(text.count(after)==1,"whole postimage "+name);text=text.replace(after,before,1)
 return text
