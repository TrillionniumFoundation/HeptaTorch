function createNesterovAssertionFix(H) {
 function run(I,B) {
  const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,passed:true});}
  function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","complete input "+p.path);need(["blob_sha","bytes","sha256"].every(k=>H.identity(raw)[k]===p[k]),"three identities "+p.path);return raw;}
  const before=read(I.original),reader=read(I.strict_reader),observer=read(I.observer),backend=read(I.backend);
  const old='    elif name == "sgd-nesterov-maximize":\n        opt = optimizer("SGD", [m.p], momentum=0.5, nesterov=True,\n                        maximize=True, weight_decay=0.125)\n        for unused in range(2):\n            opt.zero_grad()\n            backward(m.p, False)\n            opt.step()\n        snap("parameter_after", m.p); saved("optimizer_state", opt)\n';
  const replacement=old.replace("            opt.step()\n",'            need(opt.step() is None,\n                 "Nesterov maximize step without closure returns None")\n');
  need(before.split(old).length===2,"one exact original Nesterov branch");
  need(!old.includes("need("),"original branch has no explicit scenario assertion");
  need(reader.includes('and type(row["assertions"]) is list and row["assertions"]'),"strict reader requires nonempty assertion list");
  need(observer.includes('and all(row["passed"] is True for row in value["assertions"])'),"producer original all assertions predicate remains exact");
  need(backend.includes('kind = "pinned-Torch"'),"original fixed reference backend label");
  const offset=before.indexOf(old),after=before.slice(0,offset)+replacement+before.slice(offset+old.length);
  need(after.split(replacement).length===2,"one exact corrected Nesterov branch");
  need(after.replace(replacement,old)===before,"complete file exact inverse");
  need(old.match(/opt\.step\(\)/g).length===1&&replacement.match(/opt\.step\(\)/g).length===1,"one same real step call per each of the original two iterations");
  need(old.match(/range\(2\)/g).length===1&&replacement.match(/range\(2\)/g).length===1,"original two iterations exact");
  const start=before.indexOf("def scenario(B, name):"),end=before.indexOf("\n\ndef comparison_view",start);
  need(start>=0&&end>start,"complete original legacy function extent");
  const originalFunction=before.slice(start,end),newEnd=after.indexOf("\n\ndef comparison_view",start),candidateFunction=after.slice(start,newEnd);
  need(candidateFunction.replace(replacement,old)===originalFunction,"complete original function exact inverse");
  need(after.slice(0,offset)===before.slice(0,offset)&&after.slice(offset+replacement.length)===before.slice(offset+old.length),"all other complete source bytes unchanged");
  const component={schema:"heptatorch.optimizer.nesterov-nonempty-assertions-component.v1",production_path:I.original.path,before_pin:I.original,after_identity:H.identity(after),complete_before_UTF8:before,complete_after_UTF8:after,complete_restored_UTF8:after.replace(replacement,old),edits:[{offset_bytes:H.utf8(before.slice(0,offset)).length,before:old,after:replacement}],complete_legacy_function_before:originalFunction,complete_legacy_function_after:candidateFunction,complete_legacy_function_restored:candidateFunction.replace(replacement,old),strict_reader_unchanged:I.strict_reader,observation_orchestration_unchanged:I.observer,backend_unchanged:I.backend,actual_math_and_native_executed_by_generator:false,scope:"Wrap each of the two already executed real opt.step calls in the original need helper and preserve its None-return assertion. No tensor arithmetic, population, reader gate or failure policy changes."};
  const result={schema:"heptatorch.optimizer.nesterov-nonempty-assertions-generation.v1",checks,check_count:checks.length,original:I.original,candidate:{path:I.candidate_path,...H.identity(after)},component_identity:H.identity(JSON.stringify(component,null,2)+"\n"),actual_CPython_executed:false,actual_native_executed:false,actual_Torch_executed:false};
  return {candidate:after,component:JSON.stringify(component,null,2)+"\n",result:JSON.stringify(result,null,2)+"\n"};
 }
 return {run};
}
