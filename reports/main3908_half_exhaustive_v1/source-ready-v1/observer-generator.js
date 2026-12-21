function deriveCurrentHalfObservers(input,U,G) {
 "use strict";
 const files=[],ledgers=[];
 for(const family of ["half_tanh","half_sigmoid","half_exp"]){
  const original=input[family],before=original.raw;
  if(typeof before!=="string"||G(before,U)!==original.pin.blob_sha||U.identity(before).sha256!==original.pin.sha256||U.identity(before).bytes!==original.pin.bytes)throw Error("complete original observer "+family);
  let raw=before;const edits=[];
  const replace=(label,oldText,newText)=>{
   const offset=raw.indexOf(oldText);if(offset<0||raw.indexOf(oldText,offset+1)>=0)throw Error("unique edit "+family+":"+label);
   const previous=raw;raw=raw.slice(0,offset)+newText+raw.slice(offset+oldText.length);
   if(raw.slice(0,offset)+oldText+raw.slice(offset+newText.length)!==previous)throw Error("immediate inverse "+label);
   edits.push({label,character_offset:offset,before:oldText,after:newText,input:U.identity(previous),output:U.identity(raw)});
  };
  replace("retain_original_observer_repository_and_family",
   'HERE = Path(__file__).resolve().parent',
   'ADAPTER_HERE = Path(__file__).resolve().parent\nHERE = ADAPTER_HERE.parent / "'+family+'"');
  replace("require_explicit_current_source_and_build_admission",
   'def run(a, source_admission=None):',
   'def run(a, source_admission, current_build_admission):\n    if not callable(source_admission) or not callable(current_build_admission) or a.minimal:\n        raise ValueError("complete current3908 admission and full exhaustive mode required")');
  replace("current_first_image_admission",
   'built, _ = common.admit_build(REPOSITORY, a.build)',
   'built, _ = current_build_admission(a.build)');
  replace("actual_current64_object_population",
   'assert len(objects) == 16',
   'assert len(objects) == 64');
  replace("current_second_image_admission",
   'second, _ = common.admit_build(REPOSITORY, a.second_build)',
   'second, _ = current_build_admission(a.second_build)');
  replace("keep_current_f32_and_start_distinct_historical_f64_session",
   '            raw = struct.pack("<4d", -1., 0., 1., 2.)',
   '            finish(s,name)\n            name = "legacy-f64-fallback"\n            s = wire.Session(a.predecessor_build / "heptatorch", directory=a.output / name)\n            sessions.append(s)\n            count.initialize(prod, wire, s, Memory, life)\n            raw = struct.pack("<4d", -1., 0., 1., 2.)');
  const op={half_tanh:15,half_sigmoid:14,half_exp:12}[family];
  replace("explicit_historical_f64_refusal_provenance",
   '            fallback_rows.append({"dtype":4,"operation":'+op+',"retained_refusal_status":7,"owner_unchanged":True})\n            finish(s,name)',
   '            fallback_rows.append({"dtype":4,"operation":'+op+',"retained_refusal_status":7,"owner_unchanged":True,\n                                  "image_role":"historical_predecessor","image_sha256":old_image})\n            finish(s,name,old_image)');
  replace("complete_actual_current_and_legacy_roles",
   '                "two_cold_builds_identical": bool(a.second_build), "objects": objects,',
   '                "two_cold_builds_identical": bool(a.second_build), "objects": objects,\n                "current_image_objects":64,\n                "original72_refusal_image_role":"historical_predecessor",\n                "original_f64_refusal_image_role":"historical_predecessor",\n                "current_f32_fallback_image_role":"current3908",\n                "current_f64_positive_qualification_in_this_report":False,\n                "historical_predecessor_source_sha256":sha(old_source),\n                "historical_predecessor_native_sha256":old_image,');
  let inverse=raw;for(const edit of [...edits].reverse()){
   const p=edit.character_offset;if(inverse.slice(p,p+edit.after.length)!==edit.after)throw Error("full inverse target");
   inverse=inverse.slice(0,p)+edit.before+inverse.slice(p+edit.after.length);
   if(U.identity(inverse).sha256!==edit.input.sha256)throw Error("full inverse identity");
  }
  if(inverse!==before)throw Error("full original inverse");
  files.push({path:"tools/current_runtime/main3908_half_exhaustive_v1/"+family+".py",raw,pin:{blob_sha:G(raw,U),...U.identity(raw)}});
  ledgers.push({family,original:original.pin,derived:files[files.length-1].pin,complete_before:before,complete_after:raw,edits,whole_forward:true,whole_reverse:true});
 }
 return {schema:"heptatorch.main3908.half-exhaustive.observer-derivation.v1",files,complete_derivations:ledgers,CPython_executed:false,native_executed:false,Torch_executed:false,old_three_observers_unchanged:true};
}