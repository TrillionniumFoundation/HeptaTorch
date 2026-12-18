#!/usr/bin/env python3
"""Prepare an independent six-file future35 cold-source metadata draft; never execute observers."""
import argparse,ast,base64,copy,gzip,hashlib,json,sys
from pathlib import Path
AUDIT={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("pure metadata preparation cannot start a child")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("pure metadata preparation cannot use a network")
 if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("pure metadata preparation cannot load Torch")
sys.addaudithook(audit)
PREFIX="tools/current_runtime/successor_admission/"
CONSUMERS=("tests/current_runtime_f64_fixtures.py","tests/public_f64_logical/run736.py","tests/public_f64_logical/qualify736.py","tests/current_runtime_public_f64_logical192.py")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,wanted=None):
 path=Path(path);need(path.is_file() and not path.is_symlink(),"ordinary whole input");a=path.stat();raw=path.read_bytes();b=path.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable source")
 if wanted is not None:need(pin(raw)==wanted,"complete source input pin "+str(path))
 return raw
def constants(raw):
 out={}
 for node in ast.parse(raw).body:
  if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
   try:out[node.targets[0].id]=ast.literal_eval(node.value)
   except (ValueError,TypeError):pass
 return out
def definitions(text):
 rows=[]
 def visit(nodes,prefix=""):
  for node in nodes:
   if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
    name=prefix+node.name;rows.append({"name":name,"kind":type(node).__name__,"pin":pin(ast.get_source_segment(text,node).encode())});visit(node.body,name+".")
   elif isinstance(node,(ast.If,ast.Try,ast.For,ast.While,ast.With)):
    visit(node.body,prefix)
    for attr in ("orelse","finalbody"):
     visit(getattr(node,attr,[]),prefix)
    for handler in getattr(node,"handlers",[]):visit(handler.body,prefix)
 visit(ast.parse(text).body);return rows
def restore(raw,row):
 need(pin(raw)["sha256"]==row["derived_sha256"],"whole ledger current file")
 current=raw;stages=[]
 for stage in reversed(row["stages"]):
  need(pin(current)["sha256"]==stage["derived_sha256"],"whole stage derived")
  for edit in reversed(stage["replacements"]):
   before,after=edit["before"].encode(),edit["after"].encode()
   need(edit["count"]==1 and current.count(after)==1,"one full inverse anchor")
   current=current.replace(after,before,1)
  need(pin(current)["sha256"]==stage["original_sha256"],"whole stage inverse")
  stages.append({"original_sha256":stage["original_sha256"],"derived_sha256":stage["derived_sha256"],"replacements":len(stage["replacements"])})
 original=current;need(pin(original)["sha256"]==row["original_sha256"],"whole original")
 for stage in row["stages"]:
  need(pin(current)["sha256"]==stage["original_sha256"],"whole forward parent")
  for edit in stage["replacements"]:
   before,after=edit["before"].encode(),edit["after"].encode();need(current.count(before)==edit["count"]==1,"one full forward anchor");current=current.replace(before,after,1)
  need(pin(current)["sha256"]==stage["derived_sha256"],"whole forward stage")
 need(current==raw,"entire forward roundtrip")
 return original,stages
def edit(text,before,after):
 need(text.count(before)==1 and before!=after,"one unique exact edit")
 result=text.replace(before,after,1);need(result.count(after)==1,"one unique new inverse anchor")
 return result,{"before":before,"after":after,"count":1}
def prepare(a):
 a.out.mkdir(parents=True,exist_ok=False)
 base_raw=read(a.base,{"bytes":19628991,"sha256":"b12cfa39d31b8f7d15c6ae023b975f93a3217b6c33a0f14f5558912b6a13fd6a"})
 base=json.loads(base_raw);need(set(base)=={"candidate","complete_preparation_report","files","pins","predecessor","schema"},"entire original package shape")
 files={name:base64.b64decode(raw,validate=True) for name,raw in base["files"].items()};need(len(files)==len(base["pins"])==188 and set(files)==set(base["pins"]),"entire188 census")
 for name,body in files.items():need(pin(body)==base["pins"][name],"all complete source bytes "+name)
 registry_raw=read(a.registry);need(pin(registry_raw)["sha256"]=="a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78","original input registry")
 registry=json.loads(registry_raw)["original_files"].copy();need(len(registry)==205,"original205 population")
 additional=constants(files[PREFIX+"runtime.py"])["ADDITIONAL_ORIGINAL_INPUTS"];need(set(registry).isdisjoint(additional),"one extra original source")
 registry.update(additional);need(len(registry)==206,"whole original206 registry")
 cold_report_raw=read(a.cold_report,{"bytes":8544,"sha256":"5614fa5aeea86ac8bb9f44db9154e19d4f3a7a6714a880fc02d054c7df48acdf"})
 census_raw=read(a.census,{"bytes":75523,"sha256":"970e870e6bd13e73cba363c349563487e8c14dd1f98c7f9666640e966a56d555"});census=json.loads(census_raw)
 builds=census["builds"];need(set(builds)=={"native-first","native-second"},"both actual complete physical sets")
 for row in builds.values():need(row["shared_count"]==39 and row["build_local_count"]==95 and row["unique_physical_inputs"]==len(row["files"])==134,"actual physical134 =39+95")
 shared=set(builds["native-first"]["files"])&set(builds["native-second"]["files"]);need(len(shared)==39,"actual complete set intersection")
 need(len(set(builds["native-first"]["files"])|set(builds["native-second"]["files"]))==229,"actual build union229 plus10 review inputs")
 for path in shared:need(builds["native-first"]["files"][path]==builds["native-second"]["files"][path],"shared actual bytes/modes")
 actual_repo="/data/heptatorch-audit-cold3398-source-r153-v3/repository/"
 for name,sha in (("tools/current_runtime/qualification.py","d1e2027a9e0d24594cb1d86f02e99198798943c2ccf0eb1d9c098cae522571d9"),("tools/current_runtime/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")):
  need(pin(files[name])["sha256"]==sha and builds["native-first"]["files"][actual_repo+name]["sha256"]==sha,"actual complete current source identity "+name)
 manifest_paths=[p for p in shared if p.endswith("/partition/manifest.json")];need(len(manifest_paths)==1 and builds["native-first"]["files"][manifest_paths[0]]["sha256"]=="683c91fbe89df0f50d072065e098f240ccf95031ebbfbeed34c49e927aaca6a0","actual full cold manifest, not partition proof")
 ledger=json.loads(files[PREFIX+"derivations.json"]);need(len(ledger["files"])==52 and set(ledger["files"])<=set(registry),"all52 original inverse chains")
 parent_originals={};parent_proofs={}
 for name,row in ledger["files"].items():
  original,stages=restore(files[name],row);need(pin(original)["sha256"]==registry[name],"parent original whole source registry");parent_originals[name]=original;parent_proofs[name]=stages
 need(pin(parent_originals["tools/current_runtime/build.py"])["sha256"]=="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d","complete original bridge builder premise")
 previous_config=json.loads(files[PREFIX+"run-config.json"]);need(set(CONSUMERS).isdisjoint(previous_config["helper_inputs"]),"consumer sources have no direct helper-pins to update")
 updates=copy.deepcopy(files);staged={}
 for name in CONSUMERS:
  before=files[name];text=before.decode();edits=[]
  pairs=[]
  if name==CONSUMERS[0]:
   pairs=[
    ("CURRENT_SHARED_ADMISSION = '124902dbf149160d4b815908f7c46e56f5f7d1241cdbafb32fbacb4bfc64d49d'","CURRENT_SHARED_ADMISSION = 'd1e2027a9e0d24594cb1d86f02e99198798943c2ccf0eb1d9c098cae522571d9'"),
    ("CURRENT_PARTITION = 'bdcb9ead97799274133cc422262e206bfe624fbc20e4c398414df5dda39a3654'","CURRENT_PARTITION = '683c91fbe89df0f50d072065e098f240ccf95031ebbfbeed34c49e927aaca6a0'"),
    ("            inputs.bind(repository / 'tools/current_runtime/build.py', bridge.BUILDER)","            current_builder_path = repository / 'tools/current_runtime/build.py'\n            current_builder_raw = inputs.bind(current_builder_path)\n            original_builder, current_builder_inverse = current_admission.restore_observer(\n                'tools/current_runtime/build.py', current_builder_raw, inputs.bind)\n            require(sha(original_builder) == bridge.BUILDER\n                    and current_builder_inverse['whole_file_inverse_exact'] is True,\n                    'the entire current builder restores the unchanged original bridge source premise')\n            self.current_builder_sha256 = sha(current_builder_raw)\n            self.current_builder_source_inverse = current_builder_inverse"),
    ("                current_source_manifest_sha256=CURRENT_PARTITION,","                current_source_manifest_sha256=CURRENT_PARTITION,\n                current_builder_sha256=self.current_builder_sha256,\n                original_builder_sha256=bridge.BUILDER,\n                current_builder_source_inverse=self.current_builder_source_inverse,"),
    ("            require(len(physical) == 129 and built['functions'] == 3398","            require(len(physical) == 134 and built['functions'] == 3398"),
    ("                    'all129 current physical inputs,29 fresh compilers and1 linker')","                    'all134 current physical inputs,29 fresh compilers and1 linker')"),
    ("                build_sha256=report_sha, functions=3398, units=29, physical_inputs=129, files=physical,","                build_sha256=report_sha, functions=3398, units=29, physical_inputs=134, files=physical,"),
    ("                shared_admission_sha256=CURRENT_SHARED_ADMISSION, builder_sha256=bridge.BUILDER,","                shared_admission_sha256=CURRENT_SHARED_ADMISSION, builder_sha256=self.current_builder_sha256,\n                original_builder_sha256=bridge.BUILDER,\n                current_builder_source_inverse=self.current_builder_source_inverse,\n                actual_portable_builder_sha256=built['linker_image16_derivation']['derived_sha256'],\n                actual_portable_builder_derivation=built['linker_image16_derivation'],"),
   ]
  elif name==CONSUMERS[1]:
   pairs=[
    ("    inputs.bind(ROOT / 'tools/current_runtime/build.py', BUILDER_SHA)","    current_admission.historical_bind(inputs.bind)(ROOT / 'tools/current_runtime/build.py', BUILDER_SHA)"),
    ("    require(len(cold_inputs.records) == 129, 'all 129 physical cold-build inputs are required')","    require(len(cold_inputs.records) == 134, 'all 134 physical cold-build inputs are required')"),
   ]
  elif name==CONSUMERS[2]:
   pairs=[
    ("    require(result['cold_admission_inputs'] == cold_inputs and len(result['cold_admission_inputs']) == 129","    require(result['cold_admission_inputs'] == cold_inputs and len(result['cold_admission_inputs']) == 134"),
    ("            'native observer omitted one of the 129 physical cold-admission inputs')","            'native observer omitted one of the 134 physical cold-admission inputs')"),
   ]
  else:pairs=[("                and report['cold_admission_inputs'] == cold_inputs and len(cold_inputs) == 129,","                and report['cold_admission_inputs'] == cold_inputs and len(cold_inputs) == 134,")]
  for old,new in pairs:text,row=edit(text,old,new);edits.append(row)
  after=text.encode();ast.parse(after);old_defs=definitions(before.decode());new_defs=definitions(text)
  need([(r["name"],r["kind"]) for r in old_defs]==[(r["name"],r["kind"]) for r in new_defs],"entire definition order preserved "+name)
  changed=[{"name":x["name"],"before":x["pin"],"after":y["pin"]} for x,y in zip(old_defs,new_defs,strict=True) if x["pin"]!=y["pin"]]
  unchanged={x["name"]:x["pin"] for x,y in zip(old_defs,new_defs,strict=True) if x["pin"]==y["pin"]}
  stage={"schema":"heptatorch.future35-whole-source-cold-metadata.r155.v1","original_sha256":pin(before)["sha256"],"derived_sha256":pin(after)["sha256"],"replacements":edits,"complete_before_source":before.decode(),"complete_after_source":text,"changed_definitions":changed,"unchanged_definition_sha256":unchanged,"whole_file_inverse_exact":True,"actual_complete_cold_census":pin(census_raw),"original_case_or_expected_values_modified":False,"original_runtime_or_reference_request_changed":False,"native_execution_performed":False}
  row=ledger["files"][name];need(row["derived_sha256"]==stage["original_sha256"],"extend exact existing whole chain")
  row["stages"].append(stage);row["derived_sha256"]=stage["derived_sha256"];updates[name]=after;staged[name]=stage
 updates[PREFIX+"derivations.json"]=enc(ledger);config=copy.deepcopy(previous_config);config["derivations_sha256"]=pin(updates[PREFIX+"derivations.json"])["sha256"];updates[PREFIX+"run-config.json"]=enc(config)
 need({k for k in config if config[k]!=previous_config[k]}=={"derivations_sha256"},"config only complete new ledger hash")
 changed_paths=sorted(k for k in files if updates[k]!=files[k]);need(set(changed_paths)==set(CONSUMERS)|{PREFIX+"derivations.json",PREFIX+"run-config.json"},"exactly six files")
 proof_rows=[]
 for name,row in ledger["files"].items():
  original,stages=restore(updates[name],row)
  need(original==parent_originals[name] and pin(original)["sha256"]==registry[name],"all52 original complete bytes unchanged")
  proof_rows.append({"path":name,"original":pin(original),"derived":pin(updates[name]),"stages":stages,"whole_inverse_exact":True,"whole_roundtrip_exact":True,"same_original_as_parent":True})
 for name in files:
  if name not in changed_paths:need(updates[name]==files[name],"all182 other complete files unchanged")
 controls=[]
 for name in CONSUMERS:
  mutant=updates[name]+b"\n# unregistered byte mutation\n"
  try:restore(mutant,ledger["files"][name])
  except ValueError as error:controls.append({"control":"unregistered-consumer-byte","path":name,"rejected":True,"error":str(error)})
  else:raise ValueError("unregistered byte admitted")
 omitted=copy.deepcopy(ledger["files"][CONSUMERS[0]]);omitted["stages"].pop()
 try:restore(updates[CONSUMERS[0]],omitted)
 except ValueError as error:controls.append({"control":"omitted-entire-new-stage","rejected":True,"error":str(error)})
 else:raise ValueError("omitted stage admitted")
 try:need(133==len(builds["native-first"]["files"]),"whole actual physical census requires134")
 except ValueError as error:controls.append({"control":"133-input-cardinality","rejected":True,"error":str(error)})
 else:raise ValueError("133 counter admitted")
 need(AUDIT=={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0} and "torch" not in sys.modules,"strict pure source scope")
 report={"schema":"heptatorch.future35-cold-six-file-source-draft.r155.v1","status":"PASS_EXACT_SOURCE_METADATA_PREPARATION_ONLY","base_package":pin(base_raw),"original_registry":pin(registry_raw),"previous_cold_review":pin(cold_report_raw),"actual_cold_census":pin(census_raw),"complete_files":188,"changed_files":changed_paths,"unchanged_complete_files":182,"original_registry_files":206,"all52_whole_inverse_and_forward_roundtrips":proof_rows,"four_complete_new_stages":staged,"physical_inputs_per_build":134,"physical_shared":39,"physical_build_local":95,"complete_cold_readback_inputs":239,"same_all_original_source_bytes":True,"original_case_or_expected_values_modified":False,"original_observer_or_runtime_executed":False,"Torch_executed":False,"native_executed":False,"current_qualification_source":pin(updates["tools/current_runtime/qualification.py"]),"current_repository_builder_source":pin(updates["tools/current_runtime/build.py"]),"complete_original_builder":pin(parent_originals["tools/current_runtime/build.py"]),"actual_portable_builder_source_sha256":"c77287ea13e98acc8b098697d5578a4df6e75b2d57b2e012aa0989ceaab7bd40","config_changed_keys":["derivations_sha256"],"negative_controls":controls,"audit":AUDIT,"runtime_qualification_transferred":False,"remaining_family_source_dependency":"UNRESOLVED; this draft does not provide or weaken family_source and must not be used to claim complete original35 PASS."}
 final=copy.deepcopy(base);final["schema"]="heptatorch.original35-3398-future-cold-metadata-source-draft.r155.v1";final["candidate"]="/data/heptatorch-original35-8773-future35-cold-metadata-r155-v1/candidate";final["complete_preparation_report"]=report
 for name in changed_paths:final["files"][name]=base64.b64encode(updates[name]).decode();final["pins"][name]=pin(updates[name])
 final_raw=enc(final)
 supplement={"schema":"heptatorch.original35-3398-exact-six-file-cold-metadata-draft.r155.v1","base_package_raw":pin(base_raw),"candidate":final["candidate"],"final_schema":final["schema"],"previous_pins":{n:base["pins"][n] for n in changed_paths},"files":{n:final["files"][n] for n in changed_paths},"pins":{n:final["pins"][n] for n in changed_paths},"complete_preparation_report":report,"final_package_raw":pin(final_raw),"native_or_reference_execution_authorized_by_this_report":False}
 replay=copy.deepcopy(base);replay["schema"]=supplement["final_schema"];replay["candidate"]=supplement["candidate"];replay["complete_preparation_report"]=supplement["complete_preparation_report"]
 for name in changed_paths:replay["files"][name]=supplement["files"][name];replay["pins"][name]=supplement["pins"][name]
 need(enc(replay)==final_raw,"whole final package reconstructed from exact six-file supplement")
 for name in changed_paths:
  path=a.out/"overlay"/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(updates[name])
 outputs={"report.json":enc(report),"all52-complete-inverses.json":enc(proof_rows),"whole-six-file-inverse.json":enc({n:{"before":base["files"][n],"after":final["files"][n],"before_pin":base["pins"][n],"after_pin":final["pins"][n]} for n in changed_paths}),"final-package.json":final_raw,"supplement.json":enc(supplement)}
 for name,body in outputs.items():(a.out/name).write_bytes(body)
 compressed=gzip.compress(outputs["supplement.json"],compresslevel=9,mtime=0);(a.out/"supplement.json.gz").write_bytes(compressed);(a.out/"supplement.json.gz.b64").write_bytes(base64.b64encode(compressed)+b"\n")
 archive=gzip.compress(final_raw,compresslevel=9,mtime=0);(a.out/"final-package.json.gz").write_bytes(archive);(a.out/"final-package.json.gz.b64").write_bytes(base64.b64encode(archive)+b"\n")
 receipts={name:pin(read(a.out/name)) for name in outputs};receipts.update({name:pin(read(a.out/name)) for name in ("supplement.json.gz","supplement.json.gz.b64","final-package.json.gz","final-package.json.gz.b64")})
 need(read(a.base)==base_raw and read(a.census)==census_raw,"all parent inputs unchanged")
 (a.out/"outputs.json").write_bytes(enc(receipts));return report,receipts
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--base",type=Path,required=True);p.add_argument("--registry",type=Path,required=True);p.add_argument("--cold-report",type=Path,required=True);p.add_argument("--census",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated interpreter")
 report,outputs=prepare(a);print(json.dumps({"status":report["status"],"changed_files":report["changed_files"],"outputs":outputs,"audit":AUDIT},sort_keys=True))
if __name__=="__main__":main()
