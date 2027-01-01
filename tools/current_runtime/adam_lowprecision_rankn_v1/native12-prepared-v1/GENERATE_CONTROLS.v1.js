function generate(original,pins) {
  if(!pins||pins.runtime?.sha256!=="bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b"||pins.runtime?.bytes!==16091283)throw Error("exact bcf7293 source binding required");
  const wantProfile={bytes:29401,sha256:"9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d"};
  if(JSON.stringify(pins.profile)!==JSON.stringify(wantProfile))throw Error("exact source PROFILE required");
  for(const k of ["image","build","native_report"])if(!Number.isSafeInteger(pins[k]?.bytes)||pins[k].bytes<=0||!/^\x5ba-f0-9\x5d{64}$/.test(pins[k].sha256))throw Error("complete actual pin missing "+k);
  if(pins.image.bytes>16777216||pins.actual_native65_status!=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"||pins.actual_native65_exit!==0||pins.source_units!==64||pins.actual_native_processes!==65)throw Error("actual original full65 gate required before binding");
  const pyPin=p=>"("+p.bytes+","+JSON.stringify(p.sha256)+")";
  const out={},relations=[];
  function derive(key,name,fn) {
    const before=original[key];if(typeof before!=="string")throw Error("complete original absent "+key);
    let value=before;const edits=[];
    function R(a,b,n=1){if(!a||a===b)throw Error("non-edit");const c=value.split(a).length-1;if(c!==n)throw Error(name+" unique edit count "+c+"/"+n+" "+a.slice(0,80));edits.push({before:a,after:b,occurrences:n});value=value.split(a).join(b);}
    fn(R);
    let inverse=value;for(const e of [...edits].reverse()){if(e.after==="")throw Error("empty reverse requires position");if(inverse.split(e.after).length-1!==e.occurrences)throw Error("inverse multiplicity");inverse=inverse.split(e.after).join(e.before);}
    if(inverse!==before)throw Error("whole control inverse");
    out[name]=value;relations.push({source:key,target:name,before,after:value,edits,whole_forward_and_inverse_equal:true});
  }
  derive("CHECK_NATIVE_ADAM_LOWP8.v3.py","CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py",R=>{
    R("Actual lowprecision inline Adam8 against eight declared cases of the complete fixed12 reference; no VM or Torch.","Actual lowprecision Adam12 including rank5 against all complete fixed12 reference cases; no VM or Torch.");
    R('CLIENT_MANIFEST_PIN=(2683,"2d55c0af581c88e16a962927f8269bd027e82a0dfd35e9ed9c8912bb2c9f6f97")','CLIENT_MANIFEST_PIN=(2683,"37962526aa012d4825a3bcd8ff1391f83b5543221b0d96bdb60ca39039eb9987")');
    R('IMAGE_PIN=(16515072,"317071454a185df56d813149389da46992c3f63f55ca0453164978b3f3d36b3f")',"IMAGE_PIN="+pyPin(pins.image));
    R('PROFILE_PIN=(137751,"cabc377f15f6d4ce0c30344dce7ce9969525db1b74b2dcf4359131a1c9200c5f")',"PROFILE_PIN="+pyPin(pins.profile));
    R("exact_original_lowprecision_inline_fallback","exact_original_lowprecision_rankn_fallback",2);
    R("and rank <= 4 and len(fields) == 14+2*rank","and rank <= 64 and len(fields) == 14+2*rank");
    R("    shape, strides = fields[14:14+rank], fields[14+rank:]","    need((rank <= 4 and geometry_hold == geometry_bytes == 0) or\n         (rank > 4 and geometry_hold != 0 and geometry_bytes == 64+16*rank),\n         'complete original inline or external rankN geometry ownership')\n    shape, strides = fields[14:14+rank], fields[14+rank:]");
    R('spec["rank"]<=4,"only predeclared inline Half/BFloat16 public construction"','spec["rank"]<=64,"only predeclared Half/BFloat16 public construction through rank64"');
    R('"ordinary F32 step or inline Half/BFloat16 parameter/moment"','"ordinary F32 step or rankN Half/BFloat16 parameter/moment"');
    R("original120-second complete lowprecision Adam8 admitted cohort","original120-second complete lowprecision Adam12 admitted cohort");
    R("heptatorch.adam-lowprecision.actual-native-inline8.v3-half-maximum-addcdiv","heptatorch.adam-lowprecision.actual-native-rankn12.v1");
    R('"e1fca132c5aec4645524464ad6b80fb7a7e2196d59bb3ae5243585b248ff5ce9" and binding["runtime"]["content"]["bytes"]==15949692','"bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b" and binding["runtime"]["content"]["bytes"]==16091283');
    R('  selected=[0,1,3,4,6,7,9,10];outside=[2,5,8,11]\n  need([x["case"]for x in plan["cases"]if x["rank"]<=4]==selected and [x["case"]for x in plan["cases"]if x["rank"]>4]==outside,"complete explicit supported/unsupported selection")\n  report["reference_total_cases"]=12;report["admitted_reference_indices"]=selected;report["known_unsupported_rank5_indices"]=outside;report["unsupported_counted_as_Torch_compatible"]=False',
      '  selected=list(range(12))\n  need([x["case"]for x in plan["cases"]]==selected and [x["case"]for x in plan["cases"]if x["rank"]==5]==[2,5,8,11],"all fixed cases and all four actual rank5 cases")\n  report["reference_total_cases"]=12;report["admitted_reference_indices"]=selected;report["covered_ranks"]=[0,4,5];report["rank17_rank64_numerical_qualification"]=False;report["unsupported_counted_as_Torch_compatible"]=False');
    R('==8 and report["completed_stages"]==report["public53_successes"]==72 and report["actual_Adam_steps"]==24','==12 and report["completed_stages"]==report["public53_successes"]==108 and report["actual_Adam_steps"]==36');
    R("PASS_ACTUAL_NATIVE_ADAM_LOWP_INLINE8_ALL72_FIXED_TORCH_STAGES","PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN12_ALL108_FIXED_TORCH_STAGES",2);
    R("FAIL_ACTUAL_NATIVE_ADAM_LOWP_INLINE8","FAIL_ACTUAL_NATIVE_ADAM_LOWP_RANKN12");
  });
  derive("RUN_NATIVE_ADAM_LOWP8_ONCE.v2.py","RUN_NATIVE_ADAM_LOWP_RANKN12_ONCE.v1.py",R=>{
    R("One fixed lowprecision inline Adam8 native cohort","One fixed lowprecision Adam12 native cohort including rank5");
    R("heptatorch.adam-lowprecision.native8-request.v1","heptatorch.adam-lowprecision.native-rankn12-request.v1");
    R("dict(cases=8,stages=72)","dict(cases=12,stages=108)");
    R('==8 and r.get("completed_stages")==72','==12 and r.get("completed_stages")==108');
  });
  derive("READ_COMPLETE_LOWP_NATIVE_BINDING.v3.py","READ_COMPLETE_RANKN_NATIVE_BINDING.v1.py",R=>{
    R("Read completed e1fca132 lowprecision source113/native65 in full","Read completed bcf7293f highrank lowprecision source113/native65 in full");
    R('PROFILE_PIN=(137751,"cabc377f15f6d4ce0c30344dce7ce9969525db1b74b2dcf4359131a1c9200c5f")',"PROFILE_PIN="+pyPin(pins.profile));
    R('RUNTIME_PIN=(15949692,"e1fca132c5aec4645524464ad6b80fb7a7e2196d59bb3ae5243585b248ff5ce9")',"RUNTIME_PIN="+pyPin(pins.runtime));
    R('BUILD_PIN=(109479,"e7517fcad4af70b4cbd7fbbcaa7c760f145ee7eed278aa13cc52040512f0013d")',"BUILD_PIN="+pyPin(pins.build));
    R('IMAGE_PIN=(16515072,"317071454a185df56d813149389da46992c3f63f55ca0453164978b3f3d36b3f")',"IMAGE_PIN="+pyPin(pins.image));
    R('NATIVE_REPORT_PIN=(227179,"8f9603bd96599996e0425d0b4eec5ca9949ee6a3517b0b4b19911a33000ec928")',"NATIVE_REPORT_PIN="+pyPin(pins.native_report));
    R("COUNTS=dict(functions=4581,blocks=44685,instructions=211173,units_planned=64)","COUNTS=dict(functions=4626,blocks=44972,instructions=212856,units_planned=64)");
    R('WORKER=(25028,"6204457c93e1a8427b0ec6736f18c734424713a1b98b3935afb8accc9ca8e2ca")',"WORKER="+pyPin(pins.control_hash(out["CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py"])));
    R('SUPERVISOR=(4574,"62ec1043d5a9495df791aec3ca26647fd69d488c4152e9be21e91e5210d306dc")',"SUPERVISOR="+pyPin(pins.control_hash(out["RUN_NATIVE_ADAM_LOWP_RANKN12_ONCE.v1.py"])));
    R('CLIENT_MANIFEST=(2683,"2d55c0af581c88e16a962927f8269bd027e82a0dfd35e9ed9c8912bb2c9f6f97")','CLIENT_MANIFEST=(2683,"37962526aa012d4825a3bcd8ff1391f83b5543221b0d96bdb60ca39039eb9987")');
    R("heptatorch.adam-lowprecision.prepare-readonly-image.v3-half-maximum-addcdiv","heptatorch.adam-lowprecision.prepare-readonly-rankn-image.v1");
    R('build["complete_core_bodies_matched"]==4581','build["complete_core_bodies_matched"]==4626');
  });
  return {files:out,relations,scope:"prepared only; never executes a compiler, linker, VM, native image or Torch",source_runtime:pins.runtime,source_profile:pins.profile,actual_image:pins.image};
}
