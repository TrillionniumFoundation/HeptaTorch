function buildDepth3Workflow(original,oldFixture,newFixture,oldF,newF) {
 let text=original; const edits=[];
 function change(old,neu,count) {
  const found=text.split(old).length-1;
  if(found!==count||old===neu)throw Error("Workflow literal count "+JSON.stringify(old)+": "+found+" != "+count);
  edits.push({old,new:neu,occurrences:found});text=text.split(old).join(neu);
 }
 const oldPrefix="continuation/f64_nested_binary_v1/native-qualification-v1/",newPrefix="continuation/f64_nested_binary_depth3_v1/native-qualification-v1/";
 change("hia-nested-binary-native-qualification","hia-nested-binary-depth3-native-qualification",3);
 for(const name of ["fixture-input.json","prepare.py","build.py","run.py","gate.py"]) {
  const old=oldPrefix+name,count=text.split(old).length-1;if(count<1)throw Error("Missing fixture path");
  change(old,newPrefix+name,count);
 }
 change('assert pin["path"]=="'+oldPrefix+'"+role+".py"','assert pin["path"]=="'+newPrefix+'"+role+".py"',1);
 for(const role of ["source_constructor","source_constructor_input","candidate_component"])change(oldF[role].path,newF[role].path,1);
 for(let i=0;i<oldF.candidate_units.length;i++) {
  const a=oldF.candidate_units[i],b=newF.candidate_units[i];if(a.name!==b.name)throw Error("Unit order changed");
  if(a.after.path!==b.after.path)change(a.after.path,b.after.path,1);
 }
 change(".nested-binary.",".nested-binary-depth3.",4);
 change("NESTED_BINARY","NESTED_BINARY_DEPTH3",2);
 change(oldFixture.sha256,newFixture.sha256,6);
 change('FIXTURE='+JSON.stringify({...oldFixture,path:newPrefix+"fixture-input.json",sha256:newFixture.sha256}),'FIXTURE='+JSON.stringify(newFixture),1);
 change('len(fixture["expected_case_names"])==len(set(fixture["expected_case_names"]))==81','len(fixture["expected_case_names"])==len(set(fixture["expected_case_names"]))==153',1);
 change("all81","all153",2); change("complete81","complete153",1);
 change('len(gate["complete_fixed_case_names"])==81','len(gate["complete_fixed_case_names"])==153',1);
 change('len(child["complete_cases"])==81','len(child["complete_cases"])==153',1);
 change("PASS_TWO_COLD_162_ISOLATED_NESTED_NATIVE_CASE_EXECUTIONS","PASS_TWO_COLD_306_ISOLATED_NESTED_DEPTH3_NATIVE_CASE_EXECUTIONS",1);
 change("successful_native_case_executions=162","successful_native_case_executions=306",1);
 change("FAIL_TWO_COLD_NESTED_NATIVE_JOIN","FAIL_TWO_COLD_NESTED_DEPTH3_NATIVE_JOIN",1);
 change("name: nested-binary-native-qualification-","name: nested-binary-depth3-native-qualification-",1);
 let restored=text;
 for(const e of [...edits].reverse()) {
  if(restored.split(e.new).length-1!==e.occurrences)throw Error("Workflow inverse count: "+e.new);
  restored=restored.split(e.new).join(e.old);
 }
 if(restored!==original)throw Error("Whole workflow inverse failed");
 return {after:text,edits,restored};
}
