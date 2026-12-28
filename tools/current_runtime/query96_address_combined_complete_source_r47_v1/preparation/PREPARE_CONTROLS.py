"""Prepare exact address-combined controls and complete physical110 prefix; all original166 preparation predicates retained."""
import argparse,ast,base64,concurrent.futures,hashlib,json,os,pathlib,re,stat,sys,time,traceback,types
P=pathlib.Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected,seen):
 p=P(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular source")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one regular source");b=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in keys),"stable complete source")
 need(pin(b)==ident(expected),"whole expected source "+str(p))
 e=dict(path=str(p),**pin(b),physical={k:getattr(z,k)for k in keys})
 need(str(p)not in seen or seen[str(p)]==e,"stable repeated source");seen[str(p)]=e;return b
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,"complete create-only write/readback")
 return dict(path=str(path),**pin(b))
def inverse(old,new,proof):
 need(pin(old)==proof["before"]and pin(new)==proof["after"],"whole controller endpoints")
 x=old
 for e in proof["edits"]:
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(x.count(a)==1,"one forward control edit");x=x.replace(a,b,1)
 need(x==new,"complete control forward")
 for e in reversed(proof["edits"]):
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(x.count(b)==1,"one reverse control edit");x=x.replace(b,a,1)
 need(x==old,"complete control reverse")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bundle",required=True,type=P);a=ap.parse_args()
 raw=a.bundle.read_bytes();q=json.loads(raw);out=P(q["output"]);out.mkdir(parents=True,exist_ok=False)
 R=dict(schema="r47.query96.address-combined.control-preparation.v1",status="STARTING",started_time_ns=time.time_ns(),bundle=dict(path=str(a.bundle),**pin(raw)),SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 seen={};errors=[];values={};written={}
 try:
  need(q["schema"]=="r47.query96.address-combined.control-materialization.v1","fixed materialization scope")
  controls=P(q["controls"]);need(not controls.exists()and controls.is_absolute(),"fresh controls")
  need(all(q[k]is False for k in("source_execution_requested","model_execution_requested","compiler_execution_requested","native_execution_requested")),"metadata-only operation")
  need(len(q["files"])==204,"complete204 address-combined control population")
  for name,e in q["files"].items():
   need(not P(name).is_absolute()and ".."not in P(name).parts,"relative unique control")
   try:
    if "origin"in e:b=read(e["origin"],e,seen)
    elif "parts"in e:b=b"".join(read(part["path"],part,seen)for part in e["parts"])
    else:b=base64.b64decode(e["data_base64"],validate=True)
    need(pin(b)==ident(e),"complete control "+name)
    if name.endswith(".py"):ast.parse(b,name);compile(b,name,"exec")
    values[name]=b
   except BaseException as ex:errors.append(dict(member=name,expected=ident(e),origin=e.get("origin"),type=type(ex).__name__,text=str(ex)))
  need(not errors,"all complete control inputs required")
  address_values=dict(values)
  ae=q["address_package_inverse"];address_package=json.loads(read(ae["path"],ae,seen))
  need(address_package["schema"]=="r47.query96.address-combined.complete-control-package-inverse.v1"and address_package["old_control_count"]==166 and address_package["new_control_count"]==204 and address_package["added_count"]==38 and address_package["unchanged_original_count"]==161,"exact complete166 to204 package")
  need(address_package["new_files"]=={n:pin(b)for n,b in values.items()},"all204 final byte identities")
  for e in address_package["added"]:
   need(pin(values[e["path"]])==e["after"],"whole current added control");del values[e["path"]]
  changed_address=set()
  for e in address_package["changes"]:
   n=e["path"];a0=e["whole_before_utf8"].encode();b0=e["whole_after_utf8"].encode()
   need(n not in changed_address and values[n]==b0 and pin(a0)==e["before"]and pin(b0)==e["after"],"whole exact current/parent control pair")
   values[n]=a0;changed_address.add(n)
  need(changed_address=={"SOURCE.py","RUN_SOURCE.py","RUN_SOURCE_INPUTS.json","FIXED_INPUTS.json","CONTROL_MANIFEST.json"}and len(values)==166 and address_package["old_files"]=={n:pin(b)for n,b in values.items()},"all166 frozen original bytes restored before unchanged original preparation")
  address_parent_values=dict(values)
  corrected_values=dict(values);oe=q["combined_owner_correction"];owner_correction=json.loads(read(oe["path"],oe,seen))
  need(owner_correction["schema"]=="r47.query96.unroll-loop-directory.complete166-control-correction.v2"and owner_correction["original_count"]==owner_correction["current_count"]==166 and owner_correction["unchanged_count"]==162,"exact one owner-locator correction")
  need(owner_correction["new_files"]=={n:pin(b)for n,b in values.items()},"all166 corrected complete identities")
  changed_owner=set()
  for row in reversed(owner_correction["changes"]):
   name=row["path"];a0=row["whole_before_utf8"].encode();b0=row["whole_after_utf8"].encode()
   need(name not in changed_owner and values[name]==b0 and pin(b0)==row["after"]and pin(a0)==row["before"],"whole corrected member inverse")
   values[name]=a0;changed_owner.add(name)
  need(changed_owner=={"QUERY96_COMBINED_INTEGRATION.py","FIXED_INPUTS.json","CONTROL_MANIFEST.json","RUN_SOURCE_INPUTS.json"}and owner_correction["old_files"]=={n:pin(b)for n,b in values.items()},"whole original166 controls restored")
  original_combined=dict(values)
  inverse(values["QUERY96_COMBINED_INTEGRATION.py"],corrected_values["QUERY96_COMBINED_INTEGRATION.py"],owner_correction["integration_control_inverse"])
  need(len(owner_correction["integration_control_inverse"]["edits"])==1 and owner_correction["product_and_models_unchanged"]is True,"one exact binding edit only")
  spec=json.loads(corrected_values["directory/SPEC.json"])
  need(spec["owner"]=="scan3920v1_27"and "tools/current_runtime/source/units/"+spec["owner"]+".hepta"=="tools/current_runtime/source/units/scan3920v1_27.hepta","exact unit-name to original physical path mapping")
  original_request=json.loads(values["RUN_SOURCE_INPUTS.json"]);reverse_request=json.loads(corrected_values["RUN_SOURCE_INPUTS.json"])
  for row in reversed(owner_correction["request_changes"]):
   target=reverse_request
   for k in row["path"][:-1]:target=target[k]
   k=row["path"][-1];need(target[k]==row["after"],"exact corrected execution metadata");target[k]=row["before"]
  need(reverse_request==original_request and len(owner_correction["request_changes"])==7,"only seven fresh locator/execution fields")
  need(all(corrected_values[n]==values[n]for n in set(values)-changed_owner),"other162 complete controls unchanged")
  need(pin(corrected_values["SOURCE.py"])==owner_correction["unchanged_SOURCE"]and pin(corrected_values["RUN_SOURCE.py"])==owner_correction["unchanged_RUN_SOURCE"],"complete SOURCE and runner unchanged")
  final_values=dict(values);current_manifest=json.loads(values["CONTROL_MANIFEST.json"]);current_fixed=json.loads(values["FIXED_INPUTS.json"])
  need(len(values)==166 and len(current_fixed["files"])==163 and set(current_manifest["files"])==set(values)-{"CONTROL_MANIFEST.json"},"whole current166 manifest and163 fixed inputs")
  for name,e in current_manifest["files"].items():need(pin(values[name])==e,"whole current manifest member")
  for name,e in current_fixed["files"].items():need(pin(values[name])==e,"whole current fixed input")
  np=q["current_package_inverse"];current_package=json.loads(read(np["path"],np,seen))
  need(current_package["schema"]=="r47.query96.unroll-loop-directory.complete-control-package-inverse.v1"and current_package["old_control_count"]==128 and current_package["new_control_count"]==166 and current_package["unchanged_original_count"]==123 and current_package["added_count"]==38,"exact128 to166 control relation")
  need(current_package["new_files"]=={n:pin(b)for n,b in values.items()},"all166 whole current identities")
  for e in current_package["added"]:
   need(pin(values[e["path"]])==e["after"],"whole added control");del values[e["path"]]
  for e in current_package["changes"]:
   name=e["path"];a0=e["whole_before_utf8"].encode();b0=e["whole_after_utf8"].encode()
   need(pin(a0)==e["before"]and pin(b0)==e["after"]and values[name]==b0,"whole current/parent control")
   values[name]=a0
  need(len(values)==128 and current_package["old_files"]=={n:pin(b)for n,b in values.items()},"all128 complete actual parent controls restored")
  unroll_v2_values=dict(values)
  cp=q["correction"];correction_before=json.loads(read(cp["path"],cp,seen))
  need(correction_before["new_files"]=={n:pin(b)for n,b in values.items()},"entire known V2 correction endpoint")
  for e in reversed(correction_before["changes"]):
   need(values[e["path"]]==e["whole_after_utf8"].encode()and pin(values[e["path"]])==e["after"],"exact V2 inverse input")
   values[e["path"]]=e["whole_before_utf8"].encode();need(pin(values[e["path"]])==e["before"],"exact V1 restored identity")
  need(correction_before["old_files"]=={n:pin(b)for n,b in values.items()},"all128 original V1 controls restored for every original predicate")
  cm=json.loads(values["CONTROL_MANIFEST.json"])
  need(set(cm["files"])==set(values)-{"CONTROL_MANIFEST.json"},"complete control manifest")
  for name,e in cm["files"].items():need(pin(values[name])==e,"complete manifest member")
  fixed=json.loads(values["FIXED_INPUTS.json"])
  need(len(fixed["files"])==123,"complete source dependency population")
  for name,e in fixed["files"].items():need(pin(values[name])==e,"whole fixed source dependency")
  for old,new,proof in(("SOURCE.original.py","SOURCE.getw32.original.py","GETW32_SOURCE_CONTROL_INVERSE.json"),("RUN_SOURCE.original.py","RUN_SOURCE.getw32.original.py","GETW32_RUNNER_CONTROL_INVERSE.json"),("GETW7_MODEL.original.py","GETW7_MODEL_REPLAY.py","GETW7_MODEL_CONTROL_INVERSE.json"),("SOURCE.getw32.original.py","SOURCE.py","QUERY96_SOURCE_CONTROL_INVERSE.json"),("RUN_SOURCE.getw32.original.py","RUN_SOURCE.py","QUERY96_RUNNER_CONTROL_INVERSE.json")):
   inverse(values[old],values[new],json.loads(values[proof]))
  sp=json.loads(values["GETW32_SOURCE_CONTROL_INVERSE.json"]);core=sp["whole_original_semantic_core"].encode()
  need(pin(core)==sp["semantic_core"]and values["SOURCE.original.py"].count(core)==values["SOURCE.getw32.original.py"].count(core)==values["SOURCE.py"].count(core)==1,"complete original semantic core")
  gp=json.loads(values["GETW7_MODEL_CONTROL_INVERSE.json"]);core=gp["whole_original_predicate_core"].encode()
  need(pin(core)==gp["predicate_core"]and values["GETW7_MODEL.original.py"].count(core)==values["GETW7_MODEL_REPLAY.py"].count(core)==1,"complete original seven-function model core")
  pr=q["package_inverse"];package=json.loads(read(pr["path"],pr,seen))
  need(package["schema"]=="r47.query96.unroll.complete-control-package-inverse.v1"and package["old_control_count"]==105 and package["new_control_count"]==128 and package["unchanged_original_count"]==100 and package["added_count"]==23,"exact original105 to current128 package")
  need(package["new_files"]=={n:pin(b)for n,b in values.items()},"all current package bytes")
  restored=dict(values)
  for e in package["added"]:
   name=e["path"];need(pin(restored[name])==e["after"],"complete added file");del restored[name]
  for e in package["changes"]:
   name=e["path"];b=e["whole_before_utf8"].encode();a=e["whole_after_utf8"].encode()
   need(pin(b)==e["before"]and pin(a)==e["after"]and restored[name]==a,"whole original/current changed file")
   restored[name]=b
  need(len(restored)==105 and package["old_files"]=={n:pin(b)for n,b in restored.items()},"every original105 file fully restored")
  need(restored["CONTROL_MANIFEST.json"]==values["CONTROL_MANIFEST.getw32.original.json"],"entire original manifest")
  for n,e in json.loads(restored["CONTROL_MANIFEST.json"])["files"].items():need(pin(restored[n])==e,"all original105 exact pins")
  request_inverse=json.loads(values["QUERY96_SOURCE_REQUEST_INVERSE.json"]);old_request=values["RUN_SOURCE_INPUTS.getw32.original.json"];new_request=values["RUN_SOURCE_INPUTS.json"]
  need(pin(old_request)==request_inverse["before"]and pin(new_request)==request_inverse["after"]and request_inverse["whole_before_utf8"].encode()==old_request and request_inverse["whole_after_utf8"].encode()==new_request,"whole exact request endpoints")
  restored_request=json.loads(new_request)
  for e in reversed(request_inverse["changes"]):
   target=restored_request
   for key in e["path"][:-1]:target=target[key]
   key=e["path"][-1];need(target[key]==e["after"],"one exact request field");target[key]=e["before"]
  need(enc(restored_request)==old_request and len(request_inverse["changes"])==8,"only eight explicit request metadata fields")
  fi=json.loads(values["QUERY96_FIXED_INPUTS_INVERSE.json"]);old_fixed=values["FIXED_INPUTS.getw32.original.json"];new_fixed=values["FIXED_INPUTS.json"]
  need(pin(old_fixed)==fi["before"]and pin(new_fixed)==fi["after"]and fi["whole_before_utf8"].encode()==old_fixed and fi["whole_after_utf8"].encode()==new_fixed,"whole fixed input endpoints")
  restored_fixed=json.loads(new_fixed)
  for e in fi["added"]:need(restored_fixed["files"].pop(e["path"])==e["after"],"exact added fixed input")
  for e in fi["replaced"]:need(restored_fixed["files"][e["path"]]==e["after"],"exact updated fixed input");restored_fixed["files"][e["path"]]=e["before"]
  restored_fixed["schema"]=json.loads(old_fixed)["schema"]
  need(enc(restored_fixed)==old_fixed and len(fi["replaced"])==3 and len(fi["added"])==22,"all original101 fixed inputs restored")
  mi=json.loads(values["unroll/MODEL_INVERSE.json"])
  converted=dict(mi,edits=[dict(before_utf8=e["before"],after_utf8=e["after"])for e in mi["exact_edits"]])
  inverse(values["unroll/ORIGINAL_BOUNDARY_MODEL.py"],values["unroll/MODEL.py"],converted)
  need(values["SOURCE_MODEL.original.py"]==values["unroll/SOURCE_MODEL.original.py"],"exact unchanged original VM")
  cp=q["correction"];correction=json.loads(read(cp["path"],cp,seen))
  need(correction["schema"]=="r47.query96.unroll.complete128-control-correction.v2"and correction["original_count"]==correction["current_count"]==128 and correction["unchanged_count"]==124,"exact current128 correction")
  need(correction["old_files"]=={n:pin(b)for n,b in values.items()},"all original V1 package identities before correction")
  original_values=dict(values);changed=set()
  for e in correction["changes"]:
   name=e["path"];b=e["whole_before_utf8"].encode();a=e["whole_after_utf8"].encode()
   need(name not in changed and values[name]==b and pin(b)==e["before"]and pin(a)==e["after"],"whole unique control correction")
   values[name]=a;changed.add(name)
  need(changed=={"QUERY96_INTEGRATION.py","FIXED_INPUTS.json","CONTROL_MANIFEST.json","RUN_SOURCE_INPUTS.json"}and correction["new_files"]=={n:pin(b)for n,b in values.items()},"only four current control members")
  inverse(original_values["QUERY96_INTEGRATION.py"],values["QUERY96_INTEGRATION.py"],correction["integration_control_inverse"])
  restored_values=dict(values)
  for e in reversed(correction["changes"]):
   need(restored_values[e["path"]]==e["whole_after_utf8"].encode(),"exact reverse current member")
   restored_values[e["path"]]=e["whole_before_utf8"].encode()
  need(restored_values==original_values,"entire original V1 package restored")
  cm=json.loads(values["CONTROL_MANIFEST.json"]);fixed=json.loads(values["FIXED_INPUTS.json"])
  need(set(cm["files"])==set(values)-{"CONTROL_MANIFEST.json"}and len(fixed["files"])==123,"unchanged complete control populations")
  for name,e in cm["files"].items():need(pin(values[name])==e,"complete new manifest member")
  for name,e in fixed["files"].items():need(pin(values[name])==e,"complete new fixed input")
  for name,b in values.items():
   if name.endswith(".py"):ast.parse(b,name);compile(b,name,"exec")
  need(all(values[n]==original_values[n]for n in set(values)-changed),"all other124 controls unchanged")
  R["control_correction"]=dict(file=cp,changed_files=sorted(changed),all128_original_files_restored=True,old_original105_relation_rechecked=True,whole_two_edit_integration_inverse=True,original_SOURCE_and_models_unchanged=True)
  need(values==unroll_v2_values,"original V1 to V2 logic reproduced all128 parent bytes")
  values=final_values
  for old_name,new_name,proof_name in(("SOURCE.unroll.original.py","SOURCE.py","QUERY96_LOOP_SOURCE_CONTROL_INVERSE.json"),("RUN_SOURCE.unroll.original.py","RUN_SOURCE.py","QUERY96_COMBINED_RUNNER_CONTROL_INVERSE.json"),("GETW32_INTEGRATION.py","GETW32_DPTR_PHYSICAL_GATE.py","GETW32_DPTR_PHYSICAL_GATE_INVERSE.json")):
   inverse(values[old_name],values[new_name],json.loads(values[proof_name]))
  source_inverse=json.loads(values["QUERY96_LOOP_SOURCE_CONTROL_INVERSE.json"]);whole_core=source_inverse["whole_original_semantic_core"].encode()
  need(pin(whole_core)==source_inverse["semantic_core"]and values["SOURCE.unroll.original.py"].count(whole_core)==values["SOURCE.py"].count(whole_core)==1,"entire16238 original semantic core preserved")
  req=json.loads(values["QUERY96_COMBINED_SOURCE_REQUEST_INVERSE.json"])
  previous=values["RUN_SOURCE_INPUTS.unroll.original.json"];current=values["RUN_SOURCE_INPUTS.json"]
  need(pin(previous)==req["before"]and pin(current)==req["after"]and req["whole_before_utf8"].encode()==previous and req["whole_after_utf8"].encode()==current,"whole new request inverse endpoints")
  reverse_request=json.loads(current)
  for e in reversed(req["changes"]):
   t=reverse_request
   for k in e["path"][:-1]:t=t[k]
   k=e["path"][-1];need(t[k]==e["after"],"exact combined request field");t[k]=e["before"]
  need(enc(reverse_request)==previous and len(req["changes"])==8,"only eight current request metadata changes")
  fx=json.loads(values["QUERY96_COMBINED_FIXED_INPUTS_INVERSE.json"])
  previous=values["FIXED_INPUTS.unroll.original.json"];current=values["FIXED_INPUTS.json"]
  need(pin(previous)==fx["before"]and pin(current)==fx["after"]and fx["whole_before_utf8"].encode()==previous and fx["whole_after_utf8"].encode()==current,"whole current fixed-input endpoints")
  reverse_fixed=json.loads(current)
  for e in fx["added"]:need(reverse_fixed["files"].pop(e["path"])==e["after"],"exact current added dependency")
  for e in fx["replaced"]:need(reverse_fixed["files"][e["path"]]==e["after"],"exact current changed dependency");reverse_fixed["files"][e["path"]]=e["before"]
  reverse_fixed["schema"]=json.loads(previous)["schema"]
  need(enc(reverse_fixed)==previous and len(fx["replaced"])==3 and len(fx["added"])==40,"all original123 dependencies restored")
  cm=json.loads(values["CONTROL_MANIFEST.json"]);fixed=json.loads(values["FIXED_INPUTS.json"])
  need(set(cm["files"])==set(values)-{"CONTROL_MANIFEST.json"}and len(values)==166 and len(fixed["files"])==163,"complete166 current controls and163 fixed inputs")
  for n,e in cm["files"].items():need(pin(values[n])==e,"every final complete control pin")
  for n,e in fixed["files"].items():need(pin(values[n])==e,"every final fixed source dependency")
  aliases={"SOURCE.py":"SOURCE.unroll.original.py","RUN_SOURCE.py":"RUN_SOURCE.unroll.original.py","FIXED_INPUTS.json":"FIXED_INPUTS.unroll.original.json","CONTROL_MANIFEST.json":"CONTROL_MANIFEST.unroll.original.json","RUN_SOURCE_INPUTS.json":"RUN_SOURCE_INPUTS.unroll.original.json"}
  for n,b in unroll_v2_values.items():need(values[aliases.get(n,n)]==b,"every128 frozen parent control retained")
  need(values["directory/DIRECT_LOOP_SPEC.original.json"]==values["loop/SPEC.json"]and values["directory/UNROLL_SPEC.original.json"]==values["unroll/SPEC.json"]and values["directory/SOURCE_MODEL.original.py"]==values["SOURCE_MODEL.original.py"]and values["directory/UNROLL_MODEL.original.py"]==values["unroll/MODEL.py"],"all component dependencies exactly bind original controls")
  for n,b in values.items():
   if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
  R["combined_control_relation"]=dict(file=np,complete_parent_controls=128,complete_current_controls=166,all_original105_and128_predicates_preserved=True,complete_original_semantic_core=pin(whole_core),new_SOURCE_edits=len(source_inverse["edits"]),original_source_operator_and_observer_unchanged=True,current_request_metadata_changes=8)
  need(values==original_combined,"all original combined166 preparation predicates reexecuted")
  values=corrected_values
  cm=json.loads(values["CONTROL_MANIFEST.json"]);fixed=json.loads(values["FIXED_INPUTS.json"])
  need(len(values)==166 and len(fixed["files"])==163 and set(cm["files"])==set(values)-{"CONTROL_MANIFEST.json"},"complete corrected166 controls")
  for n,e in cm["files"].items():need(pin(values[n])==e,"every corrected manifest identity")
  for n,e in fixed["files"].items():need(pin(values[n])==e,"every corrected fixed identity")
  R["owner_locator_correction"]=dict(file=oe,whole_original166_inverse=True,unchanged_controls=162,one_exact_unit_name_mapping=True,request_metadata_fields=7,original_SOURCE_and_all_models_unchanged=True)
  need(values==address_parent_values,"complete original166 preparation reproduced exact parent")
  values=address_values
  aliases={"SOURCE.py":"SOURCE.combined.original.py","RUN_SOURCE.py":"RUN_SOURCE.combined.original.py","FIXED_INPUTS.json":"FIXED_INPUTS.combined.original.json","CONTROL_MANIFEST.json":"CONTROL_MANIFEST.combined.original.json","RUN_SOURCE_INPUTS.json":"RUN_SOURCE_INPUTS.combined.original.json"}
  for n,b in address_parent_values.items():need(values[aliases.get(n,n)]==b,"all166 parent files retained by exact aliases")
  cmp=json.loads(values["PROOF_COMPRESSION_CONTROL_INVERSE.json"]);compressed=cmp["whole_after_utf8"].encode()
  need(cmp["whole_before_utf8"].encode()==address_parent_values["SOURCE.py"],"whole proof-only compression donor")
  inverse(address_parent_values["SOURCE.py"],compressed,cmp)
  source_inverse=json.loads(values["QUERY96_ADDRESS_SOURCE_CONTROL_INVERSE.json"])
  inverse(compressed,values["SOURCE.py"],source_inverse)
  inverse(address_parent_values["RUN_SOURCE.py"],values["RUN_SOURCE.py"],json.loads(values["QUERY96_ADDRESS_RUNNER_CONTROL_INVERSE.json"]))
  inverse(values["GETW32_DPTR_PHYSICAL_GATE.py"],values["GETW32_ADDRESS_PHYSICAL_GATE.py"],json.loads(values["GETW32_ADDRESS_PHYSICAL_GATE_INVERSE.json"]))
  whole_core=source_inverse["whole_original_semantic_core"].encode()
  need(pin(whole_core)==source_inverse["semantic_core"]and address_parent_values["SOURCE.py"].count(whole_core)==compressed.count(whole_core)==values["SOURCE.py"].count(whole_core)==1,"whole16238 original semantic core")
  req=json.loads(values["QUERY96_ADDRESS_SOURCE_REQUEST_INVERSE.json"])
  previous=address_parent_values["RUN_SOURCE_INPUTS.json"];current=values["RUN_SOURCE_INPUTS.json"]
  need(pin(previous)==req["before"]and pin(current)==req["after"]and req["whole_before_utf8"].encode()==previous and req["whole_after_utf8"].encode()==current,"whole current request inverse")
  r=json.loads(current)
  for e in reversed(req["changes"]):
   target=r
   for k in e["path"][:-1]:target=target[k]
   k=e["path"][-1];need(target[k]==e["after"],"one exact current request field");target[k]=e["before"]
  need(enc(r)==previous and len(req["changes"])==8,"only eight current execution metadata fields")
  fx=json.loads(values["QUERY96_ADDRESS_FIXED_INPUTS_INVERSE.json"]);previous=address_parent_values["FIXED_INPUTS.json"];current=values["FIXED_INPUTS.json"]
  need(pin(previous)==fx["before"]and pin(current)==fx["after"]and fx["whole_before_utf8"].encode()==previous and fx["whole_after_utf8"].encode()==current,"whole fixed dependency inverse")
  r=json.loads(current)
  for e in fx["added"]:need(r["files"].pop(e["path"])==e["after"],"exact added fixed dependency")
  for e in fx["replaced"]:need(r["files"][e["path"]]==e["after"],"exact replaced fixed dependency");r["files"][e["path"]]=e["before"]
  r["schema"]=json.loads(previous)["schema"]
  need(enc(r)==previous and len(fx["replaced"])==3 and len(fx["added"])==38,"all163 original fixed bytes restored")
  cm=json.loads(values["CONTROL_MANIFEST.json"]);fixed=json.loads(values["FIXED_INPUTS.json"])
  need(set(cm["files"])==set(values)-{"CONTROL_MANIFEST.json"}and len(values)==204 and len(fixed["files"])==201,"whole204 controls and201 fixed identities")
  for n,e in cm["files"].items():need(pin(values[n])==e,"whole current manifest member")
  for n,e in fixed["files"].items():need(pin(values[n])==e,"whole current fixed member")
  for n,b in values.items():
   if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
  R["address_control_relation"]=dict(file=ae,complete_parent_controls=166,complete_current_controls=204,all_original105_128_166_predicates_preserved=True,whole_original_semantic_core=pin(whole_core),source_edits=len(source_inverse["edits"]),request_metadata_fields=8,original_source_operator_and_models_unchanged=True,proof_compression_level=1)
  config=json.loads(values["RUN_SOURCE_INPUTS.json"]);stage=config["stage"]
  need(stage["timeout_seconds"]==180 and stage["memory_max_bytes"]==2147483648 and stage["command"][:4]==["/usr/bin/python3","-I","-S","-B"],"original SOURCE resource/executable contract")
  need(re.fullmatch("[a-z0-9-]+",stage["name"]) and stage["unit"]=="heptatorch-r47-c188-"+stage["name"]+"-followupv2.service","exact original supervisor unit contract before dispatch")
  need(stage["command"][4]==str(controls/"SOURCE.py")and stage["command"][8]==str(controls/"PARENT_SOURCE_INDEX.json"),"exact new controller and original index argv")
  base=P(stage["command"][6]);I=json.loads(values["PARENT_SOURCE_INDEX.json"]);parent_rows={}
  for group,directory,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
   p=base/directory;need(p.is_dir(),"complete physical parent directory")
   need({x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file()}==set(I[group])and len(I[group])==count,"exact parent membership")
   for name,e in I[group].items():
    path=p/name
    try:read(path,e,seen);parent_rows[str(path)]=ident(e)
    except BaseException as ex:errors.append(dict(parent_member=group+"/"+name,path=str(path),expected=ident(e),type=type(ex).__name__,text=str(ex)))
  need(not errors and len(parent_rows)==110,"all complete original110 input identities")
  controls.mkdir(parents=True,exist_ok=False)
  tasks=[(name,controls/name,b)for name,b in values.items()]
  need(len({str(p)for n,p,b in tasks})==204,"unique independent targets")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4,thread_name_prefix="getw32-control")as executor:
   futures=[executor.submit(put,path,b)for name,path,b in tasks]
   for (name,path,b),future in zip(tasks,futures):
    e=future.result();need(e["path"]==str(path)and ident(e)==pin(b),"ordered materialization identity");written[name]=e
  for name,e in written.items():need((controls/name).read_bytes()==values[name],"all204 complete postwrite")
  for path,e in list(seen.items()):read(path,e,seen)
  pe=q["physical_prefix"];ps=q["physical_prefix_projection"]
  prefix_code=read(pe["path"],pe,seen);prefix_spec=json.loads(read(ps["path"],ps,seen));source=values["SOURCE.py"]
  need(pin(source)==prefix_spec["original_SOURCE"]and pin(prefix_code)==prefix_spec["controller"],"whole original SOURCE and explicit physical prefix")
  original_prefix=prefix_spec["whole_prefix_utf8"].encode();tail=prefix_spec["whole_preflight_tail_utf8"].encode()
  need(pin(original_prefix)==prefix_spec["exact_prefix"]and pin(tail)==prefix_spec["explicit_preflight_tail"]and source.startswith(original_prefix)and source[len(original_prefix):].startswith(prefix_spec["cutoff_before_utf8"].encode()),"exact unchanged SOURCE physical prefix and semantic stop point")
  need(prefix_code==original_prefix+tail and prefix_spec["original_prefix_unchanged"]is True and prefix_spec["semantic_models_executed"]is False and prefix_spec["full_SOURCE_qualification"]is None,"explicit preparation-only prefix boundary")
  ast.parse(prefix_code,pe["path"]);compile(prefix_code,pe["path"],"exec")
  physical_output=P(q["physical_output"]);need(not physical_output.exists(),"new physical preparation output")
  mod=types.ModuleType("_explicit_combined_physical_preparation");mod.__file__=str(controls/"SOURCE.py");sys.modules[mod.__name__]=mod
  exec(compile(prefix_code,pe["path"],"exec"),mod.__dict__)
  old_argv=sys.argv;sys.argv=[pe["path"],"--base-assembly",str(base),"--base-index",str(controls/"PARENT_SOURCE_INDEX.json"),"--output",str(physical_output)]
  try:physical_exit=mod.main()
  finally:sys.argv=old_argv
  physical_raw=(physical_output/"REPORT.json").read_bytes();physical_report=json.loads(physical_raw)
  need(physical_exit==0 and physical_report["status"]=="PASS_COMPLETE_PHYSICAL110_TWO_ORDERS_INVERSES_AND64_STRUCTURE_PREFLIGHT_ONLY","complete actual physical combination preflight")
  for key in("all110_constructed_and_read","both_complete110_component_orders_and_inverses","all_original64_and14_limits_passed","all4459_and4487_SSA_CFG_checked","all_inputs_unchanged"):need(physical_report[key]is True,"physical preflight "+key)
  need(physical_report["SOURCE_qualification"]is None and physical_report["semantic_models_executed"]is False,"physical preparation does not grant SOURCE qualification")
  R["physical_preflight"]=dict(path=str(physical_output/"REPORT.json"),**pin(physical_raw))
  R["physical_prefix"]=pe;R["physical_prefix_projection"]=ps;R["all_physical110_two_orders_inverse_and64_structure_passed"]=True
  for path,e in list(seen.items()):read(path,e,seen)
  R.update(status="PASS_COMPLETE204_CONTROL_AST_PARENT110_AND_PHYSICAL110_PREFLIGHT",controls=str(controls),control_count=204,complete_parent_count=110,control_files=written,parent_files=parent_rows,inputs=seen,all_original_control_relations_exact=True,all204_AST_and_complete_bytes=True,all110_parent_bytes=True,all_inputs_unchanged=True,actual_SOURCE=None,actual_cold=None,actual_native=None)
 except BaseException as e:R.update(status="FAIL_QUERY96_ADDRESS_COMBINED_CONTROL_PREPARATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()),input_errors=errors,written_files=written,verified_control_count=len(values))
 R["finished_time_ns"]=time.time_ns();rp=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=rp,errors=R.get("input_errors"),actual_SOURCE=None),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
