"""Admit fully validated high-rank F64 cast outputs to the existing no-grad fill path."""
import hashlib,json,re
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def apply(source,builder,spec,source_root):
 prefix="tools/current_runtime/source/";rp=prefix+"runtime.hepta";mp=prefix+"manifest.json"
 need(len(source)==82 and builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14,"fixed source population and limits")
 old=builder.parse_source(source[rp]);manifest=json.loads(source[mp]);before_manifest=source[mp]
 need(old["functions"]==4444,"complete parent runtime")
 for n,e in spec["dependencies"].items():need(pin(old["definitions"][n])==e,"whole frozen helper "+n)
 replacements=spec["replacements"];need(set(replacements)=={"native_f32_nograd_fill_admit_v1"},"exact no-grad fill admission function")
 owners={}
 for rel,b in source.items():
  if "/units/"not in rel or Path(rel).stem in builder.SUPPORT:continue
  u=builder.parse_source(b,unit=True)
  for n in u["definitions"]:need(n not in owners,"unique function owner");owners[n]=rel
 changed=dict(source);changes={}
 for n,row in replacements.items():
  b=old["definitions"][n];a=row["after_utf8"].encode();owner=owners[n]
  need(b==row["before_utf8"].encode()and pin(b)==row["before"]and pin(a)==row["after"],"whole function endpoints")
  need(owner==prefix+"units/resize_inplace_storage_v1.hepta","one original resize owner")
  f=b.decode()
  for e in row["exact_edits"]:
   need(f.count(e["before"])==1,"unique ordered forward edit");f=f.replace(e["before"],e["after"],1)
  need(f.encode()==a,"complete function forward")
  for e in reversed(row["exact_edits"]):
   need(f.count(e["after"])==1,"unique ordered reverse edit");f=f.replace(e["after"],e["before"],1)
  need(f.encode()==b,"complete function reverse")
  for p in(rp,owner):need(changed[p].count(b)==1,"one whole original body");changed[p]=changed[p].replace(b,a,1)
  changes[n]=(b,a,owner)
 new=builder.parse_source(changed[rp])
 need(new["signatures"]==old["signatures"]and set(new["definitions"])==set(old["definitions"]),"all4444 ABI and function identities")
 need({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}==set(changes),"exactly one changed body")
 need(new["functions"]==old["functions"]and new["blocks"]==old["blocks"]+2 and new["instructions"]==old["instructions"]+15,"exact structural delta")
 added={}
 for owner in {v[2]for v in changes.values()}:
  u=builder.parse_source(source[owner],unit=True)
  calls={m.decode()for m in re.findall(rb'"function"\s*:\s*"([^"]+)"',changed[owner])}
  missing=calls-set(u["signatures"]);decls=[]
  for n in sorted(missing):
   need(n in old["definitions"],"existing whole-runtime callee")
   h=old["definitions"][n].split(b"\n",1)[0]
   d=re.sub(rb" entry\([^\n]+\)$",b" external()",h)+b"\n"
   need(d!=h+b"\n","existing HIA external signature");decls.append(d)
  if decls:
   i=changed[owner].index(b"\nfn ")+1;changed[owner]=changed[owner][:i]+b"".join(decls)+changed[owner][i:]
  nu=builder.parse_source(changed[owner],unit=True)
  need(nu["exports"]==u["exports"]and all(nu["signatures"][n]==v for n,v in u["signatures"].items()),"owner ABI/effects preserved")
  need(set(nu["imports"])-set(u["imports"])==missing,"only required existing imports");added[owner]=decls
 inverse=dict(changed)
 for owner,decls in added.items():
  for d in decls:need(inverse[owner].count(d)==1,"unique import inverse");inverse[owner]=inverse[owner].replace(d,b"",1)
 for b,a,owner in changes.values():
  for p in(rp,owner):need(inverse[p].count(a)==1,"unique whole function inverse");inverse[p]=inverse[p].replace(a,b,1)
 need(inverse==source,"full source82 inverse")
 def checked(files):
  def bind(p,digest):
   b=files[prefix+Path(p).relative_to(source_root).as_posix()]
   need(pin(b)["sha256"]==digest,"complete typed source binding");return b
  return builder.check_sources(json.loads(files[mp]),source_root,bind)
 _,oldunits,oldsummary=checked(source)
 manifest["name"]+="_highrank_f64_cast_nograd_fill_r47_v1"
 manifest["runtime"].update(sha256=pin(changed[rp])["sha256"],**{k:new[k]for k in("functions","blocks","instructions")})
 for row in manifest["units"]:row["sha256"]=pin(changed[prefix+row["path"]])["sha256"]
 changed[mp]=encode(manifest)
 _,units,summary=checked(changed)
 need(len(units)==len(oldunits)==summary["units_planned"]==64,"original64 typed partitions")
 deltas=[]
 for n,ds in oldsummary["module_dependencies"].items():
  after=summary["module_dependencies"][n]
  if ds!=after:deltas.append(dict(unit=n,before=ds,after=after))
 need(deltas==spec["dependency_delta"] and len(deltas)==1,"exact existing cast-graph dependency")
 external=sum(sum(m.decode()not in u["definitions"]for m in re.findall(rb'"function"\s*:\s*"([^"]+)"',b))for _,b,u in units)
 need(external==25022 and all(summary[k]==new[k]for k in("functions","blocks","instructions")),"complete typed totals")
 changed_files=sorted(n for n in source if changed[n]!=source[n])
 need(changed_files==sorted([rp,mp,prefix+"units/resize_inplace_storage_v1.hepta"]),"only runtime, resize owner and derived manifest")
 for n,e in spec["dependencies"].items():need(pin(new["definitions"][n])==e,"unchanged whole helper after")
 return changed,dict(status="PASS_COMPLETE_HIGHRANK_F64_CAST_NOGRAD_FILL_SOURCE_INVERSE",changed_functions=sorted(changes),unchanged_functions=4443,changed_files=changed_files,added_imports={n:[d.decode()for d in ds]for n,ds in added.items()},module_dependency_delta=deltas,whole_source82_inverse=True,global_validators_unchanged=True,existing_fill_and_version_kernel_unchanged=True,counts=dict(functions=new["functions"],blocks=new["blocks"],instructions=new["instructions"],external_calls=external,unit_count=64),limits=builder.LIMITS)
