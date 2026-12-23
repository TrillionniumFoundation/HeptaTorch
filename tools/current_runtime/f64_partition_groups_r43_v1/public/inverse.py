"""Verify the complete native source60 inverse without changing either tree."""
import json,types
def verify(c,contract,patches,basis,source):
 beforepins=contract["before60"];afterpins=contract["after60"]
 c.require(len(beforepins)==len(afterpins)==60 and c.membership(basis)==sorted(beforepins)and c.membership(source)==sorted(afterpins),"complete60 source memberships")
 before={n:c.read(c.relative(basis,n),p)for n,p in beforepins.items()};after={n:c.read(c.relative(source,n),p)for n,p in afterpins.items()}
 replacements={r["function"]:(c.read(c.relative(patches,r["before"]["path"]),r["before"]),c.read(c.relative(patches,r["after"]["path"]),r["after"]))for r in contract["changed"]}
 added={r["function"]:c.read(c.relative(patches,r["added"]["path"]),r["added"])for r in contract["added"]}
 c.require(len(replacements)==13 and len(added)==16,"exact13 existing and16 added")
 rt="tools/current_runtime/source/runtime.hepta";manifest_name="tools/current_runtime/source/manifest.json";tail=b"".join(added.values());c.require(after[rt].endswith(tail),"exact ordered added suffix");inverse=after[rt][:-len(tail)]
 for name in reversed(list(replacements)):
  old,new=replacements[name];c.require(inverse.count(new)==1,"unique whole function inverse");inverse=inverse.replace(new,old,1)
 recovered={rt:inverse}
 for row in contract["units"]:
  name="tools/current_runtime/source/units/"+row["unit"]+".hepta";old=c.read(c.relative(patches,row["prefix_before"]["path"]),row["prefix_before"]);new=c.read(c.relative(patches,row["prefix_after"]["path"]),row["prefix_after"]);body=after[name];c.require(body.startswith(new),"whole unit prefix");body=body[len(new):];tail=b"".join(added[n]for n in row["functions_added"])
  if tail:c.require(body.endswith(tail),"unit added suffix");body=body[:-len(tail)]
  for n in row["functions_changed"]:
   a,b=replacements[n];c.require(body.count(b)==1,"unique unit function inverse");body=body.replace(b,a,1)
  recovered[name]=old+body
 manifest=json.loads(after[manifest_name]);prior=json.loads(before[manifest_name]);manifest["name"]=prior["name"];manifest["runtime"]=prior["runtime"];c.require(len(manifest["units"])==len(prior["units"])==42,"exact42 units")
 for a,b in zip(manifest["units"],prior["units"]):c.require(a["name"]==b["name"],"ordered manifest");a["sha256"]=b["sha256"]
 recovered[manifest_name]=c.encode(manifest);c.require(set(recovered)==set(contract["changed_files"]),"exact complete changed files")
 for name,data in after.items():c.require(recovered.get(name,data)==before[name],"whole60 inverse: "+name)
 builder=c.load_module(source/"tools/current_runtime/build.py","partition_inverse_original_builder")
 old=builder.parse_source(before[rt]);new=builder.parse_source(after[rt])
 c.require(old["functions"]==3969 and new["functions"]==3985 and set(new["definitions"])-set(old["definitions"])==set(added),"complete definition sets")
 c.require({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}==set(replacements),"only13 complete functions differ")
 def census(root,raw):
  _,units,summary=builder.check_sources(json.loads(raw[manifest_name]),root/"tools/current_runtime/source",c.read);owners={};positions={}
  for entry,body,parsed in units:
   if entry["name"]in builder.SUPPORT:continue
   for i,n in enumerate(parsed["definitions"]):c.require(n not in owners,"unique owner");owners[n]=entry["name"];positions[n]=i
  return units,summary,owners,positions
 oldunits,oldsummary,owners,positions=census(basis,before);newunits,summary,newowners,newpositions=census(source,after)
 c.require(all(newowners[n]==owners[n]and newpositions[n]==positions[n]for n in owners),"all3969 original owners and positions unchanged")
 calls=sum(sum(x.decode()in p["imports"]for x in builder.CALL.findall(raw))for _,raw,p in newunits)
 c.require(calls==32322 and summary==contract["source_summary"]and builder.LIMITS==contract["limits"],"actual calls and all14 unchanged limits")
 c.stable()
 return{"status":"PASS_COMPLETE60_FORWARD_AND_INVERSE","files":60,"before_functions":3969,"after_functions":3985,"changed_functions":13,"added_functions":16,"units":42,"external_calls":calls,"all_existing_owner_positions_unchanged":True,"all14_limits_unchanged":True,"all13_embedded_client_modules_unchanged":all(after[n]==before[n]for n in before if n.startswith("client/")or n=="CLIENT_INPUTS.json")}
