
function createIndependentSharedEntryReview(checks) {
"use strict";
const need=(ok,m)=>{checks.push(m);if(!ok)throw Error(m);};
const eq=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
const names=/^[A-Za-z_][A-Za-z0-9_]*$/,csv=s=>s?s.split(","):[];
const ps=s=>csv(s).map(v=>{const t=v.split(":");need(t.length===2&&names.test(t[0])&&names.test(t[1]),"typed parameter");return{name:t[0],type:t[1]};});
function unit(raw){
 const top=/^(hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z0-9_]*\n)(exports\(([^\n]*)\)\n)/.exec(raw);
 need(top&&raw.endsWith("\n"),"whole unit envelope");
 const signatures={},definitions={},imports={},segments=[],order=[];let offset=top[0].length;
 while(offset<raw.length){
  const h=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(([A-Za-z_][A-Za-z0-9_]*)\))\n/.exec(raw.slice(offset));
  need(h,"complete declaration");const n=h[1];need(!Object.hasOwn(signatures,n),"unique signature");
  signatures[n]={params:ps(h[2]),returns:csv(h[3]),effects:csv(h[4]),header:h[0],entry:h[6]||null};order.push(n);
  let end;
  if(h[5]==="external()"){end=offset+h[0].length;imports[n]=h[0];}
  else{const e=raw.indexOf("\nend\n",offset+h[0].length);need(e>=0,"complete function end");end=e+5;definitions[n]=raw.slice(offset,end);}
  segments.push({name:n,raw:raw.slice(offset,end),external:h[5]==="external()"});offset=end;
 }
 eq(offset,raw.length,"whole unit consumed");const exports=csv(top[3]);eq([...new Set(exports)],exports,"unique exports");
 for(const n of exports)need(Object.hasOwn(definitions,n),"every export defined");
 return{raw,header:top[1],exportLine:top[2],exports,signatures,definitions,imports,segments,order};
}
function func(raw,signatures){
 const lines=raw.split("\n"),h=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) entry\(([A-Za-z_][A-Za-z0-9_]*)\)$/.exec(lines[0]);
 need(h,"complete function header");
 const f={name:h[1],header:lines[0],params:ps(h[2]),returns:csv(h[3]),effects:csv(h[4]),entry:h[5],blocks:[]};let b=null;
 for(let i=1;i<lines.length;i++){
  const line=lines[i];
  if(line==="end"){eq(i,lines.length-2,"single whole function end");eq(lines[i+1],"","final LF");break;}
  let m=/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)$/.exec(line);
  if(m){b={name:m[1],params:ps(m[2]),header:line,ops:[],term:null};f.blocks.push(b);continue;}
  need(b&&b.term===null,"instruction before terminator");
  m=/^  (.+) = ([A-Za-z_][A-Za-z0-9_.]*)\(([^()]*)\)(.*)$/.exec(line);
  if(m){const args=csv(m[3]);need(args.every(x=>names.test(x)),"value operand syntax");b.ops.push({out:m[1]==="_"?[]:ps(m[1]),op:m[2],args,attrs:m[4],raw:line});continue;}
  m=/^  jump ([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)$/.exec(line);
  if(m){b.term={kind:"jump",edges:[{target:m[1],args:csv(m[2])}],raw:line};continue;}
  m=/^  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)$/.exec(line);
  if(m){b.term={kind:"branch",condition:m[1],edges:[{target:m[2],args:csv(m[3])},{target:m[4],args:csv(m[5])}],raw:line};continue;}
  m=/^  ret\(([^()]*)\)$/.exec(line);need(m,"closed instruction syntax");b.term={kind:"ret",args:csv(m[1]),edges:[],raw:line};
 }
 const blockMap=Object.fromEntries(f.blocks.map(x=>[x.name,x])),seen=new Set(),calls=[],edges=[],opcodes={};
 eq(Object.keys(blockMap).length,f.blocks.length,"unique blocks");need(blockMap[f.entry],"entry exists");eq(blockMap[f.entry].params,f.params,"exact entry ABI");
 const scalar=new Set(["u8","u32","u64","usize","bool"]),typed=(args,types,env,m)=>{eq(args.length,types.length,m+" arity");eq(args.map(x=>env.get(x)),types,m+" types");};
 for(const b of f.blocks){
  need(b.params.length<=16&&b.term,"parameter cap and terminator");const env=new Map();
  for(const p of b.params){need(!seen.has(p.name),"unique SSA formal");seen.add(p.name);env.set(p.name,p.type);}
  for(const op of b.ops){
   for(const a of op.args)need(env.has(a),"block-local input");
   const out=op.out.map(x=>x.type);opcodes[op.op]=(opcodes[op.op]||0)+1;
   if(op.op==="call"){
    const a=/^ \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}$/.exec(op.attrs);need(a&&signatures[a[1]],"declared callee");
    const s=signatures[a[1]];typed(op.args,s.params.map(x=>x.type),env,"call");eq(out,s.returns,"call result");need(s.effects.every(e=>f.effects.includes(e)),"callee effects covered");calls.push({block:b.name,function:a[1],args:[...op.args],results:op.out.map(x=>x.name)});
   }else if(op.op==="const"){eq(op.args,[],"const no input");need(op.out.length===1&&scalar.has(out[0]),"scalar const");need(/^ \{"value":(?:[0-9]+|true|false)\}$/.test(op.attrs),"constant literal");}
   else if(op.op==="buffer.len"){need(op.args.length===1&&["readbuf","mutbuf"].includes(env.get(op.args[0])),"buffer length input");eq(out,["usize"],"buffer length result");eq(op.attrs,"","buffer length attrs");}
   else if(op.op==="int.cast"){need(op.args.length===1&&scalar.has(env.get(op.args[0]))&&op.out.length===1&&scalar.has(out[0]),"scalar cast types");eq(op.attrs,' {"mode":"wrap"}',"cast mode");}
   else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op.op)){need(op.args.length===2&&env.get(op.args[0])===env.get(op.args[1])&&scalar.has(env.get(op.args[0])),"comparison types");eq(out,["bool"],"comparison result");eq(op.attrs,"","comparison attrs");}
   else if(/^int\.(add|sub|mul)\.wrap$/.test(op.op)){typed(op.args,["u64","u64"],env,"wrapping integer");eq(out,["u64"],"wrapping result");eq(op.attrs,"","wrapping attrs");}
   else if(/^bool\.(and|or)$/.test(op.op)){typed(op.args,["bool","bool"],env,"boolean op");eq(out,["bool"],"boolean result");eq(op.attrs,"","boolean attrs");}
   else if(op.op==="select"){need(op.args.length===3&&env.get(op.args[0])==="bool"&&env.get(op.args[1])===env.get(op.args[2]),"select types");eq(out,[env.get(op.args[1])],"select result");eq(op.attrs,"","select attrs");}
   else{eq(op.op,"buffer.fill_range","only original void buffer effect");typed(op.args,["mutbuf","usize","usize","u8"],env,"buffer fill");eq(out,[],"buffer fill void");eq(op.attrs,"","buffer fill attrs");}
   for(const p of op.out){need(!seen.has(p.name),"unique SSA result");seen.add(p.name);env.set(p.name,p.type);}
  }
  if(b.term.kind==="branch")eq(env.get(b.term.condition),"bool","branch type");
  for(const e of b.term.edges){need(blockMap[e.target]&&e.target!==f.entry,"declared nonentry target");typed(e.args,blockMap[e.target].params.map(x=>x.type),env,"edge");edges.push({from:b.name,to:e.target,args:[...e.args],words:e.args.reduce((n,a)=>n+(["readbuf","mutbuf"].includes(env.get(a))?2:1),0)});}
  if(b.term.kind==="ret")typed(b.term.args,f.returns,env,"return");
 }
 need(f.blocks.length<=256&&seen.size<=2048,"original block and SSA caps");
 return{...f,blockMap,calls,edges,ssa_count:seen.size,operations:f.blocks.reduce((n,b)=>n+b.ops.length,0),opcodes,max_parameters:Math.max(...f.blocks.map(b=>b.params.length))};
}

function projection(old,helper,mode,globalVisited){
 const oldNames=new Set(old.blocks.map(b=>b.name)),blocks=[],routes=[],usedHelpers=new Set();
 for(const ob of old.blocks){
  const start=helper.blockMap[ob.name];need(start,"original block exists");
  eq(start.params.slice(0,-1),ob.params,"original block params unchanged");eq(start.params.at(-1),{name:"shared_mode_"+ob.name,type:"u64"},"appended mode formal");
  let current=start,consumed=0,env=new Map(ob.params.map(p=>[p.name,{label:p.name,type:p.type}]));
  env.set(start.params.at(-1).name,{label:"$MODE",type:"u64",value:mode,mode:true});
  const ops=[],route=[current.name],seenPrivate=new Set();
  const value=name=>{const v=env.get(name);need(v,"exact mapped operand");return v;};
  for(;;){
   for(const op of current.ops){
    const out=op.out[0]?.name||"";
    if(/^shared_(frame|typed|optimizer)_(value|eq)_/.test(out)){
     need(op.out.length===1,"single selector result");let v;
     if(op.op==="const"){
      eq(op.args,[],"selector const input");eq(op.out[0].type,"u64","selector const type");
      const m=/^ \{"value":([0-5])\}$/.exec(op.attrs);need(m,"closed mode selector constant");v={label:"$CONST"+m[1],type:"u64",value:Number(m[1])};
     }else{
      eq(op.op,"compare.eq","selector only equality");eq(op.out[0].type,"bool","selector equality output");eq(op.args.length,2,"selector arity");eq(op.attrs,"","selector attrs");
      const a=op.args.map(value);need(a.every(x=>x.type==="u64"&&Number.isInteger(x.value)),"known mode and constant only");need(a.some(x=>x.mode===true),"mode not changed");
      v={label:"$BOOL"+(a[0].value===a[1].value),type:"bool",value:a[0].value===a[1].value};
     }
     env.set(out,v);continue;
    }
    const original=ob.ops[consumed++];need(original,"no extra original operation");
    eq(op.op,original.op,"same original operation order");eq(op.attrs,original.attrs,"same complete attributes and callee");eq(op.out.map(x=>x.type),original.out.map(x=>x.type),"same result types");eq(op.args.map(x=>value(x).label),original.args,"same original inputs");
    const outText=original.out.map(x=>x.name+":"+x.type).join(",")||"_",rendered="  "+outText+" = "+op.op+"("+op.args.map(x=>value(x).label).join(",")+")"+op.attrs;
    eq(rendered,original.raw,"whole original instruction from candidate");ops.push(rendered);
    for(let i=0;i<op.out.length;i++){
     const p=original.out[i],token={label:p.name,type:p.type},c=op.op==="const"&&/^ \{"value":([0-9]+)\}$/.exec(op.attrs);
     if(c&&Number.isSafeInteger(Number(c[1])))token.value=Number(c[1]);env.set(op.out[i].name,token);
    }
   }
   const t=current.term,internal=t.edges.some(e=>!oldNames.has(e.target));
   if(internal){
    need(t.edges.every(e=>!oldNames.has(e.target)),"private dispatch remains private");let edge;
    if(t.kind==="jump")edge=t.edges[0];
    else{eq(t.kind,"branch","private terminator");const v=value(t.condition);need(v.type==="bool"&&typeof v.value==="boolean","mode resolves private branch");edge=t.edges[v.value?0:1];}
    need(!seenPrivate.has(edge.target),"private path terminates");seenPrivate.add(edge.target);usedHelpers.add(edge.target);globalVisited.add(edge.target);
    const next=helper.blockMap[edge.target];need(next,"private target exists");eq(next.params.length,edge.args.length,"private edge arity");
    const nextEnv=new Map(next.params.map((p,i)=>{const v=value(edge.args[i]);eq(v.type,p.type,"private edge type");return[p.name,v];}));
    env=nextEnv;current=next;route.push(current.name);continue;
   }
   eq(consumed,ob.ops.length,"every original operation retained");eq(t.kind,ob.term.kind,"original terminator kind");let rendered;
   if(t.kind==="ret"){eq(t.args.map(x=>value(x).label),ob.term.args,"original return preserved");rendered="  ret("+t.args.map(x=>value(x).label).join(",")+")";}
   else{
    if(t.kind==="branch")eq(value(t.condition).label,ob.term.condition,"original branch condition");
    eq(t.edges.length,ob.term.edges.length,"original edge count");
    const es=t.edges.map((e,i)=>{
     const oe=ob.term.edges[i];eq(e.target,oe.target,"original target order");eq(e.args.length,oe.args.length+1,"one extra edge mode");
     const m=value(e.args.at(-1));need(m.mode===true&&m.value===mode&&m.type==="u64","original edge preserves wrapper mode");
     const args=e.args.slice(0,-1).map(x=>value(x).label);eq(args,oe.args,"original edge arguments preserved");return e.target+"("+args.join(",")+")";
    });
    rendered=t.kind==="jump"?"  jump "+es[0]:"  branch "+value(t.condition).label+" "+es.join(" ");
   }
   eq(rendered,ob.term.raw,"whole original terminator from candidate");
   blocks.push(ob.header+"\n"+ops.join("\n")+(ops.length?"\n":"")+rendered+"\n");
   routes.push({block:ob.name,path:route,original_operations:ops.length,original_edge_count:ob.term.edges.length});break;
  }
 }
 return{raw:old.header+"\n"+blocks.join("")+"end\n",routes,private_blocks:[...usedHelpers].sort()};
}
return{need,eq,unit,func,projection};
}


async function reviewSharedEntryPeer(IO,H) {
const PINS=[
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/before/scan3920v1_28.hepta",
    "blob_sha": "1aaea8fc61746f8760f072187842b2327e784167",
    "bytes": 534988,
    "sha256": "908463374408bd81a10629dde4d50f99b5f0c1ce1ba1ccd8461397b73ab33a84"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/after/scan3920v1_28.hepta",
    "blob_sha": "a4dd00c961462ea6ea85c57b459f0f0b6a216b70",
    "bytes": 443967,
    "sha256": "06713dc4c352c1c8e99f63dac2528f07adff0230a4fec7a8efd8363edbc1d992"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/after/shared_ua_entry_dispatch_v1.hepta",
    "blob_sha": "3acbdec0fe95102fa43d8eb582d5edb87dc27a8b",
    "bytes": 40298,
    "sha256": "8c85b3ab0efe547b6ef90d4a02f9dcad82863c10e6c7a192778bfd2765c9d376"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/transform.js",
    "blob_sha": "4f4fc9631dd3fb66497c5b91be567a95253b1616",
    "bytes": 20587,
    "sha256": "45a98c8aaa9a3d60c2e32e281f7ff5c415055756fff36f0db7d37d816f40f909"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/complete-derivation.json",
    "blob_sha": "f6e6aa1453922948524e6101f239564806eb1022",
    "bytes": 270568,
    "sha256": "1f8d781787bfdec36c3f6d7fbb345dd880554df3ef96bd1f8fa83b1b4404f317"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/numeric_capacity_partition_r40_v1.hepta",
    "blob_sha": "3a8c1997471f973566997e62a19578da58e43db1",
    "bytes": 94080,
    "sha256": "37bb6cacb4669b8a8fd55e74506d1b527203ed1927bb2641d5b2ff8e58864578"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/original_build.py",
    "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
    "bytes": 18797,
    "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/upstream_hia_selfhost_names.py",
    "blob_sha": "94c556243893e7e2aac74e5452bdd2ebe2324a18",
    "bytes": 45863,
    "sha256": "09f5f8c2f2ef8220622be4daf9d921a8ca8d6264bb7e3de62e4dc5697a96efb7"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/build_owned_module_compiler.py",
    "blob_sha": "97b4bc6692b163c85bdd3b723576bf05ecddfb94",
    "bytes": 13438,
    "sha256": "100f30829aec80caf1b333c67e936a259ae96eb08010e4c04c80012025b0aa12"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/owned_module_compiler_additions.txt",
    "blob_sha": "2f3de03988e8d4bb41116cb83ba2e4fe0b6e70eb",
    "bytes": 5030,
    "sha256": "2672ff04f50027c7310f9e7eb976aedbfb7db4d8d60d2d01d2b3c7e0436d4485"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/stack_budget_adapt.py",
    "blob_sha": "bc582074143aa0818bbc2139f811f5d4b8409904",
    "bytes": 19026,
    "sha256": "34dd29a5304383d32f3626cbb058321689f3c263053c848000277ee6f7c480e4"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/stack_compiler_additions.txt",
    "blob_sha": "7890a74e1296886a96444c05352880fe87fb3571",
    "bytes": 1599,
    "sha256": "6f43b58822aed620208b4d7300c704ce0fe9caf6cda23218a7797076f9584f96"
  },
  {
    "path": "continuation/main64_shared_ua_entry_component_v1/witness/stack_profile.json",
    "blob_sha": "0f533b6f99a259d8234652a04a6dce301360fd78",
    "bytes": 12361,
    "sha256": "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"
  }
],checks=[],R=createIndependentSharedEntryReview(checks),{need,eq}=R;
const settled=await Promise.allSettled(PINS.map(async pin=>({pin,raw:await IO.read(pin)}))),reads=[];
for(let i=0;i<settled.length;i++){need(settled[i].status==="fulfilled","whole input available");if(settled[i].status!=="fulfilled")throw settled[i].reason;const r=settled[i].value;eq(H.identity(r.raw),{blob_sha:r.pin.blob_sha,bytes:r.pin.bytes,sha256:r.pin.sha256},"whole input three identities");reads.push(r);}
const [br,ar,hr,tr,dr,or,bur,nr,oar,oer,sar,ser,spr]=reads;
const b=R.unit(br.raw),a=R.unit(ar.raw),o=R.unit(or.raw),D=JSON.parse(dr.raw),SP=JSON.parse(spr.raw),NAME="shared_ua_entry_dispatch_v1";
const modes=[
{mode:0,name:"adam_scalar64_ua_entry",frame:"adam_scalar64_frame_valid",typed:"typed_command",optimizer:"owned_optimizer_command",scratch:false},
{mode:1,name:"adam_scalar65_ua_entry",frame:"adam_scalar65_frame_valid",typed:"typed_command",optimizer:"adam_scalar65_optimizer_command",scratch:true},
{mode:2,name:"adam_scalar66_ua_entry",frame:"adam_scalar66_frame_valid",typed:"typed_command",optimizer:"adam_scalar66_optimizer_command",scratch:true},
{mode:3,name:"adam_scalar67_ua_entry",frame:"adam_scalar67_frame_valid",typed:"typed_command",optimizer:"adam_scalar67_optimizer_command",scratch:true},
{mode:4,name:"publicinspect_ua_entry_v1",frame:"frame_valid",typed:"publicinspect_typed_dispatch_v1",optimizer:"owned_optimizer_command",scratch:false},
{mode:5,name:"publicstorage_ua_entry_v1",frame:"frame_valid",typed:"publicstorage_typed_dispatch_v1",optimizer:"owned_optimizer_command",scratch:false}];
eq(D.entry_modes,modes,"six fixed public modes");eq(a.definitions[NAME],hr.raw,"complete helper matches unit");
need(!b.raw.includes(NAME),"helper absent in complete old unit");eq(b.header,a.header,"module header");
eq(a.exports,[...b.exports,NAME],"original exports sequence plus helper");
const selected=new Set(modes.map(x=>x.name)),unchanged=Object.keys(b.definitions).filter(n=>!selected.has(n));
eq(Object.keys(b.definitions).length,94,"94 original definitions");eq(unchanged.length,88,"88 unselected definitions");
eq(Object.keys(a.definitions).length,95,"95 candidate definitions");
for(const n of Object.keys(b.definitions)){eq(a.signatures[n].header,b.signatures[n].header,"whole original ABI header");if(!selected.has(n))eq(a.definitions[n],b.definitions[n],"whole unselected body");}
const calls=raw=>[...raw.matchAll(/^  .* = call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}$/gm)].map(m=>m[1]);
const removed="so_saved_live";need(b.imports[removed]&&!a.imports[removed],"remove only declared external");eq(b.raw.split(removed).length,2,"removed name declaration only");need(!b.exports.includes(removed),"not a re-export");
eq(Object.values(b.definitions).flatMap(calls).filter(n=>n===removed),[],"no original removed call");eq(Object.values(a.definitions).flatMap(calls).filter(n=>n===removed),[],"no candidate removed call");
eq(Object.keys(a.imports),Object.keys(b.imports).filter(n=>n!==removed),"complete import order except one declaration");
for(const n of Object.keys(a.imports))eq(a.imports[n],b.imports[n],"retained complete external ABI");
const abi=s=>({params:s.params.map(x=>x.type),returns:s.returns,effects:s.effects});
need(o.exports.includes(removed)&&o.definitions[removed],"owner retains exported original implementation");eq(abi(b.signatures[removed]),abi(o.signatures[removed]),"removed declaration actual owner ABI");
const ownerImports=["native_softmin_protocol_public_count","rankn_as_strided_vjp_nonoverlap","ranknmmad3128_gradient"];
for(const n of ownerImports){need(a.imports[n]&&o.definitions[n]&&o.exports.includes(n),"same owner dependency retained");eq(abi(a.signatures[n]),abi(o.signatures[n]),"retained owner ABI");}
const forward=b.header+a.exportLine+b.segments.filter(s=>s.name!==removed).map(s=>selected.has(s.name)?a.definitions[s.name]:s.raw).join("")+hr.raw;
eq(forward,ar.raw,"independent whole unit forward");
let inverse=ar.raw;need(inverse.endsWith(hr.raw),"complete helper suffix");inverse=inverse.slice(0,-hr.raw.length);
for(const row of [...modes].reverse()){eq(inverse.split(a.definitions[row.name]).length,2,"unique complete wrapper inverse");inverse=inverse.replace(a.definitions[row.name],b.definitions[row.name]);}
const splice=D.complete_literal_edits.import;eq(splice.before.replace(b.imports[removed],""),splice.after,"sole declaration import splice");
eq(inverse.split(splice.after).length,2,"unique import splice inverse");inverse=inverse.replace(splice.after,splice.before);eq(inverse.split(a.exportLine).length,2,"unique export line inverse");inverse=inverse.replace(a.exportLine,b.exportLine);eq(inverse,br.raw,"independent whole unit inverse");

const helper=R.func(hr.raw,a.signatures),visited=new Set(),proofs=[],wrappers=[],oldNames=new Set();
eq(helper.params.map(p=>p.type),["readbuf","mutbuf","mutbuf","mutbuf","u64"],"helper borrowed buffers plus mode");eq(helper.returns,["u32"],"helper return type");eq(helper.effects,["read","write","trap"],"helper declared effects");
for(const row of modes){
const old=R.func(b.definitions[row.name],b.signatures),wrapper=R.func(a.definitions[row.name],a.signatures);
for(const bb of old.blocks)oldNames.add(bb.name);
eq(wrapper.header,old.header,"exact wrapper ABI");eq(wrapper.blocks.length,1,"one wrapper block");eq(wrapper.operations,2,"wrapper two instructions");
const [c,call]=wrapper.blocks[0].ops;
eq(c,{out:[{name:"shared_mode",type:"u64"}],op:"const",args:[],attrs:' {"value":'+row.mode+'}',raw:'  shared_mode:u64 = const() {"value":'+row.mode+'}'},"exact fixed wrapper mode");
eq(call,{out:[{name:"shared_return",type:"u32"}],op:"call",args:["v0","v1","v2","v3","shared_mode"],attrs:' {"function":"'+NAME+'"}',raw:'  shared_return:u32 = call(v0,v1,v2,v3,shared_mode) {"function":"'+NAME+'"}'},"exact unchanged buffers and mode call");
eq(wrapper.blocks[0].term,{kind:"ret",args:["shared_return"],edges:[],raw:"  ret(shared_return)"},"exact wrapper result");
const p=R.projection(old,helper,row.mode,visited);eq(p.raw,b.definitions[row.name],"independent full body mode projection");
const hooks={frame:old.calls.find(c=>c.block==="b2"&&c.results[0]==="v20"),typed:old.calls.find(c=>c.block==="b23"),optimizer:old.calls.find(c=>c.block==="b27")};
eq(hooks.frame.function,row.frame,"correct frame variant");eq(hooks.typed.function,row.typed,"correct typed variant");eq(hooks.optimizer.function,row.optimizer,"correct optimizer variant");eq(hooks.optimizer.args.length,row.scratch?7:6,"original optimizer scratch argument");
proofs.push({mode:row.mode,name:row.name,identity:H.identity(p.raw),whole_body_equal:true,blocks:old.blocks.length,instructions:old.operations,edges:old.edges.length,edge_words:old.edges.reduce((n,e)=>n+e.words,0),ssa_names:old.ssa_count,hooks,private_blocks:p.private_blocks,block_paths:p.routes});
wrappers.push({name:row.name,mode:row.mode,identity:H.identity(a.definitions[row.name]),ssa_names:wrapper.ssa_count,blocks:wrapper.blocks.length,instructions:wrapper.operations});
}
eq([...visited].sort(),helper.blocks.map(x=>x.name).filter(n=>!oldNames.has(n)).sort(),"all added blocks covered by original closed modes");eq(visited.size,19,"nineteen new blocks");
eq(Object.values(a.definitions).flatMap(calls).filter(n=>n===NAME).length,6,"only six local helper calls");
const outer=Object.entries(b.definitions).filter(([n,body])=>calls(body).some(c=>selected.has(c))).map(([name,body])=>({name,identity:H.identity(body),calls:calls(body).filter(c=>selected.has(c))}));
for(const x of outer)eq(b.definitions[x.name],a.definitions[x.name],"outer caller whole body unchanged");
const work=modes.flatMap(r=>calls(b.definitions[r.name])),seen=new Set(),external=new Set();
while(work.length){const n=work.pop();if(seen.has(n))continue;seen.add(n);need(!selected.has(n),"old local call path does not reenter wrapper");if(b.definitions[n])work.push(...calls(b.definitions[n]));else external.add(n);}
const T=Function("return "+tr.raw)()(H),derived=T.derive(br.raw,or.raw);eq(derived.after,ar.raw,"actual transform callable and exact");eq(derived.helper,hr.raw,"actual transform helper exact");eq(derived.inverse(ar.raw),br.raw,"actual inverse callable and exact");
const census=u=>({definitions:Object.keys(u.definitions).length,imports:Object.keys(u.imports).length,signatures:Object.keys(u.signatures).length,exports:u.exports.length,blocks:(u.raw.match(/^block /gm)||[]).length,instructions:(u.raw.match(/^  .* = /gm)||[]).length,source_bytes:H.identity(u.raw).bytes});
const bc=census(b),ac=census(a);eq(bc,D.before_census,"whole before census");eq(ac,D.after_census,"whole after census");
eq(ac.signatures,256,"signature count stays at limit");
const ext=u=>Object.values(u.definitions).flatMap(calls).filter(n=>Object.hasOwn(u.imports,n)).length,be=ext(b),ae=ext(a);eq([be,ae,ae-be],[1303,1153,-150],"complete unit external call counts");eq(ae-be,D.external_call_occurrences.delta,"D actual external count delta");
eq(D.unchanged_complete_definitions,unchanged.map(name=>({name,identity:H.identity(b.definitions[name])})),"88 original body identities in D");eq(D.retained_original_headers,Object.keys(b.definitions).map(name=>({name,header:b.signatures[name].header})),"94 complete headers in D");

const limits={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
eq(D.original14_limits,limits,"all fourteen original limits");
need(ac.signatures<=limits.functions&&ac.blocks<=limits.blocks&&ac.instructions<=limits.instructions&&ac.source_bytes<=limits.source_bytes&&helper.blocks.length<=limits.blocks_per_function&&helper.max_parameters<=limits.parameters&&helper.returns.length<=limits.results,"all locally checkable source bounds");
need(bur.raw.includes('require(set(unit["exports"]) == unit["definitions"].keys(), "core unit must export all its functions")'),"original physical builder requires helper export");
need(nr.raw.includes("index = get(w, 480)")&&nr.raw.includes("put(w, 480, index + 1)")&&nr.raw.includes("put(w, base + 16, index)"),"fixed dense discovery-order SSA slots");
need(ser.raw.includes("extent = (variables + 2) * 16 + 576"),"actual fixed metadata frame expression");
eq(SP.stack_contract.frame_formula,"(highest_SSA_slot_index + 2) * 16 + 576","profile exact frame expression");eq(SP.stack_contract.call_and_saved_rbp_bytes,16,"call and saved rbp");eq(SP.stack_contract.maximum_admitted_path_bytes,limits.stack_path_bytes,"original stack path bound");
need(oar.raw.includes("module_signature(w, fb)")&&oer.raw.includes("def module_signature("),"whole original owned ABI boundary");
need(sar.raw.includes("ordinary_codegen_and_all_owner_checks_unchanged"),"original stack adapter ordinary checks retained");
const frames={old_each:(proofs[0].ssa_names+1)*16+576,helper:(helper.ssa_count+1)*16+576,wrapper:(wrappers[0].ssa_names+1)*16+576};
eq(frames,{old_each:12304,helper:16352,wrapper:688},"independent matched-mode local frames");
const delta=frames.helper+frames.wrapper+16-frames.old_each;eq(delta,4752,"matched-mode local frame delta");
eq([D.stack_contract.old_frame,D.stack_contract.new_helper_frame,D.stack_contract.new_wrapper_frame],[frames.old_each,frames.helper,frames.wrapper],"D frame evidence");
eq(D.stack_contract.global_graph_path_delta,null,"no false full graph bound");
return {
schema:"heptatorch.main64.shared-six-ua-entry-independent-peer.v1",
status:"PASS_LIMITED_COMPLETE_SOURCE_INTERFACE_REVIEW",
reviewer_scope:"Independent six-mode symbolic projection plus complete changed unit and specified small source interfaces. No full aggregate or 64-unit replay.",
author_relationship:"Reviewer authored the separate nine-function scalar cleanup in unit16/unit19/Silu. It is not applied here. This shared-entry candidate and its transform were authored by native_held_review.",
inputs:PINS,complete_reads:{paths:reads.length,bytes:reads.reduce((n,r)=>n+r.pin.bytes,0)},checks:checks.length,
whole_unit:{before:br.pin,after:ar.pin,forward_exact:true,inverse_exact:true,before_census:bc,after_census:ac,source_byte_delta:ac.source_bytes-bc.source_bytes,original_headers_preserved:94,other_original_bodies_preserved:88},
six_modes:proofs,wrappers,
helper:{identity:H.identity(hr.raw),parameter_types:helper.params.map(p=>p.type),returns:helper.returns,effects:helper.effects,blocks:helper.blocks.length,instructions:helper.operations,ssa_names:helper.ssa_count,max_block_parameters:helper.max_parameters,edges:helper.edges.length,edge_words:helper.edges.reduce((n,e)=>n+e.words,0),all_private_blocks_covered:visited.size},
removed_external:{name:removed,declaration:b.imports[removed],zero_calls_before_and_after:true,never_exported:true,original_owner:or.pin,owner_retained_imports:ownerImports,owner_dependency_preserved:true},
local_outer_callers:outer,
local_recursion_scope:{visited:[...seen].sort(),external_boundary:[...external].sort(),local_wrapper_reentry:false,whole_global_callgraph_SCC_checked:false},
unit_external_calls:{before:be,after:ae,delta:ae-be},
effect_order:{whole_original_instruction_and_edge_projection:true,added_pure_ops:["u64 const","u64 compare.eq"],original_frame_gate_position:true,original_typed_seven_args:true,optimizer_modes_0_4_5_six_args:true,optimizer_modes_1_2_3_seven_args:true,error_reset_gc_sync_fill_return_order_preserved:true,new_owned_constructors:0,new_owned_results:0,new_loan_ops:0},
local_stack:{formula:SP.stack_contract.frame_formula,frames,extra_call_bytes:16,matched_mode_path_delta:delta,global_graph_path_delta:null,actual_machine_metadata_checked:false,limitation:"The helper combines old callee sets. A complete mode-insensitive callgraph/SCC and actual stack metadata must pass the original inspector; +4752 is not a complete-graph bound."},
original14_limits:limits,
boundaries:{all64_name_collision:false,all64_dependency_DAG:false,whole_aggregate_manifest_inverse:false,original_compiler_owner_admission_executed:false,CPython:false,compiler:false,linker:false,native:false,new_cases:false,source_template_machine_savings_independently_verified:false,measured_native_image_savings:null,numeric_qualification_transferred:false},
pending_integration:["Original finalseven complete parent reader; all64 definition/import/export name and provider ABI scan.","Whole aggregate/unit/manifest forward and inverse, all other63 units, all14 clients and14 limits.","Complete mode-insensitive global callgraph/SCC and actual object/interface/stack metadata under original frozen compiler/linker.","Actual two-cold build and image-size gates; no inherited native or numeric qualification."],
conclusion:"No definite blocker was found in this limited source/interface domain. Six fixed public modes reproduce every original instruction, edge and result. Native/image/numeric qualification remains pending."
};
}

return reviewSharedEntryPeer;
