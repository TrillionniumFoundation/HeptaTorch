function createStateCopyLocalCalls(U,S) {
 "use strict";
 const targets={getw:"state_copy60200_getw",getr:"state_copy60200_getr",putw:"state_copy60200_putw",reply_error:"state_copy60200_reply_error"};
 const kept=new Set(["state_copy60200_getw","state_copy60200_getr"]);
 const newBodies=[
 'fn state_copy60200_putw(v0:mutbuf,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(v0:mutbuf,v1:u64,v2:u64)\n  v3:u64 = call(v0,v1,v2) {"function":"putw"}\n  ret(v3)\nend\n',
 'fn state_copy60200_reply_error(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"reply_error"}\n  ret(v2)\nend\n'
 ];
 const need=(v,m)=>{if(!v)throw Error(m);}, eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function apply(before, edits) {
  let at=0,out="",delta=0;const rows=[];
  for(const edit of edits){need(Number.isSafeInteger(edit.start)&&edit.start>=at&&edit.end>=edit.start&&before.slice(edit.start,edit.end)===edit.before,"exact ordered source edit");
   out+=before.slice(at,edit.start)+edit.after;rows.push({...edit,after_start:edit.start+delta,after_end:edit.start+delta+edit.after.length});
   at=edit.end;delta+=edit.after.length-edit.before.length;
  }
  out+=before.slice(at);let back=out;
  for(let i=rows.length-1;i>=0;i--){const r=rows[i];need(back.slice(r.after_start,r.after_end)===r.after,"entire inverse edit");back=back.slice(0,r.after_start)+r.before+back.slice(r.after_end);}
  need(back===before,"whole source inverse");return{raw:out,edits:rows,whole_inverse:true};
 }
 function compose(before) {
  const b=S.parse(before,true),defs=b.rows.filter(r=>!r.external),imports=b.rows.filter(r=>r.external),byName=new Map(b.rows.map(r=>[r.name,r]));
  need(b.name==="main_callforward_3908_v1_60"&&defs.length===57&&b.external_calls===350&&b.calls===445,"fixed state-copy unit60 population");
  const added=S.parse("hia-asm.v1 hepta.hia.program.v8 forwarders\n"+newBodies.join(""),false).rows;
  for(const r of added)need(!byName.has(r.name),"new typed local forwarder absent");
  for(const [oldName,localName]of Object.entries(targets)){
   const old=byName.get(oldName),local=byName.get(localName)||added.find(x=>x.name===localName);
   need(old&&old.external&&local&&!local.external&&eq(old.ABI,local.ABI),"exact full forwarding ABI "+oldName);
   const raw=kept.has(localName)?S.body(before,local):newBodies[added.findIndex(x=>x.name===localName)];
   need(local.blocks===1&&local.instructions===1&&eq(local.calls,[oldName]),"one-call no-arithmetic forwarding body "+localName);
   const params=/^fn [^(]+\(([^)]*)\)/.exec(raw)[1].split(",").map(x=>x.split(":")[0]);
   const call=/^  ([A-Za-z_0-9]+):u64 = call\(([^)]*)\) \{"function":"([^"]+)"\}$/m.exec(raw);
   need(call&&call[2]===params.join(",")&&call[3]===oldName&&raw.includes("\n  ret("+call[1]+")\n"),"ordered parameter and direct result preservation "+localName);
  }
  const oldExports="exports("+b.exports.join(",")+")\n",newExports="exports("+b.exports.concat(added.map(r=>r.name)).join(",")+")\n";
  const headerAt=before.indexOf(oldExports);need(headerAt>0&&before.indexOf(oldExports,headerAt+1)<0,"one complete export header");
  const edits=[{kind:"complete-export-header",start:headerAt,end:headerAt+oldExports.length,before:oldExports,after:newExports}],sites=[],perTarget={getw:0,getr:0,putw:0,reply_error:0};
  for(const row of defs){const body=S.body(before,row);
   if(kept.has(row.name))continue;
   for(const m of body.matchAll(/\{"function":"(getw|getr|putw|reply_error)"\}/g)){
    const lineStart=body.lastIndexOf("\n",m.index)+1,lineEnd=body.indexOf("\n",m.index);
    const line=body.slice(lineStart,lineEnd),target=m[1],after='{"function":"'+targets[target]+'"}';
    need(/^  [^=\n]+ = call\([^)\n]*\) \{"function":"[^"]+"\}$/.test(line),"complete actual call instruction");
    const e={kind:"call-target-only",function:row.name,target,forwarder:targets[target],start:row.offset+m.index,end:row.offset+m.index+m[0].length,before:m[0],after,complete_before_instruction:line,complete_after_instruction:line.replace(m[0],after)};
    sites.push(e);edits.push(e);perTarget[target]++;
   }
  }
  edits.push({kind:"append-two-complete-forwarders",start:before.length,end:before.length,before:"",after:newBodies.join("")});
  need(eq(perTarget,{getw:70,getr:49,putw:74,reply_error:20})&&sites.length===213,"complete213 call-target population");
  const changed=apply(before,edits),a=S.parse(changed.raw,true),rows=[];
  need(a.name===b.name&&a.rows.filter(r=>!r.external).length===59&&a.rows.length===133&&a.blocks===462&&a.instructions===1994&&a.calls===447&&a.external_calls===139,"exact emitted unit census");
  need(eq(imports,a.rows.filter(r=>r.external)),"all original external declarations unchanged");
  for(const old of defs){
   const next=a.rows.find(r=>r.name===old.name&&!r.external);need(next&&eq(next.ABI,old.ABI),"complete existing ABI "+old.name);
   const rawBefore=S.body(before,old),rawAfter=S.body(changed.raw,next),es=sites.filter(x=>x.function===old.name);
   const expect=apply(rawBefore,es.map(e=>({...e,start:e.start-old.offset,end:e.end-old.offset}))).raw;
   need(expect===rawAfter&&next.blocks===old.blocks&&next.instructions===old.instructions&&next.calls.length===old.calls.length,"full body changed solely by declared targets "+old.name);
   need(eq(next.calls,old.calls.map(n=>kept.has(old.name)?n:(targets[n]||n))),"complete ordered callee multiplicity "+old.name);
   rows.push({name:old.name,ABI:old.ABI,before:old.identity,after:next.identity,call_target_edits:es.length,blocks:old.blocks,instructions:old.instructions,complete_calls_before:old.calls,complete_calls_after:next.calls,whole_inverse:true});
  }
  need(a.rows.filter(r=>!r.external).length<=65&&a.blocks<=1000&&a.instructions<=3600&&a.identity.bytes<=1048576,"original packing/source bounds unchanged");
  return{schema:"heptatorch.main3908.state-copy60200.local-forwarder-derivation.v1",status:"PASS_SOURCE_ONLY",before,after:changed.raw,before_identity:U.identity(before),after_identity:U.identity(changed.raw),whole_inverse:true,complete_edits:changed.edits,complete_original_functions:rows,complete_new_forwarders:newBodies,complete_targets:targets,call_target_sites:213,external_call_reduction:211,added_real_call_instructions:2,per_target:perTarget,before_summary:{functions:57,signatures:b.rows.length,blocks:b.blocks,instructions:b.instructions,calls:b.calls,external_calls:b.external_calls},after_summary:{functions:59,signatures:a.rows.length,blocks:a.blocks,instructions:a.instructions,calls:a.calls,external_calls:a.external_calls},runtime_effect:"Every executed rewritten site performs one additional ordinary local call/return around the same original provider. No speedup, stack safety or native result is inferred from source counts.",original_getw_getr_shims_excluded:true,native_executed:false};
 }
 return{compose,apply,targets,newBodies};
}
