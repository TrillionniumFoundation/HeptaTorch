function derive8b83V2Controls(old,C,H){
 const need=C.need,pin=s=>H(C.bytes(s)),stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x,enc=x=>JSON.stringify(stable(x),null,2)+"\n",compact=x=>JSON.stringify(x);
 const oldPrefix="tools/current_runtime/current8b83_mov32_f64_rank64_release_ci_v1",prefix="tools/current_runtime/current8b83_mov32_f64_rank64_release_ci_v2",out={...old},relations={};
 function replace(name,edits){const before=old[name];need(typeof before==="string","whole original "+name);let after=before;for(const e of edits){need(after.split(e.before).length-1===e.count,"unique forward "+name);after=after.split(e.before).join(e.after);}let reverse=after;for(const e of [...edits].reverse()){need(reverse.split(e.after).length-1===e.count,"unique reverse "+name);reverse=reverse.split(e.after).join(e.before);}need(reverse===before,"whole inverse "+name);out[name]=after;relations[name]={before:pin(before),after:pin(after),before_utf8:before,after_utf8:after,edits,whole_forward_equal:true,whole_reverse_equal:true};return after;}
 const sup=replace("frozen/SUPERVISED65.py",[{before:" assert imported_calls==26768\n",after:" assert imported_calls==26770\n",count:1}]);
 replace("frozen/ADMIT_CURRENT_CI.py",[{before:'machine["imported_call_occurrences"]==26768',after:'machine["imported_call_occurrences"]==26770',count:1}]);
 const mach=replace("frozen/MACHINE64.py",[{before:"EXPECTED_SUPERVISOR = "+compact(pin(old["frozen/SUPERVISED65.py"]))+"\n",after:"EXPECTED_SUPERVISOR = "+compact(pin(sup))+"\n",count:1}]);
 const om=pin(old["frozen/MACHINE64.py"]),nm=pin(mach);
 replace("frozen/CI.template.py",[{before:'MACHINE_PIN = ('+om.bytes+', "'+om.sha256+'")\n',after:'MACHINE_PIN = ('+nm.bytes+', "'+nm.sha256+'")\n',count:1}]);
 const prior=JSON.parse(old["frozen/CONTROL_SOURCE_RELATIONS.json"]);
 for(const name of["SUPERVISED65.py","ADMIT_CURRENT_CI.py","MACHINE64.py","CI.template.py"]){const r=prior[name],r2=relations["frozen/"+name];need(r.after_utf8===r2.before_utf8&&compact(r.after)===compact(r2.before),"complete existing five-control chain");r.after_utf8=r2.after_utf8;r.after=r2.after;r.edits.push(...r2.edits);}
 out["frozen/CONTROL_SOURCE_RELATIONS.json"]=enc(prior);
 const driver=replace("RELEASE_CI.py",[{before:oldPrefix,after:prefix,count:1},{before:"heptatorch.current8b83-mov32-f64-rank64.release-ci.complete-inputs.v1",after:"heptatorch.current8b83-mov32-f64-rank64.release-ci.complete-inputs.v2",count:1}]);
 out["frozen/PREVIOUS_MOV32_CI.py"]=old["RELEASE_CI.py"];
 out["COMPLETE_DRIVER_DERIVATION.json"]=enc({...relations["RELEASE_CI.py"],schema:"heptatorch.current8b83.v1-to-v2.driver-complete-identity-inverse.v1",reason:"Independent v2 prefix and manifest schema only. Source/toolchain/native/machine/final algorithms unchanged."});
 const insert=String.raw` # Run the two exact production population predicates without starting either main entry.
 population_controls=[]
 machine_counts=[n for n in machine_tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="EXPECTED_COUNTS"for t in n.targets)]
 need(len(machine_counts)==1,"one complete machine population binding")
 machine_population=ast.literal_eval(machine_counts[0].value)
 need(type(machine_population["external_calls"])is int and machine_population["external_calls"]==26770,"fixed actual8b83 imported-call population")
 expected_sup=ast.parse("assert imported_calls==26770").body[0]
 sup_population=[n for n in ast.walk(sup_tree)if isinstance(n,ast.Assert)and any(isinstance(q,ast.Name)and q.id=="imported_calls"for q in ast.walk(n))]
 need(len(sup_population)==1 and ast.dump(sup_population[0],include_attributes=False)==ast.dump(expected_sup,include_attributes=False),"one exact native producer population assertion")
 admission_tree=ast.parse(f("ADMIT_CURRENT_CI.py"))
 admission_population=[n for n in ast.walk(admission_tree)if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="need"and any(isinstance(q,ast.Subscript)and isinstance(q.value,ast.Name)and q.value.id=="machine"and isinstance(q.slice,ast.Constant)and q.slice.value=="imported_call_occurrences"for q in ast.walk(n))]
 expected_admission=ast.parse('need(proof==outer["machine"]["machine_proof_readback"]and machine["imported_call_occurrences"]==26770 and machine["stack"]["required_stack_bytes"]==470272 and machine["original_limits"]==CAPS,"whole original machine proof and current bounded stack")').body[0]
 need(len(admission_population)==1 and ast.dump(admission_population[0],include_attributes=False)==ast.dump(expected_admission,include_attributes=False),"one exact final-admission population predicate; adjacent proof/stack/cap joins retained")
 for which,node in(("native",sup_population[0]),("final",admission_population[0])):
  for value in(26770,26768,26769,26771,0,-1):
   env={"need":need,"imported_calls":value,"proof":{"original":"fixture"},"outer":{"machine":{"machine_proof_readback":{"original":"fixture"}}},"machine":{"imported_call_occurrences":value,"stack":{"required_stack_bytes":470272},"original_limits":C.CAPS},"CAPS":C.CAPS}
   rejected=False
   try:exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)],type_ignores=[])),"<exact-"+which+"-population>","exec"),env)
   except(AssertionError,ValueError):rejected=True
   need(rejected==(value!=26770),"exact production population rejection "+which+" "+str(value))
   population_controls.append({"entry":which,"value":value,"accepted":not rejected,"whole_original_AST_statement_executed":True})
`;
 replace("CHECK_RELEASE_CI_PREFLIGHT.py",[
  {before:"DRIVER="+compact(pin(old["RELEASE_CI.py"]))+"\n",after:"DRIVER="+compact(pin(driver))+"\n",count:1},
  {before:' both={name:run_relation(name,source82,after)for name in("producer","reader")}\n',after:insert+' both={name:run_relation(name,source82,after)for name in("producer","reader")}\n',count:1},
  {before:'M.PREFIX+"/TRIGGER.v1.json"',after:'M.PREFIX+"/TRIGGER.v2.json"',count:1},
  {before:'"two_real_builder_relation_blocks":both,',after:'"two_real_builder_relation_blocks":both,"exact_native_and_final_population_controls":population_controls,',count:1}
 ]);
 out["COMPLETE_PREFLIGHT_DERIVATION.json"]=enc({...relations["CHECK_RELEASE_CI_PREFLIGHT.py"],schema:"heptatorch.current8b83.complete-preflight-v1-v2-relation.v1",new_checks:"Exact original native and final population AST: each accepts26770 and refuses stale26768 plus four other integers. Original26metadata/6relation/9image controls unchanged.",Python_execution_observed:false});
 out["V1_V2_CONTROL_PATCHES.json"]=enc({schema:"heptatorch.current8b83.full-v1-v2-control-patches.v1",controls:Object.fromEntries(Object.entries(relations).filter(([k])=>k.startsWith("frozen/"))),native_computational_block_changed:true,final_admission_computational_block_changed:true,changes_restricted_to_two_fixed_population_literals_and_dependent_control_pins:true,full_SOURCE_admission:null,runtime_qualified:false});
 return {files:out,relations,prefix,original_prefix:oldPrefix,native_executed:false};
}
