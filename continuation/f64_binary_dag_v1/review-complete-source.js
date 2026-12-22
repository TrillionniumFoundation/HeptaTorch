function reviewNestedBinarySource(U,T,componentRaw,sourceUnits) {
 const K=JSON.parse(componentRaw),checks=[],rows=[];
 function need(ok,label,data){checks.push({ok:!!ok,label,...(data===undefined?{}:{data})});if(!ok)throw Error(label);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function identity(raw,pin,label){const got=U.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),label,{expected:pin,actual:got});return got;}
 function replaceOnce(raw,before,after,label){need(typeof before==="string"&&before.length>0&&raw.split(before).length===2,label);return raw.replace(before,after);}
 const parse=raw=>T.parse("hia-asm.v1 hepta.hia.program.v8 finite_binary_dag\n"+raw,false).rows.filter(r=>!r.external)[0];
 const blocks=raw=>{const ms=[...raw.matchAll(/^block (\w+)\([^)]*\)\n/gm)];return Object.fromEntries(ms.map((m,i)=>[m[1],raw.slice(m.index,i+1<ms.length?ms[i+1].index:raw.length-4)]));};
 need(K.replacements.length===6&&K.additions.length===2&&K.moves.length===1,"exact finite component population");
 const original=K.replacements.find(r=>r.name==="f64binaryad_node_valid");
 for(const r of K.replacements){
  const unit=sourceUnits[r.parent_unit.name];need(typeof unit==="string","whole fixed source unit available "+r.name);
  identity(unit,r.parent_unit,"whole original unit "+r.name);
  need(unit.slice(r.parent_range[0],r.parent_range[1])===r.before,"complete original range "+r.name);
  identity(r.before,r.before_identity,"complete before "+r.name);identity(r.after,r.after_identity,"complete after "+r.name);
  let made=r.before;for(let i=0;i<r.edits.length;i++)made=replaceOnce(made,r.edits[i].before,r.edits[i].after,"forward exact edit "+r.name+"/"+i);
  need(made===r.after,"whole forward equals after "+r.name);
  let old=r.after;for(let i=r.edits.length-1;i>=0;i--)old=replaceOnce(old,r.edits[i].after,r.edits[i].before,"inverse exact edit "+r.name+"/"+i);
  need(old===r.before,"whole inverse equals before "+r.name);
  const a=parse(r.after),b=parse(r.before);need(same(a.ABI,b.ABI)&&same(a.ABI,r.ABI),"actual unchanged public ABI "+r.name);
  need(a.blocks<=256&&a.instructions<=8192,"actual local body caps "+r.name,{blocks:a.blocks,instructions:a.instructions});
  const oldBlocks=blocks(r.before),newBlocks=blocks(r.after),unchanged=[],changed=[];
  for(const [name,body] of Object.entries(oldBlocks))((newBlocks[name]===body)?unchanged:changed).push(name);
  rows.push({name:r.name,from_unit:r.from_unit,to_unit:r.to_unit,identity:U.identity(r.after),before_blocks:Object.keys(oldBlocks),unchanged_complete_blocks:unchanged,changed_or_replaced_blocks:changed,blocks:a.blocks,instructions:a.instructions,ABI:a.ABI});
 }
 for(const a of K.additions){
  identity(a.body,a.identity,"complete addition "+a.name);need(a.source_body.raw===original.before,"addition derives exact old full validator "+a.name);
  let made=replaceOnce(a.source_body.raw,"fn f64binaryad_node_valid(","fn "+a.name+"(","single helper header rename "+a.name);
  for(let i=0;i<(a.edits||[]).length;i++)made=replaceOnce(made,a.edits[i].before,a.edits[i].after,"helper literal edit "+a.name+"/"+i);
  need(made===a.body,"whole helper derivation "+a.name);
  let inverse=a.body;for(let i=(a.edits||[]).length-1;i>=0;i--)inverse=replaceOnce(inverse,a.edits[i].after,a.edits[i].before,"helper complete inverse "+a.name+"/"+i);
  inverse=replaceOnce(inverse,"fn "+a.name+"(","fn f64binaryad_node_valid(","inverse helper header "+a.name);
  need(inverse===original.before,"original complete validator restored "+a.name);
  const parsed=parse(a.body);need(same(parsed.ABI,original.ABI),"helper uses original validator ABI "+a.name);
  need(parsed.blocks<=256&&parsed.instructions<=8192,"helper original local caps "+a.name);
 }
 const terminal=K.additions.find(x=>x.name==="f64binarydag_terminal_valid_v1"),local=K.additions.find(x=>x.name==="f64binarydag_local_valid_v1");
 need(terminal.body.replace("fn f64binarydag_terminal_valid_v1(","fn f64binaryad_node_valid(")===original.before,"terminal numerical and descriptor fast path is entire original validator");
 const oldB=blocks(original.before),localB=blocks(local.body);
 const changedLocal=Object.keys(oldB).filter(n=>oldB[n]!==localB[n]);
 need(same(changedLocal,["left_tracked","right_tracked"]),"local validator changes only two original tracked-parent branches",changedLocal);
 need(Object.keys(localB).filter(n=>!oldB[n]).length===4,"local validator adds only four parent fallback blocks");
 const back=K.replacements.find(r=>r.name==="f64binaryad_backward"),bb=blocks(back.before),ba=blocks(back.after);
 need(Object.keys(bb).every(n=>bb[n]===ba[n]),"every original terminal backward block retained byte for byte");
 const move=K.moves[0];need(move.name===back.name&&move.from_unit===back.from_unit&&move.to_unit===back.to_unit&&move.body_changed===true,"changed full backward move is explicitly declared");
 for(const name of ["mse_f64_v1_preflight","mse_f64_v1_backward"]){const r=K.replacements.find(x=>x.name===name),b=blocks(r.before),a=blocks(r.after);need(Object.entries(b).filter(([n])=>n!=="start").every(([n,raw])=>a[n]===raw),"all original MSE blocks after start unchanged "+name);}
 need(!local.body.includes('"function":"f64binaryad_node_valid"'),"local predicate never recurses into global validator");
 const global=K.replacements.find(x=>x.name==="f64binaryad_node_valid").after;
 need(!global.includes('"function":"f64binaryad_node_valid"'),"finite bitmap validator has no self-call");
 return {schema:"f64-binary-dag-finite-source-review.v1",status:"PASS_FINITE_SOURCE_REVIEW_ONLY",actual_native:false,actual_Python:false,full_graph_executed:false,check_count:checks.length,checks,rows,scope:"Complete six body reversals, original terminal predicate/old backward blocks, exact helper derivation, local ABI and per-function hard caps. Placement and whole-program graph are separate."};
}
