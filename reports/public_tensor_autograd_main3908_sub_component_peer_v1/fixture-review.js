function reviewMain3908SubFixtures(raws,U) {
"use strict";
const checks=[],cases=[],lexical=[];
function need(ok,label,detail){const r={ordinal:checks.length,label,pass:!!ok};if(detail!==undefined)r.detail=detail;checks.push(r);if(!ok)throw Error(label);}
function same(a,b){if(Object.is(a,b))return true;if(!a||!b||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));}return false;}
function scan(raw){let at=0;const syntax=(ok,label)=>{if(!ok)throw Error(label+" at "+at);};const numbers=[];function ws(){while(/\s/.test(raw[at]||"")&&at<raw.length)at++;}function str(){const start=at;syntax(raw[at++]==='"',"source JSON string opening");while(at<raw.length){if(raw[at]==="\\"){at+=2;continue;}if(raw[at++]==='"')return{start,end:at,value:JSON.parse(raw.slice(start,at))};}throw Error("source string EOF");}function val(){ws();const start=at,c=raw[at];if(c==='"'){const s=str();return{kind:"string",start,end:at,value:s.value};}if(c==="{"||c==="["){at++;const object=c==="{",children=object?{}:[];ws();if(raw[at]===(object?"}":"]")){at++;return{kind:object?"object":"array",start,end:at,children};}for(;;){ws();if(object){const k=str().value;syntax(!Object.prototype.hasOwnProperty.call(children,k),"source JSON no duplicate key");ws();syntax(raw[at++]===":","source JSON colon");children[k]=val();}else children.push(val());ws();const next=raw[at++];if(next===(object?"}":"]"))break;syntax(next===",","source JSON comma");}return{kind:object?"object":"array",start,end:at,children};}for(const word of ["true","false","null"])if(raw.startsWith(word,at)){at+=word.length;return{kind:word,start,end:at};}const m=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(raw.slice(at));syntax(!!m&&m.index===0,"source JSON number syntax");at+=m[0].length;const value=JSON.parse(m[0]);numbers.push({start,end:at,lexeme:m[0],negative_zero:Object.is(value,-0)});return{kind:"number",start,end:at,value};}const root=val();ws();syntax(at===raw.length,"source JSON complete EOF");return{root,numbers};}
const buffer=new ArrayBuffer(4),view=new DataView(buffer);
function word(x){view.setFloat32(0,x,true);return view.getUint32(0,true);}
function value(w){view.setUint32(0,w,true);return view.getFloat32(0,true);}
function neg(w){return(w^0x80000000)>>>0;}
function add(a,b){return word(value(a)+value(b));}
function minus(a,b){return word(value(a)-value(b));}
function hex(ws){return ws.map(w=>[0,8,16,24].map(n=>((w>>>n)&255).toString(16).padStart(2,"0")).join("")).join("");}
function product(s){return s.reduce((a,b)=>a*b,1);}
function broadcast(a,b){const n=Math.max(a.length,b.length),shape=[];for(let i=0;i<n;i++){const aa=a[i-(n-a.length)]??1,bb=b[i-(n-b.length)]??1;if(aa===bb)shape.push(aa);else if(aa===1)shape.push(bb);else if(bb===1)shape.push(aa);else throw Error("INCOMPATIBLE_SHAPE");}return shape;}
function bindex(out,ins,flat){let x=flat,index=0,stride=1;for(let d=out.length-1,j=ins.length-1;d>=0;d--,j--){const coord=x%out[d];x=Math.floor(x/out[d]);if(j>=0){if(ins[j]!==1)index+=coord*stride;stride*=ins[j];}}return index;}
function strides(s){const out=Array(s.length);let n=1;for(let i=s.length-1;i>=0;i--){out[i]=n;n*=s[i];}return out;}
function population(f){const a=f.cases.flatMap(x=>x.actions),lifetime=f.lifetime?2:0;return{cases:f.cases.length,actions:a.length,captures:a.filter(x=>Object.prototype.hasOwnProperty.call(x,"expected")&&x.expected!==null).length+lifetime,grad_actions:a.filter(x=>x.op==="grad").length,same_grad_actions:a.filter(x=>x.op==="same_grad").length,backward_actions:a.filter(x=>x.op==="backward").length,native_refusals:a.filter(x=>Object.prototype.hasOwnProperty.call(x,"native_status")).length,host_refusals:f.host_rejections.length};}
try{
 const beforeRaw=raws["fixture-before"],afterRaw=raws["fixture-after"],newRaw=raws["new-cases"];
 need(typeof beforeRaw==="string"&&typeof afterRaw==="string"&&typeof newRaw==="string","three whole fixture source texts");
 const before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),added=JSON.parse(newRaw),baseline=JSON.parse(raws.baseline);
 const bs=scan(beforeRaw),as=scan(afterRaw),ns=scan(newRaw);
 need(before.cases.length===48&&after.cases.length===56&&added.cases.length===8,"48 original and8 additional cases");
 for(let i=0;i<48;i++){const b=bs.root.children.cases.children[i],a=as.root.children.cases.children[i],br=beforeRaw.slice(b.start,b.end),ar=afterRaw.slice(a.start,a.end);need(br===ar,"entire original case lexemes unchanged "+i);need(same(before.cases[i],after.cases[i]),"entire original case values including negative zero unchanged "+i);lexical.push({case:i,name:before.cases[i].name,before:U.identity(br),after:U.identity(ar),entire_raw_equal:true});}
 for(let i=0;i<8;i++){const n=ns.root.children.cases.children[i],a=as.root.children.cases.children[i+48],nr=newRaw.slice(n.start,n.end),ar=afterRaw.slice(a.start,a.end);need(nr===ar,"entire added case raw text preserved "+i);need(same(added.cases[i],after.cases[i+48]),"entire added case signed numeric values preserved "+i);lexical.push({case:i+48,name:added.cases[i].name,source:U.identity(nr),appended:U.identity(ar),entire_raw_equal:true});}
 const priorKeys=Object.keys(before).filter(k=>k!=="cases"&&k!=="host_rejections");
 for(const k of priorKeys)need(same(before[k],after[k]),"entire old fixture field unchanged "+k);
 need(Object.keys(after).length===Object.keys(before).length+1&&"subtraction_extension"in after,"only new top-level subtraction extension");
 for(let i=0;i<before.host_rejections.length;i++){const b=bs.root.children.host_rejections.children[i],a=as.root.children.host_rejections.children[i];need(beforeRaw.slice(b.start,b.end)===afterRaw.slice(a.start,a.end),"entire original host refusal unchanged "+i);}
 need(same(after.host_rejections.slice(before.host_rejections.length),added.host_rejections),"six host refusals appended intact");
 need(same(added.host_rejections,[{name:"non_tensor_sub",type:"TypeError"},{name:"non_tensor_sub_operator",type:"TypeError"},{name:"closed_sub_left",type:"RuntimeError"},{name:"closed_sub_right",type:"RuntimeError"},{name:"cross_Owner_sub",type:"ValueError"},{name:"closed_sub_operator",type:"RuntimeError"}]),"all six exact host failure types");
 const nzero=ns.numbers.filter(x=>x.negative_zero),bzero=bs.numbers.filter(x=>x.negative_zero),azero=as.numbers.filter(x=>x.negative_zero);
 need(nzero.length===31&&nzero.every(x=>x.lexeme==="-0.0"),"all31 new negative-zero lexemes preserved");
 need(azero.length===bzero.length+31,"complete fixture adds exactly31 negative-zero tokens");
 for(const row of nzero)need(newRaw.slice(row.start,row.end)==="-0.0","exact negative-zero token at "+row.start);
 need(Array.isArray(baseline.cases)&&baseline.cases.length===8,"complete original eight-case baseline remains separate");
 const originalObserver=raws["original-observer"],absInput=JSON.parse(raws["abs-inputmap"]),observerPin=absInput.complete_production_sources["tests/public_tensor_autograd_main3908_frontend_v1/observe.py"];
 need(typeof originalObserver==="string"&&observerPin.blob_sha==="8e27d234a8462abf935afa19b387642ecab5b848"&&same(U.identity(originalObserver),{bytes:26790,sha256:"1482dc1ba949791f251f26cf972f25ab8903d0cab192974669d6b0b0d06e8118"}),"whole published original observer bound through original production manifest");
 const lifetimeQuotes=[
  'leaf = current.tensor(fixture["lifetime"]["returned_leaf_values"], requires_grad=True)',
  'returned_capture = capture(gradient, "returned-gradient",',
  'surviving = capture(gradient, "gradient-after-parent-GC",',
  'captures=[returned_capture, surviving])'
 ];
 for(const quote of lifetimeQuotes)need(originalObserver.indexOf(quote)>=0&&originalObserver.indexOf(quote)===originalObserver.lastIndexOf(quote),"original two lifetime captures "+quote);
 const lifetimeSource=originalObserver.slice(originalObserver.indexOf("        def make_returned():"),originalObserver.indexOf('        for row in report["sessions"]:',originalObserver.indexOf("        def make_returned():")));
 need(lifetimeSource.length>0&&same(before.lifetime,after.lifetime)&&added.lifetime===undefined,"two original lifetime captures outside appended case actions remain unchanged");
 const pops={before:population(before),added:population(added),after:population(after)};
 need(pops.before.captures===334&&pops.before.native_refusals===6,"original48 pipeline population includes two lifetime captures and every native_status");
 const populationConvention={case_action_captures_before:332,case_action_captures_after:400,unchanged_lifetime_captures:2,all_pipeline_captures:402,native_refusal_field:"native_status",complete_original_lifetime_source:lifetimeSource,observer_source:observerPin};
 need(same(pops.after,{cases:56,actions:734,captures:402,grad_actions:138,same_grad_actions:54,backward_actions:65,native_refusals:7,host_refusals:26}),"independent complete56 population");
 need(same(pops.added,{cases:8,actions:126,captures:68,grad_actions:25,same_grad_actions:13,backward_actions:9,native_refusals:1,host_refusals:6}),"independent new8 population");
 need(after.actual_native_executed===false&&after.actual_Torch_executed===false&&after.full_frontend_qualified===false&&after.global_coverage_counts_changed===false,"fixture retains actual qualification false");
 const names=["sub_scalar_method_operator_orientation","sub_binary32_zero_pairs_and_signed_seed","sub_rank2_bidirectional_trailing_broadcast","sub_rank3_reverse_broadcast_explicit_mixed_seed","sub_rank4_untracked_signed_zero","sub_empty_broadcast_backward","sub_shared_operand_cancellation_clear_and_generation","sub_shape_refusal_then_released_intermediate_backward"];
 need(same(added.cases.map(c=>c.name),names),"all eight cases in fixed order");
 for(const [ci,c]of added.cases.entries()){
  const refs=new Map(),all=[],observations=[],events=[];let serial=0;
  const make=(kind,shape,words,requires,parents=[])=>{const n={serial:serial++,kind,shape:shape.slice(),words:words.slice(),requires,parents,gradient:null,closed:false,consumed:false};all.push(n);return n;};
  const get=id=>{need(refs.has(id)&&refs.get(id)!==null,"case"+ci+" live fixture identifier "+id);const n=refs.get(id);need(!n.closed,"case"+ci+" open fixture wrapper "+id);return n;};
  const snapshot=n=>({shape:n.shape,requires_grad:n.requires,words:hex(n.words)});
  function expected(n,e,ai){
   if(e===null){need(n===null,"case"+ci+" action"+ai+" exact absent gradient");return;}
   need(n!==null&&same(n.shape,e.shape)&&n.requires===e.requires_grad,"case"+ci+" action"+ai+" complete shape and requires_grad");
   need(product(n.shape)===n.words.length&&n.shape.length<=4,"case"+ci+" action"+ai+" exact rank and numel");
   need(typeof e.values_binary32_hex==="string"&&/^(?:[0-9a-f]{8})*$/.test(e.values_binary32_hex),"case"+ci+" action"+ai+" canonical explicit expected binary32 words");
   need(e.values_binary32_hex===hex(e.values.map(word)),"case"+ci+" action"+ai+" expected numeric lexemes agree with full word representation");
   need(hex(n.words)===e.values_binary32_hex,"case"+ci+" action"+ai+" independent finite binary32 words",{actual:hex(n.words),expected:e.values_binary32_hex});
   need(e.strides===null||same(strides(n.shape),e.strides),"case"+ci+" action"+ai+" stated contiguous stride expectation");
   observations.push({action:ai,id:n.serial,...snapshot(n),expected_binary32_hex:e.values_binary32_hex,empty_strides_unspecified:e.strides===null});
  }
  function backward(root,seed,retain,ai){
   need(root.requires,"case"+ci+" backward tracked root "+ai);
   need(!root.consumed,"case"+ci+" backward original retained graph still available "+ai);
   const sw=seed?seed.words:[word(1)];need(seed?same(seed.shape,root.shape)&&!seed.requires:root.words.length===1,"case"+ci+" backward exact seed domain "+ai);
   const order=[],seen=new Set();function visit(n){if(seen.has(n))return;seen.add(n);for(const p of n.parents)if(p.requires)visit(p);order.push(n);}visit(root);
   const incoming=new Map();
   const ensure=n=>{if(!incoming.has(n))incoming.set(n,{words:Array(n.words.length).fill(0),present:Array(n.words.length).fill(false)});return incoming.get(n);};
   function put(n,i,w){if(!n.requires)return;const x=ensure(n);x.words[i]=x.present[i]?add(x.words[i],w):w;x.present[i]=true;}
   const rr=ensure(root);for(let i=0;i<sw.length;i++){rr.words[i]=sw[i];rr.present[i]=true;}
   for(const n of order.slice().reverse()){
    const inc=ensure(n);
    if(n.kind==="create"){
     if(n.gradient===null)n.gradient=make("gradient",n.shape,inc.words,false);
     else{need(n.gradient.words.length===inc.words.length,"case"+ci+" existing gradient shape");for(let i=0;i<inc.words.length;i++)n.gradient.words[i]=add(n.gradient.words[i],inc.words[i]);}
    } else if(n.kind==="sub"){
     const [l,r]=n.parents;if(l.requires)ensure(l);if(r.requires)ensure(r);
     for(let i=0;i<n.words.length;i++){put(l,bindex(n.shape,l.shape,i),inc.words[i]);put(r,bindex(n.shape,r.shape,i),neg(inc.words[i]));}
    } else if(n.kind==="sum"){
     const p=n.parents[0];if(p.requires)ensure(p);for(let i=0;i<p.words.length;i++)put(p,i,inc.words[0]);
    } else if(n.kind==="neg"){
     const p=n.parents[0];if(p.requires)ensure(p);for(let i=0;i<p.words.length;i++)put(p,i,neg(inc.words[i]));
    } else throw Error("unexpected new fixture backward operation "+n.kind);
   }
   if(!retain)for(const n of order)if(n.kind!=="create")n.consumed=true;
   events.push({action:ai,kind:"source_only_backprop_algebra",retain_graph:retain,root:root.serial,reachable_nodes:order.length,leaf_bindings:order.filter(n=>n.kind==="create").map(n=>({node:n.serial,gradient:n.gradient.serial,words:hex(n.gradient.words)}))});
  }
  for(const [ai,a]of c.actions.entries()){
   let made;
   if(a.op==="create"){
    need(a.shape.length<=4&&a.shape.every(x=>Number.isSafeInteger(x)&&x>=0)&&product(a.shape)===a.values.length,"case"+ci+" creation exact size "+ai);
    need(a.values.every(x=>Number.isFinite(x)&&Math.abs(x)<=32&&Number.isInteger(x*2)),"case"+ci+" bounded exact dyadic source fixture "+ai);
    made=make("create",a.shape,a.values.map(word),a.requires_grad);refs.set(a.id,made);expected(made,a.expected,ai);
   } else if(a.op==="sub"){
    const l=get(a.left),r=get(a.right),shape=broadcast(l.shape,r.shape),words=[];for(let i=0;i<product(shape);i++)words.push(minus(l.words[bindex(shape,l.shape,i)],r.words[bindex(shape,r.shape,i)]));
    made=make("sub",shape,words,l.requires||r.requires,[l,r]);refs.set(a.id,made);need(a.method==="method"||a.method==="operator","case"+ci+" actual public subtraction entry "+ai);expected(made,a.expected,ai);
   } else if(a.op==="sum"){
    const p=get(a.input);let w=word(0);for(const x of p.words)w=add(w,x);made=make("sum",[],[w],p.requires,[p]);refs.set(a.id,made);expected(made,a.expected,ai);
   } else if(a.op==="neg"){
    const p=get(a.input);made=make("neg",p.shape,p.words.map(neg),p.requires,[p]);refs.set(a.id,made);expected(made,a.expected,ai);
   } else if(a.op==="backward"){
    backward(get(a.root),a.seed===null?null:get(a.seed),a.retain_graph,ai);
   } else if(a.op==="grad"){
    const target=get(a.target),g=target.requires?target.gradient:null;refs.set(a.id,g);expected(g,a.expected,ai);if(a.distinct_gradient_from){need(g!==null&&g!==get(a.distinct_gradient_from),"case"+ci+" fresh cleared binding distinct from held prior gradient "+ai);}
   } else if(a.op==="same_grad"){
    const target=get(a.target);need(target.gradient!==null&&target.gradient===get(a.existing),"case"+ci+" repeated getter same held wrapper "+ai);
   } else if(a.op==="clear"){
    const n=get(a.target);need(a.method==="assignment"||a.method==="zero_grad","case"+ci+" admitted clear API "+ai);const held=n.gradient;n.gradient=null;events.push({action:ai,kind:"clear-private-binding-only",prior_gradient:held?held.serial:null,held_public_gradient_open:held?!held.closed:null});
   } else if(a.op==="capture"){
    expected(get(a.target),a.expected,ai);
   } else if(a.op==="close"){
    for(const id of a.targets){need(refs.has(id),"case"+ci+" known close identifier "+id);const n=refs.get(id);if(n)n.closed=true;}
    events.push({action:ai,kind:"public-wrapper-close-only",targets:a.targets});
   } else if(a.op==="forget"){
    const n=get(a.target);refs.delete(a.target);events.push({action:ai,kind:"forget-public-wrapper-graph-still-reachable",node:n.serial});
   } else if(a.op==="collect"){
    events.push({action:ai,kind:"source-only-safe-boundary-no-native-GC-execution"});
   } else if(a.op==="sub_refusal"){
    const l=get(a.left),r=get(a.right);let refused=false;try{broadcast(l.shape,r.shape);}catch(e){refused=e.message==="INCOMPATIBLE_SHAPE";}
    need(refused&&a.native_status===2&&a.torch_exception==="RuntimeError"&&a.complete_Owner_rollback===true,"case"+ci+" exact incompatible-shape refusal and required rollback "+ai);
    events.push({action:ai,kind:"required-native-refusal",native_status:2,Torch_exception:"RuntimeError",whole_Owner_rollback_required:true,actual_Owner_rollback_executed:false});
   } else throw Error("unexpected added fixture operation "+a.op);
  }
  need([...refs.values()].filter(Boolean).every(n=>n.closed),"case"+ci+" every surviving public fixture wrapper explicitly closed");
  cases.push({case:ci+48,name:c.name,actions:c.actions.length,complete_finite_observations:observations,complete_lifecycle_plan:events,status:"PASS_FINITE_SOURCE_WORD_EXPECTATIONS_ONLY",actual_native_or_Torch_executed:false,Owner_runtime_qualified:false});
 }
 need(cases.length===8,"complete eight-case independent review");
 return{schema:"heptatorch.main3908.subtraction-independent-fixture-review.v1",status:"PASS_INDEPENDENT_EIGHT_SUB_SOURCE_FIXTURES_ONLY",source_only:true,checks:checks.length,complete_checks:checks,complete_case_lexical_bindings:lexical,complete_new_case_reviews:cases,complete_population:pops,population_convention:populationConvention,complete_new_negative_zero_lexemes:nzero,original_negative_zero_count:bzero.length,final_negative_zero_count:azero.length,scope:{new_fixture_algebra_only:true,old48_numeric_replay:false,baseline8_unchanged:true,HIA_or_Python_execution:false,Torch_execution:false,actual_lifecycle_or_Owner_qualification:false,actual_payload_reads:0,full_frontend_qualified:false}};
}catch(error){return{schema:"heptatorch.main3908.subtraction-independent-fixture-review.v1",status:"FAIL_INDEPENDENT_SOURCE_FIXTURE_REVIEW",source_only:true,error:{name:error.name,message:error.message,stack:error.stack},checks:checks.length,complete_checks:checks,complete_case_lexical_bindings:lexical,complete_new_case_reviews:cases};}
}