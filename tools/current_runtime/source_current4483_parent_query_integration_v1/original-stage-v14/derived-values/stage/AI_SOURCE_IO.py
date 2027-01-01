"""Explicit AI SOURCE file-location adapter.
Every content read delegates to the captured original complete reader.
The captured SOURCE reader and original Query populations remain unchanged.
The current SSA controller has exactly three explicit source-identity edits; its
complete original case, VM and mutant callable prefix is byte identical.
"""
import copy,hashlib,json,os,stat,sys,types
from pathlib import Path
RESOURCE={"timeout_seconds":180,"memory_max_bytes":2147483648}
QUERY_PIN={"bytes":173970,"sha256":"661fddda2e3c6781e9f216666a807fe5098dea8959b0ecc60c563ed9c5c0ae9e"}
ORIGINAL_SSA_PIN={"bytes":51758,"sha256":"e4741d685ec559af3b0444942a28c562a7f210c716c1c214ec09b78ebcf051c1"}
SSA_PIN={"bytes":51758,"sha256":"504dd9557f9f5fd7697a32a32ae10058b2bc855c9d852aeb69b97105e3b7ae44"}
QUERY_GROUPS_ROW={"bytes":19167,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-query-source-controls-v1/query-page-cursor-v1/inputs/FP8_QUERY_INTEGRATION.original.py","sha256":"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072"}
QUERY_GROUPS_CALLABLE={"bytes":3935,"sha256":"766531c0e87582fc74ce6567681050365891b5cf544f83a86c7615820e3252f8"}
SEVEN_DIRECTORY="/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core"
SEVEN_FILES={"GETW7_MODEL_REPLAY.py":{"bytes":12345,"path":"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/GETW7_MODEL_REPLAY.py","sha256":"ecdabf57f06005055475fad76184f2a68fe1b248695c1cc02f66fe380f4a15ca"},"GETW7_INPUTS.original.json":{"bytes":18081,"path":"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/GETW7_INPUTS.original.json","sha256":"806f6a901b99796663a99d4752fd673b90cd21ba70e3dc5b14ef7d9e8c5558e0"},"GETW32_EF9B_INDEX.original.json":{"bytes":38888,"path":"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/GETW32_EF9B_INDEX.original.json","sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"},"GETW7_SPEC.json":{"bytes":21468,"path":"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/GETW7_SPEC.json","sha256":"a14072187b59407da189a6c2e7cbd25e18e07888e3a0eb51d34e04067b2bd547"},"GETW7_COMPLETE_OWNER_INVERSE.json.zlib.b64":{"bytes":1488333,"path":"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/GETW7_COMPLETE_OWNER_INVERSE.json.zlib.b64","sha256":"c63eac96c353026272f583f7923e239e2e5e550dbb4cc2157510f63b7983f2dd"}}
READER_PIN={"bytes":620,"sha256":"744b93c21d68ba8da03cfb66b61ed84c0a51971415923ecba715410a0f369bb1"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"entire bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):
 need(type(row)is dict and type(row.get("bytes"))is int and row["bytes"]>=0
  and type(row.get("sha256"))is str and len(row["sha256"])==64
  and all(c in"0123456789abcdef"for c in row["sha256"]),"complete byte identity")
 return {k:row[k]for k in("bytes","sha256")}
def path(value):
 need(isinstance(value,(str,os.PathLike)),"explicit file path")
 text=os.fspath(value);need(type(text)is str,"text path")
 p=Path(text);need(p.is_absolute()and str(p)==text and not text.startswith("//")
  and "\x00"not in text and ".."not in p.parts,"normalized absolute path")
 return p
def row(value):
 need(type(value)is dict and set(value)=={"path","bytes","sha256"},"complete immutable file row")
 return dict(path=str(path(value["path"])),**ident(value))
def pairs(values):
 result={}
 for key,value in values:
  need(key not in result,"unique JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def inside(p,root):return p==root or root in p.parents
def ordinary_directory(p):
 need(not any(v.is_symlink()for v in(p,*p.parents))and p.is_dir(),"actual ordinary directory")
 return p
class AliasIO:
 def __init__(self,strict,settings,settings_row,alias_raw,directory_raw,stage_manifest,stage_manifest_row):
  need(callable(strict),"captured original complete reader");self.strict=strict
  self.settings=copy.deepcopy(settings);self.settings_row=row(settings_row)
  self.stage_manifest=copy.deepcopy(stage_manifest);self.stage_manifest_row=row(stage_manifest_row)
  need(settings["schema"]=="r54.c8fd.ai-source-explicit-io-settings.v1"
   and settings["resource"]==RESOURCE and settings["original_source_reader"]==READER_PIN
   and settings["full_SOURCE_admission"]is None,"explicit original-budget location-only settings")
  need(pin(alias_raw)==ident(settings["read_aliases"])and pin(directory_raw)==ident(settings["directory_aliases"]),
   "whole immutable alias documents")
  self.aliases=parse(alias_raw);self.directory_document=parse(directory_raw)
  need(self.aliases["schema"]==settings["read_alias_schema"]
   and self.directory_document["schema"]==settings["directory_alias_schema"],"exact explicit alias schemas")
  need(self.directory_document["complete_file_aliases"]==settings["read_aliases"]
   and self.directory_document["virtual_inventory_used_instead_of_rglob"]is False
   and self.directory_document["full_SOURCE_admission"]is None,"real directory closure and exact complete file map")
  self.input_root=path(settings["input_root"]);self.stage_root=path(settings["stage_root"])
  self.output_roots=tuple(path(settings[k])for k in("source_output","actual_output"))
  roots=(self.input_root,self.stage_root,*self.output_roots)
  need(len(set(roots))==4 and all(not inside(a,b)for a in roots for b in roots if a!=b),"four independent actual roots")
  self.files={};self.actual_files={};self.current_files={}
  for item in self.aliases["aliases"]:
   need(type(item)is dict and set(item)=={"logical","actual","complete_bytes_equal","evidence"}
    and item["complete_bytes_equal"]is True,"entire explicit byte-equal alias")
   logical,actual=row(item["logical"]),row(item["actual"])
   need(ident(logical)==ident(actual)and actual["path"]==str(self.input_root)+"/logical"+logical["path"],
    "original full logical identity and explicit actual hierarchy")
   need(logical["path"]not in self.files and actual["path"]not in self.actual_files,"one bijective physical alias")
   self.files[logical["path"]]=dict(logical=logical,actual=actual)
   self.actual_files[actual["path"]]=dict(logical=logical,actual=actual)
  need(len(self.files)==settings["input_count"]and sum(x["logical"]["bytes"]for x in self.files.values())==settings["input_bytes"],
   "entire fixed input population")
  self.directories={}
  for item in self.directory_document["directories"]:
   need(set(item)=={"logical","actual"},"explicit directory mapping")
   logical,actual=path(item["logical"]),path(item["actual"])
   need(str(actual)==str(self.input_root)+"/logical"+str(logical)and str(logical)not in self.directories,
    "one actual directory for each unchanged logical directory")
   self.directories[str(logical)]=actual
  need(len(self.directories)==settings["directory_count"],"all complete physical directory locators")
  scopes=self.directory_document["closed_scopes"]
  need(len(scopes)==len(settings["closed_scope_counts"])and len({v["name"]for v in scopes})==len(scopes)
   and {v["name"]:v["expected_count"]for v in scopes}==settings["closed_scope_counts"],"all original closed scopes")
  for scope in scopes:
   need(set(scope)=={"name","logical","actual","expected_count","expected_relative_files","actual_relative_files","all_real_rglob_files_checked"}
    and scope["all_real_rglob_files_checked"]is True,"entire original directory evidence")
   names=scope["expected_relative_files"]
   need(type(names)is list and names==sorted(set(names))and len(names)==scope["expected_count"]
    and names==scope["actual_relative_files"],"whole fixed real member set")
   need(str(self.directory(scope["logical"]))==scope["actual"],"complete physical directory identity")
   expected=sorted(str(path(p).relative_to(path(scope["logical"])))for p in self.files
    if inside(path(p),path(scope["logical"])))
   need(names==expected,"closed scope equals complete corresponding file aliases")
  self.stage_files={}
  need(type(stage_manifest.get("files"))is dict,"complete actual stage manifest")
  for name,identity in stage_manifest["files"].items():
   rel=Path(name);need(type(name)is str and str(rel)==name and not rel.is_absolute()and ".."not in rel.parts,"normalized stage name")
   self.stage_files[str(self.stage_root/rel)]=dict(path=str(self.stage_root/rel),**ident(identity))
  self.stage_files[self.stage_manifest_row["path"]]=self.stage_manifest_row
  need(self.stage_manifest_row["path"]==str(self.stage_root/"CONTROL_MANIFEST.json")
   and self.settings_row["path"]in self.stage_files
   and self.stage_files[self.settings_row["path"]]==self.settings_row,"exact independent new stage")
  self.fixed_documents={r["path"]:row(r)for r in(settings["read_aliases"],settings["directory_aliases"])}
  self.current_declared=[row(r)for r in settings["current_inputs"]]
  need([r["path"]for r in self.current_declared]==sorted({r["path"]for r in self.current_declared})
   and len(self.current_declared)==settings["current_input_count"]
   and sum(r["bytes"]for r in self.current_declared)==settings["current_input_bytes"],
   "complete sorted current input allowlist with exact identities")
  for r in self.current_declared:
   key=r["path"];p=path(key)
   need(key not in self.stage_files and key not in self.fixed_documents
    and not any(inside(p,root)for root in(self.stage_root,*self.output_roots)),
    "current inputs never grant stage or output permissions")
   if key in self.files:
    need(r==self.files[key]["logical"],"entire current/original logical identity agrees")
   elif key in self.actual_files:
    need(r==self.actual_files[key]["actual"],"entire current/original actual identity agrees")
   else:
    need(not inside(p,self.input_root),"no unbound path beneath the original closed input root")
    self.current_files[key]=r
  controls=settings["model_relocation"]
  need(type(controls)is dict and set(controls)=={"relation","binding","postcheck","configuration","binding_inverse","postcheck_inverse"},
   "all complete explicit model migration controls")
  for r in controls.values():need(self.stage_files.get(r["path"])==row(r),"model migration controls belong to exact actual stage")
  model_configuration=parse(self.read(controls["configuration"]["path"],controls["configuration"]))
  need(model_configuration["aliases"]==settings["read_aliases"]
   and model_configuration["current_program"]==ident(controls["postcheck"]),"same complete model input graph and derived controller")
  for name in("origin_custody","copy_custody"):
   r=row(model_configuration[name])
   need(r["path"]not in self.fixed_documents and r["path"]not in self.stage_files
    and r["path"]not in self.files and r["path"]not in self.actual_files,"distinct explicitly declared entity-custody document")
   self.fixed_documents[r["path"]]=r
 def directory(self,value):
  logical=str(path(value));need(logical in self.directories,"declared real input directory "+logical)
  return ordinary_directory(self.directories[logical])
 def location(self,value):
  p=path(value);key=str(p)
  if key in self.files:return dict(self.files[key]["actual"])
  if key in self.actual_files:return dict(self.actual_files[key]["actual"])
  if key in self.stage_files:return dict(self.stage_files[key])
  if key in self.fixed_documents:return dict(self.fixed_documents[key])
  if key in self.current_files:return dict(self.current_files[key])
  need(any(inside(p,root)for root in self.output_roots),"unknown input path is not an owned output "+key)
  return dict(path=key)
 def read(self,value,expected=None):
  selected=self.location(value)
  if expected is not None:
   identity=ident(expected)
   if "bytes"in selected:need(identity==ident(selected),"expected bytes match alias, authority path remains unchanged")
  else:identity=ident(selected)if"bytes"in selected else None
  delegated=expected if expected is not None else selected if"bytes"in selected else None
  result=self.strict(selected["path"],delegated)
  need(type(result)is bytes and(identity is None or pin(result)==identity),"whole original delegated read result")
  return result
 def query_path(self,value):
  p=path(value);key=str(p)
  if key=="/proc/self/cgroup"or inside(p,Path("/sys/fs/cgroup")):return p
  if key in self.directories:return self.directory(p)
  return Path(self.location(p)["path"])
 def scan_directories(self):
  observations=[]
  for scope in self.directory_document["closed_scopes"]:
   root=self.directory(scope["logical"]);observed=[]
   for p in root.rglob("*"):
    need(not p.is_symlink(),"no symbolic directory member")
    mode=p.lstat().st_mode;need(stat.S_ISREG(mode)or stat.S_ISDIR(mode),"ordinary real directory member")
    if stat.S_ISREG(mode):observed.append(p.relative_to(root).as_posix())
   observed.sort()
   need(observed==scope["expected_relative_files"],"actual complete directory membership "+scope["name"])
   observations.append(dict(name=scope["name"],logical=scope["logical"],actual=scope["actual"],
    expected_count=scope["expected_count"],actual_relative_files=observed,real_rglob_executed=True))
  return observations
 def stage_readback(self):
  root=ordinary_directory(self.stage_root);names=[]
  for p in root.rglob("*"):
   need(not p.is_symlink(),"ordinary new execution-stage member")
   mode=p.lstat().st_mode;need(stat.S_ISREG(mode)or stat.S_ISDIR(mode),"regular file or directory in actual stage")
   if stat.S_ISREG(mode):names.append(p.relative_to(root).as_posix())
  expected=sorted(Path(p).relative_to(root).as_posix()for p in self.stage_files)
  need(sorted(names)==expected,"entire new stage closure")
  rows=[]
  for key in sorted(self.stage_files):
   r=self.stage_files[key];need(pin(self.strict(r["path"],r))==ident(r),"whole unchanged new execution control");rows.append(r)
  return rows
 def final_readback(self):
  records=[]
  for key in sorted(self.files):
   item=self.files[key];raw=self.read(key,item["logical"])
   records.append(dict(logical=item["logical"],actual=item["actual"],result=pin(raw)))
  for r in self.fixed_documents.values():need(pin(self.strict(r["path"],r))==ident(r),"unchanged full alias document")
  current_records=[]
  for r in self.current_declared:
   raw=self.read(r["path"],r)
   current_records.append(dict(input=r,actual=self.location(r["path"]),result=pin(raw)))
  stage=self.stage_readback();directories=self.scan_directories()
  return dict(schema="r54.c8fd.ai-source-complete-explicit-io-readback.v1",status="PASS_ALL_BOUND_INPUTS_AND_REAL_DIRECTORIES_ONLY",
   settings=self.settings_row,read_aliases=self.settings["read_aliases"],directory_aliases=self.settings["directory_aliases"],
   complete_file_count=len(records),complete_input_bytes=sum(x["result"]["bytes"]for x in records),
   original_expected_path_authority_preserved=True,original_logical_paths_unchanged=True,
   original_complete_reader_delegated_on_every_content_read=True,no_input_or_result_cache=True,
   records=records,current_records=current_records,current_exact_input_count=len(current_records),
   current_exact_input_bytes=sum(x["result"]["bytes"]for x in current_records),
   additional_exact_path_count=len(self.current_files),no_current_directory_allowance=True,
   closed_scopes=directories,stage_files=stage,resource=RESOURCE,full_SOURCE_admission=None)
 def _model_record_controls(self,original_binding_raw=None):
  spec=self.settings["model_relocation"]
  names={"relation","binding","postcheck","configuration","binding_inverse","postcheck_inverse"}
  need(type(spec)is dict and set(spec)==names,"all six explicit original-model migration controls")
  for r in spec.values():need(self.stage_files.get(r["path"])==row(r),"complete actual model-control stage membership")
  raw={name:self.read(r["path"],r)for name,r in spec.items()}
  def inverse(name,after_name,expected,edits_count):
   v=parse(raw[name]);before=v["before"]["whole_utf8"].encode();after=v["after"]["whole_utf8"].encode()
   need(pin(before)==expected==ident(v["before"])and after==raw[after_name]and pin(after)==ident(v["after"])
    and len(v["edits"])==edits_count,"entire exact original/current model-control inverse")
   forward=before
   for e in v["edits"]:
    a,b=e["before"].encode(),e["after"].encode();need(forward.count(a)==1,"unique complete model-control change");forward=forward.replace(a,b,1)
   need(forward==after,"full model-control forward")
   back=after
   for e in reversed(v["edits"]):
    a,b=e["before"].encode(),e["after"].encode();need(back.count(b)==1,"unique model-control inverse");back=back.replace(b,a,1)
   need(back==before,"full original model-control inverse")
   return before
  original_binding=inverse("binding_inverse","binding",{"bytes":9067,"sha256":"940ab7c98d63b2adf1356c849bdea3a9af4fa372f2d8a1f144f8bc887b328a76"},11)
  original_postcheck=inverse("postcheck_inverse","postcheck",{"bytes":11308,"sha256":"013f4378cda9fb2a6b0f763e3b344908fb5a7d79c74a4b756f2c165d102705f5"},3)
  legacy="/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2"
  need(self.read(legacy+"/MODEL_BINDING_CHECK.py",pin(original_binding))==original_binding
   and self.read(legacy+"/model_records/records/model-validation-v1/CHECK_MODELS.py",pin(original_postcheck))==original_postcheck,
   "both complete original programs preserved at original logical identities")
  if original_binding_raw is not None:need(original_binding_raw==original_binding,"same original SOURCE binding-control bytes")
  modules={}
  for name in("relation","binding"):
   m=types.ModuleType("_explicit_model_record_"+name);m.__file__=spec[name]["path"]
   exec(compile(raw[name],m.__file__,"exec"),m.__dict__);modules[name]=m
  return spec,raw,modules,original_binding,original_postcheck
 def verify_original_archive_stdout(self,value):
  legacy="/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/model_records"
  verifier=self.location(legacy+"/VERIFY.py");handoff=self.location(legacy+"/HANDOFF.json")
  need(ident(verifier)=={"bytes":7567,"sha256":"e9b6b1affad943066c7591d2f656da8a6e0656a4a5152d0d2ed8f2750350830d"},
   "entire original archive verifier identity")
  self.read(verifier["path"],verifier);h=parse(self.read(handoff["path"],handoff))
  expected_summary=dict(status="PASS_SMALL_ORIGINAL_RECORD_ARCHIVE_ONLY",files=70,
   original_record_files=h["original_record_files"],
   model_counts=dict(original_cases=4,original_repeat_steps=8,negative_controls=130,helper_mutations=4,rollback_states=32,rollback_mutations=6),
   getter7_controls=1302,getter7_mutations=8,source_gate_executed=False,model_executed=False,
   compiler_executed=False,native_executed=False,large_proofs_in_this_archive=False)
  stdout_path=self.output_roots[0]/"ORIGINAL_RECORD_ARCHIVE_VERIFIER.stdout.log"
  stdout_raw=self.read(stdout_path)
  need(stdout_raw==(json.dumps(expected_summary,sort_keys=True)+"\n").encode(),
   "complete exact original archive stdout, including every byte and newline")
  expected=dict(verifier=verifier,archive_handoff=handoff,stdout=dict(path=str(stdout_path),**pin(stdout_raw)),
   complete_summary=expected_summary,original_call_count=1,original_exit_code=0,
   full_stdout_captured_without_content_change=True,original_verifier_bytes_unchanged=True)
  need(type(value)is dict and set(value)==set(expected)
   and json.dumps(value,sort_keys=True,allow_nan=False)==json.dumps(expected,sort_keys=True,allow_nan=False),
   "all exact archive stdout fields bound without unknown lines or bool integer substitution")
  return expected
 def verify_model_records(self,original_binding_raw,contract,archive,candidate,context,out,read,put,parse,enc):
  spec,raw,modules,original_binding,original_postcheck=self._model_record_controls(original_binding_raw)
  configuration=parse(raw["configuration"])
  need(configuration["aliases"]==self.settings["read_aliases"],"same complete1046 input graph for original model records")
  migration=dict(module=modules["relation"],program=raw["postcheck"],configuration=spec["configuration"],
   logical_archive=str(path(archive)),actual_archive=str(self.directory(archive)),cwd=str(self.stage_root))
  result=modules["binding"].verify(contract,archive,candidate,context,out,read,put,parse,enc,migration)
  need(result["unchanged_readonly_postcheck"]==pin(original_postcheck)
   and result["actual_readonly_postcheck"]==pin(raw["postcheck"])
   and result["original_strict_inplace_gate_executed_on_AI"]is False,
   "original archived controller and actual migrated controller remain distinct")
  self.verify_original_archive_stdout(result["original_record_archive_verification"])
  result["explicit_model_record_controls"]=copy.deepcopy(spec)
  return result
 def verify_model_record_result(self,binding):
  spec,raw,modules,original_binding,original_postcheck=self._model_record_controls()
  need(binding["explicit_model_record_controls"]==spec
   and binding["unchanged_readonly_postcheck"]==pin(original_postcheck)
   and binding["actual_readonly_postcheck"]==pin(raw["postcheck"])
   and binding["readonly_execution_kind"]=="EXPLICIT_VERIFIED_CROSS_HOST_ENTITY_RELATION"
   and binding["original_strict_inplace_gate_executed_on_AI"]is False,"complete explicit migration qualification boundary")
  archive=self.verify_original_archive_stdout(binding["original_record_archive_verification"])
  relation=modules["relation"].Relocation(spec["configuration"])
  relation.verify_program(raw["postcheck"],original_postcheck)
  need(binding["source_entity_custody"]==relation.configuration["origin_custody"]
   and binding["destination_entity_custody"]==relation.configuration["copy_custody"],
   "same actual original and destination entity custody")
  current_raw=self.read(binding["readonly_recheck_report"]["path"],binding["readonly_recheck_report"])
  proof_raw=self.read(binding["actual_original300_entity_proof"]["path"],binding["actual_original300_entity_proof"])
  complete=relation.compare_report(current_raw,relation.previous_raw,proof_raw)
  stored=parse(self.read(binding["complete_original_result_relocation_relation"]["path"],binding["complete_original_result_relocation_relation"]))
  need(stored==complete,"all original report fields and real entity relations independently recomputed")
  actual_root=path(binding["readonly_recheck_report"]["path"]).parent
  need(self.read(actual_root/"CHECK_MODELS.py",pin(raw["postcheck"]))==raw["postcheck"],
   "actual derived postcheck complete code reread")
  inv=parse(self.read(binding["output_locator_inverse"]["path"],binding["output_locator_inverse"]))
  before,after=inv["whole_before_utf8"].encode(),inv["whole_after_utf8"].encode()
  old,new=inv["before_token"].encode(),inv["after_token"].encode()
  need(pin(before)==inv["before"]=={"bytes":861,"sha256":"3d40b859a137010ad2cb5e3c585affcd012c4883fc6f7d43c1f7edd5a1b269e2"}and pin(after)==inv["after"]and before.count(old)==1 and after.count(new)==1
   and before.replace(old,new,1)==after and after.replace(new,old,1)==before
   and parse(after)==dict(parse(before),output=str(actual_root))
   and self.read(actual_root/"INPUTS.json",pin(after))==after,"entire unchanged one-field declaration inverse")
  return dict(controls=spec,complete_result_relation=binding["complete_original_result_relocation_relation"],
   original_record_archive_verification=archive,
   actual_entity_proof=binding["actual_original300_entity_proof"],all300_real_entity_relations_independently_verified=True,
   all276_original_source_entity_predicates_retained=True,all_non_location_original_results_exact=True,
   original_strict_inplace_gate_executed_on_AI=False,model_or_postcheck_reexecuted=False,full_SOURCE_admission=None)
 def seven_directory_plan(self,logical):
  logical=path(logical)
  need(str(logical)==SEVEN_DIRECTORY,"one exact original seven-control logical directory")
  actual=self.directory(logical)
  scopes=[x for x in self.directory_document["closed_scopes"]if x["name"]=="query_core163"]
  need(len(scopes)==1 and scopes[0]["logical"]==str(logical)and scopes[0]["actual"]==str(actual)
   and scopes[0]["expected_count"]==163,"entire original query163 real-directory mapping")
  files={}
  for name,expected in SEVEN_FILES.items():
   need(self.files.get(expected["path"],{}).get("logical")==expected,"exact original seven file alias "+name)
   selected=self.location(expected["path"])
   need(selected["path"]==str(actual/name)and ident(selected)==ident(expected),
    "exact actual seven member at its declared real directory")
   need(pin(self.read(expected["path"],expected))==ident(expected),"complete unchanged original seven file")
   files[name]=dict(logical=expected,actual=selected)
  return dict(schema="r47.ai-source.original-seven-real-directory-plan.v1",
   logical_directory=str(logical),actual_directory=str(actual),closed_scope="query_core163",
   complete_scope_files=163,files=files,original_input_paths_not_rewritten=True,
   original_model_reader_unchanged=True,global_pathlib_modified=False)
 def seven_directory_binding(self,invocation):
  need(type(invocation)is dict and set(invocation)=={"module","callable","directory","output",
   "original_call_count","all_other_arguments_preserved_by_identity","original_function_returned"},
   "complete original query caller-directory invocation")
  need(invocation["module"]==QUERY_GROUPS_ROW and invocation["callable"]==QUERY_GROUPS_CALLABLE
   and type(invocation["original_call_count"])is int and invocation["original_call_count"]==1
   and invocation["all_other_arguments_preserved_by_identity"]is True
   and invocation["original_function_returned"]is True,"one entire unchanged original four-group callable")
  plan=self.seven_directory_plan(invocation["directory"]["logical_directory"])
  need(invocation["directory"]==plan,"complete exact original/actual seven directory plan")
  output=path(invocation["output"])
  need(output==self.output_roots[0]/"query-models"/"original","exact independently owned query output")
  input_path=output/"SEVEN_MODEL_INPUTS.json";inverse_path=output/"SEVEN_MODEL_REQUEST_INVERSE.json"
  model_root=output/"seven-body-model";basis=output/"seven-model-donor"
  oqraw=self.read(SEVEN_FILES["GETW7_INPUTS.original.json"]["path"],SEVEN_FILES["GETW7_INPUTS.original.json"])
  qraw=self.read(input_path);oq=parse(oqraw);q=parse(qraw);expected=copy.deepcopy(oq)
  expected["root"]=str(model_root);expected["basis"]=str(basis)
  for name,filename in(("index","GETW32_EF9B_INDEX.original.json"),("spec","GETW7_SPEC.json")):
   expected[name]=dict(plan["files"][filename]["actual"])
  expected["owner_inverse"]["transport"]=dict(plan["files"]["GETW7_COMPLETE_OWNER_INVERSE.json.zlib.b64"]["actual"])
  need(q==expected,"unchanged original seven declaration except original five permitted locators")
  invraw=self.read(inverse_path);inv=parse(invraw)
  fields=["root","basis","index/path","spec/path","owner_inverse/transport/path"]
  need(type(inv)is dict and set(inv)=={"before","after","whole_before_utf8","whole_after_utf8",
   "changed_locator_fields","all_semantic_values_unchanged"}and inv["before"]==pin(oqraw)
   and inv["after"]==pin(qraw)and inv["whole_before_utf8"].encode()==oqraw
   and inv["whole_after_utf8"].encode()==qraw and inv["changed_locator_fields"]==fields
   and inv["all_semantic_values_unchanged"]is True,"whole original five-locator request inverse")
  restored=copy.deepcopy(q)
  for name in("root","basis"):restored[name]=oq[name]
  for name in("index","spec"):restored[name]["path"]=oq[name]["path"]
  restored["owner_inverse"]["transport"]["path"]=oq["owner_inverse"]["transport"]["path"]
  need(restored==oq,"complete original seven request independently restored")
  actual_model=self.read(model_root/"MODEL.py",ident(SEVEN_FILES["GETW7_MODEL_REPLAY.py"]))
  need(actual_model==self.read(SEVEN_FILES["GETW7_MODEL_REPLAY.py"]["path"],SEVEN_FILES["GETW7_MODEL_REPLAY.py"])
   and self.read(model_root/"INPUTS.json")==qraw,"whole unchanged actually declared seven model and input")
  return dict(schema="r47.ai-source.original-seven-real-directory-binding.v1",
   invocation=copy.deepcopy(invocation),actual_request=dict(path=str(input_path),**pin(qraw)),
   complete_request_inverse=dict(path=str(inverse_path),**pin(invraw)),
   actual_model=dict(path=str(model_root/"MODEL.py"),**pin(actual_model)),
   all_original_five_locator_inverse_fields_checked=True,original_model_and_reader_bytes_unchanged=True,
   actual_paths_resolve_to_declared_real_files=True,actual_stat_values_not_replaced=True,
   unknown_input_paths_rejected=True,whole_original_models_reexecuted_by_adapter=False,
   full_SOURCE_admission=None)
 def matching_source_lineage(self):
  controller=self.settings["original_query"];raw=self.read(controller["path"],controller)
  need(pin(raw)==QUERY_PIN,"whole unified Query endpoint controller")
  Q=types.ModuleType("_unified_exact_query_endpoint_io");Q.__file__=controller["path"]
  exec(compile(raw,Q.__file__,"exec"),Q.__dict__)
  endpoint=self.settings["current_endpoint"]
  source_row=endpoint["source_index"];source=parse(self.read(source_row["path"],source_row))
  groups={g:{}for g,count in Q.GROUPS}
  for g,count in Q.GROUPS:
   need(len(source[g])==count,"all complete current source roles in Query IO")
   for name,r in source[g].items():groups[g][name]=self.read(r["path"],r)
  index,origin,mapping,members=Q.endpoint(endpoint,groups,self.read)
  numeric_endpoint=dict(source_index=mapping["original_source_index"],original_index=mapping["original_origin_index"],member_path_map=mapping["original_member_map"])
  prior=parse(self.read(numeric_endpoint["source_index"]["path"],numeric_endpoint["source_index"]))
  original_endpoint={key:Q.PRIOR_ENDPOINT_K[key]for key in("source_index","original_index","member_path_map")}
  original=parse(self.read(original_endpoint["source_index"]["path"],original_endpoint["source_index"]))
  runtime="tools/current_runtime/source/runtime.hepta"
  before=prior["source82"][runtime];after=index["source82"][runtime]
  old=self.read(before["path"],before);now=self.read(after["path"],after)
  need(old==now==groups["source82"][runtime]and ident(before)==ident(after)==Q.K["runtime_after"],
   "entire numeric/current model HIA runtime bytes equal")
  need(index==source and len(members)==110 and mapping["unchanged_members"]==109 and mapping["changed_members"]==1,
   "complete unified Query lineage independently rechecked before original model derivation")
  return dict(schema="r54.unified.query-io-source-lineage.v1",
   original_endpoint=original_endpoint,original_runtime=original["source82"][runtime],
   numeric_endpoint=numeric_endpoint,numeric_runtime=before,current_endpoint=endpoint,current_runtime=after,
   whole_runtime=pin(now),whole_query_controller=controller,complete_original_numeric_and_current110_read=True,
   unchanged_members=109,changed_members=1,complete_unified_derivation=mapping["whole_derivation"],
   whole_source110_producer=Q.UNIFIED_BINDING["whole_source110_producer"],
   numeric_HIA82_byte_equal=True,source_only=True,full_SOURCE_admission=None,model_executed=False,native_executed=False)
 def verify_query_controller_derivation(self):
  spec=self.settings["query_controller_relation"]
  need(set(spec)=={"original_model","whole_inverse","original_callable_prefix"},
   "complete explicit original/current SSA identity relation")
  original=self.read(spec["original_model"]["path"],spec["original_model"])
  current=self.read(self.settings["original_ssa"]["path"],self.settings["original_ssa"])
  v=parse(self.read(spec["whole_inverse"]["path"],spec["whole_inverse"]))
  matching=self.matching_source_lineage()
  need(v["schema"]=="r54.c8fd.current67-main-exact-source-identity-derivation.v1"
   and v["source_endpoint"]==matching["current_endpoint"]and matching["current_endpoint"]==self.settings["current_endpoint"]
   and v["current_runtime"]==matching["current_runtime"]
   and v["previous_source_endpoint"]==matching["original_endpoint"]and v["previous_current_runtime"]==matching["original_runtime"]
   and original==v["before"]["whole_utf8"].encode()and pin(original)==ORIGINAL_SSA_PIN==ident(v["before"])
   and current==v["after"]["whole_utf8"].encode()and pin(current)==SSA_PIN==ident(v["after"]),
   "both whole original/current SSA bodies and exact source endpoint")
  prefix={"bytes":38652,"sha256":"f496be158c18d81a2a1260c31d2746f4988153828f4c601b082d651c98e2ef60"}
  need(spec["original_callable_prefix"]==v["original38652_callable_prefix"]==prefix
   and original[:38652]==current[:38652]and pin(original[:38652])==prefix,
   "all original complete case, VM and mutant callables remain byte identical")
  expected=[
   (41528,'require(len(definitions) == 4461, "full runtime population changed")',
          'require(len(definitions) == 4470, "full runtime population changed")'),
   (41605,'require(parsed["blocks"] == 44269 and parsed["instructions"] == 211637, "runtime shape")',
          'require(parsed["blocks"] == 44356 and parsed["instructions"] == 211317, "runtime shape")'),
   (43807,'require(len(closure) == 390, "original static callee closure changed")',
          'require(len(closure) == 395, "original static callee closure changed")')]
  need(len(v["edits"])==3,"exactly three declared source-identity substitutions")
  forward=original
  for e,(at,a,b)in zip(v["edits"],expected):
   a,b=a.encode(),b.encode()
   need(e["offset"]==at and e["before_utf8"].encode()==a and e["after_utf8"].encode()==b
    and forward[at:at+len(a)]==a and pin(forward)==e["whole_before"],
    "exact fixed source-identity edit and complete before bytes")
   forward=forward[:at]+b+forward[at+len(a):]
   need(pin(forward)==e["whole_after"],"complete source-identity edit after bytes")
  need(forward==current,"whole derived SSA controller")
  for at,a,b in reversed(expected):
   a,b=a.encode(),b.encode();need(forward[at:at+len(b)]==b,"whole inverse source identity")
   forward=forward[:at]+a+forward[at+len(b):]
  need(forward==original and v["all_verifier_callables_original"]is False
   and v["complete_original_case_VM_and_mutant_callables_unchanged"]is True
   and v["all_original_main_predicates_except_three_exact_source_identity_assertions_unchanged"]is True,
   "complete original SSA restored and explicit derived main scope")
  return dict(original_model=spec["original_model"],current_model=self.settings["original_ssa"],
   whole_inverse=spec["whole_inverse"],source_identity_edits=3,original_callable_prefix=prefix,
   complete_forward_inverse=True,all_verifier_callables_original=False,
   original_case_VM_and_mutant_callables_unchanged=True,matching_source_lineage=matching,full_SOURCE_admission=None)
 def query_scope(self,module,raw,query_row):return QueryScope(self,module,raw,query_row)
 def verify_query_record(self,record,model_request_row):
  need(record["schema"]=="r54.c8fd.ai-source-explicit-query-ssa-io.v1"and record["status"]=="PASS_COMPLETE_CURRENT_QUERY_SSA_IO_AND_ORIGINAL_POPULATIONS_ONLY",
   "complete actual Query IO binding report")
  relation=self.verify_query_controller_derivation()
  need(record["source_identity_derivation"]==relation,"complete actual current SSA derivation retained")
  q=parse(self.read(model_request_row["path"],model_request_row))
  initial=[q[name]for name in("controller","builder","runtime","before","after","derivation","read_chain")]
  for fixture in q["fixtures"]:initial.extend((fixture,fixture["census"]))
  need(len(initial)==11,"all original SSA bound inputs")
  final=[model_request_row,*initial];expected=[]
  for item in initial:
   expected.append(dict(path=item["path"],expected=item,actual=self.location(item["path"]),result=ident(item),
    original_read_exact_returned=True,strict_reader_returned=True,whole_results_equal=True))
  for item in final:
   expected.append(dict(path=item["path"],expected=ident(item),actual=self.location(item["path"]),result=ident(item),
    original_read_exact_returned=True,strict_reader_returned=True,whole_results_equal=True))
  need(record["read_exact_calls"]==expected and len(expected)==23,"all11 original initial and all12 final model file reads")
  seven=record["original_seven_directory_binding"]
  need(self.seven_directory_binding(seven["invocation"])==seven,
   "complete original seven caller-directory binding independently recomputed")
  need(record["query"]==self.settings["original_query"]and record["ssa"]==self.settings["original_ssa"]
   and record["request"]==model_request_row and record["actual_original_main_exit_code"]==0
   and record["source_bytes_unchanged"]is True and record["all_original_global_bindings_restored"]is True
   and record["global_pathlib_modified"]is False and record["model_algorithm_modified"]is False,
   "exact explicit nested file locations and original actual main invocation")
  for item in expected:need(pin(self.read(item["path"],item["expected"]))==item["result"],"every recorded SSA input wholly reread")
  return dict(all23_original_model_reads_checked=True,all_original_algorithms_and_globals_restored=True,
   query=self.settings["original_query"],ssa=self.settings["original_ssa"],model_request=model_request_row,
   source_identity_derivation=relation)
class QueryScope:
 def __init__(self,io,module,raw,query_row):
  self.io=io;self.module=module;self.raw=raw;self.query=row(query_row);self.opened=False;self.closed=False
  self.model=None;self.calls=[];self.request=None;self.exit_code=None;self.saved_model=None
  self.groups_module=None;self.saved_groups=None;self.installed_groups=None;self.groups_invocation=None
  need(pin(raw)==QUERY_PIN==ident(self.query)and self.query==io.settings["original_query"]
   and module.__file__==self.query["path"]and module.Path is Path,"actual original Query module and Path binding")
  self.derivation=io.verify_query_controller_derivation()
  self.saved_path=module.Path;self.saved_loader=module.module
 def __enter__(self):
  need(not self.opened and not self.closed,"one explicit Query path scope");self.opened=True
  self.installed_path=self.io.query_path;self.module.Path=self.installed_path
  def loader(name,raw,logical):
   is_ssa=str(logical)==self.io.settings["original_ssa"]["path"]
   is_groups=str(logical)==QUERY_GROUPS_ROW["path"]
   if is_groups:
    need(name=="_page_cursor_original_query_groups"and pin(raw)==ident(QUERY_GROUPS_ROW)
     and self.groups_module is None and raw.count(b"def replay_query_groups(")==1
     and pin(raw[raw.index(b"def replay_query_groups("):])==QUERY_GROUPS_CALLABLE,
     "one complete original19167 module and entire3935 callable")
   if is_ssa:
    need(name=="_page_cursor_same_source_complete_ssa"and pin(raw)==SSA_PIN
     and self.model is None,"exact one unchanged whole SSA source before definition loading")
   result=self.saved_loader(name,raw,logical)
   if is_groups:
    self.groups_module=result;self.saved_groups=result.replay_query_groups
    need(result.__file__==QUERY_GROUPS_ROW["path"]and type(self.saved_groups)is types.FunctionType,
     "actual original complete query callable just loaded")
    def groups(C,context,J,fixed,here,out,read,put,packed,mark):
     need(self.groups_invocation is None and result.replay_query_groups is self.installed_groups,
      "one explicitly mapped original query invocation")
     plan=self.io.seven_directory_plan(here)
     scope=next(x for x in self.io.directory_document["closed_scopes"]if x["name"]=="query_core163")
     need(type(fixed)is dict and set(fixed)==set(scope["expected_relative_files"])and len(fixed)==163,
      "entire unchanged original query fixed population")
     for name,expected in SEVEN_FILES.items():
      need(pin(fixed[name])==ident(expected),"original seven fixed bytes unchanged "+name)
     original_seven=context["G"].replay7
     invocation=dict(module=QUERY_GROUPS_ROW,callable=QUERY_GROUPS_CALLABLE,directory=plan,output=str(path(out)),
      original_call_count=1,all_other_arguments_preserved_by_identity=True,original_function_returned=False)
     self.groups_invocation=invocation
     value=self.saved_groups(C,context,J,fixed,Path(plan["actual_directory"]),out,read,put,packed,mark)
     need(context["G"].replay7 is original_seven and result.replay_query_groups is self.installed_groups,
      "original G replay7 and scoped full-query binding remain unchanged")
     invocation["original_function_returned"]=True
     return value
    self.installed_groups=groups;result.replay_query_groups=groups
   if is_ssa:
    need(result.Path is Path,"original whole SSA Path binding")
    self.model=result;self.saved_model=(result.Path,result.read_exact,result.main)
    result.Path=self.io.query_path;original_read=result.read_exact;original_main=result.main
    def exact(value,expected):
     strict=self.io.read(value,expected);original=original_read(value,expected)
     need(original==strict,"entire original SSA read equals original strict SOURCE reader")
     self.calls.append(dict(path=str(path(value)),expected=copy.deepcopy(expected),actual=self.io.location(value),
      result=pin(original),original_read_exact_returned=True,strict_reader_returned=True,whole_results_equal=True))
     return original
    def main():
     need(len(sys.argv)==5 and sys.argv[0]==self.io.settings["original_ssa"]["path"]
      and sys.argv[1]=="--request"and sys.argv[3]=="--request-sha256","whole actual original SSA invocation")
     b=self.io.read(sys.argv[2]);self.request=dict(path=sys.argv[2],**pin(b))
     need(self.request["sha256"]==sys.argv[4],"complete generated actual SSA request")
     code=original_main();self.exit_code=code;return code
    self.installed_model=(result.Path,exact,main);result.read_exact=exact;result.main=main
   return result
  self.loader=loader;self.module.module=loader;return self
 def __exit__(self,kind,error,tb):
  valid=False
  try:
   valid=getattr(self.module,"module",None)is self.loader and getattr(self.module,"Path",None)is self.installed_path
   if self.model is not None:
    valid=valid and tuple(getattr(self.model,n,None)for n in("Path","read_exact","main"))==self.installed_model
   if self.groups_module is not None:
    valid=valid and getattr(self.groups_module,"replay_query_groups",None)is self.installed_groups
  finally:
   if self.model is not None:self.model.Path,self.model.read_exact,self.model.main=self.saved_model
   if self.groups_module is not None:self.groups_module.replay_query_groups=self.saved_groups
   self.module.Path=self.saved_path;self.module.module=self.saved_loader;self.closed=True
  need(valid,"all explicit Query and SSA IO bindings remained installed until restoration")
  return False
 def report(self):
  need(self.closed and self.model is not None and self.request is not None and self.exit_code==0
   and self.groups_module is not None and self.groups_invocation is not None
   and self.groups_module.replay_query_groups is self.saved_groups,
   "whole original SSA main completed before IO proof")
  need(self.module.Path is self.saved_path and self.module.module is self.saved_loader
   and(self.model.Path,self.model.read_exact,self.model.main)==self.saved_model,"all exact original bindings restored")
  value=dict(schema="r54.c8fd.ai-source-explicit-query-ssa-io.v1",status="PASS_COMPLETE_CURRENT_QUERY_SSA_IO_AND_ORIGINAL_POPULATIONS_ONLY",
   query=self.query,ssa=self.io.settings["original_ssa"],request=self.request,read_exact_calls=self.calls,
   source_identity_derivation=self.derivation,
   actual_original_main_exit_code=self.exit_code,source_bytes_unchanged=True,all_original_global_bindings_restored=True,
   original_seven_directory_binding=self.io.seven_directory_binding(self.groups_invocation),
   global_pathlib_modified=False,model_algorithm_modified=False,full_SOURCE_admission=None)
  self.io.verify_query_record(value,self.request);return value
def load(strict,settings_raw,settings_row,stage_manifest,stage_manifest_row):
 settings=parse(settings_raw)
 need(settings["input_count"]==1046 and settings["input_bytes"]==249582537 and settings["directory_count"]==169
  and len(settings["closed_scope_counts"])==10,"entire fixed current SOURCE input graph")
 aliases=strict(settings["read_aliases"]["path"],settings["read_aliases"])
 directories=strict(settings["directory_aliases"]["path"],settings["directory_aliases"])
 io=AliasIO(strict,settings,settings_row,aliases,directories,stage_manifest,stage_manifest_row)
 io.stage_readback();io.scan_directories()
 for r in io.current_declared:need(pin(io.read(r["path"],r))==ident(r),"whole initial current input read")
 return io

QUERY_PIN={'bytes': 350582, 'sha256': '6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706'}
SSA_PIN={'bytes': 51758, 'sha256': '28ff54273ffb0c0e72bd6ff859bbf08c7bf163fbbecee08b6882cc2af0b393b0'}
QUERY_GROUPS_ROW={'bytes': 19167, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-query-controls-v1/query-page-cursor-v1/inputs/FP8_QUERY_INTEGRATION.original.py', 'sha256': 'd86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072'}
CI147_INPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-inputs-v14'
CI147_PRIOR_IO_ROW={'path': '/heptatorch/current110-source147-inputs-v1/PRIOR_AI_SOURCE_IO.py', 'bytes': 44871, 'sha256': '2255e20c36234da6e90d74dc073c2ea2848b1213c6cd591c8679374c29a199c1'}
CI147_PRIOR_IO_SETTINGS_ROW={'path': '/heptatorch/current110-source147-inputs-v1/PRIOR_IO_BINDINGS.json', 'bytes': 367108, 'sha256': 'ea741629a33ecd1f9621f90c771a82ed3c67e589b251f91e33742b00767d9371'}
# Explicit current147 adapter. Every original44871-byte input reader is retained above.
CI147_OriginalAliasIO=AliasIO

class AliasIO(CI147_OriginalAliasIO):
 def __init__(self,strict,settings,settings_row,alias_raw,directory_raw,stage_manifest,stage_manifest_row):
  super().__init__(strict,settings,settings_row,alias_raw,directory_raw,stage_manifest,stage_manifest_row)
  binding=row(settings["current_location_aliases"])
  need(binding["path"]==str(Path(CI147_INPUT_ROOT)/"CURRENT_LOCATION_ALIASES.json"),"one fixed complete current147 alias document")
  raw=strict(binding["path"],binding);need(pin(raw)==ident(binding),"whole current147 location declaration")
  document=parse(raw)
  need(set(document)=={"schema","input_root","aliases","all_original1192_rows_retained","full_SOURCE_admission"}
   and document["schema"]=="heptatorch.current110.source147.explicit-current-file-aliases.v1"
   and document["input_root"]==CI147_INPUT_ROOT and document["all_original1192_rows_retained"]is True
   and document["full_SOURCE_admission"]is None,"exact additional fixed-file declaration without directory authority")
  need(type(document["aliases"])is list and len(document["aliases"])>0,"complete nonempty fixed alias population")
  names=set();actuals=set();records=[]
  for item in document["aliases"]:
   need(type(item)is dict and set(item)=={"logical","actual","whole_bytes_equal"} and item["whole_bytes_equal"]is True,"one exact complete byte alias")
   logical,actual=row(item["logical"]),row(item["actual"]);key=logical["path"]
   need(key not in names and actual["path"]not in actuals and key in self.current_files and self.current_files[key]==logical,"one already authorized complete current input")
   need(ident(logical)==ident(actual) and inside(path(actual["path"]),Path(CI147_INPUT_ROOT)) and actual["path"]!=binding["path"],"same bytes at one explicit isolated physical locator")
   need(not any(inside(path(actual["path"]),root)for root in(self.input_root,self.stage_root,*self.output_roots)),"new exact aliases do not overlap historical roots, controls or outputs")
   names.add(key);actuals.add(actual["path"]);self.current_files[key]=actual;records.append(item)
  need([x["logical"]["path"]for x in records]==sorted(names),"complete fixed alias order")
  self.ci147_location_row=binding;self.ci147_location_raw=raw;self.ci147_location_records=records
  self.ci147_query_context=None

 def final_readback(self):
  result=super().final_readback()
  need(self.strict(self.ci147_location_row["path"],self.ci147_location_row)==self.ci147_location_raw,"entire current file-alias declaration unchanged")
  for item in self.ci147_location_records:
   need(self.location(item["logical"]["path"])==item["actual"] and pin(self.read(item["logical"]["path"],item["logical"]))==ident(item["actual"]),"all exact added location relations reread through original reader")
  result["complete_current_location_binding"]=dict(document=self.ci147_location_row,aliases=copy.deepcopy(self.ci147_location_records),
   whole_original_location_and_read_callables_unchanged=True,all_original1192_rows_retained=True,no_directory_permission_added=True)
  return result

 def bind_current_query_context(self,context):
  need(type(context)is dict and "ci_previous_unified_context"in context and "ci_source_endpoint"in context and "ci_semantic_bridge_raw"in context,"complete actual SOURCE physical context")
  need(context["ci_source_endpoint"]["endpoint"]==self.settings["current_endpoint"],"same actual source147 endpoint")
  need(self.ci147_query_context is None or self.ci147_query_context is context,"one exact physical context for this reader instance")
  self.ci147_query_context=context

 def matching_source_lineage(self):
  need(self.ci147_query_context is not None,"actual complete physical context precedes Query IO qualification")
  controller=self.settings["original_query"];raw=self.read(controller["path"],controller)
  need(pin(raw)==QUERY_PIN,"whole current147 Query endpoint controller")
  Q=types.ModuleType("_source147_exact_query_endpoint_io");Q.__file__=controller["path"];exec(compile(raw,Q.__file__,"exec"),Q.__dict__)
  prior_raw=self.read(CI147_PRIOR_IO_ROW["path"],CI147_PRIOR_IO_ROW)
  prior_settings_raw=self.read(CI147_PRIOR_IO_SETTINGS_ROW["path"],CI147_PRIOR_IO_SETTINGS_ROW)
  need(pin(prior_raw)==ident(CI147_PRIOR_IO_ROW) and pin(prior_settings_raw)==ident(CI147_PRIOR_IO_SETTINGS_ROW),"both whole original IO source and settings")
  Prior=types.ModuleType("_source147_complete_prior_alias_io");Prior.__file__=CI147_PRIOR_IO_ROW["path"]
  exec(compile(prior_raw,Prior.__file__,"exec"),Prior.__dict__)
  holder=types.SimpleNamespace(settings=parse(prior_settings_raw),read=self.read)
  original=Prior.AliasIO.matching_source_lineage(holder)
  endpoint=self.settings["current_endpoint"];source_row=endpoint["source_index"];source=parse(self.read(source_row["path"],source_row))
  groups={g:{name:self.read(r["path"],r)for name,r in source[g].items()}for g,count in Q.GROUPS}
  index,origin,mapping,members=Q.endpoint(endpoint,groups,self.read,self.ci147_query_context)
  previous=self.ci147_query_context["ci_previous_unified_context"];previous_endpoint=previous["current_physical_binding"]["current_endpoint"]
  need(original["current_endpoint"]==previous_endpoint and original["whole_runtime"]==pin(previous["after"]["source82"][Q.RP]),"complete old unified IO lineage independently reexecuted")
  previous_row=parse(previous["current_physical_binding"]["source_index_raw"])["source82"][Q.RP]
  current_row=index["source82"][Q.RP]
  need(index==source and len(members)==110 and self.read(current_row["path"],current_row)==groups["source82"][Q.RP],"entire current110 Query IO endpoint")
  return dict(schema="heptatorch.current110.source147.query-io-source-lineage.v1",
   original_endpoint=previous_endpoint,original_runtime=previous_row,current_endpoint=endpoint,current_runtime=current_row,
   whole_runtime=pin(groups["source82"][Q.RP]),whole_query_controller=controller,complete_previous_unified_io_relation=original,
   canonical_profile=Q.K["canonical_profile"],complete_source_relation=Q.K["complete_source_relation"],
   all110_current_original_and_profile_members_read=True,all18_current_function_changes_and4452_unchanged_verified=True,
   all28_client_bytes_identical=True,all_original14_limits_retained=True,
   source_only=True,full_SOURCE_admission=None,model_executed=False,native_executed=False)

 def query_scope(self,module,raw,query_row,current_physical_context):
  self.bind_current_query_context(current_physical_context)
  return QueryScope(self,module,raw,query_row)

 def verify_query_controller_derivation(self):
  spec=self.settings["query_controller_relation"]
  need(set(spec)=={"original_model","whole_inverse","original_callable_prefix"},
   "complete explicit original/current SSA identity relation")
  original=self.read(spec["original_model"]["path"],spec["original_model"])
  current=self.read(self.settings["original_ssa"]["path"],self.settings["original_ssa"])
  v=parse(self.read(spec["whole_inverse"]["path"],spec["whole_inverse"]))
  matching=self.matching_source_lineage()
  need(v["schema"]=="r54.c8fd.current67-main-exact-source-identity-derivation.v1"
   and v["source_endpoint"]==matching["current_endpoint"]and matching["current_endpoint"]==self.settings["current_endpoint"]
   and v["current_runtime"]==ident(matching["current_runtime"])
   and v["previous_source_endpoint"]==matching["original_endpoint"]and v["previous_current_runtime"]==ident(matching["original_runtime"])
   and original==v["before"]["whole_utf8"].encode()and pin(original)==ORIGINAL_SSA_PIN==ident(v["before"])
   and current==v["after"]["whole_utf8"].encode()and pin(current)==SSA_PIN==ident(v["after"]),
   "both whole original/current SSA bodies and exact source endpoint")
  prefix={"bytes":38652,"sha256":"f496be158c18d81a2a1260c31d2746f4988153828f4c601b082d651c98e2ef60"}
  need(spec["original_callable_prefix"]==v["original38652_callable_prefix"]==prefix
   and original[:38652]==current[:38652]and pin(original[:38652])==prefix,
   "all original complete case, VM and mutant callables remain byte identical")
  expected=[
   (41528,'require(len(definitions) == 4461, "full runtime population changed")',
          'require(len(definitions) == 4470, "full runtime population changed")'),
   (41605,'require(parsed["blocks"] == 44269 and parsed["instructions"] == 211637, "runtime shape")',
          'require(parsed["blocks"] == 44438 and parsed["instructions"] == 210404, "runtime shape")'),
   (43807,'require(len(closure) == 390, "original static callee closure changed")',
          'require(len(closure) == 395, "original static callee closure changed")')]
  need(len(v["edits"])==3,"exactly three declared source-identity substitutions")
  forward=original
  for e,(at,a,b)in zip(v["edits"],expected):
   a,b=a.encode(),b.encode()
   need(e["offset"]==at and e["before_utf8"].encode()==a and e["after_utf8"].encode()==b
    and forward[at:at+len(a)]==a and pin(forward)==e["whole_before"],
    "exact fixed source-identity edit and complete before bytes")
   forward=forward[:at]+b+forward[at+len(a):]
   need(pin(forward)==e["whole_after"],"complete source-identity edit after bytes")
  need(forward==current,"whole derived SSA controller")
  for at,a,b in reversed(expected):
   a,b=a.encode(),b.encode();need(forward[at:at+len(b)]==b,"whole inverse source identity")
   forward=forward[:at]+a+forward[at+len(b):]
  need(forward==original and v["all_verifier_callables_original"]is False
   and v["complete_original_case_VM_and_mutant_callables_unchanged"]is True
   and v["all_original_main_predicates_except_three_exact_source_identity_assertions_unchanged"]is True,
   "complete original SSA restored and explicit derived main scope")
  return dict(original_model=spec["original_model"],current_model=self.settings["original_ssa"],
   whole_inverse=spec["whole_inverse"],source_identity_edits=3,original_callable_prefix=prefix,
   complete_forward_inverse=True,all_verifier_callables_original=False,
   original_case_VM_and_mutant_callables_unchanged=True,matching_source_lineage=matching,full_SOURCE_admission=None)
