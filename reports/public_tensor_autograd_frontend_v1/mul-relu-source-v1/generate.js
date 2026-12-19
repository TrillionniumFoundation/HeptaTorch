function generatePublicTensorMulReluSources(input,U){
 const keys=["core","observers","wire","admission","metadata"];
 if(JSON.stringify(Object.keys(input.complete_stage_sources))!==JSON.stringify(keys))throw Error("exact five ordered source stages");
 const state=new Function("return ("+input.complete_shared_generator+");")()(input,U);
 for(const key of keys)new Function("return ("+input.complete_stage_sources[key]+");")()(state,input);
 return state.finish();
}
