function deriveF64MeanPublicAPI(I,B,H) {
  const checks=[];
  function need(ok,name){if(!ok)throw Error(name);checks.push({name,status:"PASS"});}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function ident(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
  function read(pin){const s=B[pin.blob_sha];need(typeof s==="string","whole input "+pin.path);need(same(H.identity(s),ident(pin)),"three identities "+pin.path);need(H.utf8(s).length===s.length,"ASCII byte offsets "+pin.path);return s;}
  function apply(s,e,record){
    const needle=e.before||e.anchor;
    need(typeof needle==="string"&&needle.length>0,"nonempty exact anchor "+e.role);
    const at=s.indexOf(needle);
    need(at>=0&&s.indexOf(needle,at+1)<0,"one exact position "+e.role);
    const after=s.slice(0,at)+e.after+s.slice(at+e.before.length);
    const row={role:e.role,kind:e.before?"replace":"insert",offset_bytes:at,before:e.before,after:e.after};
    if(e.anchor)row.anchor=e.anchor;
    record.push(row);
    need(after.slice(at,at+e.after.length)===e.after,"complete forward "+e.role);
    return after;
  }
  function inverse(s,edits){for(const e of [...edits].reverse()){need(s.slice(e.offset_bytes,e.offset_bytes+e.after.length)===e.after,"complete inverse segment "+e.role);s=s.slice(0,e.offset_bytes)+e.before+s.slice(e.offset_bytes+e.after.length);}return s;}
  function methods(s){
    const heads=[...s.matchAll(/^(class|def) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*$/gm)];
    const result={};
    for(const m of s.matchAll(/^    def ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\):\n/gm)){
      const owner=heads.filter(h=>h.index<m.index).slice(-1)[0];
      if(!owner||owner[1]!=="class")continue;
      let end=m.index+m[0].length;
      while(end<s.length){const n=s.indexOf("\n",end),last=n<0?s.length:n+1,line=s.slice(end,n<0?s.length:n);if(line.trim()&&!line.startsWith("     "))break;end=last;}
      const base=owner[2]+"."+m[1];
      let key=base,ordinal=1;
      while(key in result){ordinal+=1;key=base+"#"+ordinal;}
      need(ordinal<=2,"complete method including property setter "+key);
      result[key]=s.slice(m.index,end).replace(/\n+$/,"\n");
    }
    return result;
  }
  need(I.schema==="heptatorch.f64.mean-ad.public-api-input.v1","input schema");
  const canonical=read(I.canonical_runtime),runtime=read(I.runtime_before),f32=read(I.f32_candidate),f32Component=JSON.parse(read(I.f32_component)),init=read(I.package_init_before);
  need(same(ident(f32Component.canonical_before),ident(I.canonical_runtime))&&same(ident(f32Component.candidate_after),ident(I.f32_candidate)),"fixed seven-edit F32 component endpoints");
  need(f32Component.edits.length===7,"seven existing F32 edits");
  const oldMethods=methods(canonical),runtimeMethods=methods(runtime);
  need(canonical.replace(oldMethods["Runtime._load"],runtimeMethods["Runtime._load"])===runtime,"execution runtime differs only in the original complete load method");
  let fromCanonical=canonical;const donorEdits=[];
  for(const e of f32Component.edits)fromCanonical=apply(fromCanonical,e,donorEdits);
  need(fromCanonical===f32,"original F32 seven-edit whole forward");
  need(inverse(f32,donorEdits)===canonical,"original F32 seven-edit whole inverse");
  let current=runtime;const edits=[];
  for(const e of f32Component.edits)current=apply(current,e,edits);
  const f32OnCurrent=current;
  need(f32.replace(oldMethods["Runtime._load"],runtimeMethods["Runtime._load"])===f32OnCurrent,"current execution load with all exact F32 donor operations");
  need(I.runtime_edits.length===5&&I.init_edits.length===2,"only five public scope additions and two package export edits");
  for(const e of I.runtime_edits)current=apply(current,e,edits);
  let newInit=init;const initEdits=[];
  for(const e of I.init_edits)newInit=apply(newInit,e,initEdits);
  need(edits.length===12,"seven donor plus five public edits");
  const restoredRuntime=inverse(current,edits),restoredInit=inverse(newInit,initEdits);
  need(restoredRuntime===runtime&&restoredInit===init,"complete actual execution runtime and installed package inverse");
  const currentMethods=methods(current),f32Methods=methods(f32OnCurrent);
  const preserved=[];
  for(const [name,body]of Object.entries(runtimeMethods)){if(name==="Tensor.sum"||name==="Runtime._sum")continue;need(currentMethods[name]===body,"original execution method preserved "+name);preserved.push({name,identity:H.identity(body)});}
  const preservedF32=[];
  for(const name of ["Tensor.sum","Runtime._sum","Runtime._mean_dimensions"]){need(currentMethods[name]===f32Methods[name],"complete inherited F32 method preserved "+name);preservedF32.push({name,identity:H.identity(currentMethods[name])});}
  const dispatch=I.runtime_edits.find(e=>e.role==="Runtime._mean F64 dispatch");
  need(currentMethods["Runtime._mean"].replace(dispatch.after,dispatch.before)===f32Methods["Runtime._mean"],"original F32 mean body recovered by the one F64 branch inverse");
  const doc=I.runtime_edits.find(e=>e.role==="Tensor.mean public scope");
  need(currentMethods["Tensor.mean"].replace(doc.after,doc.before)===f32Methods["Tensor.mean"],"original Tensor mean delegation unchanged");
  need(currentMethods["Runtime._load"]===runtimeMethods["Runtime._load"],"complete current execution admission unchanged");
  need(!currentMethods["Runtime._mean_f64_global_locked"].includes("_grad_acquires"),"gradient getter ownership flag unchanged");
  need((currentMethods["Runtime._mean_f64_global_locked"].match(/_exchange_locked/g)||[]).length===1&&currentMethods["Runtime._mean_f64_global_locked"].includes("[(4, 8, value._handle)]"),"one actual mean command");
  need(newInit.includes("NativeError, tensor, empty, mean,")&&newInit.includes('"empty", "mean",'),"installed import and public export");
  const outputs=[
   {path:I.output_runtime,installed_relative:"heptatorch/tensors.py",before:I.runtime_before,after:{path:I.output_runtime,...H.identity(current)},edits,before_whole:runtime,after_whole:current,whole_inverse:restoredRuntime},
   {path:I.output_init,installed_relative:"heptatorch/__init__.py",before:I.package_init_before,after:{path:I.output_init,...H.identity(newInit)},edits:initEdits,before_whole:init,after_whole:newInit,whole_inverse:restoredInit}
  ];
  const functionalMethods={};
  for(const name of ["Tensor.sum","Runtime._sum","Tensor.mean","Runtime._mean","Runtime._mean_dimensions","Runtime._mean_f64_global_locked"]){functionalMethods[name]={before:runtimeMethods[name]||"",after:currentMethods[name],before_identity:H.identity(runtimeMethods[name]||""),after_identity:H.identity(currentMethods[name])};}
  return {schema:"heptatorch.f64.mean-ad.public-api-complete-derivation.v1",status:"PASS_COMPLETE_SOURCE_FORWARD_INVERSE",inputs:I,outputs,
    complete_functional_methods:functionalMethods,preserved_execution_methods:preserved,preserved_F32_methods:preservedF32,
    current_execution_load:{before_identity:H.identity(runtimeMethods["Runtime._load"]),after_identity:H.identity(currentMethods["Runtime._load"]),unchanged:true},
    complete_checks:checks,check_count:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,HIA_compiler_executed:false,
    loader_scope:"The existing current _load is unchanged. A separate actual 4012 admission and complete installed-init execution are required for tracked F64 qualification.",
    canonical_installation_modified:false,branch_ref_updated:false};
}
