function reviewMain3908SquareComponent(input,U){
"use strict";
const checks=[],cases=[],wordRows=[];const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=x=>U.identity(x);
function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
const C=JSON.parse(input.composition),S=JSON.parse(input.source_cut),after=C.complete_after,before=C.complete_before,old=JSON.parse(before.fixture),f=JSON.parse(after.fixture),add=JSON.parse(input.additions),profile=JSON.parse(after.profile),parentProfile=JSON.parse(before.profile);
need(C.status==="PASS_SOURCE_COMPOSITION_ONLY"&&S.status==="PASS_COMPLETE_SELECTED_SOURCE_ONLY","complete component and source cut identities");
need(C.Div_publication===null&&S.Div_publication===null,"no invented Div publication");
need(C.logical_Div_ready===S.logical_Div_ready,"one frozen logical parent");
need(input.baseline===before.baseline&&input.baseline===after.baseline,"all original baseline bytes unchanged");
need(same(U.identity(input.baseline),{bytes:3451,sha256:"8ab5893f5047ca20de2ec2a6a31833a700813981a23744a77e718ca585db879f"}),"fixed original eight baseline fixture");
need(f.cases.length===72&&old.cases.length===64&&add.cases.length===8,"full current and old case populations");
need(same(f.cases.slice(0,64),old.cases)&&same(f.cases.slice(64),add.cases),"whole prior cases retained and exactly eight appended");
need(same(f.host_rejections.slice(0,32),old.host_rejections)&&same(f.host_rejections.slice(32),add.host_rejections),"whole host refusals and exact three additions");
for(const k of Object.keys(old))if(k!=="cases"&&k!=="host_rejections")need(same(f[k],old[k]),"unchanged original fixture root field "+k);
function methods(raw){
 const lines=raw.split("\n"),out=[],classRows=[];let cls=null,classStart=-1,occ={};
 for(let i=0;i<lines.length;i++){
  const cl=/^class (NativeError|Tensor|Runtime)(?:\([^)]*\))?:$/.exec(lines[i]);
  if(cl){cls=cl[1];classStart=i;classRows.push(cls);occ={};continue;}
  if(cls&&/^\S/.test(lines[i])&&i!==classStart){cls=null;continue;}
  if(!cls)continue;
  const m=/^    def ([A-Za-z_][A-Za-z0-9_]*)\(/.exec(lines[i]);if(!m)continue;
  let start=i;while(start>classStart&&/^    @/.test(lines[start-1]))start--;
  let end=i+1;while(end<lines.length){if(/^\S/.test(lines[end])||/^    (?:def |@)/.test(lines[end]))break;end++;}
  while(end>i+1&&lines[end-1]==="")end--;
  const n=occ[m[1]]||0;occ[m[1]]=n+1;out.push({key:cls+"."+m[1]+"#"+n,body:lines.slice(start,end).join("\n")+"\n",name:m[1],class:cls});
 }
 need(same(classRows,["NativeError","Tensor","Runtime"]),"all three exact class domains");
 return out;
}
const oldMethods=methods(before.API),newMethods=methods(after.API),nm=Object.fromEntries(newMethods.map(x=>[x.key,x]));
need(oldMethods.length===77&&newMethods.length===79,"real ClassDef direct method counts77 to79, including NativeError");
for(const row of oldMethods)need(nm[row.key]?.body===row.body,"complete prior method unchanged "+row.key);
const extra=newMethods.filter(x=>!oldMethods.some(o=>o.key===x.key));need(same(extra.map(x=>x.key),["Tensor.square#0","Runtime._square#0"]),"only two new direct methods");
need((before.API.match(/^    def pairs\(items\):$/gm)||[]).length===1&&(after.API.match(/^    def pairs\(items\):$/gm)||[]).length===1,"one independent module-local decode pairs remains outside classes");
const square=nm["Runtime._square#0"].body,abs=nm["Runtime._abs#0"].body;
need(square===abs.replace("def _abs(","def _square(").replace("[(3, 26,","[(3, 16,").replace('"abs metadata failure cleanup: ','"square metadata failure cleanup: '),"complete existing unary lifecycle and error handler reused");
need(nm["Tensor.square#0"].body.includes("return self._live()._square(self)")&&!square.includes("_matmul_operand")&&!square.includes("_grad_acquires"),"native-only square call and no new selected ownership provenance");
need(!/\b(?:float|sum|pow)\(/.test(square)&&!square.includes("Math.")&&!square.includes("torch"),"production square has no arithmetic or Torch fallback");
need(profile.domain.square==="public3 operation16; shape-preserving native F32 square","explicit public3/op16 profile");
need(profile.autograd_contract.created_node_operations.at(-1)===51&&profile.autograd_contract.ordinary_operations.at(-1)==="square","exact new graph kind and operation");
const stripped=JSON.parse(after.profile);delete stripped.square_extension;delete stripped.domain.square;stripped.autograd_contract.created_node_operations.pop();stripped.autograd_contract.ordinary_operations.pop();stripped.autograd_contract.metadata_dtype_origin=stripped.autograd_contract.metadata_dtype_origin.replace("/div/square/gradient","/div/gradient");
need(same(stripped,parentProfile),"entire parent profile restored without new scope leakage");
need(profile.square_extension.nonfinite_runtime_or_Torch_equivalence_qualified===false&&profile.square_extension.Python_gradient_math===false&&profile.square_extension.actual_native_executed===false&&profile.square_extension.actual_reference_executed===false,"no unsupported runtime or nonfinite qualification");
let inverse={...after};
for(const e of C.complete_edits.slice().reverse()){let raw=inverse[e.file];need(same(id(raw),e.after_whole),"reverse whole input "+e.label);need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"reverse span "+e.label);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);need(same(id(raw),e.before_whole),"reverse whole output "+e.label);inverse[e.file]=raw;}
for(const k of Object.keys(before))need(inverse[k]===before[k],"complete source reverse "+k);
let forward={...before};
for(const e of C.complete_edits){let raw=forward[e.file];need(raw.slice(e.offset,e.offset+e.before.length)===e.before,"second forward exact span "+e.label);raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);need(same(id(raw),e.after_whole),"second forward whole "+e.label);forward[e.file]=raw;}
for(const k of Object.keys(after))need(forward[k]===after[k],"complete second forward "+k);
need(S.request[0]===3&&S.request[1]===16&&S.created_kind===51,"full original request and graph source path");
need(S.complete_selected_functions.length===234&&S.additional_complete_function_names.length===15&&S.complete_module_origins.length===38,"full source body and module populations");
need(S.scope.HIA_modified===false&&S.scope.whole_transitive_closure_claimed===false&&S.scope.actual_native_executed===false,"source evidence has an explicit finite boundary");
const by=Object.fromEntries(S.complete_selected_functions.map(x=>[x.name,x]));
need(by.opt_in_square_f32.body.includes('squared:u64 = call(w,w) {"function":"mulf"}'),"original finite forward order");
need(by.opt_in_square_f32_gradient_word.body.includes('tx:u64 = call(two,xo) {"function":"mulf"}')&&by.opt_in_square_f32_gradient_word.body.includes('product:u64 = call(gm,tm) {"function":"mulf"}'),"original finite backward two-product order");
need(by.record_body.body.includes("square_saves_input")&&by.incoming_gadd.body.includes('v169:u64 = call(v144,v152,v148) {"function":"put4"}'),"saved input and first gradient write retain original words");
function words(values){const b=new Uint8Array(values.length*4),d=new DataView(b.buffer);values.forEach((v,i)=>{need(Number.isFinite(v)&&Object.is(Math.fround(v),v),"finite exactly represented binary32 fixture value "+wordRows.length+"/"+i);d.setFloat32(i*4,v,true);});return Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");}
const fmul=(a,b)=>Math.fround(Math.fround(a)*Math.fround(b)),fadd=(a,b)=>Math.fround(Math.fround(a)+Math.fround(b));
function shapeStride(shape){let stride=1;const out=Array(shape.length);for(let i=shape.length-1;i>=0;i--){out[i]=stride;stride*=shape[i];}return shape.includes(0)?null:out;}
function checkExpected(e,node,label){
 need(e!==null&&typeof e==="object"&&Array.isArray(e.shape)&&Array.isArray(e.values),label+" complete expected");
 need(e.shape.length<=4&&e.shape.every(n=>Number.isSafeInteger(n)&&n>=0),label+" exact rank and dimensions");
 const n=e.shape.reduce((a,b)=>a*b,1);need(n===e.values.length,label+" numel matches full values");
 const got=words(node.values),declared=words(e.values);need(typeof e.values_binary32_hex==="string"&&/^(?:[0-9a-f]{8})*$/.test(e.values_binary32_hex)&&e.values_binary32_hex===declared,label+" whole explicit little-endian expected bits");
 need(same(e.shape,node.shape)&&e.requires_grad===node.req&&same(e.strides,shapeStride(node.shape)),label+" expected metadata");
 need(got===e.values_binary32_hex,label+" finite expected original ordered word operation");
 wordRows.push({label,shape:e.shape,expected_binary32:e.values_binary32_hex,computed_finite_words:got,source_expectation_only:true});
}
let nativeActions=0,gradActions=0,captures=0,backs=0,noneCount=0,gens=0;
for(const c of add.cases){
 const objects=new Map(),nodes=[],bindings=new Map(),closed=new Set(),forgotten=new Set();let next=0,localGrad=0;
 function get(k){const x=objects.get(k);need(!!x&&!closed.has(k),c.name+" live fixture reference "+k);return x;}
 function publish(k,n){need(!objects.has(k),c.name+" new fixture handle label "+k);objects.set(k,n);}
 function node(op,shape,values,req,parents=[]){const n={ordinal:next++,op,shape:shape.slice(),values:values.slice(),req,parents,backwardUsed:false,graphAvailable:true};nodes.push(n);return n;}
 function backward(root,seed,retain){need(root.req,c.name+" differentiable root");need(root.graphAvailable,c.name+" graph remains retained when reused");const order=[],seen=new Set();function visit(n){if(seen.has(n))return;seen.add(n);n.parents.forEach(visit);order.push(n);}visit(root);
  const incoming=new Map([[root,seed.slice()]]);function addGrad(n,v){if(!n.req)return;need(v.length===n.values.length,c.name+" full gradient contribution size");if(!incoming.has(n))incoming.set(n,v.slice());else incoming.set(n,incoming.get(n).map((x,i)=>fadd(x,v[i])));}
  for(const n of order.slice().reverse()){const g=incoming.get(n);if(!g)continue;if(n.op==="square"){const x=n.parents[0];addGrad(x,g.map((v,i)=>fmul(v,fmul(2,x.values[i]))));}else if(n.op==="sum"){const x=n.parents[0];addGrad(x,x.values.map(()=>g[0]));}else need(n.op==="create",c.name+" exact finite fixture graph operation");}
  for(const n of order)if(n.op==="create"&&n.req&&incoming.has(n)){const g=incoming.get(n);if(bindings.has(n))bindings.get(n).values=bindings.get(n).values.map((x,i)=>fadd(x,g[i]));else{const gradient=node("gradient",n.shape,g,false);gradient.generation=++gens;bindings.set(n,gradient);}}
  root.backwardUsed=true;root.graphAvailable=retain;
 }
 for(let ai=0;ai<c.actions.length;ai++){
  const a=c.actions[ai],label=c.name+"/"+ai+"/"+a.op;let observed=null;
  if(a.op==="create"){observed=node("create",a.shape,a.values,a.requires_grad);publish(a.id,observed);need(typeof a.requires_grad==="boolean",label+" boolean requires_grad");}
  else if(a.op==="square"){const x=get(a.input);observed=node("square",x.shape,x.values.map(v=>fmul(v,v)),x.req,[x]);publish(a.id,observed);nativeActions++;}
  else if(a.op==="sum"){const x=get(a.input);let s=0;for(const v of x.values)s=fadd(s,v);observed=node("sum",[],[s],x.req,[x]);publish(a.id,observed);}
  else if(a.op==="backward"){const root=get(a.root);const seed=a.seed===null?(need(root.values.length===1,label+" legal implicit scalar seed"),[1]):get(a.seed).values;need(seed.length===root.values.length,label+" same shape seed full population");backward(root,seed,a.retain_graph);backs++;}
  else if(a.op==="grad"){const n=get(a.target),g=bindings.get(n)||null;gradActions++;localGrad++;if(a.expected===null){need(g===null,label+" intentionally absent gradient");need(n.op==="create"||n.req===false,label+" no new intentional tracked nonleaf warning");noneCount++;}else{need(!!g,label+" expected gradient binding");if(a.distinct_gradient_from)need(get(a.distinct_gradient_from)!==g,label+" independent fresh gradient generation");publish(a.id,g);observed=g;}}
  else if(a.op==="same_grad"){need(bindings.get(get(a.target))===get(a.existing),label+" same fixture gradient binding");}
  else if(a.op==="clear"){need(["assignment","zero_grad"].includes(a.method),label+" existing clear method");bindings.delete(get(a.target));}
  else if(a.op==="capture")observed=get(a.target);
  else if(a.op==="close"){for(const t of a.targets){get(t);closed.add(t);}}
  else if(a.op==="forget"){get(a.target);forgotten.add(a.target);objects.delete(a.target);}
  else if(a.op==="collect"){need(forgotten.size>0,label+" actual fixture forget precedes collection");}
  else throw Error("unsupported new fixture action "+a.op);
  if(a.expected!==undefined&&a.expected!==null){need(!!observed,label+" observed fixture value exists");checkExpected(a.expected,observed,label);captures++;}
 }
 need([...objects.keys()].every(k=>closed.has(k)),c.name+" every remaining public fixture label explicitly closed");
 cases.push({name:c.name,actions:c.actions.length,grad_actions:localGrad,complete_finite_literal_consistency:true,actual_native_execution:false,actual_Torch_execution:false,actual_lifecycle_execution:false});
}
need(cases.length===8&&captures===44&&gradActions===13&&backs===8,"complete new finite fixture populations");
need(nativeActions===10&&noneCount===5,"ten square actions and five explicit absent observations");
need(gens===8,"eight expected leaf gradient generations across seven differentiable cases");
need(add.native_refusals_added===0,"no new native refusal population substituted");
need(same(add.host_rejections,[{name:"closed_square_method",type:"RuntimeError"},{name:"square_extra_argument",type:"TypeError"},{name:"square_out_keyword",type:"TypeError"}]),"three exact new host refusal cases");
const all=f.cases.flatMap(c=>c.actions);need(all.length===945&&all.filter(a=>a.expected!==undefined&&a.expected!==null).length+2===512&&all.filter(a=>a.op==="grad").length===176,"all72 current fixture full population");
return{
schema:"heptatorch.public.tensor-main3908.square-component-review.v1",status:"PASS_SOURCE_AND_NEW_FINITE_FIXTURE_CONSISTENCY_ONLY",
complete_checks:checks,complete_new_case_consistency:cases,complete_new_expected_word_checks:wordRows,
method_counts:{classes:["NativeError","Tensor","Runtime"],parent_direct:77,current_direct:79,independent_nested_decode_pairs:1},
complete_population:C.complete_population,new_actions:86,new_public_captures:44,new_grad_actions:13,new_square_actions:nativeActions,new_absent_grad_observations:noneCount,
literal_signed_zero_counts:{parent_numeric_tokens:(before.fixture.match(/(?<![A-Za-z0-9_.])-0\.0(?=[,\]\s}])/g)||[]).length,additional_numeric_tokens:(input.additions.match(/(?<![A-Za-z0-9_.])-0\.0(?=[,\]\s}])/g)||[]).length,current_numeric_tokens:(after.fixture.match(/(?<![A-Za-z0-9_.])-0\.0(?=[,\]\s}])/g)||[]).length},
source_math_is_not_a_runtime_emulator:true,
scope:{native_executed:false,Torch_executed:false,Python_executed:false,nonfinite_actual_qualified:false,Owner_or_lifecycle_actual_qualified:false,consumer_integration:false,Div_publication:null}
};
}