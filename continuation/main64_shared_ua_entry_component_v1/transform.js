(function createSharedEntryComponent(H) {
"use strict";
const NAME="shared_ua_entry_dispatch_v1";
const MODES=[
 {mode:0,name:"adam_scalar64_ua_entry",frame:"adam_scalar64_frame_valid",typed:"typed_command",optimizer:"owned_optimizer_command",scratch:false},
 {mode:1,name:"adam_scalar65_ua_entry",frame:"adam_scalar65_frame_valid",typed:"typed_command",optimizer:"adam_scalar65_optimizer_command",scratch:true},
 {mode:2,name:"adam_scalar66_ua_entry",frame:"adam_scalar66_frame_valid",typed:"typed_command",optimizer:"adam_scalar66_optimizer_command",scratch:true},
 {mode:3,name:"adam_scalar67_ua_entry",frame:"adam_scalar67_frame_valid",typed:"typed_command",optimizer:"adam_scalar67_optimizer_command",scratch:true},
 {mode:4,name:"publicinspect_ua_entry_v1",frame:"frame_valid",typed:"publicinspect_typed_dispatch_v1",optimizer:"owned_optimizer_command",scratch:false},
 {mode:5,name:"publicstorage_ua_entry_v1",frame:"frame_valid",typed:"publicstorage_typed_dispatch_v1",optimizer:"owned_optimizer_command",scratch:false}
];
const REMOVED="so_saved_live";
const need=(v,m)=>{if(!v)throw Error("shared entry component: "+m);};
const same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
const copy=x=>JSON.parse(JSON.stringify(x));
const csv=s=>s?s.split(","):[];
const ps=s=>csv(s).map(x=>{const m=/^([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+)$/.exec(x);need(m,"parameter syntax");return {name:m[1],type:m[2]};});
const fmt=a=>a.map(p=>p.name+":"+p.type).join(",");
const sub=(s,m)=>s.replace(/\b[A-Za-z_][A-Za-z0-9_]*\b/g,n=>Object.hasOwn(m,n)?m[n]:n);
const once=(s,a,b,m)=>{need(a!==""&&s.split(a).length===2,m+" exact unique preimage");return s.replace(a,b);};
function parseUnit(raw) {
 need(typeof raw==="string"&&raw.endsWith("\n"),"whole newline-terminated unit");
 const top=/^(hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z0-9_]*\n)(exports\(([^\n]*)\)\n)/.exec(raw);
 need(top,"unit envelope");
 const signatures={},definitions={},imports={},order=[];
 let at=top[0].length;
 while(at<raw.length){
  const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(([A-Za-z_][A-Za-z0-9_]*)\))\n/.exec(raw.slice(at));
  need(m,"complete top-level parse at "+at);
  const name=m[1];need(!Object.hasOwn(signatures,name),"unique signature "+name);
  signatures[name]={params:ps(m[2]),results:csv(m[3]),effects:csv(m[4]),entry:m[5]==="external()"?null:m[6],header:m[0]};order.push(name);
  if(m[5]==="external()"){imports[name]=m[0];at+=m[0].length;}
  else{
   const end=raw.indexOf("\nend\n",at+m[0].length);need(end>=0,"complete function "+name);
   definitions[name]=raw.slice(at,end+5);at=end+5;
  }
 }
 const exports=csv(top[3]);same([...new Set(exports)],exports,"unique exports");
 for(const n of exports)need(Object.hasOwn(definitions,n),"export definition "+n);
 return {raw,header:top[1],exportLine:top[2],exports,signatures,definitions,imports,order};
}
function parseFunction(body) {
 const head=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z0-9_]*)\)\n/.exec(body);
 need(head,"function header");
 let at=head[0].length;const blocks=[];
 while(body.slice(at)!=="end\n"){
  const m=/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)\n/.exec(body.slice(at));need(m,"whole block at "+at);
  const next=body.indexOf("\nblock ",at+m[0].length),end=body.indexOf("\nend\n",at+m[0].length);need(end>=0,"function end");
  const stop=next>=0&&next<end?next:end;
  const lines=body.slice(at+m[0].length,stop+1).split("\n");need(lines.pop()==="","block newline");
  need(lines.length>=1,"block terminator");const term=lines.pop();
  need(/^  (ret\(|jump |branch |trap)/.test(term),"closed terminator "+m[1]);
  blocks.push({name:m[1],params:ps(m[2]),ops:lines,term});at=stop+1;
 }
 return {name:head[1],params:ps(head[2]),returns:csv(head[3]),effects:csv(head[4]),entry:head[5],header:head[0],blocks};
}
function renderBlock(b){return "block "+b.name+"("+fmt(b.params)+")\n"+b.ops.join("\n")+(b.ops.length?"\n":"")+b.term+"\n";}
function edges(term){
 if(/^  ret\(/.test(term)||/^  trap/.test(term))return [];
 const out=[...term.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)].map(m=>({target:m[1],args:csv(m[2])}));
 need(out.length===(term.startsWith("  branch ")?2:1),"edge count");return out;
}
function addModeEdge(term,mode){return edges(term).length?term.replace(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g,(_,n,a)=>n+"("+a+(a?",":"")+mode+")"):term;}
function block(name,params,ops,term){return {name,params,ops,term};}
function renameEnv(env,prefix){
 const params=env.map((p,i)=>({name:prefix+"_p"+i,type:p.type}));
 const map=Object.fromEntries(env.map((p,i)=>[p.name,params[i].name]));return {params,map};
}
function dispatch(prefix,origin,env,pre,tests,cases,fallback,finish) {
 const result=[],rootMode="shared_mode_"+origin.name,envNames=env.map(p=>p.name);
 const testName=i=>i===0?origin.name:"shared_"+prefix+"_test_"+i;
 const caseName=c=>"shared_"+prefix+"_case_"+c;
 for(let i=0;i<tests.length;i++){
  const ren=i===0?{params:origin.params,map:{}}:renameEnv(env,testName(i));
  const localMode=ren.map[rootMode]||rootMode,val="shared_"+prefix+"_value_"+i,eq="shared_"+prefix+"_eq_"+i;
  const zeroRef=prefix==="frame"&&i===0?(ren.map.v18||"v18"):null;
  const ops=i===0?[...pre]:[];
  if(!zeroRef)ops.push("  "+val+':u64 = const() {"value":'+tests[i]+"}");
  ops.push("  "+eq+":bool = compare.eq("+localMode+","+(zeroRef||val)+")");
  const args=envNames.map(n=>ren.map[n]||n).join(",");
  const no=i+1<tests.length?testName(i+1):caseName(fallback);
  result.push(block(testName(i),ren.params,ops,"  branch "+eq+" "+caseName(tests[i])+"("+args+") "+no+"("+args+")"));
 }
 for(const c of [...tests,fallback]){
  const ren=renameEnv(env,caseName(c)),res="shared_"+prefix+"_result_"+c;
  const op=sub(cases[c],{...ren.map,[prefix==="frame"?"v20":prefix==="typed"?"v322":"v392"]:res});
  result.push(block(caseName(c),ren.params,[op],finish(ren.map,res)));
 }
 return result;
}
function baseline(base,row) {
 let b=once(base,"fn adam_scalar64_ua_entry(","fn "+row.name+"(","entry name");
 b=once(b,'{"function":"adam_scalar64_frame_valid"}','{"function":"'+row.frame+'"}',"frame hook");
 b=once(b,'{"function":"typed_command"}','{"function":"'+row.typed+'"}',"typed hook");
 const old='  v392:u64 = call(v366,v367,v368,v391,v374,v372) {"function":"owned_optimizer_command"}';
 const neu='  v392:u64 = call(v366,v367,v368,v391,v374,v372'+(row.scratch?",v369":"")+') {"function":"'+row.optimizer+'"}';
 return once(b,old,neu,"optimizer hook");
}
function helperFrom(base) {
 const parsed=parseFunction(base),originalNames=parsed.blocks.map(b=>b.name),expanded=[];
 const lifted=parsed.blocks.map(b=>({...copy(b),params:[...copy(b.params),{name:"shared_mode_"+b.name,type:"u64"}],term:addModeEdge(b.term,"shared_mode_"+b.name)}));
 for(const b of lifted){
  if(b.name==="b2"){
   need(b.ops.length===4,"frame block four operations");
   need(b.ops[2]==='  v20:u64 = call(v12) {"function":"adam_scalar64_frame_valid"}',"frame exact site");
   const env=[...b.params,{name:"v18",type:"u64"}],joinName="shared_frame_join",ren=renameEnv([...env,{name:"v20",type:"u64"}],joinName);
   const cases={};for(let m=0;m<5;m++)cases[m]='  v20:u64 = call(v12) {"function":"'+(m<4?MODES[m].frame:"frame_valid")+'"}';
   expanded.push(...dispatch("frame",b,env,b.ops.slice(0,2),[0,1,2,3],cases,4,
    (map,res)=>"  jump "+joinName+"("+env.map(p=>map[p.name]).concat(res).join(",")+")"));
   expanded.push(block(joinName,ren.params,b.ops.slice(3).map(s=>sub(s,ren.map)),sub(b.term,ren.map)));
  }else if(b.name==="b23"||b.name==="b27"){
   const typed=b.name==="b23",prefix=typed?"typed":"optimizer",record=typed?"v321":"v391";
   need(b.ops.length===5,"dispatcher block five operations");
   const env=[...b.params,{name:record,type:"u64"}],cases={},tests=typed?[4,5]:[1,2,3],fallback=0;
   for(const m of [...tests,fallback]){
    if(typed)cases[m]='  v322:u64 = call(v296,v297,v298,v299,v321,v304,v302) {"function":"'+MODES[m].typed+'"}';
    else cases[m]='  v392:u64 = call(v366,v367,v368,v391,v374,v372'+(MODES[m].scratch?",v369":"")+') {"function":"'+MODES[m].optimizer+'"}';
   }
   expanded.push(...dispatch(prefix,b,env,b.ops.slice(0,4),tests,cases,fallback,(map,res)=>sub(b.term,{...map,[typed?"v322":"v392"]:res})));
  }else expanded.push(b);
 }
 const params=[...parsed.params,{name:"shared_mode_b0",type:"u64"}];
 const header="fn "+NAME+"("+fmt(params)+") -> ("+parsed.returns.join(",")+") effects("+parsed.effects.join(",")+") entry("+parsed.entry+")\n";
 return {body:header+expanded.map(renderBlock).join("")+"end\n",originalNames};
}
function wrapper(before,row) {
 const f=parseFunction(before);need(f.params.length===4&&f.blocks[0].name==="b0","four original buffer parameters");
 return f.header+"block b0("+fmt(f.params)+")\n"+'  shared_mode:u64 = const() {"value":'+row.mode+"}\n"+
  '  shared_return:u32 = call(v0,v1,v2,v3,shared_mode) {"function":"'+NAME+'"}\n'+"  ret(shared_return)\nend\n";
}

function specialize(helper,base,mode) {
 need(Number.isInteger(mode)&&mode>=0&&mode<6,"closed wrapper mode");
 const f=parseFunction(helper),orig=parseFunction(base),table=Object.fromEntries(f.blocks.map(b=>[b.name,b]));
 const oldNames=new Set(orig.blocks.map(b=>b.name)),out=[];
 for(const old of orig.blocks){
  let b=table[old.name],map={},known={},ops=[],steps=0;need(b,"original block retained");
  known["shared_mode_"+old.name]=mode;
  const alias=n=>Object.hasOwn(map,n)?map[n]:n;
  for(;;){
   need(++steps<=16,"finite private dispatch");
   for(const op of b.ops){
    const def=/^  ([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^()]*)\)(?: (.*))?$/.exec(op);
    if(def&&/^shared_(frame|typed|optimizer)_(value|eq)_/.test(def[1])){
     const args=csv(def[4]).map(alias),attrs=def[5]?JSON.parse(def[5]):null;
     if(def[3]==="const")known[def[1]]=attrs.value;
     else{need(def[3]==="compare.eq"&&args.length===2&&args.every(n=>Object.hasOwn(known,n)),"known selector operands");known[def[1]]=known[args[0]]===known[args[1]];}
     continue;
    }
    if(def&&/^shared_(frame|typed|optimizer)_result_/.test(def[1]))map[def[1]]=def[1].startsWith("shared_frame_")?"v20":def[1].startsWith("shared_typed_")?"v322":"v392";
    const rendered=sub(op,map);ops.push(rendered);
    if(def&&def[3]==="const"){const attrs=def[5]?JSON.parse(def[5]):null;if(attrs)known[alias(def[1])]=attrs.value;}
   }
   const es=edges(b.term),internal=es.some(e=>!oldNames.has(e.target));
   if(!internal){
    let term=sub(b.term,map);
    if(es.length)term=term.replace(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g,(_,target,a)=>{
     const args=csv(a),m=args.pop();need(known[m]===mode,"mode threaded to old edge");return target+"("+args.join(",")+")";
    });
    out.push(block(old.name,copy(old.params),ops,term));break;
   }
   need(es.every(e=>!oldNames.has(e.target)),"private dispatch edge domain");
   let chosen;
   if(es.length===1)chosen=es[0];
   else{const cond=/^  branch ([A-Za-z_][A-Za-z0-9_]*) /.exec(b.term)[1];need(typeof known[alias(cond)]==="boolean","mode-only branch proven");chosen=es[known[alias(cond)]?0:1];}
   const dest=table[chosen.target];need(dest,"private destination exists");same(dest.params.length,chosen.args.length,"private edge arity");
   const fresh={...map};for(let i=0;i<dest.params.length;i++)fresh[dest.params[i].name]=alias(chosen.args[i]);map=fresh;b=dest;
  }
 }
 const row=MODES[mode],header=orig.header.replace("fn adam_scalar64_ua_entry(","fn "+row.name+"(");
 return header+out.map(renderBlock).join("")+"end\n";
}
function auditFunction(body,signatures) {
 const f=parseFunction(body),blocks=Object.fromEntries(f.blocks.map(b=>[b.name,b])),global=new Set();
 let edgeCount=0,edgeWords=0,opCount=0,maxParams=0,calls=0;
 const word=t=>["readbuf","mutbuf","buffer","chain"].includes(t)?2:1;
 const needTyped=(args,types,scope,m)=>{same(args.length,types.length,m+" arity");for(let i=0;i<args.length;i++){need(Object.hasOwn(scope,args[i]),m+" defined "+args[i]);same(scope[args[i]],types[i],m+" type "+i);}};
 for(const b of f.blocks){
  maxParams=Math.max(maxParams,b.params.length);need(b.params.length<=16,"original parameter cap");const scope={};
  for(const p of b.params){need(!global.has(p.name),"unique SSA "+p.name);global.add(p.name);scope[p.name]=p.type;}
  for(const op of b.ops){
   const m=/^  (.+) = ([A-Za-z0-9_.]+)\(([^()]*)\)(?: (.*))?$/.exec(op);need(m,"complete op "+b.name);
   const args=csv(m[3]),attrs=m[4]?JSON.parse(m[4]):null;
   for(const a of args)need(Object.hasOwn(scope,a),"local operand "+a+" in "+b.name);
   const results=m[1]==="_"?[]:ps(m[1]);
   if(m[2]==="call"){
    const sig=signatures[attrs.function];need(sig,"callee signature "+attrs.function);
    needTyped(args,sig.params.map(p=>p.type),scope,"call "+attrs.function);same(results.map(p=>p.type),sig.results,"call results");
    need(sig.effects.every(e=>f.effects.includes(e)),"declared effects cover callee");calls++;
   }
   if(/^shared_.*_(value|eq)_/.test(results[0]?.name||"")){
    need(["const","compare.eq"].includes(m[2]),"new selector operation closure");
    if(m[2]==="const"){same(results[0].type,"u64","mode constant type");need(Number.isInteger(attrs.value)&&attrs.value>=0&&attrs.value<=5,"closed mode constant");}
    else{needTyped(args,["u64","u64"],scope,"mode comparison");same(results[0].type,"bool","mode predicate type");}
   }
   for(const r of results){need(!global.has(r.name),"unique result "+r.name);global.add(r.name);scope[r.name]=r.type;}opCount++;
  }
  if(b.term.startsWith("  branch ")){const c=/^  branch (\w+) /.exec(b.term)[1];same(scope[c],"bool","branch predicate");}
  for(const e of edges(b.term)){
   need(blocks[e.target],"edge destination");need(e.target!==f.entry,"no branch to entry");
   needTyped(e.args,blocks[e.target].params.map(p=>p.type),scope,"edge "+b.name+" to "+e.target);
   edgeWords+=e.args.reduce((n,a)=>n+word(scope[a]),0);edgeCount++;
  }
  if(b.term.startsWith("  ret(")){const a=csv(/^  ret\(([^()]*)\)$/.exec(b.term)[1]);needTyped(a,f.returns,scope,"return");}
 }
 need(f.blocks.length<=256&&global.size<=2048,"function block/SSA limits");same(f.blocks.find(b=>b.name===f.entry).params,f.params,"entry ABI");
 return {blocks:f.blocks.length,instructions:opCount,edges:edgeCount,edge_words:edgeWords,max_block_parameters:maxParams,ssa_names:global.size,calls,returns:f.returns,parameter_types:f.params.map(p=>p.type)};
}
function derive(beforeRaw,ownerRaw) {
 const before=parseUnit(beforeRaw),owner=parseUnit(ownerRaw);
 need(!Object.hasOwn(before.signatures,NAME),"new helper absent locally");
 same(before.exports,Object.keys(before.definitions).sort((a,b)=>before.exports.indexOf(a)-before.exports.indexOf(b)),"all old definitions exported");
 same(Object.keys(before.definitions).length,94,"94 original definitions");same(Object.keys(before.imports).length,162,"162 original imports");
 const removed=before.imports[REMOVED];need(removed,"removed external exists");same(beforeRaw.split(REMOVED).length,2,"removed name appears only in its declaration");
 need(!before.exports.includes(REMOVED),"removed external not re-exported");
 same(before.signatures[REMOVED].params.map(p=>p.type),owner.signatures[REMOVED].params.map(p=>p.type),"owner exact parameter ABI");
 same(before.signatures[REMOVED].results,owner.signatures[REMOVED].results,"owner return ABI");same(before.signatures[REMOVED].effects,owner.signatures[REMOVED].effects,"owner effects ABI");
 need(owner.exports.includes(REMOVED),"owner still exports original implementation");
 const retained=["native_softmin_protocol_public_count","rankn_as_strided_vjp_nonoverlap","ranknmmad3128_gradient"];
 for(const name of retained){
  need(before.imports[name]&&owner.definitions[name]&&owner.exports.includes(name),"same owner dependency retained "+name);
  same(before.signatures[name].params.map(p=>p.type),owner.signatures[name].params.map(p=>p.type),"retained import parameter ABI "+name);
  same(before.signatures[name].results,owner.signatures[name].results,"retained import result ABI "+name);same(before.signatures[name].effects,owner.signatures[name].effects,"retained import effects "+name);
 }
 const base=before.definitions[MODES[0].name];need(base,"base body");
 for(const row of MODES)same(baseline(base,row),before.definitions[row.name],"complete original three-hook relation "+row.name);
 const derived=helperFrom(base),helper=derived.body,wrappers={};let after=beforeRaw;
 const oldExport=before.exportLine,newExport=oldExport.slice(0,-2)+","+NAME+")\n";after=once(after,oldExport,newExport,"append one internal HIA export");
 const where=beforeRaw.indexOf(removed),previous=beforeRaw.lastIndexOf("\nfn ",where-2)+1,next=beforeRaw.indexOf("\nfn ",where+removed.length-1)+1;
 need(previous>0&&next>where,"external neighbor anchors");
 const followingEnd=beforeRaw.indexOf("\n",next)+1,importBefore=beforeRaw.slice(previous,followingEnd),importAfter=importBefore.replace(removed,"");
 need(importBefore.includes(removed)&&!importAfter.includes(REMOVED),"external splice");after=once(after,importBefore,importAfter,"remove one unused external declaration");
 const functionRoutes=[];
 for(const row of MODES){const old=before.definitions[row.name],neu=wrapper(old,row);wrappers[row.name]=neu;after=once(after,old,neu,"whole wrapper "+row.name);functionRoutes.push({name:row.name,before:old,after:neu});}
 need(after.endsWith("end\n"),"append boundary");after+=helper;
 const parsed=parseUnit(after);same(parsed.exports,[...before.exports,NAME],"original export order plus one");
 same(Object.keys(parsed.definitions).length,95,"95 definitions");same(Object.keys(parsed.imports).length,161,"161 imports");same(Object.keys(parsed.signatures).length,256,"256 unchanged signature cap");
 for(const name of Object.keys(before.definitions)){same(parsed.signatures[name].header,before.signatures[name].header,"original complete ABI header "+name);if(!MODES.some(r=>r.name===name))same(parsed.definitions[name],before.definitions[name],"88 unchanged complete bodies "+name);}
 const projections=[];for(const row of MODES){const projected=specialize(helper,base,row.mode);same(projected,before.definitions[row.name],"full mode projection "+row.name);projections.push({mode:row.mode,name:row.name,identity:H.identity(projected),complete_body_equal:true});}
 const newAudit={};for(const n of [NAME,...MODES.map(r=>r.name)])newAudit[n]=auditFunction(parsed.definitions[n],parsed.signatures);
 const oldAudit={};for(const row of MODES)oldAudit[row.name]=auditFunction(before.definitions[row.name],before.signatures);
 const inverse=x=>{need(x.endsWith(helper),"complete appended helper inverse");x=x.slice(0,-helper.length);for(const route of [...functionRoutes].reverse())x=once(x,route.after,route.before,"inverse "+route.name);x=once(x,importAfter,importBefore,"inverse external declaration");return once(x,newExport,oldExport,"inverse export");};
 same(inverse(after),beforeRaw,"whole unit exact inverse");
 const callsOf=x=>[...x.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),selected=new Set(MODES.map(r=>r.name)),defs=before.definitions,seen=new Set(),work=MODES.flatMap(r=>callsOf(defs[r.name]));
 while(work.length){const n=work.pop();if(seen.has(n)||!defs[n])continue;seen.add(n);need(!selected.has(n),"no old local callback to wrapper");work.push(...callsOf(defs[n]));}
 same(Object.values(parsed.definitions).flatMap(b=>callsOf(b)).filter(n=>n===NAME).length,6,"only six new helper calls in unit");
 const census=u=>({definitions:Object.keys(u.definitions).length,imports:Object.keys(u.imports).length,signatures:Object.keys(u.signatures).length,exports:u.exports.length,blocks:(u.raw.match(/^block /gm)||[]).length,instructions:(u.raw.match(/ = /g)||[]).length,source_bytes:H.identity(u.raw).bytes});
 const beforeCensus=census(before),afterCensus=census(parsed);need(afterCensus.blocks<=2560&&afterCensus.instructions<=8192&&afterCensus.source_bytes<=1048576,"original unit caps");
 return {before:beforeRaw,after,helper,wrappers,modes:MODES,removed_import:removed,retained_owner_imports:retained,
  edits:{export:{before:oldExport,after:newExport},import:{before:importBefore,after:importAfter},function_routes:functionRoutes,appended_helper:helper},
  before_census:beforeCensus,after_census:afterCensus,old_audit:oldAudit,new_audit:newAudit,mode_projections:projections,local_callback_search:{visited:[...seen].sort(),wrapper_reached:false},inverse};
}
return {name:NAME,modes:MODES,parseUnit,parseFunction,edges,auditFunction,derive,specialize};
})
