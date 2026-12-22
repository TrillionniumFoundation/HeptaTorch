function buildDepth3Runner(base, additions) {
 const head="def main():";
 const at=base.indexOf(head);
 if(at<0 || base.indexOf(head,at+1)!==-1)throw Error("unique baseline main");
 if(additions.length!==14672||!additions.startsWith("def depth3_plan():\n")||!additions.endsWith("\n\n\n"))throw Error("complete transferred five-function draft");
 let main=base.slice(at);
 const changes=[];
 const replace=(old,neu,count)=>{
  const actual=main.split(old).length-1;
  if(actual!==count)throw Error("main literal occurrence: "+JSON.stringify(old)+" "+actual);
  changes.push({old,new:neu,occurrences:count}); main=main.split(old).join(neu);
 };
 replace(".nested-binary.",".nested-binary-depth3.",3);
 replace("NESTED_BINARY","NESTED_BINARY_DEPTH3",2);
 replace("plan()","depth3_plan()",4);
 replace("len(depth3_plan()) == 81","len(depth3_plan()) == 153",1);
 replace('built["private_probe"]["actual_relocations"] == 31782','built["private_probe"]["actual_relocations"] == 31801',1);
 replace('            if case["kind"] == "batch-saved-rollback":',
 '            if case["kind"] == "depth3-numeric":\n                result = depth3_numeric(active, case, R)\n            elif case["kind"] in ("depth3-saved-depth1", "depth3-saved-depth2",\n                                 "depth3-saved-batch-rollback"):\n                result = depth3_saved(active, case, R)\n            elif case["kind"] == "seed-retain-depth-boundaries":\n                result = depth3_boundary(active, case, R)\n            elif case["kind"] == "batch-saved-rollback":',1);
 replace('len(report["sessions"]) == 81','len(report["sessions"]) == 153',1);
 replace("complete actual81 and nine original owned-entry controls","complete actual153 and nine original owned-entry controls",1);
 replace('        report["error"] = traceback.format_exc()\n',
 '        report["error"] = traceback.format_exc()\n        failed_case = getattr(error, "complete_depth3_case", None)\n        if failed_case is not None:\n            report["complete_cases"].append(failed_case)\n',1);
 replace("cases=81","cases=153",1);
 const after=base.slice(0,at)+additions+main;
 function split(text) {
  const starts=[...text.matchAll(/^def ([a-zA-Z_][a-zA-Z_0-9]*)\(/gm)].map(m=>({name:m[1],offset:m.index}));
  const funcs={};
  starts.forEach((s,i)=>{if(funcs[s.name])throw Error("repeated function");funcs[s.name]=text.slice(s.offset,i+1<starts.length?starts[i+1].offset:text.length);});
  return funcs;
 }
 const beforeFunctions=split(base),afterFunctions=split(after);
 const preserved=[];
 for(const [name,body] of Object.entries(beforeFunctions))if(name!=="main"){
  if(afterFunctions[name]!==body)throw Error("changed original non-main function "+name);
  preserved.push(name);
 }
 if(preserved.length!==12)throw Error("fixed twelve preserved original functions");
 const added=Object.keys(afterFunctions).filter(n=>!(n in beforeFunctions));
 if(JSON.stringify(added)!==JSON.stringify(["depth3_plan","depth3_graph","depth3_numeric","depth3_saved","depth3_boundary"]))throw Error("exact five added functions");
 let restoredMain=main;
 for(const e of [...changes].reverse()){
  if(restoredMain.split(e.new).length-1!==e.occurrences)throw Error("inverse occurrence "+e.new);
  restoredMain=restoredMain.split(e.new).join(e.old);
 }
 const restored=base.slice(0,at)+restoredMain;
 if(restored!==base)throw Error("whole runner inverse");
 return {schema:"heptatorch.f64.depth3-runner.source-derivation.v1",complete_before:base,complete_additions:additions,complete_after:after,complete_restored:restored,ordered_main_edits:changes,original_non_main_functions_preserved:preserved,added_functions:added,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
