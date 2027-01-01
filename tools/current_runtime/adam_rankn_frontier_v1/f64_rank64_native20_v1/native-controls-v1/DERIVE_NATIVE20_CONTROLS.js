"use strict";
module.exports = function(c,originals){
 const result={},relations=[];
 function patch(name,source,edits){
  let after=source;const rows=[];
  for(const [before,next,count=1]of edits){
   if(after.split(before).length-1!==count||before===next)throw Error(name+" original exact edit");
   after=after.split(before).join(next);rows.push({before,after:next,count});
  }
  let reverse=after;for(const h of rows.slice().reverse()){
   if(reverse.split(h.after).length-1!==h.count)throw Error(name+" inverse count");
   reverse=reverse.split(h.after).join(h.before);
  }
  if(reverse!==source)throw Error("whole inverse");result[name]=after;relations.push({path:name,before_utf8:source,after_utf8:after,edits:rows,whole_forward_reverse_equal:true});
 }
 const tuple=p=>"("+p.bytes+","+JSON.stringify(p.sha256)+")";
 patch("CHECK_NATIVE_ADAM_F64_RANK64_20.v1.py",originals.worker,[
 ['"""Actual public F64-inline Adam24 against the frozen216-stage Torch reference; no VM or Torch."""','"""Actual public F64 rank5..64 Adam20 against the frozen180-stage reference; no VM or Torch."""'],
 ['PLAN_PIN=(37208,"9c11d60e88909eaf175e5d81fcc3be4162c70b02ed996049e0c17459c2273d05")','PLAN_PIN=(46377,"4f001b10387c0de22473d329ffdf5764aa964e09e17ce8681db14de2c7c867b4")'],
 ['REFERENCE_PIN=(1660838,"39833f98a41c4db8cb7c05dc90a1c874132cad8fe3c49f7884c47b998d6b80e6")','REFERENCE_PIN=(2230675,"b189905c0ce527d502467b84e0b3b8536ed56a60453f7ef687c11e0cce2648c0")'],
 ['CLIENT_MANIFEST_PIN=(2683,"a071a944787fe8dfa0651f93a035ab642f229f1009a072a044e7dfd801a6e256")','CLIENT_MANIFEST_PIN=(2683,"301bc3429637d2f37d610bc9de4faa8da1feaac4b27affcd6d9c6dae49330ca4")'],
 ['IMAGE_PIN=(16445440,"c414114764ee30c3d9bd547b535aa69c0c8cf548c158aaae96c9defa08c9b439")','IMAGE_PIN='+tuple(c.image)],
 ['PROFILE_PIN=(123645,"67f382160f55fc94efeb8505be4cc3b669dbda825f5eb33af173fa813193caf6")','PROFILE_PIN='+tuple(c.profile)],
 ['original120-second complete AdamF64-24 cohort','original120-second complete AdamF64-rank64-20 cohort'],
 ['heptatorch.adam-f64.actual-native24.v1','heptatorch.adam-f64-rank64.actual-native20.v1'],
 ['heptatorch.adam-f64.native65-image-binding.v1','heptatorch.adam-f64-rank64.native65-image-binding.v1'],
 ['binding["runtime"]["content"]["sha256"]=="fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac" and binding["runtime"]["content"]["bytes"]==15868752','binding["runtime"]["content"]["sha256"]=='+JSON.stringify(c.runtime.sha256)+' and binding["runtime"]["content"]["bytes"]=='+c.runtime.bytes],
 ['reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL24_ADAM_F64_LIFECYCLES_ONLY"and len(plan["cases"])==len(reference["cases"])==24 and reference["completed_stages"]==216 and plan["F64_cases"]==20 and plan["F32_controls"]==4,"complete actual fixed24/216 reference"','reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL20_ADAM_F64_RANK64_LIFECYCLES_ONLY"and len(plan["cases"])==len(reference["cases"])==20 and reference["completed_stages"]==180 and plan["F64_cases"]==20 and plan["F32_controls"]==0,"complete actual fixed20/180 reference"'],
 ['PASS_ACTUAL_NATIVE_ADAM_F64_24_ALL216_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_ADAM_F64_RANK64_20_ALL180_FIXED_TORCH_STAGES',2],
 ['report["completed_cases"]==report["passed_cases"]==24 and report["completed_stages"]==report["public53_successes"]==216 and report["actual_Adam_steps"]==72','report["completed_cases"]==report["passed_cases"]==20 and report["completed_stages"]==report["public53_successes"]==180 and report["actual_Adam_steps"]==60'],
 ['FAIL_ACTUAL_NATIVE_ADAM_F64_24','FAIL_ACTUAL_NATIVE_ADAM_F64_RANK64_20']
 ]);
 patch("RUN_NATIVE_ADAM_F64_RANK64_20_ONCE.v1.py",originals.outer,[
 ['heptatorch.adam-f64.native24-request.v1','heptatorch.adam-f64-rank64.native20-request.v1'],
 ['q["cohort"]==dict(cases=24,stages=216)','q["cohort"]==dict(cases=20,stages=180)'],
 ['r.get("completed_cases")==r.get("passed_cases")==24 and r.get("completed_stages")==216','r.get("completed_cases")==r.get("passed_cases")==20 and r.get("completed_stages")==180']
 ]);
 patch("READ_COMPLETE_F64_RANK64_NATIVE_BINDING.v1.py",originals.reader,[
 ['"""Read completed fce3 F64-inline source113/native65 in full; no execution or new qualification."""','"""Read completed root-v2 F64 rank64 source113/native65 in full; no application execution."""'],
 ['PROFILE_PIN=(123645,"67f382160f55fc94efeb8505be4cc3b669dbda825f5eb33af173fa813193caf6")','PROFILE_PIN='+tuple(c.profile)],
 ['RUNTIME_PIN=(15868752,"fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac")','RUNTIME_PIN='+tuple(c.runtime)],
 ['BUILD_PIN=(107424,"f68fcf8a484db365e43fb7636be43e10dfd96f7b0280556a0b5f618211a05888")','BUILD_PIN='+tuple(c.build)],
 ['IMAGE_PIN=(16445440,"c414114764ee30c3d9bd547b535aa69c0c8cf548c158aaae96c9defa08c9b439")','IMAGE_PIN='+tuple(c.image)],
 ['NATIVE_REPORT_PIN=(217081,"9bfd12a7445b9619f89e756d0aa76b60bf6a63485e4bd4cae1aaff76787780a3")','NATIVE_REPORT_PIN='+tuple(c.native_report)],
 ['COUNTS=dict(functions=4540,blocks=44506,instructions=210354,units_planned=64)','COUNTS=dict(functions=4540,blocks='+c.counts.blocks+',instructions='+c.counts.instructions+',units_planned=64)'],
 ['heptatorch.adam-f64.prepare-readonly-image.v1','heptatorch.adam-f64-rank64.prepare-readonly-image.v1'],
 ['heptatorch.adam-f64.native65-image-binding.v1','heptatorch.adam-f64-rank64.native65-image-binding.v1']
 ]);
 return {files:result,relations};
};
