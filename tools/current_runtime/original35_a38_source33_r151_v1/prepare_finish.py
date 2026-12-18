"""Create complete source transition/profile and preserve every original inverse."""
from prepare_base import *

def transition_create(ctx,profile,component):
 before=(INPUT/"transition.py").read_bytes()
 pairs=[
  ('and profile["units"] == 17 and len(profile["object_sha256"]) == 17,\n         "explicit current source and all17 actual objects")',
   'and profile["units"] == 29 and len(profile["object_sha256"]) == 29,\n         "explicit current source and all29 actual objects")'),
  ('need(component_admission["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"\n'
   '         and component_admission["source_sha256"] == sha(candidate)\n'
   '         and component_admission["functions"] == len(new)\n'
   '         and component_admission["whole_source_inverse_verified"] is True,\n'
   '         "the current independently composed source admission is required")',
   'need(component_admission["status"] == "PASS_INT64_LOWRANK_SOURCE_INVERSE_AND_ORIGINAL_STATIC_GATES"\n'
   '         and component_admission["source"]["sha256"] == sha(candidate)\n'
   '         and component_admission["functions"] == len(new)\n'
   '         and component_admission["whole_parent_inverse_exact"] is True\n'
   '         and component_admission["whole_edit_roundtrip_exact"] is True\n'
   '         and component_admission["all3397_original_SSA_checks"] is True\n'
   '         and component_admission["original_call_ABI_and_DAG_checked"] is True\n'
   '         and component_admission["original_dense_parser_checked"] is True,\n'
   '         "the complete independently composed current source admission is required")'),
  ('"canonical_functions": 800, "functions": len(new), "units": 17,',
   '"canonical_functions": 800, "functions": len(new), "units": 29,')]
 after,proof=edits_exact(before,pairs,"explicit29-object source constructor and complete actual original-static producer contract")
 oldrestore=ast.dump(next(n for n in ast.parse(before).body if isinstance(n,ast.FunctionDef) and n.name=="restore"),include_attributes=False)
 newrestore=ast.dump(next(n for n in ast.parse(after).body if isinstance(n,ast.FunctionDef) and n.name=="restore"),include_attributes=False)
 assert oldrestore==newrestore
 helper(ctx,SUCCESSOR+"/transition-a38-prepare.py",after)
 helper(ctx,SUCCESSOR+"/transition-a38-prepare-inverse.json",encoded(proof))
 path=OUT/"source-helper-execution"/"transition-a38-prepare.py";path.write_bytes(after)
 module=load(path,"actual_a38_whole_source_transition_preparation")
 contract,delta,fullproof=module.create(ctx["canonical"],ctx["actual"],profile,component)
 original=load(INPUT/"transition.py","actual_a38_unchanged_complete_source_restore")
 restored,again=original.restore(ctx["actual"],ctx["canonical"],delta,contract)
 assert restored==ctx["canonical"] and again==fullproof
 return contract,delta,fullproof

def finish(ctx):
 first_raw=(INPUT/"new-build.json").read_bytes();first=json.loads(first_raw)
 second_raw=(INPUT/"new-second-build.json").read_bytes();second=json.loads(second_raw)
 pair_raw=(INPUT/"new-paired-report.json").read_bytes();pair=json.loads(pair_raw)
 fixed=json.loads(ctx["overlay"][SUCCESSOR+"/cold-identity.json"])
 source_raw=(INPUT/"actual-source-admission.json").read_bytes();source=json.loads(source_raw)
 assert sha(first_raw)==fixed["build_sha256"]==pair["builds"]["native-first"]["build"]["sha256"]
 assert sha(second_raw)==pair["builds"]["native-second"]["build"]["sha256"]=="468940fe6f481b72b5a538d20579233fd2d24095011207f2898f9acf941fb31e"
 assert pair["status"]=="PASS_COMPLETE_SOURCE_BOUND_PAIRED_NATIVE_PRODUCTS"
 assert pair["source"]["sha256"]==source["source"]["sha256"]==NEW_SOURCE
 assert first["source_sha256"]==second["source_sha256"]==NEW_SOURCE
 assert first["native_sha256"]==second["native_sha256"]==NEW_IMAGE
 assert pair["complete_products_identical"] is True and pair["product_count"]==94
 profile=dict(schema="heptatorch.successor.actual-two-cold-profile.v1",
  build_directory=NEW_BUILD,build_sha256=sha(first_raw),
  cold_build_manifest=NEW_BUILD+"/manifest.json",source_manifest=NEW_PARTITION+"/manifest.json",
  original_source_manifest=NEW_PARTITION+"/manifest.json",
  manifest_sha256=fixed["manifest_sha256"],source_manifest_role="actual complete source-partition input from the cold producer receipt",
  functions=3397,units=29,source_sha256=NEW_SOURCE,native_sha256=NEW_IMAGE,
  object_order=fixed["object_order"],object_sha256=fixed["object_sha256"],
  second_build_directory=str(Path(NEW_BUILD).parent/"native-second"),second_build_sha256=sha(second_raw),
  derived_qualification_sha256=sha(ctx["derived"]["tools/current_runtime/qualification.py"]),
  source_inverse_sha256=sha(source_raw),
  source_inverse_role="complete published parent-function inverse and original static source gates; canonical800 inverse is separately required",
  source_partition_proof_sha256=pair["partition"]["sha256"],
  source_partition_proof_path=NEW_PARTITION+"/partition.json",
  paired_native_report_sha256=sha(pair_raw),
  numerical_qualification_granted=False,historical_native_PASS_transferred=False)
 contract,delta,sourceproof=transition_create(ctx,profile,source)
 helper(ctx,SUCCESSOR+"/actual-source-admission-a38.json",source_raw)
 helper(ctx,SUCCESSOR+"/complete-canonical800-a38-inverse.json",encoded(sourceproof))
 helper(ctx,SUCCESSOR+"/basis-run-config3335.json",(INPUT/"run-config.json").read_bytes())
 helper(ctx,SUCCESSOR+"/basis-actual-profile3335.json",(INPUT/"actual-profile.json").read_bytes())
 helper(ctx,SUCCESSOR+"/owner-observation-source-a38-inverse.json",encoded(ctx["owner_source_derivation"]))
 # Every prior stage remains intact and restores its original complete file.
 inventory=json.loads((OLD_CORPUS/SUCCESSOR/"original-inputs.json").read_bytes())
 original_pins=dict(inventory["original_files"])
 original_pins["tests/current_runtime_original35/observer.py"]="b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
 inverses={}
 for rel,row in ctx["journal"]["files"].items():
  raw=ctx["derived"][rel];assert sha(raw)==row["derived_sha256"]
  for stage in reversed(row["stages"]):
   assert sha(raw)==stage["derived_sha256"]
   for edit in reversed(stage["replacements"]):
    a,b=edit["after"].encode(),edit["before"].encode()
    assert edit["count"]==1 and raw.count(a)==1
    raw=raw.replace(a,b,1)
   assert sha(raw)==stage["original_sha256"]
  assert sha(raw)==row["original_sha256"]==original_pins[rel]
  inverses[rel]=dict(original_sha256=sha(raw),derived_sha256=row["derived_sha256"],stages=len(row["stages"]))
 assert len(inverses)==52 and len(original_pins)==206
 ctx["overlay"].update(ctx["derived"])
 config=json.loads((INPUT/"run-config.json").read_bytes())
 previous_helper_inputs=copy.deepcopy(config["helper_inputs"])
 config["helper_inputs"].update(ctx["helpers"])
 assert set(previous_helper_inputs)<=set(config["helper_inputs"])
 new_component={path:row["sha256"] for path,row in first["inputs"].items()}
 new_component.update({NEW_BUILD+"/build.json":sha(first_raw),
  NEW_PARTITION+"/partition.json":pair["partition"]["sha256"],
  str(Path(NEW_BUILD).parent/"native-second/build.json"):sha(second_raw),
  str(Path(NEW_BUILD).parent/"report.json"):sha(pair_raw)})
 for path,digest in new_component.items():
  assert path not in config["component_admission_inputs"] or config["component_admission_inputs"][path]==digest
 config["component_admission_inputs"].update(new_component)
 config.update(actual_complete_source_admission_sha256=sha(source_raw),
  actual_source_partition_sha256=pair["partition"]["sha256"],actual_profile_sha256=sha(encoded(profile)),
  derived_qualification_sha256=profile["derived_qualification_sha256"],
  derivations_sha256=sha(encoded(ctx["journal"])),source_transition_sha256=sha(encoded(contract)),
  delta_sha256=sha(delta))
 for name,raw in (("run-config.json",encoded(config)),("actual-profile.json",encoded(profile)),
                  ("source-transition.json",encoded(contract)),("derivations.json",encoded(ctx["journal"])),
                  ("delta.hepta",delta)):
  ctx["overlay"][SUCCESSOR+"/"+name]=raw
 repo=OUT/"overlay"
 for relative,raw in ctx["overlay"].items():
  path=repo/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
 expected={rel:pin(raw) for rel,raw in ctx["overlay"].items()}
 report=dict(schema="heptatorch.original35.actual-a38-source33-preparation.r151.v1",
  status="PASS_COMPLETE_OVERLAY_PREPARATION_ONLY",source_sha256=NEW_SOURCE,native_sha256=NEW_IMAGE,
  candidate=TARGET,predecessor_candidate=OLD_TARGET,original_registered_inputs=206,
  original_observer_derivations=52,complete_original_observer_inverses=inverses,
  source_transition=sourceproof,profile=profile,helper_inputs=len(config["helper_inputs"]),
  preserved_prior_helper_inputs=len(previous_helper_inputs),files=expected,
  original_33_stages_executed=False,native_executed=False,Torch_executed=False,
  original35_qualified=False,numerical_qualification_transferred=False)
 (OUT/"report.json").write_bytes(encoded(report))
 (OUT/"new-observer-stages.json").write_bytes(encoded(ctx["proofs"]))
 # Delta is reconstructed remotely from the fixed actual source and the full transition.
 transferable={rel:base64.b64encode(raw).decode() for rel,raw in ctx["overlay"].items() if not rel.endswith("/delta.hepta")}
 capsule=dict(schema="heptatorch.original35.actual-a38-source33-overlay.r151.v1",
  predecessor=OLD_TARGET,candidate=TARGET,files=transferable,pins=expected,
  complete_preparation_report=report)
 capsule_raw=encoded(capsule);archive=gzip.compress(capsule_raw,compresslevel=9,mtime=0)
 (OUT/"overlay-package.json").write_bytes(capsule_raw)
 (OUT/"overlay-package.json.gz").write_bytes(archive)
 (OUT/"overlay-package.json.gz.base64").write_text(base64.b64encode(archive).decode()+"\n")
 print(json.dumps(dict(status=report["status"],files=len(expected),original_inverses=52,
  capsule=pin(capsule_raw),gzip=pin(archive),delta=pin(delta)),sort_keys=True),flush=True)
 return report
