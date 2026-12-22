"use strict";
function reviewParameterDetach(input,H){
 const MASK=18446744073709551615n,HIGH=9223372036854775808n;
 const checks=[],cases=[],guards=[],functions={},sources={};
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,cases,guards};throw e;}}
 const stringify=x=>JSON.stringify(x,(_,v)=>typeof v==="bigint"?v.toString():v);
 function eq(a,b){return stringify(a)===stringify(b);}
 const K=JSON.parse(input.complete_component);
 need(eq(H.identity(input.complete_component),{blob_sha:input.component.blob_sha,bytes:input.component.bytes,sha256:input.component.sha256}),"complete physical component identity");
 for(const r of input.complete_functions){need(eq(H.identity(r.complete_body),r.body),"complete body identity "+r.name);need(r.end-r.start===r.body.bytes,"exact whole-unit range "+r.name);sources[r.name]=r.complete_body;}
 need(sources.rankndetach3227_previous_detach===K.changes[0].complete_before,"exact original detach body");
 need(K.changes[0].complete_after.replace(K.changes[0].edits[0].after,K.changes[0].edits[0].before)===sources.rankndetach3227_previous_detach,"whole detach inverse");
 for(const [n,r]of Object.entries(sources))functions[n]=parseFunction(n,r);
 for(const h of input.changed_function_direct_headers){need(eq(H.identity(h.complete_header),h.identity),"complete unit33 callee declaration "+h.name);}
 need(eq([...new Set([...K.changes[0].complete_after.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]))],input.changed_function_direct_headers.map(h=>h.name)),"all changed-function actual callees declared");
 const afterParsed=parseFunction("rankndetach3227_previous_detach",K.changes[0].complete_after);
 const beforeParsed=functions.rankndetach3227_previous_detach;
 function parseFunction(name,raw){
  const h=/^fn ([^(]+)\(([^)]*)\).*entry\(([^)]*)\)\n/.exec(raw),blocks={},ms=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  need(h&&h[1]===name,"actual HIA text parsed "+name);
  for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
  return {args:h[2].split(",").map(x=>x.split(":")[0]),entry:h[3],blocks};
 }
 function invoke(name,args,s){
  if(!functions[name])return external(name,args,s);
  const f=functions[name];s.calls[name]=(s.calls[name]||0)+1;let block=f.entry,values=args;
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
    else if(op==="bit.or")r=a[0]|a[1];else if(op==="bit.and")r=a[0]&a[1];
    else if(op==="int.add.wrap")r=(a[0]+a[1])&MASK;else if(op==="int.sub.wrap")r=(a[0]-a[1])&MASK;else if(op==="int.mul.wrap")r=(a[0]*a[1])&MASK;else if(op==="int.div.checked"){if(a[1]===0n)throw Error("NON_NATIVE divide by zero");r=a[0]/a[1];}
    else if(op==="int.rem.checked"){if(a[1]===0n)throw Error("NON_NATIVE remainder by zero");r=a[0]%a[1];}
    else if(op==="buffer.len")r=s.buffer_length;else if(op==="int.cast")r=a[0]&MASK;
    else if(op==="select")r=a[0]?a[1]:a[2];else throw Error("NON_NATIVE unsupported operation "+op);
    v.set(m[1],r);
   }
   if(!transition)throw Error("NON_NATIVE missing terminator");
  }
 }

 function get(s,p){return s.memory.get(p)||0n;}
 function put(s,p,w){s.memory.set(p,w&MASK);return 0n;}
 function ptr(n){return 4096n+1024n*n;}
 function row(s,kind,handle){return s.slots.get(kind+":"+handle)||0n;}
 function external(name,a,s){
  s.external_calls[name]=(s.external_calls[name]||0)+1;
  if(name==="dptr")return ptr(a[1]);
  if(name==="getw"||/^main3884calls_getw_[0-9]+$/.test(name)||name==="so_uget")return get(s,a[1]);
  if(name==="putw"||name==="so_uput")return put(s,a[1],a[2]);
  if(name==="terror"){if(get(s,0n)===0n)put(s,0n,a[1]);return 0n;}
  if(name==="dtype_width")return [4n,8n,1n,8n,8n,2n,2n][Number(a[0])]||0n;
  if(name==="object_address")return a[1];
  if(name==="descriptor_page"||name==="storage_capacity")return s.failure===name?0n:1n;
  if(name==="memory_fill"){if(a[2]>672n||a[2]%8n!==0n||a[3]!==0n)throw Error("undeclared fill");for(let j=0n;j<a[2];j+=8n)put(s,a[1]+j,0n);return 0n;}
  if(name==="so_slot_new"){if(a[1]!==1n)throw Error("only no-own tensor allocation modeled");const h=++s.next_handle,r=700000n+(h-101n)*128n;s.slots.set("1:"+h,r);for(let j=0n;j<64n;j+=8n)put(s,r+j,0n);return h;}
  if(name==="so_slot_lookup")return row(s,a[1],a[2]);
  if(name==="so_tensor_live")return row(s,1n,a[1]);
  if(name==="so_storage_live"){const r=row(s,2n,a[1]);return r&&get(s,r+40n)>0n?r:0n;}
  if(name==="so_version_live"){const r=row(s,3n,a[1]);return r&&get(s,r+24n)>0n?r:0n;}
  if(name==="so_storage_retain"||name==="so_version_retain"){
   if(s.failure===name)return 1n;
   const k=name==="so_storage_retain"?2n:3n,r=row(s,k,a[1]),off=k===2n?40n:24n;
   if(!r||get(s,r+off)===0n)return 1n;
   put(s,r+off,get(s,r+off)+1n);s.retain_events.push({kind:k.toString(),handle:a[1].toString()});return 0n;
  }
  if(name==="native_softmin_protocol_public_count"){if(a[0]>2n)throw Error("encoded public counts outside finite fixtures");return a[0]===1n?1n:0n;}
  if(name==="resolve_handle")return a[1];
  if(name==="tensor_dtype")return get(s,ptr(a[1])+576n);
  if(name==="rankn_shape_base")return ptr(a[1])+96n;
  if(name==="rankn_stride_base")return ptr(a[1])+128n;
  if(name==="u1555_rankn_geometry_count"){
   const rank=a[1],shape=a[2],stride=a[3],length=a[4],offset=a[5];let n=1n,last=offset;
   if(rank>4n||offset>length)return 0n;
   for(let j=0n;j<rank;j++){const d=get(s,shape+8n*j);if(d>262144n)return 0n;n*=d;}
   if(n===0n)return 1n;
   for(let j=0n;j<rank;j++)last+=(get(s,shape+8n*j)-1n)*get(s,stride+8n*j);
   return n<=16777216n&&last<length?n+1n:0n;
  }
  if(name==="ranknmmad3128_binding_node"){
   const p=ptr(a[1]);if(get(s,p+384n)||get(s,p+392n)||get(s,p+360n))throw Error("bound gradients outside finite release domain");return 0n;
  }
  if(name==="so_slot_drop"){const key=a[1]+":"+a[2];if(!s.slots.has(key))return 1n;s.slots.delete(key);s.drop_events.push({kind:a[1].toString(),handle:a[2].toString()});return 0n;}
  if(name==="so_extent_release"){s.extent_events.push({address:a[1].toString(),bytes:a[2].toString()});return 0n;}
  throw Error("undeclared NON_NATIVE primitive or semantic frontier: "+name);
 }
 function makeState(f){
  const s={memory:new Map(),slots:new Map(),next_handle:101n,buffer_length:16777216n,failure:f.failure||null,steps:0,calls:{},external_calls:{},retain_events:[],drop_events:[],extent_events:[],gc_frontier:[]};
  put(s,0n,BigInt(f.initial_status||0));put(s,8n,2n);put(s,120n,1n);
  const p=ptr(1n),shape=f.shape.map(BigInt),dtype=BigInt(f.dtype),width=[4n,8n,1n,8n,8n,2n,2n][f.dtype];
  let count=1n;for(const d of shape)count*=d;
  const strides=[];let stride=1n;for(let i=shape.length-1;i>=0;i--){strides[i]=stride;stride*=shape[i]||1n;}
  if(f.strides)for(let i=0;i<strides.length;i++)strides[i]=BigInt(f.strides[i]);
  const offset=BigInt(f.offset||0),length=BigInt(f.storage_numel===undefined?Number(count):f.storage_numel)*width;
  for(let j=0n;j<672n;j+=8n)put(s,p+j,0n);
  for(const [off,w]of [[0,BigInt(shape.length)],[8,count],[16,HIGH+1000000n+offset],[32,BigInt(f.requires)],[64,1n],[192,101n],[200,1n],[216,11n],[224,21n],[232,offset],[240,1n],[304,1n],[320,1n],[576,dtype]])put(s,p+BigInt(off),w);
  for(let i=0;i<shape.length&&i<4;i++){put(s,p+96n+8n*BigInt(i),shape[i]);put(s,p+128n+8n*BigInt(i),strides[i]);}
  for(const [off,w]of Object.entries(f.source_fields||{}))put(s,p+BigInt(off),BigInt(w));
  const tr=700000n,sr=800000n,vr=800512n;s.slots.set("1:101",tr);s.slots.set("2:11",sr);s.slots.set("3:21",vr);
  for(const [off,w]of [[16,11n],[24,21n],[32,offset],[40,length-offset],[48,1n],[56,0n]])put(s,tr+BigInt(off),w);
  for(const [off,w]of [[16,1000000n],[24,length],[32,length],[40,1n],[48,1n]])put(s,sr+BigInt(off),w);
  put(s,vr+16n,7n);put(s,vr+24n,1n);
  const words=f.words||[];for(let i=0;i<words.length;i++)put(s,HIGH+1000000n+offset+8n*BigInt(i),BigInt("0x"+words[i]));
  return s;
 }
 function snapshot(s){
  return {memory:[...s.memory].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(([a,v])=>[a.toString(),v.toString()]),slots:[...s.slots].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(([k,v])=>[k,v.toString()]),steps:s.steps,complete_function_call_counts:{...s.calls},complete_primitive_call_counts:{...s.external_calls},retain_events:s.retain_events.map(x=>({...x})),drop_events:s.drop_events.map(x=>({...x})),extent_events:s.extent_events.map(x=>({...x})),gc_frontier:s.gc_frontier.map(x=>({...x})),status:get(s,0n).toString()};
 }
 function descriptorSnapshot(s,n){const p=ptr(n),words=[];for(let j=0n;j<672n;j+=8n)words.push(get(s,p+j).toString());return{node:n.toString(),complete_84_words:words};}
 function clone(s){return{...s,memory:new Map(s.memory),slots:new Map(s.slots),calls:{...s.calls},external_calls:{...s.external_calls},retain_events:s.retain_events.slice(),drop_events:s.drop_events.slice(),extent_events:s.extent_events.slice(),gc_frontier:s.gc_frontier.slice()};}
 function runOne(f,after){
  functions.rankndetach3227_previous_detach=after?afterParsed:beforeParsed;
  const s=makeState(f),sourceBefore=descriptorSnapshot(s,1n);
  const y=invoke("rankndetach3227_previous_detach",[s,BigInt(f.argument_node===undefined?1:f.argument_node)],s);
  const rawAfterDetach=snapshot(s),fieldsAfterDetach=y?descriptorSnapshot(s,y):null;
  let handle=0n,geometry=null,leaf=null,enabled=null,finish=null,release=null;
  if(y&&get(s,0n)===0n){
   handle=invoke("publish_tensor",[s,y],s);
   if(f.dtype===4){
    geometry=invoke("f64ad_geometry",[s,y],s);
    leaf=invoke("f64mmad2806_previous_f64ad_node_valid",[s,y],s);
    if(after&&leaf===1n){
     enabled=invoke("unifiedhalf2876_previous_leaf_requires_grad",[s,handle,1n],s);
     finish=invoke("finish_command",[s,2n],s);
    }
   }
  }
  const beforeRelease=snapshot(s),nodeBeforeRelease=y?descriptorSnapshot(s,y):null,sourceAfter=descriptorSnapshot(s,1n);
  if(after&&y&&get(s,0n)===0n&&f.dtype===4&&leaf===1n){
   const detached=invoke("ranknmmad3128_raw_row_release",[s,y],s);
   const middle={storage_refs:get(s,800040n).toString(),version_refs:get(s,800536n).toString(),storage_live:!!row(s,2n,11n),version_live:!!row(s,3n,21n)};
   const original=invoke("ranknmmad3128_raw_row_release",[s,1n],s);
   release={detached:detached.toString(),middle,original:original.toString(),complete_after:snapshot(s)};
  }
  return{state:s,result:{fixture:f,id:f.id,patched:after,returned:y.toString(),published:handle.toString(),geometry:geometry===null?null:geometry.toString(),plain_leaf:leaf===null?null:leaf.toString(),enabled:enabled===null?null:enabled.toString(),finish:finish===null?null:finish.toString(),source_before:sourceBefore,complete_after_detach:rawAfterDetach,descriptor_after_detach:fieldsAfterDetach,source_after:sourceAfter,descriptor_before_release:nodeBeforeRelease,complete_before_release:beforeRelease,release},afterDetachState:null};
 }
 let guardBase=null;
 for(const f of input.fixtures){
  const b=runOne(f,false),a=runOne(f,true);cases.push({id:f.id,complete_original:b.result,complete_candidate:a.result});
  const bm=new Map(b.result.complete_after_detach.memory),am=new Map(a.result.complete_after_detach.memory),all=new Set([...bm.keys(),...am.keys()]);
  const diffs=[...all].filter(k=>bm.get(k)!==am.get(k)).map(k=>({address:k,before:bm.get(k)||"0",after:am.get(k)||"0"}));
  cases[cases.length-1].complete_detach_memory_diff=diffs;
  const selected=f.dtype===4&&a.result.descriptor_after_detach!==null||f.dtype===4&&am.has((ptr(2n)+64n).toString());
  need(diffs.length===(selected?1:0)&&(!selected||diffs[0].address===(ptr(2n)+64n).toString()&&diffs[0].before==="1"&&diffs[0].after==="2"),f.id+" only dtype4 self-base word can differ");
  need(b.result.returned===a.result.returned&&b.result.published===a.result.published,f.id+" original return/publication unchanged");
  need(eq(b.result.complete_after_detach.retain_events,a.result.complete_after_detach.retain_events),f.id+" exact same original retain calls");
  need(eq(b.result.source_before,b.result.source_after)&&eq(a.result.source_before,a.result.source_after),f.id+" source descriptor and requires flag unchanged");
  if(a.result.returned!=="0"&&f.dtype===4){
   need(b.result.geometry==="0"&&b.result.plain_leaf==="0",f.id+" original complete geometry and leaf predicates reject copied base");
   need(a.result.geometry==="1"&&a.result.plain_leaf==="1",f.id+" candidate complete geometry and leaf predicates accept");
   need(a.result.enabled===a.result.published&&a.result.finish==="1",f.id+" actual positive F64 leaf90/publish/finish text reaches success");
   need(a.result.descriptor_after_detach.complete_84_words[25]==="2",f.id+" actual descriptor starts raw200=2");
   need(a.result.descriptor_before_release.complete_84_words[25]==="1"&&a.result.descriptor_before_release.complete_84_words[4]==="1",f.id+" actual publication and requires flag");
   need(a.result.release.detached==="1"&&a.result.release.original==="1"&&a.result.release.middle.storage_refs==="1"&&a.result.release.middle.version_refs==="1",f.id+" original row release preserves source Storage and Version until its own release");
   need(a.result.release.complete_after.extent_events.length===1&&!a.result.release.complete_after.slots.some(([k])=>k==="2:11"||k==="3:21"),f.id+" shared extent released once in declared primitive model");
  }
 }
 functions.rankndetach3227_previous_detach=afterParsed;
 const sf=input.fixtures[0],s=makeState(sf),y=invoke("rankndetach3227_previous_detach",[s,1n],s),h=invoke("publish_tensor",[s,y],s);
 for(const g of input.negative_guards){
  const q=clone(s);if(g.resource==="version")q.slots.delete("3:21");else put(q,ptr(y)+BigInt(g.offset),BigInt(g.value));
  const geo=invoke("f64ad_geometry",[q,y],q),leaf=invoke("f64mmad2806_previous_f64ad_node_valid",[q,y],q);
  guards.push({fixture:g,geometry:geo.toString(),plain_leaf:leaf.toString(),complete_after:snapshot(q)});
  need(leaf===0n,"unchanged strict leaf rejects "+g.id);
 }
 {const q=clone(s),r=invoke("unifiedhalf2876_previous_leaf_requires_grad",[q,h,2n],q);guards.push({fixture:{id:"flag2"},returned:r.toString(),complete_after:snapshot(q)});need(r===0n&&get(q,0n)===7n,"actual F64 leaf flag2 still status7");}
 {const q=clone(s),r=invoke("unifiedhalf2876_previous_leaf_requires_grad",[q,999n,1n],q);guards.push({fixture:{id:"invalid-public-handle"},returned:r.toString(),complete_after:snapshot(q)});need(r===0n&&get(q,0n)===1n,"actual invalid public handle still status1");}
 return{schema:"heptatorch.f64-parameter-detach.actual-text-controls.v1",status:"PASS_FINITE_SOURCE_AND_DECLARED_NON_NATIVE_MEMORY_MODELS",source_checks:checks.length,scenarios:cases.length,negative_guards:guards.length,complete_checks:checks,complete_scenarios:cases,complete_negative_guards:guards,
 bound_function_identities:input.complete_functions.map(r=>({name:r.name,body:r.body,whole_unit:r.whole_unit,start:r.start,end:r.end})),
 actually_interpreted_functions:[...new Set(cases.flatMap(c=>[c.complete_original,c.complete_candidate].flatMap(r=>Object.keys(r.release?r.release.complete_after.complete_function_call_counts:r.complete_before_release.complete_function_call_counts))).concat(guards.flatMap(g=>Object.keys(g.complete_after.complete_function_call_counts))))].sort(),
 model_boundary:{actual_HIA_function_text:true,JS_bigint_instruction_evaluation:true,primitive_memory_slots_geometry_and_resources:true,descriptor_allocator_body_executed:true,actual_Owner_transaction:false,full_gc:false,complete_graph_collect_since_public_live_path_executed:true,release_checked_at_original_raw_row_helper:true,negative_original90_full_fallback_not_executed:true,actual_CPython:false,actual_native:false,actual_Torch:false}};
}
