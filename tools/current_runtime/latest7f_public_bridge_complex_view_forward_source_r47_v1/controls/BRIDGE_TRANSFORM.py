"""Exact public60018 bridge and unchanged whole-function relocation."""
import hashlib,json
RP="tools/current_runtime/source/runtime.hepta"
PATCH={"bytes":26838,"sha256":"bcd7b86cc575abaece186ac92794b1d5e3af8cbbb23e0e8786a08a61632e0cf3"}
ADAPTATION={"bytes":3804,"sha256":"1280a8f346ae0c98f4e11cdeb25ede11203822af0e5835c37f1e76609a8cdf46"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(obj):return(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def once(raw,before,after):
 need(before!=after and raw.count(before)==1,"unique complete preimage")
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"unique complete inverse")
 return result
def validate(spec,adaptation):
 need(pin(enc(spec))==PATCH and pin(enc(adaptation))==ADAPTATION,"entire frozen component specifications")
 need(len(spec["functions"])==len(spec["imports"])==len(spec["relocations"])==1,"fixed one-function/import/move population")
 f,i,r=spec["functions"][0],spec["imports"][0],spec["relocations"][0]
 need(f["name"]=="rankn_to_copy_command"and r["name"]=="rankn_mixed_compare_previous_command","exact names")
 need(pin(f["whole_before"].encode())==f["before"]and pin(f["whole_after"].encode())==f["after"],"whole command bodies")
 need(pin(r["body"].encode())==r["body_pin"],"whole unchanged relocated body")
 need(r["source"]==f["owner"]==i["owner"]and r["target"]!=r["source"],"original ownership")
 return f,i,r
def apply(files,spec,adaptation,reverse=False):
 f,i,r=validate(spec,adaptation);out=dict(files)
 for row in adaptation["owners"]:
  need(row["path"]in out and pin(out[row["path"]])==row["after"if reverse else"before"],"whole owner endpoint")
 old,new=f["whole_before"].encode(),f["whole_after"].encode()
 source,target=r["source"],r["target"];body=r["body"].encode();anchor=r["source_anchor"].encode()
 fragments=((source,"source_exports_before","source_exports_after"),(target,"target_exports_before","target_exports_after"),(target,"target_external_before","target_external_after"))
 need(RP in out,"complete aggregate runtime required")
 if reverse:
  need(out[target].endswith(body),"exact relocated target tail")
  out[target]=out[target][:-len(body)]
  for p,a,b in reversed(fragments):out[p]=once(out[p],r[b].encode(),r[a].encode())
  out[source]=once(out[source],anchor,body+anchor)
  out[i["owner"]]=once(out[i["owner"]],i["after"].encode(),i["before"].encode())
  for p in(RP,f["owner"]):out[p]=once(out[p],new,old)
 else:
  for p in(RP,f["owner"]):out[p]=once(out[p],old,new)
  out[i["owner"]]=once(out[i["owner"]],i["before"].encode(),i["after"].encode())
  need(body not in out[target],"target has no second complete body")
  out[source]=once(out[source],body+anchor,anchor)
  for p,a,b in fragments:out[p]=once(out[p],r[a].encode(),r[b].encode())
  out[target]+=body
 for row in adaptation["owners"]:need(pin(out[row["path"]])==row["before"if reverse else"after"],"whole transformed owner endpoint")
 need(set(out)==set(files),"all source membership preserved")
 return out
