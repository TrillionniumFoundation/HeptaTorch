function replayNoWriteClosure(assets,B,E){
 const check=eval("("+assets.checker+")"),negative=eval("("+assets.negative_checker+")"),inv=assets.effect_guard_inverse;
 if(B.pin(inv.before.text).bytes!==inv.before.bytes||B.pin(inv.before.text).sha256!==inv.before.sha256||B.pin(inv.after.text).bytes!==inv.after.bytes||B.pin(inv.after.text).sha256!==inv.after.sha256)throw Error("whole checker pins");
 const a=inv.edit.before_fragment,b=inv.edit.after_fragment;
 if(inv.before.text.split(a).length!==2||inv.after.text.split(b).length!==2||inv.before.text.replace(a,b)!==inv.after.text||inv.after.text.replace(b,a)!==inv.before.text||assets.checker!==inv.after.text)throw Error("entire checker forward and inverse");
 const old=eval("("+inv.before.text+")")(assets.input,B),actual=check(assets.input,B);
 if(E(old)!==E(actual)||E(actual)!==E(assets.actual))throw Error("entire positive result");
 const negatives=negative(check,assets.input,assets.putw,B,E);
 if(E(negatives)!==E(assets.negatives))throw Error("entire negative result");
 return{schema:"r54.c8fd.readonly-closure.replay.v1",status:"PASS_ENTIRE_POSITIVE_AND_NEGATIVE_REPLAY",function_count:actual.function_count,complete_body_bytes:actual.total_function_bytes,negative_count:negatives.count,all_negative_mutations_fully_repinned:true,forward_and_inverse:true,positive_result:B.pin(E(actual)),negative_result:B.pin(E(negatives)),model_or_native_executed:false};
}
