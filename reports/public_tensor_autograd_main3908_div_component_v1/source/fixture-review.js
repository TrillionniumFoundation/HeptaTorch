function reviewMain3908DivisionFixtureSource(raw,U){
"use strict";
const checks=[],details=[];const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);function need(x,label){if(!x)throw Error(label);checks.push({label,pass:true});}
function words(values){const b=new ArrayBuffer(values.length*4),d=new DataView(b);values.forEach((v,i)=>{need(Number.isFinite(v)&&Object.is(Math.fround(v),v),"fixture value is exact finite binary32 at "+i);d.setFloat32(i*4,v,true);});return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("");}
function hex(values){const b=new ArrayBuffer(values.length*4),d=new DataView(b);values.forEach((v,i)=>d.setFloat32(i*4,v,true));return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("");}
function numel(shape){return shape.reduce((n,d)=>n*d,1);}
function broadcast(a,b){const o=[];for(let i=1;i<=Math.max(a.length,b.length);i++){const x=a.at(-i)??1,y=b.at(-i)??1;if(x!==y&&x!==1&&y!==1)throw Error("incompatible fixture shape");o.unshift(x===1?y:y===1?x:x);}return o;}
function index(shape,outshape,k){const coords=Array(outshape.length);for(let i=outshape.length-1;i>=0;i--){coords[i]=k%outshape[i];k=Math.floor(k/outshape[i]);}let at=0;for(let i=0;i<shape.length;i++)at=at*shape[i]+(shape[i]===1?0:coords[i+outshape.length-shape.length]);return at;}
function forward(a,b){const shape=broadcast(a.shape,b.shape);const values=Array.from({length:numel(shape)},(_,i)=>Math.fround(a.values[index(a.shape,shape,i)]/b.values[index(b.shape,shape,i)]));return{shape,values};}
function gradients(a,b,seed,outShape){const left=new Array(numel(a.shape)),right=new Array(numel(b.shape));const leftSeen=new Array(left.length).fill(false),rightSeen=new Array(right.length).fill(false);
function put(values,seen,at,value){if(!seen[at]){values[at]=value;seen[at]=true;}else values[at]=Math.fround(values[at]+value);}
for(let i=0;i<seed.length;i++){const l=index(a.shape,outShape,i),r=index(b.shape,outShape,i),x=a.values[l],y=b.values[r],g=seed[i];
const dl=Math.fround(g/y),ratio=Math.fround(x/y),ratio2=Math.fround(ratio/y),dr=-Math.fround(g*ratio2);
put(left,leftSeen,l,dl);put(right,rightSeen,r,dr);}
for(let i=0;i<left.length;i++)if(!leftSeen[i])left[i]=0;for(let i=0;i<right.length;i++)if(!rightSeen[i])right[i]=0;return{left,right};}
const data=JSON.parse(raw);need(data.cases.length===8&&data.host_rejections.length===6,"only the eight appended cases and six host refusals");
need((raw.match(/-0\.0/g)||[]).length===25,"25 explicit negative-zero JSON number tokens survive");
const names=data.cases.map(c=>c.name);need(new Set(names).size===8,"unique complete case names");
function row(c,id){const a=c.actions.find(a=>a.id===id);need(!!a,c.name+" exact action "+id);return a;}
function check(c,id,shape,values){const a=row(c,id);need(!!a.expected,c.name+" explicit expected "+id);need(same(a.expected.shape,shape),c.name+" complete expected shape "+id);need(hex(a.expected.values)===hex(values),c.name+" exact independently derived binary32 words "+id);need(a.expected.values_binary32_hex===hex(values),c.name+" entire explicit hex "+id);details.push({case:c.name,role:id,shape,complete_expected_binary32_hex:hex(values)});}
for(const c of data.cases){
 const live=new Set(),defined=new Set();for(let i=0;i<c.actions.length;i++){const a=c.actions[i],tag=c.name+" action"+i;
  if(a.expected){need(Array.isArray(a.expected.shape)&&a.expected.shape.length<=4&&a.expected.shape.every(x=>Number.isSafeInteger(x)&&x>=0),tag+" original rank zero through four");need(a.expected.values.length===numel(a.expected.shape),tag+" complete scalar population");need(words(a.expected.values)===a.expected.values_binary32_hex,tag+" complete raw expected word identity");}
  if(a.op==="create"){need(!defined.has(a.id),tag+" fresh local role");defined.add(a.id);live.add(a.id);need(words(a.values)===a.expected.values_binary32_hex,tag+" input signed-zero words");}
  else if(["div","sum"].includes(a.op)){for(const x of a.op==="div"?[a.left,a.right]:[a.input])need(live.has(x),tag+" live source operand "+x);need(!defined.has(a.id),tag+" fresh result role");defined.add(a.id);live.add(a.id);}
  else if(a.op==="grad"){need(live.has(a.target),tag+" live grad target");if(a.expected!==null){need(!defined.has(a.id),tag+" fresh held gradient role");defined.add(a.id);live.add(a.id);}if(a.distinct_gradient_from)need(live.has(a.distinct_gradient_from),tag+" old gradient remains held");}
  else if(a.op==="same_grad")need(live.has(a.target)&&live.has(a.existing),tag+" both aliases remain live");
  else if(a.op==="backward"){need(live.has(a.root)&&(a.seed===null||live.has(a.seed)),tag+" live root and explicit seed");}
  else if(a.op==="close"){for(const x of a.targets){need(live.has(x),tag+" explicit live local release "+x);live.delete(x);}}
  else if(a.op==="forget"){need(live.has(a.target),tag+" forgotten local still live");live.delete(a.target);}
  else if(a.op==="capture"||a.op==="clear")need(live.has(a.target),tag+" held local remains live");
  else if(a.op==="div_refusal")need(live.has(a.left)&&live.has(a.right)&&a.native_status===2&&a.complete_Owner_rollback===true&&a.torch_exception==="RuntimeError",tag+" exact separate native and reference refusal boundary");
  else need(a.op==="collect",tag+" only existing collection operation");
 }
 need(live.size===0,c.name+" every local role eventually released");
 need(!c.actions.some(a=>a.op==="retain_grad"||a.op==="matmul"),c.name+" no new retained or selected matmul domain");
}
{
 const c=data.cases[0],x=row(c,"x"),y=row(c,"y");check(c,"method",[],forward(x,y).values);check(c,"operator",[],forward(y,x).values);const g=gradients(x,y,[1],[]);check(c,"gx",[],g.left);check(c,"gy",[],g.right);
}
for(const k of[1,2,3]){
 const c=data.cases[k],x=row(c,"x"),y=row(c,"y"),f=forward(x,y);check(c,"quotient",f.shape,f.values);
 const seed=c.actions.some(a=>a.id==="seed")?row(c,"seed").values:Array(numel(f.shape)).fill(1),g=gradients(x,y,seed,f.shape);
 check(c,"gx",x.shape,g.left);check(c,"gy",y.shape,g.right);
 if(k===2)check(c,"loss",[],[f.values.reduce((a,b)=>Math.fround(a+b),0)]);
}
{
 const c=data.cases[4],f=forward(row(c,"x"),row(c,"y"));check(c,"method",f.shape,f.values);check(c,"operator",f.shape,f.values);
 need(c.actions.filter(a=>a.op==="grad").every(a=>a.expected===null),"untracked rank4 observations all None");
 const expected="000040000000408000000000000000800100000001000080ffffff7efffffffe";
 need(row(c,"method").expected.values_binary32_hex===expected,"normal/subnormal tie-to-even signed-zero and maximum finite words explicit");
}
{
 const c=data.cases[5],x=row(c,"x"),y=row(c,"y"),f=forward(x,y);need(numel(f.shape)===0,"empty division broadcasts without executing a scalar division");
 check(c,"quotient",f.shape,[]);check(c,"loss",[],[0]);const g=gradients(x,y,[],f.shape);check(c,"gx",x.shape,g.left);check(c,"gy",y.shape,g.right);
}
{
 const c=data.cases[6],x=row(c,"x"),f=forward(x,x);check(c,"quotient",f.shape,f.values);check(c,"fresh",f.shape,f.values);check(c,"loss",[],[2]);check(c,"fresh-loss",[],[2]);
 const g=gradients(x,x,[1,1],f.shape),cancel=g.left.map((v,i)=>Math.fround(v+g.right[i]));
 check(c,"g",[2],cancel);check(c,"current",[2],cancel.map(v=>Math.fround(v+v)));check(c,"fresh-gradient",[2],cancel);
 need(row(c,"fresh-gradient").distinct_gradient_from==="current","new post-clear binding distinct while old gradient remains held");
}
{
 const c=data.cases[7],x=row(c,"x"),bad=row(c,"wrong");let refused=false;try{broadcast(x.shape,bad.shape);}catch(_){refused=true;}need(refused,"precise native shape2/shape3 mismatch");
 const y=row(c,"divisor"),f=forward(x,y),g=gradients(x,y,[1,1],f.shape);check(c,"quotient",f.shape,f.values);check(c,"loss",[],[4]);check(c,"gx",x.shape,g.left);
 const backwardAt=c.actions.findIndex(a=>a.op==="backward"),closeAt=c.actions.findIndex(a=>a.op==="close"&&a.targets.includes("divisor")),forgetAt=c.actions.findIndex(a=>a.op==="forget"&&a.target==="quotient");
 need(closeAt>=0&&closeAt<backwardAt&&forgetAt>=0&&forgetAt<backwardAt,"both public divisor release and intermediate GC precede original saved-input backward");
}
const snapshots=new Map();for(const c of data.cases){for(const a of c.actions){if(a.id&&a.expected)snapshots.set(c.name+"/"+a.id,a.expected);if(a.op==="capture"){const prior=snapshots.get(c.name+"/"+a.target);need(!!prior&&same(prior.shape,a.expected.shape)&&prior.values_binary32_hex===a.expected.values_binary32_hex,c.name+" held capture preserves all words "+a.target);}}}
const actions=data.cases.flatMap(c=>c.actions),population={cases:8,actions:actions.length,captures:actions.filter(a=>a.expected!=null).length,grad_actions:actions.filter(a=>a.op==="grad").length,same_grad_actions:actions.filter(a=>a.op==="same_grad").length,backward_actions:actions.filter(a=>a.op==="backward").length,native_refusals:actions.filter(a=>a.native_status!==undefined).length,host_refusals:data.host_rejections.length};
need(population.actions===125&&population.captures===66&&population.grad_actions===25&&population.same_grad_actions===13&&population.backward_actions===9&&population.native_refusals===1,"complete additional population derived from all actions");
need(data.scope.nonfinite_Torch_word_equivalence_claimed===false&&data.scope.nonfinite_native_source_separately_bound===true,"finite actual fixture scope distinct from complete nonfinite source branches");
return{schema:"heptatorch.public.tensor-main3908.division-fixture-source-review.v1",status:"PASS_FINITE_FIXTURE_SOURCE_REVIEW_ONLY",whole_additions:U.identity(raw),population,complete_independently_derived_words:details,complete_source_checks:checks,
scope:{fixture_algebra_only:true,not_native_interpreter:true,not_Torch_oracle:true,production_arithmetic_fallback:false,original_56_numerical_suite_repeated:false,actual_binary32_runtime_comparison:false,actual_owner_lifecycle:false,nonfinite_Torch_word_equivalence:false,full_frontend_qualified:false}};
}