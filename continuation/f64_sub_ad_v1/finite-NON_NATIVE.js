"use strict";
function runF64SubFiniteNonNative(component,fixture,gradientCopy,U){
 const MASK=(1n<<64n)-1n,SIGN=1n<<63n,checks=[],cases=[],functions={};
 function need(v,label){checks.push({label,pass:!!v});if(!v){const e=Error(label);e.complete_partial_result={checks,cases};throw e;}}
 function parseFunction(name,raw){
  const h=/^fn ([^(]+)\(([^)]*)\).*entry\(([^)]*)\)\n/.exec(raw),blocks={},ms=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  need(h&&h[1]===name,"actual HIA text parsed "+name);
  for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
  return {args:h[2].split(",").map(x=>x.split(":")[0]),entry:h[3],blocks};
 }

 const ab=new ArrayBuffer(8),dv=new DataView(ab);
 function bits(x){dv.setFloat64(0,x,true);return dv.getBigUint64(0,true);}
 function number(x){dv.setBigUint64(0,x,true);return dv.getFloat64(0,true);}
 const hex=x=>x.toString(16).padStart(16,"0"),from=w=>BigInt("0x"+w);
 const count=shape=>shape.reduce((a,b)=>a*b,1);
 function state(options={}){return{nodes:new Map(),next:1n,error:0n,steps:0,allocations:0,events:[],writes:[],leaf_gradients:new Map(),retained:new Map(),options};}
 function make(s,shape,values,requires=1,temporary=false){
  const id=s.next++,fields=new Map(),set=(k,v)=>fields.set(BigInt(k),BigInt(v));
  set(0,shape.length);set(8,count(shape));set(32,requires);set(40,0);set(64,id);set(200,temporary?2:0);set(208,0);set(216,id+1000n);set(224,id+2000n);set(240,1);set(304,1);set(320,1);set(576,4);
  let stride=1;for(let i=shape.length-1;i>=0;i--){set(96+8*i,shape[i]);set(128+8*i,stride);stride*=Math.max(shape[i],1);}
  s.nodes.set(id,{id,shape:shape.slice(),logical:values.slice(),fields,binding:true,version:0});return id;
 }
 function node(s,id){const n=s.nodes.get(id);if(!n)throw Error("NON_NATIVE missing node "+id);return n;}
 function field(s,id,off){return node(s,id).fields.get(BigInt(off))||0n;}
 function get(s,a){if(a===0n)return s.error;return field(s,a/1024n,a%1024n);}
 function put(s,a,v){node(s,a/1024n).fields.set(a%1024n,v);return 1n;}
 function shapeSame(s,a,b){return s.nodes.has(a)&&s.nodes.has(b)&&field(s,a,576)===field(s,b,576)&&JSON.stringify(node(s,a).shape)===JSON.stringify(node(s,b).shape);}
 function geometry(s,id){return s.nodes.has(id)&&node(s,id).shape.length<=4&&field(s,id,576)===4n&&field(s,id,304)===1n&&field(s,id,240)===1n;}
 function allocate(s,shape,values){s.allocations++;s.events.push({call:"fake_allocator",ordinal:s.allocations,raw200:2,shape:shape.slice()});if(s.options.fail_allocation===s.allocations)return 0n;return make(s,shape,values,0,true);}
 function accumulate(s,id,words,role){s.events.push({call:role,node:id.toString(),complete_words:words.map(hex)});if(s.options.fail_leaf===id)return 0n;const old=s.leaf_gradients.get(id);s.leaf_gradients.set(id,old?old.map((w,i)=>bits(number(w)+number(words[i]))):words.slice());return 1n;}
 function external(name,args,s){
  const a=args;
  if(name==="dptr")return a[1]*1024n;
  if(name==="getw"||name==="main3884calls_getw_48")return get(s,a[1]);
  if(name==="putw")return put(s,a[1],a[2]);
  if(name==="valid")return s.nodes.has(a[1])?1n:0n;
  if(name==="f64ad_geometry")return geometry(s,a[1])?1n:0n;
  if(name==="f64ad_binding_valid")return node(s,a[1]).binding?1n:0n;
  if(name==="f64permview_operand_v1")return geometry(s,a[1])&&field(s,a[1],32)===1n&&field(s,a[1],8)<=256n&&[0n,17n,44n].includes(field(s,a[1],40))?1n:0n;
  if(name==="gradient_shape_matches")return shapeSame(s,a[1],a[2])?1n:0n;
  if(name==="f64binaryad_previous_binary"){s.events.push({call:"original_fallback",operation:a[1].toString()});return 777n;}
  if(name==="f64binaryad_add_tensor"||name==="f64binaryad_multiply_tensor"){
   const l=node(s,a[2]),r=node(s,a[3]),op=a[1];need(shapeSame(s,a[2],a[3]),"modeled unchanged arithmetic receives same shape");
   s.events.push({call:name,operation:op.toString(),left:a[2].toString(),right:a[3].toString()});
   const values=l.logical.map((w,i)=>bits(op===1n?number(w)+number(r.logical[i]):op===2n?number(w)-number(r.logical[i]):number(w)*number(r.logical[i])));
   return allocate(s,l.shape,values);
  }
  if(name==="f64inplacead_record"){
   const x=node(s,a[1]),op=a[2];for(const [k,v]of [[40,op],[48,a[3]],[56,a[4]],[72,1n],[80,1n]])x.fields.set(BigInt(k),v);
   for(const p of [a[3],a[4]])node(s,p).fields.set(208n,field(s,p,208)+1n);
   if(op===3n){x.fields.set(280n,100000n+a[3]);x.fields.set(288n,100000n+a[4]);}
   s.events.push({call:name,kind:op.toString(),left:a[3].toString(),right:a[4].toString(),saved:[field(s,a[1],280).toString(),field(s,a[1],288).toString()]});return a[1];
  }
  if(name==="f64ad_saved_valid")return a[1]===100000n+a[2]?1n:0n;
  if(name==="graph_saved_check"){s.events.push({call:name,saved:a[1].toString()});if(s.options.saved_fail){s.error=6n;return 0n;}return 1n;}
  if(name==="terror"){if(s.error===0n)s.error=a[1];s.events.push({call:name,code:a[1].toString()});return 0n;}
  if(name==="typed_descriptor"){
   need(a[4]===1n&&a[5]===4n,"actual gradient copy selects width8 dtype4 owned descriptor");
   const parent=node(s,a[2]/1024n);need(BigInt(parent.shape.length)===a[1],"actual gradient copy keeps complete rank and shape");
   return allocate(s,parent.shape,Array(count(parent.shape)).fill(0n));
  }
  if(name==="is_dense")return 1n;
  if(name==="tget")return node(s,a[1]).logical[Number(a[2])];
  if(name==="taddr")return 1000000000n+a[1]*1000000n+a[2]*8n;
  if(name==="typed_store"){
   need(a[2]===8n,"complete F64 store width");
   const p=a[1]-1000000000n,id=p/1000000n,i=Number((p%1000000n)/8n);
   if(s.options.fail_write===s.writes.length+1){s.error=9n;return 0n;}
   need(i<node(s,id).logical.length,"modeled store within exact logical allocation");
   node(s,id).logical[i]=a[3];s.writes.push({node:id.toString(),index:i,word:hex(a[3]),raw200:field(s,id,200).toString()});return 1n;
  }
  if(name==="bump_version"){node(s,a[1]).version++;return 1n;}
  if(name==="f64inplacead_contract_matches")return 1n;
  if(name==="f64binaryad_retain"){
   s.events.push({call:name,node:a[1].toString(),seed:a[2].toString()});if(s.options.fail_retain)return 0n;
   const old=s.retained.get(a[1]),g=node(s,a[2]).logical;s.retained.set(a[1],old?old.map((w,i)=>bits(number(w)+number(g[i]))):g.slice());return 1n;
  }
  if(name==="f64binaryad_add_leaf"||name==="f64binaryad_computed_leaf")return accumulate(s,a[1],node(s,a[2]).logical,name);
  if(name==="f64binaryad_sum_computed"){
   s.events.push({call:name,left:a[1].toString(),right:a[2].toString()});
   const x=node(s,a[1]),y=node(s,a[2]);x.logical=x.logical.map((w,i)=>bits(number(w)+number(y.logical[i])));return a[1];
  }
  if(name==="release_backward_saved"){
   const n=node(s,a[1]);n.fields.set(280n,0n);n.fields.set(288n,0n);n.fields.set(328n,1n);s.events.push({call:name,node:a[1].toString()});return 1n;
  }
  throw Error("NON_NATIVE unsupported external "+name);
 }
 function invoke(name,args,s){
  if(!functions[name])return external(name,args,s);
  const f=functions[name];let block=f.entry,values=args;
  while(true){if(++s.steps>2000000)throw Error("NON_NATIVE bounded evaluator budget");const b=f.blocks[block],v=new Map(b.args.map((n,i)=>[n,values[i]]));let transition=false;
   const read=x=>{if(!v.has(x))throw Error("unbound "+x);return v.get(x);},as=x=>x?x.split(",").map(read):[];
   for(const line of b.lines){let m;if((m=/^  ret\(([^)]*)\)$/.exec(line)))return read(m[1]);
    if((m=/^  jump ([^(]+)\(([^)]*)\)$/.exec(line))){block=m[1];values=as(m[2]);transition=true;break;}
    if((m=/^  branch ([^ ]+) ([^(]+)\(([^)]*)\) ([^(]+)\(([^)]*)\)$/.exec(line))){const q=read(m[1]);block=q?m[2]:m[4];values=as(q?m[3]:m[5]);transition=true;break;}
    m=/^  ([^:]+):[^ ]+ = ([^(]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(!m)throw Error("unsupported actual HIA line "+line);const a=as(m[3]),op=m[2];let r;
    if(op==="const")r=BigInt(/^\{"value":([0-9]+)\}$/.exec(m[4])[1]);
    else if(op==="call")r=invoke(JSON.parse(m[4]).function,a,s);
    else if(op==="compare.eq")r=a[0]===a[1];else if(op==="compare.ne")r=a[0]!==a[1];else if(op==="compare.lt")r=a[0]<a[1];else if(op==="compare.le")r=a[0]<=a[1];else if(op==="compare.gt")r=a[0]>a[1];else if(op==="compare.ge")r=a[0]>=a[1];
    else if(op==="bool.and")r=a[0]&&a[1];else if(op==="bool.or")r=a[0]||a[1];else if(op==="bool.not")r=!a[0];
    else if(op==="bit.or")r=a[0]|a[1];else if(op==="bit.and")r=a[0]&a[1];else if(op==="bit.xor")r=a[0]^a[1];
    else if(op==="int.add.wrap")r=(a[0]+a[1])&MASK;else if(op==="int.sub.wrap")r=(a[0]-a[1])&MASK;else if(op==="int.mul.wrap")r=(a[0]*a[1])&MASK;else if(op==="int.div.checked"){if(a[1]===0n)throw Error("NON_NATIVE divide by zero");r=a[0]/a[1];}
    else if(op==="select")r=a[0]?a[1]:a[2];else throw Error("NON_NATIVE unsupported operation "+op);
    v.set(m[1],r);
   }
   if(!transition)throw Error("NON_NATIVE missing terminator");
  }
 }

 function install(which){for(const r of component.complete_replacements)functions[r.name]=parseFunction(r.name,which==="before"?r.complete_before:r.complete_after);functions.f64inplacead_gradient_copy=parseFunction("f64inplacead_gradient_copy",gradientCopy.complete_body);}
 function snapshot(s){return{error:s.error.toString(),allocations:s.allocations,events:s.events,writes:s.writes,leaf_gradients:[...s.leaf_gradients].map(([id,a])=>({id:id.toString(),words:a.map(hex)})),retained:[...s.retained].map(([id,a])=>({id:id.toString(),words:a.map(hex)})),nodes:[...s.nodes.values()].map(n=>({id:n.id.toString(),shape:n.shape,words:n.logical.map(hex),version:n.version,fields:[...n.fields].map(([k,v])=>[k.toString(),v.toString()])})),HIA_block_transitions:s.steps};}
 function record(label,s,result,extra={}){const row={label,returned:result.toString(),...extra,complete_observed:snapshot(s)};cases.push(row);return row;}
 function setup(c,operation=2n){const s=state(),l=make(s,c.shape,c.left_words.map(from)),r=c.alias==="same-tensor-object"?l:make(s,c.shape,c.right_words.map(from));const y=invoke("binary",[s,operation,l,r],s);return{s,l,r,y};}
 function sameWords(a,b){return JSON.stringify(a.map(hex))===JSON.stringify(b.map(hex));}
 need(fixture.cases.length===12&&fixture.population===12,"independent twelve-case population fixed");
 need(U.identity(gradientCopy.complete_body).sha256===gradientCopy.identity.sha256,"complete actual gradient copy body identity");
 install("after");
 for(const c of fixture.cases){
  const {s,l,r,y}=setup(c);need(y!==0n&&y!==777n&&s.error===0n,c.id+" actual new forward selection");
  need(field(s,y,40)===2n&&field(s,y,280)===0n&&field(s,y,288)===0n,c.id+" kind2 and no Saved payload");
  if(c.mutations_after_forward)for(const m of c.mutations_after_forward){const n=node(s,m.operand==="left"?l:r);n.logical=m.words.map(from);n.version++;}
  let leftExpected=null,rightExpected=null,result=0n;
  for(const ss of c.seed_words){
   const words=ss===null?Array(count(c.shape)).fill(bits(1)):ss.map(from),seed=ss===null?0n:make(s,c.shape,words,0),before=seed?node(s,seed).logical.slice():null;
   result=invoke("f64binaryad_backward",[s,y,seed,0n],s);
   need(result===1n&&s.error===0n,c.id+" actual backward control-flow completed");
   if(seed)need(sameWords(node(s,seed).logical,before),c.id+" original incoming seed remains bit-identical");
   const neg=words.map(w=>w^SIGN);
   if(l===r){const both=words.map((w,i)=>bits(number(w)+number(neg[i])));leftExpected=leftExpected?leftExpected.map((w,i)=>bits(number(w)+number(both[i]))):both;}
   else{leftExpected=leftExpected?leftExpected.map((w,i)=>bits(number(w)+number(words[i]))):words;rightExpected=rightExpected?rightExpected.map((w,i)=>bits(number(w)+number(neg[i]))):neg;}
  }
  need(sameWords(s.leaf_gradients.get(l),leftExpected),c.id+" complete left derivative words");
  if(l!==r)need(sameWords(s.leaf_gradients.get(r),rightExpected),c.id+" complete right true-negation derivative words");
  need(!s.events.some(e=>e.call==="graph_saved_check"||e.call==="release_backward_saved"),c.id+" no nonexistent Saved payload read or release");
  need(s.writes.every(w=>w.raw200==="2"),c.id+" modeled actual allocator uses raw200=2 throughout private copy stores");
  record(c.id,s,result,{fixed_case:c,scope:"NON_NATIVE actual candidate HIA control flow; original memory, geometry, Owner and arithmetic primitives are explicit fakes"});
 }
 for(const op of [1n,3n])for(const shared of [false,true]){
  const c={shape:[3],left_words:[1,-2,3].map(bits).map(hex),right_words:[-4,2,0.5].map(bits).map(hex),alias:shared?"same-tensor-object":"distinct-leaves"};
  let prior=null;
  for(const which of ["before","after"]){install(which);const {s,y}=setup(c,op),seed=make(s,[3],[0,-0,1.25].map(bits),0),result=invoke("f64binaryad_backward",[s,y,seed,0n],s),row=record("original-"+op+"-"+shared+"-"+which,s,result);need(result===1n,"existing add/mul route still completes "+op+"/"+shared+"/"+which);const projection={...row.complete_observed};delete projection.HIA_block_transitions;if(prior)need(JSON.stringify(projection)===JSON.stringify(prior),"complete old/new modeled side effects identical "+op+"/"+shared);else prior=projection;}
 }
 install("after");
 const base=fixture.cases[3];
 for(const which of ["saved-left","saved-right","freed"]){const {s,y}=setup(base);node(s,y).fields.set(BigInt(which==="saved-left"?280:which==="saved-right"?288:328),1n);const result=invoke("f64binaryad_saved_check",[s,y],s);record("reject-sub-"+which,s,result);need(result===0n&&s.error===7n,"kind2 cannot acquire multiplication Saved/freed state "+which);}
 for(const which of ["allocation","store","retain"]){const {s,y}=setup(base),g=make(s,base.shape,base.seed_words[0].map(from),0);if(which==="allocation")s.options.fail_allocation=s.allocations+1;if(which==="store")s.options.fail_write=1;if(which==="retain")s.options.fail_retain=true;const result=invoke("f64binaryad_backward",[s,y,g,0n],s);record("modeled-failure-"+which,s,result);need(result===0n&&s.leaf_gradients.size===0,"no modeled leaf publish before failed sub temporary stage "+which);}
 for(const req of [[1,0],[0,1]]){const s=state(),l=make(s,[],[bits(1)],req[0]),r=make(s,[],[bits(2)],req[1]),result=invoke("binary",[s,2n,l,r],s);record("single-tracked-fallback-"+req.join("-"),s,result);need(result===777n&&s.allocations===0,"single-tracked sub remains actual original fallback selection "+req);}
 {const s=state(),l=make(s,[1],[bits(1)]),r=make(s,[3],[bits(2),bits(3),bits(4)]),result=invoke("binary",[s,2n,l,r],s);record("broadcast-fallback",s,result);need(result===777n&&s.allocations===0,"new sub route does not broaden exact same-shape predicate");}
 {const s=state(),l=make(s,[257],Array(257).fill(bits(1))),r=make(s,[257],Array(257).fill(bits(2))),result=invoke("binary",[s,2n,l,r],s);record("finite-domain-fallback",s,result);need(result===777n&&s.allocations===0,"unchanged fake finite operand validator rejects count257");}
 const rawSeeds=[0n,0x8000000000000000n,0x7ff0000000000000n,0xfff0000000000000n,0x7ff8000000000123n,0xfff8000000000456n,0x7ff0000000000789n];
 for(const seedWord of rawSeeds){const c={shape:[],left_words:[hex(bits(1))],right_words:[hex(bits(2))],alias:"distinct-leaves"},q=setup(c),g=make(q.s,[],[seedWord],0),result=invoke("f64binaryad_backward",[q.s,q.y,g,0n],q.s);record("raw-sign-bit-"+hex(seedWord),q.s,result);need(result===1n&&q.s.leaf_gradients.get(q.r)[0]===(seedWord^SIGN)&&node(q.s,g).logical[0]===seedWord,"actual XOR preserves every non-sign bit "+hex(seedWord));}
 return{schema:"heptatorch.f64-sub.finite-NON_NATIVE-controls.v1",status:"PASS_FINITE_NON_NATIVE_ACTUAL_HIA_TEXT",component_identity:U.identity(JSON.stringify(component)),case_input_identity:U.identity(JSON.stringify(fixture)),checks:checks.length,complete_checks:checks,cases:cases.length,complete_cases:cases,mode:"actual four candidate bodies and original complete gradient_copy interpreted using inherited parser/evaluator; memory/Owner/geometry/old arithmetic/leaf accumulation are explicitly modeled",actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,actual_Owner_atomicity:false,qualification:"NONE",limits:"This checks local control flow and raw-word sign negation. It does not execute actual allocator/Storage/Version/leaf providers or establish rollback."};
}
