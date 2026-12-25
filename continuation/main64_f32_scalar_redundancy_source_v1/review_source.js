"use strict";

function parseFunction(raw, unitSignatures) {
 const n="[A-Za-z_][A-Za-z_0-9]*";
 const hm=new RegExp("^fn ("+n+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) entry\\(("+n+")\\)$").exec(raw.split("\n")[0]);
 if(!hm)throw Error("complete function header");
 const ps=s=>s?s.split(",").map(x=>{const a=x.split(":");if(a.length!==2||!new RegExp("^"+n+"$").test(a[0]))throw Error("parameter");return {name:a[0],type:a[1]};}):[];
 const args=s=>s?s.split(",").map(x=>{if(!new RegExp("^"+n+"$").test(x))throw Error("value operand "+x);return x;}):[];
 const lines=raw.split("\n"),blocks=[],allDefs=new Set();let b=null;
 for(let i=1;i<lines.length;i++){
   const line=lines[i];if(line==="end"){if(i!==lines.length-2||lines[i+1]!=="")throw Error("function end");break;}
   const bm=new RegExp("^block ("+n+")\\(([^)]*)\\)$").exec(line);
   if(bm){b={name:bm[1],params:ps(bm[2]),header:line,statements:[]};blocks.push(b);for(const p of b.params){if(allDefs.has(p.name))throw Error("duplicate local "+p.name);allDefs.add(p.name);}continue;}
   if(!b)throw Error("statement without block");
   let m=new RegExp("^  ("+n+"):("+n+") = ([A-Za-z_][A-Za-z_0-9.]*)\\(([^)]*)\\)(.*)$").exec(line),s;
   if(m){s={kind:"assignment",name:m[1],type:m[2],op:m[3],args:args(m[4]),attrs:m[5],raw:line};if(allDefs.has(s.name))throw Error("duplicate assignment "+s.name);allDefs.add(s.name);}
   else if((m=new RegExp("^  jump ("+n+")\\(([^)]*)\\)$").exec(line)))s={kind:"jump",edges:[{target:m[1],args:args(m[2])}],raw:line};
   else if((m=new RegExp("^  branch ("+n+") ("+n+")\\(([^)]*)\\) ("+n+")\\(([^)]*)\\)$").exec(line)))s={kind:"branch",cond:m[1],edges:[{target:m[2],args:args(m[3])},{target:m[4],args:args(m[5])}],raw:line};
   else if((m=/^  ret\(([^)]*)\)$/.exec(line)))s={kind:"ret",args:args(m[1]),raw:line};
   else throw Error("unsupported statement "+line);
   b.statements.push(s);
 }
 if(!blocks.length||new Set(blocks.map(x=>x.name)).size!==blocks.length)throw Error("blocks");
 const map=new Map(blocks.map(x=>[x.name,x]));const entry=map.get(hm[5]);
 if(!entry||JSON.stringify(entry.params)!==JSON.stringify(ps(hm[2])))throw Error("entry ABI");
 const uses={};const use=x=>uses[x]=(uses[x]||0)+1;
 for(const b of blocks){
  const env=new Map(b.params.map(x=>[x.name,x.type]));
  function values(xs){for(const x of xs){if(!env.has(x))throw Error("nonlocal/undefined "+hm[1]+"."+b.name+"."+x);use(x);}}
  for(let i=0;i<b.statements.length;i++){const s=b.statements[i];
   if(s.kind==="assignment"){
    values(s.args);
    if(s.op==="call"){const a=/^\s+\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}$/.exec(s.attrs);if(!a||!unitSignatures[a[1]])throw Error("call signature");const sig=unitSignatures[a[1]];if(JSON.stringify(s.args.map(x=>env.get(x)))!==JSON.stringify(sig[0])||sig[1].length!==1||sig[1][0]!==s.type)throw Error("call ABI");}
    env.set(s.name,s.type);
   } else {
    if(i!==b.statements.length-1)throw Error("terminator position");
    if(s.cond){values([s.cond]);if(env.get(s.cond)!=="bool")throw Error("branch bool");}
    if(s.kind==="ret"){values(s.args);if(JSON.stringify(s.args.map(x=>env.get(x)))!==JSON.stringify(hm[3]?hm[3].split(","):[]))throw Error("ret ABI");}
    for(const edge of s.edges||[]){values(edge.args);const dest=map.get(edge.target);if(!dest||JSON.stringify(edge.args.map(x=>env.get(x)))!==JSON.stringify(dest.params.map(x=>x.type)))throw Error("edge ABI");}
   }
  }
  if(!b.statements.length||b.statements[b.statements.length-1].kind==="assignment")throw Error("missing terminator");
 }
 return {name:hm[1],header:lines[0],entry:hm[5],blocks,uses};
}
function pureDeadEligible(s) {
 const one=new Set(["const","int.add.wrap"]);
 return s.kind==="assignment"&&s.type==="u64"&&one.has(s.op);
}



function emitFunction(f) {
 const lines=[f.header];
 for(const b of f.blocks){lines.push("block "+b.name+"("+b.params.map(p=>p.name+":"+p.type).join(",")+")");
  for(const s of b.statements){
   if(s.kind==="assignment")lines.push("  "+s.name+":"+s.type+" = "+s.op+"("+s.args.join(",")+")"+s.attrs);
   else if(s.kind==="ret")lines.push("  ret("+s.args.join(",")+")");
   else if(s.kind==="jump")lines.push("  jump "+s.edges[0].target+"("+s.edges[0].args.join(",")+")");
   else if(s.kind==="branch")lines.push("  branch "+s.cond+" "+s.edges.map(e=>e.target+"("+e.args.join(",")+")").join(" "));
   else throw Error("emit unknown statement");
  }
 }
 return lines.join("\n")+"\nend\n";
}
function reduceScalarRedundancy(raw,signatures) {
 let f=parseFunction(raw,signatures);
 if(emitFunction(f)!==raw)throw Error("whole parser roundtrip");
 const aliases=[],dead=[],parameters=[],edgeArguments=[];
 for(const b of f.blocks){
  const env=new Map(b.params.map(p=>[p.name,p.type])),constants=new Map(),sub=new Map(),out=[];
  const resolve=x=>{const seen=new Set();while(sub.has(x)){if(seen.has(x))throw Error("alias cycle");seen.add(x);x=sub.get(x);}return x;};
  for(const s of b.statements){
   if(s.args)s.args=s.args.map(resolve);if(s.cond)s.cond=resolve(s.cond);
   for(const e of s.edges||[])e.args=e.args.map(resolve);
   let alias=null,rule=null;
   if(s.kind==="assignment"&&s.type==="u64"&&s.args.length===2&&s.args.every(x=>env.get(x)==="u64")){
    const [x,y]=s.args;
    if(s.op==="bit.or"&&x===y){alias=x;rule="u64 bit.or(x,x)=x";}
    else if(s.op==="bit.or"&&constants.get(y)==="0"){alias=x;rule="u64 bit.or(x,constant0)=x";}
    else if(s.op==="bit.or"&&constants.get(x)==="0"){alias=y;rule="u64 bit.or(constant0,x)=x";}
   }
   if(alias){aliases.push({block:b.name,removed:s.raw,result:s.name,replacement:alias,rule});sub.set(s.name,alias);continue;}
   if(s.kind==="assignment"){env.set(s.name,s.type);if(s.op==="const"){const m=/^\s+\{"value":(0|1)\}$/.exec(s.attrs);if(m)constants.set(s.name,m[1]);}}
   out.push(s);
  }
  b.statements=out;
 }
 let current=emitFunction(f),iterations=0;
 while(true){
  f=parseFunction(current,signatures);const removals=new Map();
  for(const b of f.blocks)if(b.name!==f.entry){
   const slots=b.params.map((p,i)=>({p,i})).filter(({p})=>["u64","bool"].includes(p.type)&&!f.uses[p.name]);
   if(slots.length)removals.set(b.name,slots);
  }
  let count=0;
  for(const b of f.blocks){
   const slots=removals.get(b.name)||[];
   for(const {p,i}of slots){parameters.push({iteration:iterations,block:b.name,index:i,name:p.name,type:p.type,whole_function_use_count:0});count++;}
   b.params=b.params.filter((p,i)=>!slots.some(x=>x.i===i));
   const kept=[];
   for(const s of b.statements){
    if(pureDeadEligible(s)&&!f.uses[s.name]){
     const localTypes=new Map([...b.params.map(p=>[p.name,p.type]),...b.statements.filter(z=>z.kind==="assignment").map(z=>[z.name,z.type])]);
     if(s.op==="const"){
       const literal=/^\s+\{"value":(0|[1-9][0-9]*)\}$/.exec(s.attrs);
       if(!literal||BigInt(literal[1])>18446744073709551615n)throw Error("deleted constant is not an in-range u64 literal");
     } else if(s.op==="int.add.wrap"&&(s.args.length!==2||s.args.some(x=>localTypes.get(x)!=="u64")))throw Error("deleted wrapping addition is not pure u64");
     if(s.op!=="const"&&!s.args.every(x=>/^[A-Za-z_][A-Za-z_0-9]*$/.test(x)))throw Error("pure scalar operands");
     dead.push({iteration:iterations,block:b.name,removed:s.raw,name:s.name,type:s.type,operation:s.op,whole_function_use_count:0});count++;continue;
    }
    for(const e of s.edges||[]){const drop=removals.get(e.target)||[];
     for(const {p,i}of drop)edgeArguments.push({iteration:iterations,source_block:b.name,target_block:e.target,index:i,argument:e.args[i],parameter:p.name,type:p.type});
     e.args=e.args.filter((x,i)=>!drop.some(d=>d.i===i));
    }
    kept.push(s);
   }
   b.statements=kept;
  }
  if(!count)break;
  current=emitFunction(f);if(++iterations>raw.length)throw Error("nonterminating finite deletion");
 }
 const after=emitFunction(parseFunction(current,signatures));
 const b=parseFunction(raw,signatures),a=parseFunction(after,signatures);
 if(b.header!==a.header||b.entry!==a.entry||JSON.stringify(b.blocks.map(x=>x.name))!==JSON.stringify(a.blocks.map(x=>x.name)))throw Error("ABI/blocks changed");
 const beforeCalls=b.blocks.flatMap(x=>x.statements.filter(s=>s.kind==="assignment"&&s.op==="call").map(s=>({block:x.name,raw:s.raw,args:s.args,attrs:s.attrs,name:s.name,type:s.type})));
 const afterCalls=a.blocks.flatMap(x=>x.statements.filter(s=>s.kind==="assignment"&&s.op==="call").map(s=>({block:x.name,raw:s.raw,args:s.args,attrs:s.attrs,name:s.name,type:s.type})));
 if(beforeCalls.length!==afterCalls.length)throw Error("call deleted");
 for(let i=0;i<beforeCalls.length;i++){
  const x=beforeCalls[i],y=afterCalls[i],subs=new Map(aliases.filter(z=>z.block===x.block).map(z=>[z.result,z.replacement]));
  const resolve=v=>{while(subs.has(v))v=subs.get(v);return v;};
  if(x.block!==y.block||x.name!==y.name||x.type!==y.type||x.attrs!==y.attrs||JSON.stringify(x.args.map(resolve))!==JSON.stringify(y.args))throw Error("call sequence/equivalent arguments");
 }
 for(let i=0;i<b.blocks.length;i++){
  const x=b.blocks[i],y=a.blocks[i],xt=x.statements[x.statements.length-1],yt=y.statements[y.statements.length-1],
   sub=new Map(aliases.filter(z=>z.block===x.name).map(z=>[z.result,z.replacement]));
  const resolve=v=>{while(sub.has(v))v=sub.get(v);return v;};
  if(xt.kind!==yt.kind||resolve(xt.cond)!==yt.cond||JSON.stringify((xt.edges||[]).map(e=>e.target))!==JSON.stringify((yt.edges||[]).map(e=>e.target)))throw Error("control changed");
  if(xt.kind==="ret"&&JSON.stringify(xt.args.map(resolve))!==JSON.stringify(yt.args))throw Error("return value changed");
 }

 for(let i=0;i<b.blocks.length;i++){
  const oldBlock=b.blocks[i],newBlock=a.blocks[i],
    sub=new Map(aliases.filter(z=>z.block===oldBlock.name).map(z=>[z.result,z.replacement]));
  const resolve=v=>{while(sub.has(v))v=sub.get(v);return v;};
  const removed=new Set([...aliases.filter(z=>z.block===oldBlock.name).map(z=>z.result),...dead.filter(z=>z.block===oldBlock.name).map(z=>z.name)]);
  const beforeStatements=oldBlock.statements.filter(s=>s.kind==="assignment"&&!removed.has(s.name));
  const afterStatements=newBlock.statements.filter(s=>s.kind==="assignment");
  if(beforeStatements.length!==afterStatements.length)throw Error("retained instruction count");
  for(let k=0;k<beforeStatements.length;k++){
    const x=beforeStatements[k],y=afterStatements[k];
    if(x.name!==y.name||x.type!==y.type||x.op!==y.op||x.attrs!==y.attrs
      ||JSON.stringify(x.args.map(resolve))!==JSON.stringify(y.args))throw Error("every retained instruction/order/operand value");
  }
  const ot=oldBlock.statements[oldBlock.statements.length-1],nt=newBlock.statements[newBlock.statements.length-1];
  for(let k=0;k<(ot.edges||[]).length;k++){
    const oe=ot.edges[k],ne=nt.edges[k],op=b.blocks.find(z=>z.name===oe.target).params,np=a.blocks.find(z=>z.name===ne.target).params;
    const expected=np.map(p=>{const at=op.findIndex(q=>q.name===p.name&&q.type===p.type);if(at<0)throw Error("new block argument not inherited");return resolve(oe.args[at]);});
    if(JSON.stringify(expected)!==JSON.stringify(ne.args))throw Error("exact remaining incoming edge argument projection");
  }
 }
 const protectedBefore=b.blocks.map(x=>({block:x.name,parameters:x.params.filter(p=>!["u64","bool"].includes(p.type))}));
 const protectedAfter=a.blocks.map(x=>({block:x.name,parameters:x.params.filter(p=>!["u64","bool"].includes(p.type))}));
 if(JSON.stringify(protectedBefore)!==JSON.stringify(protectedAfter))throw Error("buffer/capability block parameter changed");
 return {after,proof:{aliases,dead_assignments:dead,removed_scalar_block_parameters:parameters,removed_incoming_edge_arguments:edgeArguments,
  iterations,call_count:beforeCalls.length,all_calls_preserved_in_original_block_order:true,
  retained_call_arguments_equal_after_exact_bit_or_alias_resolution:true,
  header_and_external_ABI_identical:true,all_block_labels_branch_targets_conditions_and_returns_preserved:true,
  buffer_and_capability_parameters_unchanged:true,blocks_before:b.blocks.length,blocks_after:a.blocks.length,
  source_bytes_before:raw.length,source_bytes_after:after.length,instructions_removed:aliases.length+dead.length}};
}


async function reviewScalarSource(IO,H,I) {
 const checks=[],reads=[],need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
 const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const pins=[I.final_observing_input,I.original_HIA_parser,...I.whole_units.map(u=>u.pin)];
 const settled=await Promise.allSettled(pins.map(p=>IO.read(p))),raws=[];
 for(let i=0;i<pins.length;i++){need(settled[i].status==="fulfilled","whole fixed read "+pins[i].path);const raw=settled[i].value;need(same(H.identity(raw),pin3(pins[i])),"whole three identities "+pins[i].path);raws.push(raw);reads.push(pins[i]);}
 const M=JSON.parse(raws[0]),parse=Function(raws[1]+";return parseCompleteHIA;")();
 need(same(M.final_source,I.final_source),"actual selected final-source program/input/D/READY");
 need(Object.keys(M.source82_after).length===82&&Object.keys(M.client14).length===14&&M.final_census.units===64,
      "fixed actual82/14/64 descriptor boundary");
 const units={};
 for(let i=0;i<I.whole_units.length;i++){
   const spec=I.whole_units[i],raw=raws[i+2],name=spec.logical.split("/").pop(),parsed=parse(raw,true);
   need(same(M.source82_after[spec.logical],pin3(spec.pin)),"full current selected source unit identity "+name);
   need(same(M.source82_before[spec.logical],pin3(spec.pin)),"observing builder overlay did not alter source unit "+name);
   need(!units[name],"unique selected whole unit "+name);
   units[name]={spec,raw,parsed};
 }
 need(Object.keys(units).length===6&&I.selected_functions.length===102,"six whole units and102 explicit selected functions");
 const seen=new Set(),candidates=[],scanned=[],unusedBufferParameters=[];
 for(const row of I.selected_functions){
   const key=row.unit+"\0"+row.name;need(!seen.has(key),"unique selected function "+row.unit+"/"+row.name);seen.add(key);
   const u=units[row.unit],before=u.parsed.definitions[row.name];
   need(typeof before==="string","whole concrete selected definition "+row.name);
   const parsed=parseFunction(before,u.parsed.signatures);
   for(const b of parsed.blocks)if(b.name!==parsed.entry)for(const p of b.params)
      if(!["u64","bool"].includes(p.type)&&!parsed.uses[p.name])unusedBufferParameters.push({unit:row.unit,function:row.name,block:b.name,name:p.name,type:p.type});
   const result=reduceScalarRedundancy(before,u.parsed.signatures);
   need(result.proof.header_and_external_ABI_identical&&result.proof.buffer_and_capability_parameters_unchanged
      &&result.proof.all_calls_preserved_in_original_block_order,"full local typed/control/effect boundary "+row.name);
   scanned.push({unit:row.unit,name:row.name,identity:H.identity(before),blocks:parsed.blocks.length,changed:before!==result.after});
   if(before!==result.after)candidates.push({...row,before:{identity:H.identity(before),body:before},after:{identity:H.identity(result.after),body:result.after},proof:result.proof});
 }
 const descriptions=candidates.map(r=>({unit:r.unit,name:r.name,before:r.before.identity,after:r.after.identity,source_bytes_removed:r.before.identity.bytes-r.after.identity.bytes,scalar_block_parameters_removed:r.proof.removed_scalar_block_parameters.length,incoming_edge_arguments_removed:r.proof.removed_incoming_edge_arguments.length,identity_assignments_removed:r.proof.aliases.length,dead_pure_assignments_removed:r.proof.dead_assignments.length}));
 need(same(descriptions,I.function_candidates),"exact nine full function candidates and all original three identities");
 const unitResults=[];
 for(const name of Object.keys(units)){
   const u=units[name],selected=candidates.filter(x=>x.unit===name);let after=u.raw;
   for(const c of selected){need(after.split(c.before.body).length===2,"unique whole replacement "+name+"/"+c.name);after=after.replace(c.before.body,c.after.body);}
   const ap=parse(after,true);
   need(same(u.parsed.exports,ap.exports)&&same(u.parsed.imports,ap.imports)&&same(u.parsed.signatures,ap.signatures),
      "all imports/exports/function ABI retained "+name);
   need(same(u.parsed.order,ap.order)&&u.parsed.stats.blocks===ap.stats.blocks,"definition and block population retained "+name);
   for(const n of u.parsed.order)if(!selected.some(c=>c.name===n))need(u.parsed.definitions[n]===ap.definitions[n],"entire unselected definition "+name+"/"+n);
   let inverse=after;for(const c of [...selected].reverse()){need(inverse.split(c.after.body).length===2,"unique whole inverse "+name+"/"+c.name);inverse=inverse.replace(c.after.body,c.before.body);}
   need(inverse===u.raw,"entire source unit inverse "+name);
   if(selected.length){
     const expected=I.after_unit_candidates.find(p=>p.path.endsWith("/"+name));
     need(expected&&same(H.identity(after),pin3(expected)),"full after unit exact identity "+name);
     unitResults.push({unit:name,before:u.spec.pin,after:expected,before_statistics:u.parsed.stats,after_statistics:ap.stats,functions:selected.map(x=>x.name),whole_inverse:true,unit_caps_rechecked:true});
   } else need(after===u.raw,"whole surveyed unit unchanged "+name);
 }
 const totals={functions:candidates.length,units:unitResults.length,source_bytes_removed:candidates.reduce((n,x)=>n+x.before.identity.bytes-x.after.identity.bytes,0),
 instructions_removed:candidates.reduce((n,x)=>n+x.proof.instructions_removed,0),block_count_change:0,
 scalar_block_parameters_removed:candidates.reduce((n,x)=>n+x.proof.removed_scalar_block_parameters.length,0),
 incoming_edge_arguments_removed:candidates.reduce((n,x)=>n+x.proof.removed_incoming_edge_arguments.length,0),
 identity_assignments_removed:candidates.reduce((n,x)=>n+x.proof.aliases.length,0),
 dead_pure_assignments_removed:candidates.reduce((n,x)=>n+x.proof.dead_assignments.length,0)};
 need(same(totals,I.totals),"actual SOURCE totals exactly600 bytes/11 assignments/13 scalar params/15 edge args");
 need(unusedBufferParameters.length===49&&I.retained_buffer_parameter_boundary.removed_buffer_parameters===0,
      "all49 surveyed unused buffer parameters deliberately retained");
 need(!unitResults.some(x=>x.unit==="scan3920v1_28.hepta"),"independent candidate never modifies shared-entry unit28");
 const aliases=candidates.flatMap(x=>x.proof.aliases),dead=candidates.flatMap(x=>x.proof.dead_assignments);
 need(aliases.every(x=>/u64 bit\.or\(/.test(x.rule))&&dead.every(x=>["const","int.add.wrap"].includes(x.operation)),
      "only explicit exact u64 identities, constants and nontrapping wrapping additions removed");
 return {schema:"heptatorch.main64.f32-scalar-redundancy.source-review.v1",
 status:"PASS_COMPLETE_NARROW_SOURCE_CANDIDATE",
 scope:"Six whole fixed units and102 selected F32-related definitions; final aggregate and other58 units not re-read, no compiler/native execution.",
 author_relationship:"Author-generated source candidates; independent review and future complete SOURCE integration remain separate.",
 inputs:I,checks:{count:checks.length,items:checks},whole_reads:{count:reads.length,bytes:reads.reduce((n,p)=>n+p.bytes,0),files:reads},
 totals,selected_definitions:scanned,complete_function_candidates:candidates,complete_unit_candidates:unitResults,
 intentionally_retained_unused_buffer_parameters:unusedBufferParameters,
 proof_boundaries:{header_and_external_function_ABI_unchanged:true,all_block_labels_conditions_targets_and_returns_preserved:true,
 all_retained_instructions_preserve_order_and_values_under_exact_u64_aliases:true,all_call_sites_preserved:true,
 remaining_edge_arguments_exact_name_and_type_projection:true,no_buffer_parameter_or_memory_protocol_changes:true,
 all_new_units_under_original_source_limits:true,full82_and64_successor_not_run:true,
 original14_limits:M.original14_limits,client14_descriptors_unchanged:M.client14},
 qualifications:{source_only:true,CPython_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,
 native_image_bytes_saved:null,solves_93089_byte_text_overflow:false,no_size_or_qualification_transfer:true,
 new_test_population:false,Actions_accessed:false,closed_logs_or_artifacts_fetched:false,refs_written:false}
 };
}
return reviewScalarSource;
