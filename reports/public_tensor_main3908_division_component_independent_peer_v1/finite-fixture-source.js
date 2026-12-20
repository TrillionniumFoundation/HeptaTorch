function reviewDivFiniteFixtureSource(additions,check) {
"use strict";
const f=Math.fround;
function shapeSize(s){return s.reduce((p,x)=>p*x,1);}
function words(values){const b=new ArrayBuffer(values.length*4),d=new DataView(b);values.forEach((x,i)=>d.setFloat32(i*4,x,true));return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("");}
function broadcast(a,b){const n=Math.max(a.length,b.length),out=[];for(let i=0;i<n;i++){const x=a[i-(n-a.length)]??1,y=b[i-(n-b.length)]??1;if(x===y)out.push(x);else if(x===1)out.push(y);else if(y===1)out.push(x);else throw Error("incompatible source fixture shape");}return out;}
function sourceIndex(out,index,shape){const coord=Array(out.length);for(let i=out.length-1;i>=0;i--){coord[i]=index%out[i];index=Math.floor(index/out[i]);}let at=0;for(let i=0;i<shape.length;i++)at=at*shape[i]+(shape[i]===1?0:coord[i+out.length-shape.length]);return at;}
function meta(node){let stride=1;const strides=Array(node.shape.length);for(let i=node.shape.length-1;i>=0;i--){strides[i]=stride;stride*=node.shape[i];}return{shape:node.shape,requires_grad:node.requires,strides:node.shape.includes(0)?null:strides,values_binary32_hex:words(node.values)};}
function equals(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const reports=[];
for(let ci=0;ci<additions.cases.length;ci++){
 const item=additions.cases[ci],names=new Map(),nodes=[],events=[];
 let generation=0, backwardCount=0, captureCount=0;
 function node(op,shape,values,requires,parents=[]){const n={op,shape:[...shape],values:values.map(f),requires,parents,gradient:null,serial:nodes.length};nodes.push(n);return n;}
 function get(name){check(names.has(name),item.name+" existing model handle "+name);return names.get(name);}
 function capture(n,expected,label){const actual=meta(n);check(equals(actual.shape,expected.shape),label+" source shape");check(actual.requires_grad===expected.requires_grad,label+" source requires flag");check(equals(actual.strides,expected.strides),label+" source stride expectation");check(actual.values_binary32_hex===expected.values_binary32_hex,label+" complete binary32 words");check(words(expected.values)===expected.values_binary32_hex,label+" literal words including signed zero");captureCount++;return actual;}
 function back(root,seed){
  const order=[],seen=new Set();
  const visit=n=>{if(seen.has(n))return;seen.add(n);n.parents.forEach(visit);order.push(n);};visit(root);
  const grads=new Map();
  const initial=seed?seed.values:[1];
  check(seed?equals(seed.shape,root.shape):shapeSize(root.shape)===1,item.name+" explicit seed shape or scalar");
  grads.set(root,initial.map(f));
  const add=(n,i,x)=>{if(!n.requires)return;let g=grads.get(n);if(!g){g=Array(shapeSize(n.shape));grads.set(n,g);}g[i]=g[i]===undefined?x:f(g[i]+x);};
  for(const n of [...order].reverse()){
   const g=grads.get(n)||Array(shapeSize(n.shape)).fill(0);
   if(n.op==="sum"){const parent=n.parents[0];for(let i=0;i<parent.values.length;i++)add(parent,i,g[0]);}
   else if(n.op==="div"){
    const [left,right]=n.parents;
    for(let i=0;i<n.values.length;i++){
     const li=sourceIndex(n.shape,i,left.shape),ri=sourceIndex(n.shape,i,right.shape),up=g[i]??0;
     if(left.requires)add(left,li,f(up/right.values[ri]));
     if(right.requires){
      const quotient=f(left.values[li]/right.values[ri]);
      const twice=f(quotient/right.values[ri]);
      const product=f(up*twice);
      add(right,ri,f(-product));
     }
    }
   }
  }
  for(const n of order)if(n.op==="create"&&n.requires){
   const incoming=(grads.get(n)||Array(shapeSize(n.shape)).fill(0)).map(x=>x??0);
   if(!n.gradient)n.gradient={op:"gradient",shape:[...n.shape],values:incoming,requires:false,generation:++generation};
   else n.gradient.values=n.gradient.values.map((x,i)=>f(x+incoming[i]));
  }
  backwardCount++;
 }
 for(let ai=0;ai<item.actions.length;ai++){
  const a=item.actions[ai],label=item.name+" action "+ai,evt={ordinal:ai,op:a.op};
  if(a.op==="create"){
   check(a.values.length===shapeSize(a.shape),label+" complete input population");
   check(a.values.every(Number.isFinite),label+" all source inputs finite");
   const n=node("create",a.shape,a.values,a.requires_grad);names.set(a.id,n);
   evt.model_expected=capture(n,a.expected,label);
  }else if(a.op==="div"){
   const l=get(a.left),r=get(a.right),shape=broadcast(l.shape,r.shape);
   const values=Array.from({length:shapeSize(shape)},(_,i)=>f(l.values[sourceIndex(shape,i,l.shape)]/r.values[sourceIndex(shape,i,r.shape)]));
   const n=node("div",shape,values,l.requires||r.requires,[l,r]);names.set(a.id,n);
   evt.model_expected=capture(n,a.expected,label);
  }else if(a.op==="sum"){
   const p=get(a.input);let total=0;for(const x of p.values)total=f(total+x);
   const n=node("sum",[],[total],p.requires,[p]);names.set(a.id,n);evt.model_expected=capture(n,a.expected,label);
  }else if(a.op==="backward"){
   check(a.native_status===undefined,label+" new finite backward is not a declared refusal");
   back(get(a.root),a.seed===null?null:get(a.seed));evt.retain_graph=a.retain_graph;evt.model_only=true;
  }else if(a.op==="grad"){
   const n=get(a.target),g=n.requires?n.gradient:null;
   if(a.expected===null){check(g===null,label+" expected absent model gradient");evt.model_absent=true;}
   else{
    check(g!==null,label+" computed finite derivative exists");
    if(a.distinct_gradient_from)check(g!==get(a.distinct_gradient_from),label+" clear creates new model generation");
    names.set(a.id,g);evt.model_expected=capture(g,a.expected,label);
   }
  }else if(a.op==="same_grad"){
   check(get(a.target).gradient===get(a.existing),label+" model cached identity");evt.model_only=true;
  }else if(a.op==="clear"){get(a.target).gradient=null;evt.model_only=true;}
  else if(a.op==="capture"){evt.model_expected=capture(get(a.target),a.expected,label);}
  else if(a.op==="close"){a.targets.forEach(get);evt.public_names=a.targets;evt.native_lifetime_verified=false;}
  else if(a.op==="forget"){check(names.delete(a.target),label+" forget removes model public name");evt.native_lifetime_verified=false;}
  else if(a.op==="collect"){evt.native_lifetime_verified=false;}
  else if(a.op==="div_refusal"){
   let failed=false;try{broadcast(get(a.left).shape,get(a.right).shape);}catch(e){failed=true;}
   check(failed,label+" dimensions conflict independently");
   check(a.native_status===2&&a.torch_exception==="RuntimeError"&&a.complete_Owner_rollback===true,label+" exact original refusal requirements retained");
   evt.source_shape_conflict=true;evt.native_status_executed=false;
  }else throw Error("unexpected new action "+a.op);
  events.push(evt);
 }
 reports.push({name:item.name,actions:item.actions.length,source_model_captures:captureCount,source_model_backward_requests:backwardCount,complete_model_events:events});
}
return{schema:"heptatorch.division.independent-finite-fixture-source.v1",status:"PASS_FINITE_FIXTURE_EXPECTATIONS_ONLY",complete_cases:reports,scope:{only_eight_new_source_fixtures:true,host_F32_formula_on_finite_binary32_data:true,exact_native_operation_order_in_right_derivative:true,original_fifty_six_cases_executed:false,native_executed:false,Python_executed:false,Torch_executed:false,HIA_interpreted:false,native_Owner_lifecycle_qualified:false,production_fallback_added:false,full_frontend_qualified:false}};
}
