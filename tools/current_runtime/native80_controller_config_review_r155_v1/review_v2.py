#!/usr/bin/env python3
"""Static native80 controller/config review; never import or execute capsule modules."""
import ast,hashlib,json,sys
from pathlib import Path,PurePosixPath
R=Path("/dev/shm/heptatorch-audit-native80-review-r155-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(p):
 p=Path(p);need(p.is_file() and not p.is_symlink(),"regular immutable source input");a=p.stat();b=p.read_bytes();z=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns),"whole input stable");return b
def definitions(raw):
 text=raw.decode();result={}
 def walk(n,prefix=""):
  for v in ast.iter_child_nodes(n):
   if isinstance(v,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)):
    name=prefix+v.name;need(name not in result,"unique source definition")
    result[name]=ast.get_source_segment(text,v).encode();walk(v,name+".")
   else:walk(v,prefix)
 walk(ast.parse(text));return result
def roundtrip(before,after,proof):
 need(pin(before)==proof["original"] and pin(after)==proof["effective"],"entire controller endpoint pins")
 s=before.decode()
 for e in proof["edits"]:
  need(type(e["count"]) is int and e["count"]>0 and s.count(e["before"])==e["count"],"whole forward edit count")
  s=s.replace(e["before"],e["after"])
 need(s.encode()==after,"whole controller forward bytes")
 for e in reversed(proof["edits"]):
  need(s.count(e["after"])==e["count"],"whole inverse edit count")
  s=s.replace(e["after"],e["before"])
 need(s.encode()==before,"whole controller inverse bytes")
 return dict(original=pin(before),effective=pin(after),edits=proof["edits"],full_forward_and_inverse=True)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated static review")
 paths={n:R/"inputs"/n for n in ("package.json","complete-preview.json","reference-manifest.json")}
 before={n:read(p) for n,p in paths.items()}
 package_raw,preview_raw,manifest_raw=(before[n] for n in paths)
 need(pin(package_raw)==dict(bytes=663582,sha256="fbee2a82862ccf73d70ac069736635476c87f002bdf5302950e372224a007e7c") and blob(package_raw)=="7219d1750f214078a4ea1243d757cc36f5729e34","complete published final59 package")
 need(blob(preview_raw)=="ee64cf910ab3afe361c95b58a6293f32364d07c5","complete published52 preview")
 need(blob(manifest_raw)=="62a1658d624084273278af3e5b9f07c76bd651c7","complete original reference manifest")
 package,preview,manifest=(json.loads(x) for x in (package_raw,preview_raw,manifest_raw))
 need(package["schema"]=="heptatorch.singlediv80.complete-native-capsule.r155.v1" and len(package["files"])==59,"exact final59 population")
 files={}
 for name,row in package["files"].items():
  path=PurePosixPath(name);need(not path.is_absolute() and ".." not in path.parts,"relative complete capsule member")
  raw=row["text"].encode();need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"every complete final file "+name)
  files[name]=raw
  if name.endswith(".py"):ast.parse(raw)
 need(len(preview["files"])==52,"original52 preview population")
 for name,row in preview["files"].items():
  raw=row["text"].encode();need(set(row)=={"text","pin"} and pin(raw)==row["pin"] and raw==files["probe/"+name],"all52 complete preview sources byte-identical")
 extra=set(files)-{"probe/"+n for n in preview["files"]}
 need(extra=={"probe/runtime-config.json","probe/source-index.json","controller.py","original-div48-controller.py","original-sub36-controller.py","basis-div48-controller-inverse.json","controller-inverse.json"},"exact seven binding/controller additions")
 C=json.loads(files["probe/runtime-config.json"]);index=json.loads(files["probe/source-index.json"])
 need(pin(files["probe/source-index.json"])==package["source_manifest"],"full source-index package pin")
 need(index["schema"]=="heptatorch.f64-singlediv80.native-source.r155.v1" and set(index["files"])==set(preview["files"])|{"runtime-config.json"},"exact53 source-index set")
 for name,want in index["files"].items():need(pin(files["probe/"+name])==want,"whole final indexed source/config "+name)
 source=dict(bytes=11152676,sha256="fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4")
 image=dict(bytes=12558336,sha256="eca371c362a098ce6bbb71417f1e5de891aab00d17cc4c2e8b8a20cde4561325")
 parent=dict(bytes=11141987,sha256="41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c")
 cold="/data/heptatorch-ng6-singlediv3400-h-cold-r155-v2"
 reference="/data/heptatorch-ng6-singlediv80-fixed-reference-r155-v1"
 need(C["schema"]=="heptatorch.singlediv80.native-binding.r155.v1" and C["source"]==source and C["native"]==image and C["parent"]==parent,"complete exact new source/image and parent identities")
 need(C["cold_root"]==cold and C["reference_root"]==reference,"exact authorized cold/reference roots")
 need(C["arguments"]==dict(binary=cold+"/paired/native-first/heptatorch",build_report=cold+"/paired/native-first/build.json",parent_source="/data/heptatorch-ng6-f64div3399-h-cold-r154-v2/source-out/aggregate.hepta"),"exact source/build input argv binding")
 literals={}
 for node in ast.parse(files["probe/binding.py"]).body:
  if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
   try:literals[node.targets[0].id]=ast.literal_eval(node.value)
   except (ValueError,TypeError):pass
 need(literals["SOURCE"]==source["sha256"],"binding module same source identity")
 old=files["original-div48-controller.py"];original=files["original-sub36-controller.py"];actual=files["controller.py"]
 immediate=json.loads(files["controller-inverse.json"]);prior=json.loads(files["basis-div48-controller-inverse.json"])
 need(prior["original_source"].encode()==original,"entire declared sub36 original controller")
 old_roundtrip=roundtrip(original,old,prior);new_roundtrip=roundtrip(old,actual,immediate)
 need(immediate["whole_original_inverse"] is True and prior["complete_original_inverse"] is True,"declared inverse flags correspond to full actual byte reconstruction")
 defs=[definitions(x) for x in (original,old,actual)]
 need(list(defs[0])==list(defs[1])==list(defs[2]),"all original controller definitions retained")
 unchanged=("need","pin","read","load","save","complete","main.execute")
 for name in unchanged:need(defs[0][name]==defs[1][name]==defs[2][name],"entire original helper/receipt/process body "+name)
 controller_text=actual.decode()
 need('dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")' in controller_text,"original full process-source identity retained")
 need(manifest["source_root"]==reference and manifest["file_count"]==len(manifest["files"])==46 and manifest["all_files_reread"] is True,"exact original complete reference archive manifest")
 need(len(C["reference_files"])==11 and len(C["reference_source_files"])==33,"entire11 metadata plus33 reference source population")
 reference_rows=[]
 for name,want in C["reference_files"].items():
  got=manifest["files"][name];need({k:got[k] for k in ("bytes","sha256")}==want,"strict original reference metadata pin "+name)
  reference_rows.append(dict(path=name,bytes=want["bytes"],sha256=want["sha256"],original_mode=got["mode"]))
 for name,want in C["reference_source_files"].items():
  got=manifest["files"]["source/"+name];need({k:got[k] for k in ("bytes","sha256")}==want,"entire original reference source pin "+name)
 need(C["reference_source_manifest"]=={k:manifest["files"]["source/source-index.json"][k] for k in ("bytes","sha256")},"exact executed reference source manifest")
 need(C["custody"]==C["reference_files"]["actual/complete-private-before.json"]==C["reference_files"]["actual/complete-private-after.json"],"both complete custody files same literal pin")
 accounted=set(C["reference_files"])|{"source/"+n for n in C["reference_source_files"]}|{"source/source-index.json"}
 remainder=sorted(set(manifest["files"])-accounted);need(remainder==["frozen-package.json"],"only package transport is outside executed source/result set")
 cases=json.loads(files["probe/cases.json"]);need(len(cases)==80 and [c["id"] for c in cases]==list(range(80)),"all80 unchanged literal cases")
 counts=dict(cases=len(cases),events=0,backwards=0,errors=0,mutations=0)
 for c in cases:
  need(c["operation"]=="div" and c["scope"]=="single_grad_same_shape" and c["requires_grad"] in ([True,False],[False,True]) and c["shared_parent"] is False,"complete single-gradient source domain")
  counts["events"]+=len(c["actions"]);counts["backwards"]+=sum(x.startswith("backward_") for x in c["actions"]);counts["mutations"]+=sum(x.startswith("mutate_") for x in c["actions"]);counts["errors"]+=c["error_events"]
 need(counts==dict(cases=80,events=240,backwards=204,errors=20,mutations=24),"controller source denominators derive from literal80 population")
 required=('value["actual_backward_calls"]==204','value["genuine_Saved_errors"]==20','value["successful_backward_calls"]==184','value["actual_mutations"]==24','value["reference_cases"]==80','value["reference_events"]==240','value["reference_backwards"]==204','value["cases"]==value["sessions"]==80','all160_individual_case_reports_reread=True')
 need(all(s in controller_text for s in required),"all explicit new population/controller obligations")
 binding_defs=definitions(files["probe/binding.py"]);reader_defs=definitions(files["probe/reader.py"])
 need('for name,want in index["files"].items():need(identity(HERE/name)==want' in binding_defs["source_spec"].decode(),"actual source_spec binds runtime config and all53 complete sources")
 need('for name,want in C["reference_files"].items():' in reader_defs["read_reference"].decode() and 'binding.need(binding.identity(path)==want' in reader_defs["read_reference"].decode(),"reference reader requires all11 literal metadata files")
 need('source_raw=T.read(source/"source-index.json")' in reader_defs["read_reference"].decode() and 'index["files"]==C["reference_source_files"]' in reader_defs["read_reference"].decode(),"actual reference source-index exact-set binding")
 need(before=={n:read(p) for n,p in paths.items()},"all complete review inputs unchanged")
 out=R/"actual-v2";out.mkdir(parents=True,exist_ok=False)
 rounds=dict(sub36_to_div48=old_roundtrip,div48_to_singlediv80=new_roundtrip,unchanged_complete_definitions={name:pin(defs[2][name]) for name in unchanged})
 (out/"complete-controller-roundtrips.json").write_bytes(enc(rounds))
 report=dict(schema="heptatorch.native80-independent-controller-config-review.r155.v1",status="PASS_COMPLETE_STATIC_CONTROLLER_AND_CONFIG_REVIEW_ONLY",package=pin(package_raw),package_git_blob=blob(package_raw),preview=pin(preview_raw),preview_git_blob=blob(preview_raw),reference_manifest=pin(manifest_raw),reference_manifest_git_blob=blob(manifest_raw),files=59,preview_sources_byte_identical=52,indexed_sources_and_runtime_config=53,controller_complete_inverse_stages=2,original_controller_complete_receipt_and_execute_bodies_unchanged=True,source=source,native=image,parent=parent,cold_root=cold,reference_root=reference,reference_metadata=reference_rows,reference_source_files=33,reference_source_manifest=C["reference_source_manifest"],unaccounted_execution_files=[],transport_only_reference_manifest_members=remainder,literal_source_population=counts,declared_successful_backward_calls=counts["backwards"]-counts["errors"],source_index=pin(files["probe/source-index.json"]),runtime_config=pin(files["probe/runtime-config.json"]),all_input_bytes_unchanged=True,newly_found_source_binding_errors=[],project_module_imported=False,controller_or_observer_executed=False,native_executed=False,Torch_executed=False,actual_runtime_outcome_inferred=False,job_5bb8_started_or_retried_here=False,global_family_proof_supplied=False,notes=["The46-member manifest is the independently supplied immutable reference archive index; no new physical reference reads were performed.","The existing52-source preview remains identical. This review adds exact final config/index/controller relations only.","The original277 external helpers,35 cold metadata files and physical native products remain mandatory actual preflight reads; this source review does not claim their execution."],outputs={"complete-controller-roundtrips.json":pin(read(out/"complete-controller-roundtrips.json"))})
 (out/"report.json").write_bytes(enc(report));print(json.dumps({k:report[k] for k in ("status","files","preview_sources_byte_identical","indexed_sources_and_runtime_config","controller_complete_inverse_stages","literal_source_population")}),flush=True)
if __name__=="__main__":main()
