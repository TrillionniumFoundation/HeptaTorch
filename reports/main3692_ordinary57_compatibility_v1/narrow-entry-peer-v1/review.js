function reviewMain3692NarrowEntries(packetRaw, fragmentRaw, U) {
 const expectedPacket={bytes:1547497,sha256:"d1309a744bf763b6984565fae50fdcdce3c3f4b1413c0bdf9901d1d8bdf95c20"};
 const expectedFragment={bytes:104792,sha256:"2ee94e590fbf6db070c0b14da1aff845028a7c17248af1f940e536b5e12d99ef"};
 const checks=[],facts=[];
 function ck(label,ok,detail){checks.push({label,passed:!!ok,...(detail===undefined?{}:{detail})});if(!ok)throw Error(label);}
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function pin(raw,want,label){const actual=U.identity(raw);ck(label,eq(actual,{bytes:want.bytes,sha256:want.sha256}),actual);}
 function name(s){return /^fn ([A-Za-z0-9_]+)\(/.exec(s)[1];}
 function calls(s){return [...s.matchAll(/call\(([^)]*)\) \{"function":"([A-Za-z0-9_]+)"\}/g)].map(m=>({args:m[1],name:m[2]}));}
 function sig(s){const m=/^fn [A-Za-z0-9_]+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(s);if(!m)throw Error("signature");return [m[1]?m[1].split(",").map(x=>x.split(":")[1]):[],m[2]?m[2].split(","):[],m[3].split(",").sort()];}
 function neutral(s){return s.replace(/^fn [A-Za-z0-9_]+\(/,"fn __DECL__(").replace(/\{"function":"[A-Za-z0-9_]+"\}/g,'{"function":"__CALLEE__"}');}
 pin(packetRaw,expectedPacket,"complete packet");pin(fragmentRaw,expectedFragment,"complete independent fragment");
 const p=JSON.parse(packetRaw),d=JSON.parse(p.complete_files["draft.json"]),readme=p.complete_files["README.md"];
 for(const row of p.complete_file_roster)pin(p.complete_files[row.name],row,"packet file "+row.name);
 ck("packet fragment exact",fragmentRaw===p.complete_files["functions.hepta"]);
 const fs={};for(const m of fragmentRaw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n/gm)){ck("unique "+m[1],!fs[m[1]]);fs[m[1]]=m[0];}
 ck("32 full functions and exact fragment header",Object.keys(fs).length===32&&fragmentRaw.replace(/^fn [A-Za-z0-9_]+\([^\n]*\n[\s\S]*?^end\n/gm,"")==="hia-asm.v1 hepta.hia.program.v8 main3692_compatibility_fragment\n");
 ck("only two replacements",eq(d.replacements.map(x=>x.name),["backward_command","gradient_assign"]));
 ck("30 additions and32 derivations",d.additions.length===30&&d.complete_derivations.length===32);
 const observed=[];let edits=0;
 for(const r of d.complete_derivations){
  const old=r.complete_original,fin=r.complete_derived;
  pin(old,r.original,"original "+r.target);pin(fin,r.derived,"derived "+r.target);
  ck("complete fragment body "+r.target,fin===fs[r.target]&&name(old)===r.original_name&&name(fin)===r.target);
  ck("non-name bytes "+r.target,neutral(old)===neutral(fin)&&eq(sig(old),sig(fin)));
  const expected=old.replace(/^fn [A-Za-z0-9_]+\(/,"fn "+r.target+"(").replace(/\{"function":"([A-Za-z0-9_]+)"\}/g,(m,n)=>'{"function":"'+(d.complete_mapping[n]??n)+'"}');
  ck("independent exact rename "+r.target,expected===fin);
  const oc=calls(old),nc=calls(fin);ck("call population "+r.target,oc.length===nc.length&&oc.length===r.complete_call_mapping.length);
  for(let i=0;i<oc.length;i++){
   ck("call operands and destination "+r.target+":"+i,oc[i].args===nc[i].args&&nc[i].name===(d.complete_mapping[oc[i].name]??oc[i].name));
   const item={caller:r.target,ordinal:i,callee:nc[i].name,arguments:nc[i].args?nc[i].args.split(",").length:0};observed.push(item);
   const abi=d.complete_call_ABI_checks.find(a=>a.caller===item.caller&&a.ordinal===i);
   ck("supplied ABI evidence "+r.target+":"+i,abi&&abi.callee===item.callee&&abi.arguments===item.arguments&&abi.ABI[0].length===item.arguments);
   if(fs[item.callee])ck("internal actual declaration ABI "+r.target+":"+i,eq(sig(fs[item.callee]),abi.ABI));
  }
  let cur=old;
  for(const [i,e]of r.complete_source_stages.entries()){
   pin(cur,e.original,"stage before "+r.target+":"+i);
   const pos=[];for(let at=0;(at=cur.indexOf(e.before,at))>=0;at+=e.before.length)pos.push(at);
   ck("whole line positions "+r.target+":"+i,e.before.endsWith("\n")&&e.after.endsWith("\n")&&!e.before.slice(0,-1).includes("\n")&&!e.after.slice(0,-1).includes("\n")&&eq(pos,e.positions)&&pos.length===e.occurrences);
   const next=cur.split(e.before).join(e.after);pin(next,e.derived,"stage after "+r.target+":"+i);
   ck("global inverse "+r.target+":"+i,next.split(e.after).join(e.before)===cur);
   let inv=next;for(let j=pos.length-1;j>=0;j--){const at=pos[j]+j*(e.after.length-e.before.length);ck("coordinate bytes "+r.target+":"+i+":"+j,inv.slice(at,at+e.after.length)===e.after);inv=inv.slice(0,at)+e.before+inv.slice(at+e.after.length);}
   ck("coordinate inverse "+r.target+":"+i,inv===cur);cur=next;edits++;
  }
  ck("full ledger output "+r.target,cur===fin);
  facts.push({name:r.target,parent:r.source_parent,original:r.original,derived:r.derived,edits:r.complete_source_stages.length,calls:nc.length});
 }
 ck("79 exact line edits",edits===79);ck("374 complete calls",observed.length===374&&d.complete_call_ABI_checks.length===374);
 for(const r of d.additions)ck("addition "+r.name,fs[r.name]===r.body&&eq(U.identity(r.body),r.identity));
 for(const r of d.replacements)ck("replacement "+r.name,fs[r.name]===r.after&&eq(U.identity(r.before),r.original)&&eq(U.identity(r.after),r.derived));
 const back=d.replacements[0],ga=d.replacements[1],alias=fs.main3692compat_previous_backward_command,b=fs.backward_command;
 ck("full original main backward alias",alias.replace(/^fn main3692compat_previous_backward_command\(/,"fn backward_command(")===back.before);
 for(const s of [
 'branch v6 lookup(s,handle,seedhandle,retain,v2) previous(s,handle,seedhandle,retain)',
 'branch v9 select(lookup_s,lookup_handle,lookup_seedhandle,lookup_retain,lookup_saved,v7) restore(lookup_s,lookup_handle,lookup_seedhandle,lookup_retain,lookup_saved)',
 'branch v12 seed(select_s,select_node,select_seedhandle,select_retain) restore(select_s,select_handle,select_seedhandle,select_retain,select_saved)',
 'call(restore_s,v19,restore_saved) {"function":"putw"}',
 'jump previous(restore_s,restore_handle,restore_seedhandle,restore_retain)',
 'call(previous_s,previous_handle,previous_seedhandle,previous_retain) {"function":"main3692compat_previous_backward_command"}',
 'branch v17 execute(explicit_s,explicit_node,v15,explicit_retain) zero()'
 ])ck("complete backward edge "+s,b.includes(s));
 const marker="block start(s:mutbuf,node:u64,gradient:u64)\n",tail=ga.before.slice(ga.before.indexOf(marker));
 ck("entire original gradient main tail",ga.after.slice(ga.after.indexOf(marker))===tail&&d.retained_assignment_tail.complete_tail===tail);
 for(const s of [
 'retain_assign_clear:bool = compare.eq(retain_assign_gradient,retain_assign_zero)',
 'branch retain_assign_clear retained_select(retain_assign_s,retain_assign_node,retain_assign_gradient) start(retain_assign_s,retain_assign_node,retain_assign_gradient)',
 'branch retain_select_yes retained_validate(retain_select_s,retain_select_node,retain_select_gradient) start(retain_select_s,retain_select_node,retain_select_gradient)',
 'branch retain_validate_yes retained_clear(retain_validate_s,retain_validate_node) start(retain_validate_s,retain_validate_node,retain_validate_gradient)'
 ])ck("complete clear prelude edge "+s,ga.after.includes(s));
 ck("only prelude selector/target/clear calls",eq(calls(ga.after.slice(0,ga.after.indexOf(marker))).map(x=>x.name),["ranknmmad3128_selected","main3692dag_ranknretain_v1_target","main3692dag_ranknretain_v1_grad_clear"]));
 ck("clear uses current unbind andGC",eq(calls(fs.main3692dag_ranknretain_v1_grad_clear).map(x=>x.name),["main3692dag_ranknretain_v1_target","ranknmmad3128_unbind","graph_collect","terror"]));
 ck("target uses current leaf/node",eq(calls(fs.main3692dag_ranknretain_v1_target).map(x=>x.name),["ranknmmad3128_leaf","ranknmmad3128_node"]));
 for(const[n,r]of Object.entries(d.complete_protected_current_main_bodies)){pin(r.complete_body,r.identity,"protected "+n);ck("protected not replaced "+n,!fs[n]);}
 ck("active retain originalerror7",d.complete_protected_current_main_bodies.ranknf64partial_retained_gate.complete_body.includes('v14:u64 = const() {"value":7}')&&d.complete_mapping.ranknf64partial_retained_gate==="ranknf64partial_retained_gate");
 for(const a of d.complete_alias_relationships){pin(a.complete_original,a.original,"alias source "+a.original_name);pin(a.complete_alias,a.alias,"alias target "+a.current_main_alias);ck("existing alias declaration only "+a.current_main_alias,a.complete_original.replace(/^fn [A-Za-z0-9_]+\(/,"fn "+a.current_main_alias+"(")===a.complete_alias);}
 ck("other5 roots remain main",Object.entries(d.root_dispositions).filter(([n])=>!["backward_command","gradient_assign"].includes(n)).length===5&&Object.entries(d.root_dispositions).filter(([n])=>!["backward_command","gradient_assign"].includes(n)).every(([,v])=>v==="preserve_main"));
 ck("no whole candidate identity",d.planned_population.actual_whole_candidate_identity===null&&d.whole_source_composed===false);
 ck("no execution claims",["Python_executed","HIA_VM_executed","native_executed","Torch_executed","full_donor_public32_retained_Bool_query_features_merged","latest_3439_retained57_and_Owner_merged"].every(k=>d[k]===false));
 for(const s of ["not an executable whole aggregate","still rejects active nonleaf retention","The graph guard is not read-only.","no trap-cleanup","No full candidate SHA","qualification `HOLD`"])ck("README limitation "+s,readme.includes(s));
 return {schema:"heptatorch.main3692.narrow-independent-peer.v1",status:"PASS_SCOPED_SOURCE_ENTRIES_AND_RENAME_BOUNDARIES_ONLY",inputs:{packet:expectedPacket,fragment:expectedFragment},checks:checks.length,complete_checks:checks,complete_function_facts:facts,complete_call_sites:observed,findings:[
  {id:"fallback",status:"SOURCE_CONFIRMED",detail:"Complete main backward alias retained. Normal decline restores header0 before original fallback. Explicit-seed lookup failure after selection returns zero instead of becoming fallback."},
  {id:"gradient_clear",status:"SOURCE_CONFIRMED_RUNTIME_OPEN",detail:"Only gradient==0 reaches new prelude; nonzero and both selector declines use the entire original main tail. Selected clear intentionally bypasses old assignment census and calls current unbind/GC. No live-owner equivalence or state-neutral failed-predicate claim."},
  {id:"renames",status:"SOURCE_CONFIRMED",detail:"All32 bodies preserve every non-name byte and call operands.30 additions consist of one main declaration alias and29 donor clones."},
  {id:"limitations",status:"HOLD",detail:"No parent aggregate or whole composition/DAG loaded. External ABI evidence is checked for supplied-draft consistency only, not freshly rebound to whole parents. Original main retained_gate error7 and existing normal-return guard proof remain dependencies."}
 ],author_4927_replay_executed:false,guard_280_replay_executed:false,whole_aggregate_loaded:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
