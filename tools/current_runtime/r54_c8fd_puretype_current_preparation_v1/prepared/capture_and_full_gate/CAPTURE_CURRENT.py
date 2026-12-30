import hashlib,json,os,resource,signal,stat,sys,time,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(60)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
observed={}
def read(path,w=None):
 p=Path(path);need(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"ordinary absolute input")
 a=p.stat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"unique regular whole input")
 raw=p.read_bytes();b=p.stat();fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k) for k in fields)==tuple(getattr(b,k) for k in fields) and len(raw)==a.st_size,"stable complete input")
 got=pin(raw)
 if w is not None:need(got=={k:w[k] for k in ("bytes","sha256")},"complete expected input "+str(p))
 need(str(p) not in observed or observed[str(p)]==got,"whole repeated input stable")
 observed[str(p)]=got;return raw
def put(path,raw,mode=0o644):
 p=Path(path);need(not p.exists() and not p.is_symlink(),"create-only artifact");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:need(f.write(raw)==len(raw),"whole write");f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(read(p)==raw,"complete output readback");return {"path":str(p),**pin(raw)}
def files_below(path):
 p=Path(path);need(p.is_dir() and not p.is_symlink(),"fixed capture directory")
 result=[]
 for f in sorted(p.rglob("*")):
  need(not f.is_symlink(),"no captured symlinks")
  if f.is_file():result.append(str(f))
 return result
def archive(path,names):
 names=sorted(set(names));need(0<len(names)<4096,"bounded whole archive members")
 rows=[]
 for i,name in enumerate(names):
  raw=read(name);need(len(raw)<=67108864,"whole member bound")
  rows.append({"original_path":name,"member":"files/%05d"%i,**pin(raw),"mode":stat.S_IMODE(Path(name).stat().st_mode)})
 need(sum(r["bytes"] for r in rows)<=536870912,"complete expanded archive bound")
 manifest={"schema":"heptatorch.original48.finished-normal-physical-capture.v1","files":len(rows),"logical_bytes":sum(r["bytes"] for r in rows),"rows":rows}
 p=Path(path);need(not p.exists(),"create-only complete archive")
 with zipfile.ZipFile(p,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for row in rows:
   raw=read(row["original_path"],row)
   info=zipfile.ZipInfo(row["member"],(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|row["mode"])<<16;info.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  info=zipfile.ZipInfo("manifest.json",(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,enc(manifest),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 with p.open("rb") as f:os.fsync(f.fileno())
 with zipfile.ZipFile(p) as z:
  need(set(z.namelist())=={"manifest.json"}|{r["member"] for r in rows} and len(z.namelist())==len(rows)+1,"exact whole archive census")
  need(z.read("manifest.json")==enc(manifest),"full manifest inverse")
  for row in rows:
   raw=z.read(row["member"]);need(raw==read(row["original_path"],row) and stat.S_IMODE(z.getinfo(row["member"]).external_attr>>16)==row["mode"],"whole member inverse and mode")
  need(z.testzip() is None,"complete archive CRCs")
 return {"path":str(p),**pin(read(p)),"files":len(rows),"logical_bytes":manifest["logical_bytes"],"manifest":pin(enc(manifest))}
FROZEN_CAPTURE_REQUEST=json.loads("{\"assets\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/R54_PURETYPE_NATIVE_ASSETS.json\",\"bytes\":4061222,\"sha256\":\"0a4294b9df0807839eb87c068b0724ed1108a88f828f8a4d1d61efc17abf2317\"},\"engine\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/tools/acceptance_contracts.py\",\"bytes\":14181,\"sha256\":\"a7269e1e52f5df36b9fac7d489d930a78c56954afbb292eb95eda5eebecde9bd\"},\"native_root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-r54-observation-v1\",\"output\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/current-r54-contract-root-v1\",\"physical_manifest\":{\"bytes\":12259,\"sha256\":\"6c8f64c988920a51964c17f1722df48784e855558672c1c763176f3d8b4df9d2\"},\"profile\":{\"schema\":\"heptatorch.puretype.current-r54-c8fd.cold-pair-profile.v1\",\"base_commit\":\"34ca28b9d5be7ce445fbf466d45e002a59b67664\",\"repository\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository\",\"paired\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-native-r54-v1/paired\",\"composition_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json\",\"bytes\":22939,\"sha256\":\"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a\"},\"portable_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/runtime/current110_r54/SOURCE_INDEX.json\",\"bytes\":20161,\"sha256\":\"9b2a4d776a78ba49fe08eb9631ec8b2390783b649d23430894d2155a59ae7c4b\"},\"source\":{\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"},\"native\":{\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"functions\":4470,\"first\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109077,\"sha256\":\"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254\"}},\"second\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109082,\"sha256\":\"40842f42517ef407a5d14a594917d1c35d9e189bf4ecdcd58db885da400fc3ca\"}},\"controls\":{\"tests/integrated_compat_r53_v1/common.py\":{\"bytes\":7829,\"sha256\":\"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392\"},\"tests/integrated_compat_r53_v1/verify.py\":{\"bytes\":15075,\"sha256\":\"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f\"},\"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json\":{\"bytes\":4465,\"sha256\":\"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e\"},\"tests/integrated_compat_r53_v1/FIXED_PLANS.json\":{\"bytes\":52729,\"sha256\":\"2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c\"}},\"builder\":{\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"stack_reader\":{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"qualification\":{\"full_contract\":false,\"registry_changed\":false,\"original_SOURCE\":false,\"whole_pytorch\":false,\"old_R53_native_qualification_transferred\":false},\"canonical_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"bytes\":41463,\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"origin_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"bytes\":41460,\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"bytes\":96385,\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"},\"type_source_relation\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/SOURCE_RELATION.json\",\"bytes\":196803,\"sha256\":\"4217f0ebe28f1d44e414d1a4e90115a53a8399d28b6b8ee172342325e39bea29\"},\"supervised_native\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch\",\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"toolchain\":{\"stack-linker-session\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-linker-session\",\"bytes\":450560,\"sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\"},\"stack-module-compiler\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-module-compiler\",\"bytes\":729088,\"sha256\":\"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f\"}}},\"reference\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/reference-input/reference.zip\",\"bytes\":11629329,\"sha256\":\"6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0\"},\"schema\":\"heptatorch.r54.c8fd.puretype-evidence-capture-request.v1\"}")
started=time.monotonic();cpu=time.process_time();q=json.load(sys.stdin)
need(q.get("ready")is True and type(q.get("execution"))is dict,"unbound complete current capture refused before outputs")
fixed=dict(q)
for name in("ready","execution","controller"):fixed.pop(name)
need(fixed==FROZEN_CAPTURE_REQUEST,"all fixed current capture inputs and original reference identity")
need(q["execution"]["path"]==q["native_root"]+"/actual/report.json","only this fresh full native observation")
need(q["controller"]==Path(__file__).read_text(),"whole actual source-owned capture controller")
out=Path(q["output"]);need(not out.exists(),"fresh isolated complete evidence");out.mkdir()
put(out/"PACK_CONTROL.py",q["controller"].encode());put(out/"PACK_REQUEST.json",enc(q))
assets=json.loads(read(q["assets"]["path"],q["assets"]))
for row in assets["files"]:read(row["path"],row)
profile=q["profile"]
for row in (profile["composition_index"],profile["portable_index"]):read(row["path"],row)
first=Path(profile["first"]["root"]);second=Path(profile["second"]["root"])
a=json.loads(read(first/"native/build.json",profile["first"]["build"]))
b=json.loads(read(second/"native/build.json",profile["second"]["build"]))
need(a["units"]==b["units"] and len(a["units"])==64 and len(a["processes"])==len(b["processes"])==65,"complete actual cold records")
physical_root=Path(profile["first"]["candidate"])/"source82/tools/current_runtime/source"
physical_raw=read(physical_root/"manifest.json",q["physical_manifest"]);physical=json.loads(physical_raw)
need(enc(physical)==physical_raw and "expected_native_sha256" not in physical and all("expected_object_sha256" not in e for e in physical["units"]),"exact original manifest bytes and unbound metadata")
qualified=json.loads(physical_raw);qualified["expected_native_sha256"]=profile["native"]["sha256"]
need([e["name"] for e in qualified["units"]]==[e["name"] for e in a["units"]],"same original64 ordering")
for planned,actual in zip(qualified["units"],a["units"]):
 need(planned["sha256"]==actual["source_sha256"],"actual object binds planned source")
 planned["expected_object_sha256"]=actual["object_sha256"]
restored=json.loads(enc(qualified));del restored["expected_native_sha256"]
for e in restored["units"]:del e["expected_object_sha256"]
need(enc(restored)==physical_raw,"complete metadata augmentation inverse")
source_rows=[]
for entry in [qualified["runtime"]]+qualified["units"]:
 raw=read(physical_root/entry["path"]);need(pin(raw)["sha256"]==entry["sha256"],"whole canonical source copy")
 source_rows.append(put(out/"tools/current_runtime/source"/entry["path"],raw))
qualified_row=put(out/"tools/current_runtime/source/manifest.json",enc(qualified))
inverse=put(out/"COMPLETE_MANIFEST_METADATA_INVERSE.json",enc({"schema":"heptatorch.r54.c8fd.puretype.actual-manifest-metadata-inverse.v1","before":{"path":str(physical_root/"manifest.json"),**pin(physical_raw),"utf8":physical_raw.decode()},"after":{**qualified_row,"utf8":enc(qualified).decode()},"first_build":profile["first"]["build"],"second_build":profile["second"]["build"],"only_expected_native_and64_expected_object_fields_added":True,"HIA_source_bytes_changed":False,"full_contract_qualified":False}))
evidence=out/"evidence";evidence.mkdir()
native=put(evidence/"native.heptatorch",read(first/"native/heptatorch",profile["native"]))
execution=put(evidence/"execution.json",read(q["execution"]["path"],q["execution"]))
reference=put(evidence/"reference.zip",read(q["reference"]["path"],q["reference"]))
build_names=files_below(first)+files_below(second)
build_names.extend(row["path"] for row in assets["files"])
build_names.extend([profile["composition_index"]["path"],profile["portable_index"]["path"],q["engine"]["path"]])
build_names.extend(files_below(profile["paired"]))
build_names.extend([q["assets"]["path"]])
for label in("first","second"):
 candidate=Path(profile[label]["candidate"]);composition=json.loads(read(profile["composition_index"]["path"],profile["composition_index"]))
 actual={str(Path(n).relative_to(candidate)):pin(read(n)) for n in files_below(candidate)}
 need(actual==composition["files"]and len(actual)==110,"entire actual current110 source candidate in capture")
 build_names.extend(str(candidate/n)for n in actual)
for record in(a,b):
 for name,w in record["inputs"].items():read(name,w);build_names.append(name)
for field in("canonical_index","origin_index","member_path_map"):
 row=profile[field];read(row["path"],row);build_names.append(row["path"])
mapping=json.loads(read(profile["member_path_map"]["path"],profile["member_path_map"]))
need(len(mapping["members"])==110,"complete original canonical110 mapping retained")
for item in mapping["members"]:
 for field in("desktop","original"):
  row=item[field];read(row["path"],row);build_names.append(row["path"])
row=mapping["complete_input_readback"];read(row["path"],row);build_names.append(row["path"])
row=profile["supervised_native"]
need(read(row["path"],row)==read(first/"native/heptatorch",profile["native"]),"whole supervised-current image relation")
build_names.append(row["path"])
build=archive(evidence/"build.zip",build_names)
readback=archive(evidence/"readback.zip",files_below(q["native_root"]))
for row in source_rows:read(row["path"],row)
for path,w in list(observed.items()):read(path,w)
report={"schema":"heptatorch.r54.c8fd.puretype.complete-evidence-capture.v1","status":"PASS_COMPLETE_EVIDENCE_CAPTURE_ONLY","base_commit":profile["base_commit"],"source":profile["source"],"native":profile["native"],"manifest":qualified_row,"complete_manifest_inverse":inverse,"copied_sources":source_rows,"roles":{"native_image":native,"execution":execution,"reference":reference,"build":build,"readback":readback},"complete_final_reread":True,"all_inputs":observed,"wall_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"max_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"new_native_execution":False,"full_contract_qualified":False,"registry_changed":False}
row=put(out/"CAPTURE_REPORT.json",enc(report))
print(json.dumps({"status":report["status"],"report":row,"manifest":qualified_row,"inverse":inverse,"roles":report["roles"]},sort_keys=True),flush=True)
