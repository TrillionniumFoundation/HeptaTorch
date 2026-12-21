async function reviewPostscanP0(input,readRaw,U,G,capture) {
 const checks=[],reads=[],raws=new Map();
 function need(v,label){if(!v)throw Error("postscan independent SOURCE: "+label);checks.push(label);}
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function samePin(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
 function check(raw,p,label){const q=identity(raw);need(samePin(q,p),label+" complete bytes/SHA/Git");return q;}
 async function read(p,label){if(raws.has(p.blob_sha))return raws.get(p.blob_sha);const raw=await readRaw(p);check(raw,p,label);raws.set(p.blob_sha,raw);reads.push({label,pin:p});return raw;}
 function fn(raw,name){const m=new RegExp("^fn "+name+"\\([^\\n]* entry\\([^\\n]*\\)\\n","m").exec(raw);need(!!m,"actual complete function exists "+name);const end=raw.indexOf("\nend\n",m.index)+5;need(end>m.index,"actual function EOF "+name);return{start:m.index,end,body:raw.slice(m.index,end)};}
 function defs(raw){const m=[...raw.matchAll(/^fn ([^(]+)\([^\n]* entry\([^\n]*\)\n/gm)],out={};for(const x of m){const end=raw.indexOf("\nend\n",x.index)+5;need(!out[x[1]]&&end>x.index,"unique bounded actual definition "+x[1]);out[x[1]]=raw.slice(x.index,end);}return out;}
 function blocks(raw){const m=[...raw.matchAll(/^block ([^(]+)\([^\n]*\)\n/gm)],out={};for(let i=0;i<m.length;i++)out[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length-4);return out;}
 const component=JSON.parse(await read(input.component,"component")),cut=JSON.parse(await read(input.cut,"source cut")),contract=JSON.parse(await read(input.source_contract,"source contract"));
 need(component.replacements.length===1&&component.moves.length===1&&component.additions.length===0,"one replaced body and one unchanged move; no new core functions");
 need([component.actual_CPython,component.actual_native,component.actual_Torch,component.refs_written].every(x=>x===false),"component scope remains SOURCE");
 need(samePin(component.baseline_source_contract,input.source_contract)&&samePin(cut.source_contract,input.source_contract),"both source scopes bind exact current source contract");
 const units=new Map(contract.complete_units.map(x=>[x.blob_sha,x]));need(units.size===64,"fixed complete64 source roster");
 for(const p of input.whole_sources){if(p.path.endsWith(".hepta"))need(samePin(units.get(p.blob_sha)||{},p),"whole unit belongs to fixed contract "+p.name);await read(p,"direct source "+(p.name||p.path));}
 const cutChecks=[];
 for(const x of cut.complete_functions){check(x.body,x.identity,"cut complete body "+x.name);need(samePin(units.get(x.unit.blob_sha)||{},x.unit),"cut unit identity "+x.name);need(x.end-x.start===x.body.length,"cut full range "+x.name);const whole=raws.get(x.unit.blob_sha);if(whole!==undefined){need(whole.slice(x.start,x.end)===x.body,"whole direct source matches cut "+x.name);cutChecks.push(x.name);}}
 const runtime=raws.get(cut.complete_Runtime.pin.blob_sha);need(typeof runtime==="string","complete public Runtime whole source read");
 for(const x of cut.complete_Runtime.methods){check(x.body,x.identity,"Runtime method "+x.name);need(runtime.slice(x.character_start,x.character_end)===x.body,"whole Runtime method exact "+x.name);}
 const r=component.replacements[0],move=component.moves[0];need(r.name==="f64clonejoin_previous_backward"&&move.name==="cumsumad_f64_v1_pullback","exact requested production names");
 check(r.before,r.before_identity,"full replacement before");check(r.after,r.after_identity,"full replacement after");check(move.complete_body,move.identity,"unmodified moved pullback");
 need(raws.get(r.before_location.unit.blob_sha).slice(r.before_location.start,r.before_location.end)===r.before,"replacement original full actual range");
 need(raws.get(move.original_location.unit.blob_sha).slice(move.original_location.start,move.original_location.end)===move.complete_body,"pullback original full actual range");
 need(r.before.split("\n")[0]===r.after.split("\n")[0],"replacement complete typed ABI unchanged");
 let forward=r.before;for(const [i,e]of r.edits.entries()){check(forward,e.stage_before_identity,"literal stage before "+i);need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"literal exact before "+i);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);check(forward,e.stage_after_identity,"literal stage after "+i);}
 need(forward===r.after,"complete two-edit forward byte equality");let reverse=r.after;for(const [i,e]of [...r.edits].reverse().entries()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"literal exact inverse "+i);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}need(reverse===r.before,"complete two-edit inverse byte equality");
 const beforeBlocks=blocks(r.before),afterBlocks=blocks(r.after);
 for(const [name,body]of Object.entries(beforeBlocks))if(name!=="linear_f64_choose")need(afterBlocks[name]===body,"original complete block preserved "+name);
 const additions=Object.keys(afterBlocks).filter(n=>!(n in beforeBlocks));need(additions.every(n=>n.startsWith("scanpost_")),"new blocks restricted to explicit scanpost dispatch");
 need(afterBlocks.scanpost_binary_select.includes('"function":"f64binaryad_node_valid"')&&afterBlocks.scanpost_binary_edge.includes('"function":"f64binaryad_backward"'),"binary selects original validator and backward");
 need(afterBlocks.scanpost_retained_stop.includes('"function":"f64binaryad_retain"')&&!afterBlocks.scanpost_retained_stop.includes("pullback"),"no-gradient parent stops at original retain operation");
 need(afterBlocks.scanpost_sum_element.includes("compare.eq(sse_stored,sse_one)")&&afterBlocks.scanpost_sum_element.includes("compare.eq(sse_error,sse_zero)"),"sum write checks both complete store and original state");
 need(afterBlocks.scanpost_retain.includes("loop(srs,srparent,srnext,srr,sr_one)"),"vector contribution marks original computed flag");
 const afterReports=[];
 for(const u of component.provisional_units){const old=raws.get(u.original.blob_sha);need(typeof old==="string","complete old provisional unit read");const current=await read({...u.after,path:u.new_path},"provisional after unit");const bd=defs(old),ad=defs(current);const changed=[],added=[],removed=[];
  for(const [name,body]of Object.entries(bd)){if(!(name in ad))removed.push(name);else if(ad[name]!==body)changed.push(name);}
  for(const name of Object.keys(ad))if(!(name in bd))added.push(name);
  if(u.original.blob_sha===r.before_location.unit.blob_sha){need(JSON.stringify(changed)===JSON.stringify([r.name]),"unit49 only exact replaced definition");need(JSON.stringify(added)===JSON.stringify([move.name])&&removed.length===0,"unit49 only exact moved pullback added");need(ad[r.name]===r.after&&ad[move.name]===move.complete_body,"actual after definitions exact");}
  else{need(changed.length===0&&added.length===0&&JSON.stringify(removed)===JSON.stringify([move.name]),"unit53 only original pullback removed");}
  afterReports.push({before:u.original,after:{...u.after,path:u.new_path},changed,added,removed});
 }
 const legacy=await read(input.legacy_interpreter,"original interpreter"),der=JSON.parse(await read(input.interpreter_derivation,"interpreter two-edit derivation"));
 need(legacy.slice(der.parse_range.start,der.parse_range.end)===der.complete_parse&&legacy.slice(der.invoke_range.start,der.invoke_range.end)===der.complete_invoke_before,"interpreter exact original slices");
 let evalForward=der.complete_invoke_before;for(const e of der.edits){need(evalForward.split(e.before).length===2,"interpreter unique forward edit");evalForward=evalForward.replace(e.before,e.after);}need(evalForward===der.complete_invoke_after,"interpreter full forward");
 let evalReverse=der.complete_invoke_after;for(const e of [...der.edits].reverse())evalReverse=evalReverse.replace(e.after,e.before);need(evalReverse===der.complete_invoke_before,"interpreter full inverse");
 const controls=await read(input.controls,"final finite controls"),fix=JSON.parse(await read(input.control_fix,"full evaluator repair"));
 need(controls===fix.after,"final evaluator exact repaired complete source");let fixed=fix.before;for(const e of fix.edits){need(fixed.split(e.before).length===2,"evaluator fix unique source");fixed=fixed.replace(e.before,e.after);}need(fixed===fix.after,"complete evaluator fix forward");for(const e of [...fix.edits].reverse())fixed=fixed.replace(e.after,e.before);need(fixed===fix.before,"complete evaluator fix inverse");
 const extraNames=["f64ad_node_valid","f64binaryad_saved_check"],extra=[];
 for(const name of extraNames){let found;for(const p of input.whole_sources){const raw=raws.get(p.blob_sha);if(!p.path.endsWith(".hepta"))continue;if(new RegExp("^fn "+name+"\\([^\\n]* entry\\(","m").test(raw)){need(found===undefined,"unique real extra definition "+name);const body=fn(raw,name);found={name,pin:p,...body};}}need(!!found,"extra original dependency "+name);extra.push(found);}
 const controlFn=new Function(controls+";return runPostscanFiniteControls;")(),partial=[];
 let completeReturn,completeThrow=null,returned=false;
 try{completeReturn=controlFn(component,cut,extra,U,x=>partial.push(x));returned=true;}catch(e){completeThrow={name:e?.name,message:e?.message,stack:e?.stack};}
 const controlPacket={schema:"heptatorch.f64-postscan.peer-original-control-return.v1",scope:"independent-NON_NATIVE-02",returned_present:returned,complete_return:returned?completeReturn:null,thrown_present:!returned,complete_throw:completeThrow,complete_partial_case_captures:returned?null:partial};
 const controlRaw=JSON.stringify(controlPacket,null,2)+"\n";capture("complete-original-control-return-before-comparison",controlRaw);
 need(returned,"finite controls return success; original throw is captured before rejection");
 const expected=await read(input.expected_control,"complete original expected finite controls");need(controlRaw===expected,"all complete control returns equal before/after fresh invocation");
 need(completeReturn.cases.length===20&&completeReturn.checks.length===108,"finite20 scenarios /108 explicit assertions");
 const result={schema:"heptatorch.f64-postscan.independent-source-peer.v1",status:"PASS_FINITE_SOURCE_REVIEW_ONLY",checks,read_roster:reads,whole_cut_functions_verified:cutChecks,all_cut_function_identities_verified:cut.complete_functions.map(x=>({name:x.name,identity:x.identity,unit:x.unit,start:x.start,end:x.end})),component:input.component,production_delta:afterReports,retained_old_blocks:Object.keys(beforeBlocks).filter(n=>n!=="linear_f64_choose"),new_blocks:additions,complete_NON_NATIVE_control_return:controlPacket,interpretation_scope:{real_HIA_control_flow:true,JS_memory_and_floating_primitives:true,old_primitive_Owner_admission_is_mocked:true,actual_native:false,actual_Torch:false,actual_CPython:false,whole64_graph_replayed:false,production_changed:false},limitations:["Models do not qualify actual memory allocation, ABI, owner lifetimes, compiler/ELF/stack, or Torch numerics.","Preflight stale/freed rejection is before gradient writes; later allocation/store failures preserve prior partial state and do not promise rollback.","Original failed evaluator run and read-only display syntax failures remain historical."],confirmed_new_production_blockers:[]};
 capture("complete-original-independent-review-return",JSON.stringify(result,null,2)+"\n");return result;
}
