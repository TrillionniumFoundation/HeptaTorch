#!/usr/bin/env python3
"""Exact eight observed empty runtime metadata entries; complete V2 source inverse."""
import copy,hashlib,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"original35_activation1247_exact_binding_v2"
METADATA_SHA="616be4662b32834a1a6336efa924315a8fdddcafd39b7fb924de5db95b00ad0f"
OLD_PINS=json.loads("{\"basis.json\":{\"sha256\":\"c686ab056d0df99d3c6711bf73f58a4ae978ef5f3bd401ffe74ddf34ee4abcd3\",\"bytes\":10218},\"rebinding.py\":{\"sha256\":\"56822d3df088e05e6f9e873553bed73e23250245f86051ecd94fbddb12b6104d\",\"bytes\":5145},\"prepare.py\":{\"sha256\":\"77773a9d2b3893dc6270dbe673bae1e81c561ca850465d2c6dd25c7f4b28422e\",\"bytes\":49967},\"source_checks.py\":{\"sha256\":\"26df6787294d1956ca5bcf84523d91c1521fdb2c17665cc7e2a817693ea43a62\",\"bytes\":13048},\"run_source_checks.py\":{\"sha256\":\"5433760f7b739f5901d499419d8b7cf37519a06284c3265bb2c2d2b089c2c6b6\",\"bytes\":11099},\"README.md\":{\"sha256\":\"321f0e03fdf17dd0530670fb5f14a22af1ec5739cb254d23cb259631a9baace6\",\"bytes\":2991},\"source-rebinding.json\":{\"sha256\":\"a3561c5876754ca4e5f75aa77bb7d8ddbc9206b6cd05d077c1de8c44a4632371\",\"bytes\":42921},\"previous9428/prepare.py\":{\"sha256\":\"a1099c7a54541a7a70a6ae05a2f22d398f324bd81790bd4ccce603fdc54333e9\",\"bytes\":48444},\"previous9428/basis.json\":{\"sha256\":\"3c936378718aae29f48f60edb384dad0c991ffe5f578c697386d7aea8e0efd22\",\"bytes\":10218},\"previous9428/README.md\":{\"sha256\":\"aed939bb4751e57fc6d11fbd9d99df3bda0dd85449ba5ed6f3c9f64ae62f3dc3\",\"bytes\":1969},\"previous9428/source_checks.py\":{\"sha256\":\"d4445b446a10c9cc39d47a6be387835d3b3260beee911200e320b357b01d1a8a\",\"bytes\":12819},\"previous9428/run_source_checks.py\":{\"sha256\":\"aef9086b1afc2c546407e0ad113ffa24996c77010d796dd6186caf06b0d56d5e\",\"bytes\":11060}}")
CURRENT=("basis.json","prepare.py","source_checks.py","run_source_checks.py","README.md")
def inverse(p,raw,edits):
 text=raw.decode()
 for e in reversed(edits):
  p.need(set(e)=={"before","after","count","role"} and type(e["count"])is int and e["count"]>0 and text.count(e["after"])==e["count"],"whole current correction inverse anchor")
  text=text.replace(e["after"],e["before"],e["count"])
 return text.encode()
def metadata(p):
 raw=p.read(HERE/"runtime-metadata-census.json",METADATA_SHA);value=json.loads(raw)
 p.need(value["schema"]=="heptatorch.original35.exact1247.runtime-metadata-census.v1" and value["original_source_files"]==56 and value["runtime_metadata_files"]==8
  and value["source_bytes_unchanged"]is True and value["runtime_metadata_modified"]is False and value["arbitrary_metadata_ignored"]is False,"exact observed non-source metadata scope")
 return value
def validate_entries(p,directory,entries,declared):
 meta=metadata(p);expected=meta["directories"][directory]
 p.need(type(entries)is dict and set(declared)==set(expected["source_names"]) and set(entries)==set(expected["entries"]),"all original source entries and only fixed observed runtime entries")
 for name,row in entries.items():
  p.need(type(row)is dict and set(row)=={"mode","nlink","bytes","regular","sha256","symlink"}
   and all(type(row[k])is int for k in("mode","nlink","bytes"))
   and type(row["regular"])is type(row["symlink"])is bool
   and type(row["sha256"])is str and re.fullmatch("[0-9a-f]{64}",row["sha256"])is not None,"strict complete physical census row")
  p.need(row==expected["entries"][name] and row["regular"]is True and row["symlink"]is False and row["nlink"]==1,"whole source or exact runtime metadata identity")
  if name in expected["runtime_metadata_names"]:
   p.need(row["bytes"]==0 and row["mode"]==0o600 and row["sha256"]==hashlib.sha256(b"").hexdigest(),"exact eight empty regular0600 runtime entries")
 return {"source_files":len(expected["source_names"]),"runtime_metadata_files":len(expected["runtime_metadata_names"])}
def validate_directory(p,path,declared):
 rows={}
 for entry in path.iterdir():
  s=entry.lstat();p.need(stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode),"no directory or symlink in fixed census")
  raw=p.read(entry);z=entry.lstat()
  p.need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_nlink,z.st_mtime_ns,z.st_ctime_ns),"census entry unchanged during full read")
  rows[entry.name]=dict(mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,bytes=len(raw),regular=True,symlink=False,sha256=p.sha(raw))
 return validate_entries(p,path.name,rows,declared)
def check(p):
 mraw=p.read(HERE/"preparation-correction.json");m=json.loads(mraw)
 p.need(m["schema"]=="heptatorch.original35.exact1247.precise-runtime-census-correction.v3"
  and m["original_directory"]==str(OLD) and m["derived_directory"]==str(HERE)
  and m["source_basis_unchanged"]is True and m["metadata_census_sha256"]==METADATA_SHA
  and set(m["files"])==set(CURRENT),"complete V2 correction manifest")
 old=p.load(OLD/"prepare.py",OLD_PINS["prepare.py"]["sha256"],"original35_complete_v2_preparation_parent")
 values=old.framework_inputs()
 for name,row in OLD_PINS.items():
  before=p.read(OLD/name,row["sha256"]);saved=p.read(HERE/"prior-v2"/name,row["sha256"])
  p.need(before==saved and len(before)==row["bytes"],"all twelve complete V2 originals preserved")
  values[OLD/name]=before;values[HERE/"prior-v2"/name]=saved
 edits=0
 for name in CURRENT:
  row=m["files"][name];old_raw=values[OLD/name];raw=p.read(HERE/name,row["derived_sha256"])
  p.need(row["original_sha256"]==OLD_PINS[name]["sha256"] and row["original_bytes"]==len(old_raw)
   and row["derived_bytes"]==len(raw) and inverse(p,raw,row["edits"])==old_raw,"all five original V2 current files recovered")
  values[HERE/name]=raw;edits+=len(row["edits"])
 p.need(values[HERE/"basis.json"]==values[OLD/"basis.json"],"all actual source identities and all56 original production pins unchanged")
 basis=json.loads(values[HERE/"basis.json"]);meta=metadata(p)
 p.need(set(meta["directories"])==set(basis["directories"])
  and sum(len(x["source_names"])for x in meta["directories"].values())==56
  and sum(len(x["runtime_metadata_names"])for x in meta["directories"].values())==8,"same full seven-directory source census")
 for directory,row in meta["directories"].items():
  for name in row["source_names"]:
   p.need(row["entries"][name]["sha256"]==basis["original_files"][directory+"/"+name],"each original complete source pin")
 values[HERE/"runtime-metadata-census.json"]=p.read(HERE/"runtime-metadata-census.json",METADATA_SHA)
 values[HERE/"preparation-correction.json"]=mraw
 return dict(status="PASS_WHOLE_V2_PREPARATION_INVERSE_AND_EXACT_RUNTIME_METADATA_ONLY",files=5,original_production_files=56,inverse_edits=edits,actual_math_completion_admitted=False),values
def controls(p):
 meta=metadata(p);target="original35_activation1217_common_execution_v1"
 expected=meta["directories"][target];good=copy.deepcopy(expected["entries"]);declared=set(expected["source_names"])
 p.need(validate_entries(p,target,good,declared)=={"source_files":9,"runtime_metadata_files":8},"actual observed census positive")
 variants=[]
 def add(label,value,names=None,directory=target):variants.append((label,value,declared if names is None else names,directory))
 add("not-dictionary",list(good.items()))
 add("empty",{})
 x=copy.deepcopy(good);del x[sorted(declared)[0]];add("missing-source",x)
 x=copy.deepcopy(good);x["unknown-source.py"]=copy.deepcopy(next(iter(good.values())));add("unknown-source",x)
 x=copy.deepcopy(good);x[".hepta-lock-unknown"]=copy.deepcopy(next(iter(good.values())));add("unobserved-runtime-name",x)
 x=copy.deepcopy(good);del x[expected["runtime_metadata_names"][0]];add("missing-fixed-metadata",x)
 add("wrong-declared-source-set",copy.deepcopy(good),declared|{"invented.py"})
 add("metadata-in-other-directory",copy.deepcopy(good),directory="original35_activation1217_common_v1")
 changes=(("mode",0o644),("nlink",2),("bytes",1),("sha256","0"*64),("regular",False),("symlink",True),("bytes",False),("nlink",True))
 for name in expected["runtime_metadata_names"]:
  for index,(key,value) in enumerate(changes):
   x=copy.deepcopy(good);x[name][key]=value;add(name+"-"+str(index),x)
 x=copy.deepcopy(good);x[expected["runtime_metadata_names"][0]]["unknown"]=False;add("extra-row-field",x)
 x=copy.deepcopy(good);x[sorted(declared)[0]]["sha256"]="0"*64;add("source-digest",x)
 refused=[]
 for label,rows,names,directory in variants:
  try:validate_entries(p,directory,rows,names)
  except(AssertionError,ValueError,KeyError,TypeError)as exc:refused.append({"label":label,"error_type":type(exc).__name__})
  else:raise AssertionError("damaged census accepted: "+label)
 p.need(len(variants)==len(refused)==74,"all74 actual source-census refusal roles")
 actual=[validate_directory(p,HERE.parent/d,set(v["source_names"])) for d,v in meta["directories"].items()]
 p.need(sum(r["source_files"]for r in actual)==56 and sum(r["runtime_metadata_files"]for r in actual)==8,"all actual original56 and exact runtime8")
 return dict(status="PASS_ALL74_EXACT_RUNTIME_CENSUS_REFUSALS_AND56_SOURCE_FILES_ONLY",refusals=refused,negative_controls=74,original_source_files=56,recognized_runtime_metadata=8,production_sources_changed=False,native_executed=False)
