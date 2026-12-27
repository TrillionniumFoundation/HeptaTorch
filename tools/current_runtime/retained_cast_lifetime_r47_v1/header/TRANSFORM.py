"""Exact kind43 retained-gradient state repair; unchanged source bodies remain byte-identical."""
import hashlib,json,re
RT="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
NAME="rankn_cast_ad_header_r46_v1"
OWNER="tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def replace(raw,old,new):
 assert raw.count(old)==1
 out=raw.replace(old,new,1);assert out.count(new)==1 and out.replace(new,old,1)==raw
 return out
def forward(source,spec):
 out=dict(source);before=spec["whole_before"].encode();after=spec["whole_after"].encode()
 assert pin(before)==spec["before"]and pin(after)==spec["after"]
 for p in(RT,OWNER):out[p]=replace(out[p],before,after)
 imp=spec["import_change"]
 if imp["added"]:out[OWNER]=replace(out[OWNER],imp["anchor"].encode(),(imp["declaration"]+imp["anchor"]).encode())
 out[MR]=replace(out[MR],spec["manifest_before"].encode(),spec["manifest_after"].encode())
 return out
def inverse(source,spec):
 out=dict(source);before=spec["whole_before"].encode();after=spec["whole_after"].encode()
 imp=spec["import_change"]
 if imp["added"]:out[OWNER]=replace(out[OWNER],(imp["declaration"]+imp["anchor"]).encode(),imp["anchor"].encode())
 for p in(RT,OWNER):out[p]=replace(out[p],after,before)
 out[MR]=replace(out[MR],spec["manifest_after"].encode(),spec["manifest_before"].encode())
 return out
