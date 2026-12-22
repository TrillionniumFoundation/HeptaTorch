function buildTypedPermuteNoAD(I,B,H) {
  const checks=[], need=(ok,message)=>{checks.push({check:message,passed:!!ok});if(!ok)throw Error(message);};
  const enc=v=>JSON.stringify(v,null,2)+"\n", id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}), same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const read=p=>{const raw=B[p.blob_sha];need(typeof raw==="string"&&same(H.identity(raw),id(p)),"complete fixed input "+p.path);return raw;};
  need(I.schema==="heptatorch.typed-permute.noad.HIA-fixed-input.v1"&&I.source_only===true,"fixed two-function candidate input");
  need(I.changes.length===2&&I.changes[0].name==="sd_permute_tensor"&&I.changes[1].name==="to_command","exact two existing function edits");
  need(same(I.new_noAD_dtype_codes,[2,5,6])&&same(I.unchanged_original_dtype_codes,[0,4])&&I.required_requires_grad===0&&I.unsupported_new_requires_grad_status===7,"exact typed noAD admission domain");
  const S=JSON.parse(read(I.source)); read(I.native);read(I.runtime);
  const checkerSources=[I.structure,I.SSA,I.typed_calls,I.original_builder].map(p=>({pin:p,raw:read(p)}));
  need(checkerSources[2].raw.includes('need(len(done) == 4033, "all4005+18+10 complete scoped functions")'),"original typed population remains fixed4033");
  const HEADER=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/;
  function parse(raw) {
    const header=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(!!header,"complete original unit header");
    let at=header[0].length;const ex=/^exports\(([^\n]*)\)\n/.exec(raw.slice(at));need(!!ex,"complete unit exports");at+=ex[0].length;
    const defs={}, signatures={}, names=[], imports=[], external={};
    while(at<raw.length) {
      const h=HEADER.exec(raw.slice(at));need(!!h,"complete sequential function envelope");const name=h[1];need(!(name in signatures),"unique function envelope "+name);
      const parameters=h[2]?h[2].split(","):[], results=h[3]?h[3].split(","):[], effects=h[4]?h[4].split(","):[];
      need(parameters.every(p=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(p))&&parameters.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"original whole ABI limits "+name);
      signatures[name]=[parameters.map(p=>p.split(":")[1]),results,effects.slice().sort()];
      if(h[5]==="external()"){imports.push(name);external[name]=h[0];at+=h[0].length;}
      else {const end=raw.indexOf("\nend\n",at+h[0].length);need(end>=0,"complete body end "+name);defs[name]=raw.slice(at,end+5);names.push(name);at=end+5;}
    }
    const exports=ex[1].split(","),blocks=(raw.match(/^block /gm)||[]).length,instructions=(raw.match(/ = /g)||[]).length;
    need(new Set(exports).size===exports.length&&exports.every(n=>n in defs),"complete unique exports");
    need(H.utf8(raw).length<=1048576&&Object.keys(signatures).length<=256&&blocks<=2560&&instructions<=8192,"unchanged native unit limits");
    return {header:header[0],exports,defs,signatures,names,imports,external,blocks,instructions};
  }
  function inspect(name,body,parsed) {
    const header=HEADER.exec(body);need(!!header&&header[1]===name&&header[5].startsWith("entry("),"original one whole defined function "+name);
    const blockRows=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)], blocks=Object.fromEntries(blockRows.map(m=>[m[1],m[2]?m[2].split(","):[]]));
    const definitions=[...body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)].map(m=>m[1]),parameters=Object.values(blocks).flat().map(p=>p.split(":",1)[0]);
    need(Object.keys(blocks).length===blockRows.length&&blockRows.length>0&&blockRows.length<=256,"original unique block labels and limits "+name);
    need(new Set(definitions.concat(parameters)).size===definitions.length+parameters.length,"original full-function SSA uniqueness "+name);
    need(Object.values(blocks).every(a=>a.length<=16),"original block ABI limits "+name);
    const entry=header[5].slice(6,-1), entryRows=blockRows.filter(m=>m[1]===entry);
    need(entryRows.length===1&&entryRows[0][2]===header[2],"complete compiler header and entry parameter names/types/order "+name);
    const types={};const declare=text=>{if(!text||text==="_")return;if(text.startsWith("(")){need(text.endsWith(")"),"whole multi-result declaration");text=text.slice(1,-1);}for(const part of text.split(",")){const m=/^([A-Za-z_][A-Za-z_0-9]*):([A-Za-z_][A-Za-z_0-9]*)$/.exec(part);need(!!m&&(!(m[1] in types)||types[m[1]]===m[2]),"original consistent typed declaration "+name);types[m[1]]=m[2];}};
    declare(header[2]);
    for(const line of body.split("\n")){
      if(line.startsWith("block ")){const m=/^block [A-Za-z_][A-Za-z_0-9]*\((.*)\)$/.exec(line);need(!!m,"whole block spelling");declare(m[1]);}
      else if(line.startsWith("  ")&&line.includes(" = "))declare(line.slice(2,line.indexOf(" = ")));
    }
    const targets=[];let branchCount=0,callCount=0;
    for(const line of body.split("\n")){
      if(line.startsWith("  jump ")||line.startsWith("  branch ")){
        const ts=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];
        need(ts.length===(line.startsWith("  jump ")?1:2),"original whole branch/jump syntax "+name);
        for(const t of ts){const args=t[2]?t[2].split(","):[];need(t[1] in blocks&&blocks[t[1]].length===args.length,"original branch target and arity "+name);need(args.every((a,i)=>a in types&&types[a]===blocks[t[1]][i].split(":")[1]),"complete branch argument types "+name);}
        branchCount++;
      }
      if(line.includes(" = call(")){
        const m=/^  (.+) = call\(([^)]*)\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}$/.exec(line);need(!!m,"original complete call spelling "+name);
        const sig=parsed.signatures[m[3]],args=m[2]?m[2].split(","):[];
        const lhs=m[1].startsWith("(")?m[1].slice(1,-1):m[1],results=lhs==="_"?[]:lhs.split(",").map(x=>x.split(":")[1]);
        need(!!sig&&args.every(a=>a in types)&&same(args.map(a=>types[a]),sig[0])&&same(results,sig[1]),"original exact call/results ABI "+name+" -> "+m[3]);targets.push(m[3]);callCount++;
      }
    }
    const highest=Math.max(0,Object.keys(types).length-1);need(highest<=2047,"original compiler SSA capacity "+name);
    return {name,whole:H.identity(body),blocks:blockRows.length,instructions:(body.match(/ = /g)||[]).length,branch_or_jump_sites:branchCount,calls:callCount,callees:[...new Set(targets)].sort(),highest_ssa_slot:highest,header_entry_parameters_equal:true,complete_original_structure_predicates:true,complete_local_call_ABIs:true};
  }
  const unitTransitions=[],changedFunctions=[],outputs=[],functionChecks=[];
  for(const change of I.changes) {
    const sourcePin=S.complete_units.find(p=>p.name===change.unit.name);need(!!sourcePin&&same(id(sourcePin),id(change.unit))&&sourcePin.path===change.unit.path,"unit fixed by current complete SOURCE");
    const before=read(change.unit),old=parse(before),oldBody=old.defs[change.name];need(typeof oldBody==="string","changed complete function exists");
    const localOffset=oldBody.indexOf(change.literal_before);need(localOffset>=0&&oldBody.indexOf(change.literal_before,localOffset+1)<0,"one exact complete literal edit "+change.name);
    const afterBody=oldBody.slice(0,localOffset)+change.literal_after+oldBody.slice(localOffset+change.literal_before.length);
    need(afterBody.slice(localOffset,localOffset+change.literal_after.length)===change.literal_after&&afterBody.slice(0,localOffset)+change.literal_before+afterBody.slice(localOffset+change.literal_after.length)===oldBody,"whole function forward and inverse "+change.name);
    const wholeOffset=before.indexOf(oldBody);need(wholeOffset>=0&&before.indexOf(oldBody,wholeOffset+1)<0,"unique full body in source unit");
    const after=before.slice(0,wholeOffset)+afterBody+before.slice(wholeOffset+oldBody.length),fresh=parse(after);
    need(after.slice(0,wholeOffset)+oldBody+after.slice(wholeOffset+afterBody.length)===before,"complete source unit inverse "+change.name);
    need(same(old.names,fresh.names)&&same(old.imports,fresh.imports)&&same(old.exports,fresh.exports)&&same(old.signatures,fresh.signatures)&&old.header===fresh.header&&same(old.external,fresh.external),"whole original unit envelope, order, imports, exports and ABI unchanged");
    const changed=old.names.filter(n=>old.defs[n]!==fresh.defs[n]);need(same(changed,[change.name]),"only selected whole function changes");
    for(const n of old.names)if(n!==change.name)need(old.defs[n]===fresh.defs[n],"whole unchanged local body "+n);
    const a=inspect(change.name,oldBody,old),b=inspect(change.name,afterBody,fresh);
    need(same(a.callees,b.callees),"no new callee-set or native external dependency "+change.name);
    need(b.calls-a.calls===(change.name==="sd_permute_tensor"?2:0)&&b.blocks-a.blocks===(change.name==="sd_permute_tensor"?2:0),"exact source call/block delta "+change.name);
    need(oldBody.slice(0,oldBody.indexOf("\n")+1)===afterBody.slice(0,afterBody.indexOf("\n")+1),"entire original function header unchanged");
    const afterPin={path:change.candidate_path,...H.identity(after)};
    unitTransitions.push({name:change.unit.name,production_path:change.unit.path,before:{...change.unit,source:before},after:{...afterPin,source:after},whole_body_offset:wholeOffset,whole_function_forward_inverse:true,whole_unit_forward_inverse:true});
    changedFunctions.push({name:change.name,unit:change.unit.name,before:{...H.identity(oldBody),source:oldBody},after:{...H.identity(afterBody),source:afterBody},literal_edit:{offset:localOffset,before:change.literal_before,after:change.literal_after},before_unit:change.unit,after_unit:afterPin});
    outputs.push({path:change.candidate_path,...H.identity(after),source:after});
    functionChecks.push({before:a,after:b});
  }
  const permute=changedFunctions[0],router=changedFunctions[1];
  need(permute.literal_edit.before==="  branch pf_ok b2(pfs,pfr,pfd,pfsh,pfst,pfn) b3(pfs)\n","original F32 success branch retained");
  need(permute.literal_edit.after.includes('npd_i64:u64 = const() {"value":2}')&&permute.literal_edit.after.includes('npd_f16:u64 = const() {"value":5}')&&permute.literal_edit.after.includes('npd_bf16:u64 = const() {"value":6}')&&permute.literal_edit.after.includes('npr_requires_offset:u64 = const() {"value":32}')&&permute.literal_edit.after.includes('branch npr_plain b2(npr_s,npr_rank,npr_dims,npr_shape,npr_stride,npr_node) b3(npr_s)'),"explicit noAD three-dtype branch and original status7 refusal target");
  need(router.literal_edit.before==='  rejected_half:bool = bool.and(v84,other_f64_command)\n'&&router.literal_edit.after==='  rejected_half:bool = bool.and(v84,rejected_f64_opcode)\n',"only half116 dispatcher admission changes");
  const component={schema:"heptatorch.typed-permute.noad.complete-HIA-component.v1",status:"SOURCE_ONLY_CANDIDATE",base_commit:I.base_commit,base_SOURCE:I.source,base_SOURCE_snapshot:I.source_snapshot,base_native:I.native,unchanged_public_runtime:I.runtime,changed_functions:changedFunctions,added_functions:[],moves:[],unit_rows:unitTransitions.map(r=>({name:r.name,production_path:r.production_path,before:{path:r.before.path,...id(r.before)},after:{path:r.after.path,...id(r.after)}})),source_profile:{opcode:116,new_dtype_codes:[2,5,6],requires_grad:0,new_required_failure_status:7,original_dtype_codes:[0,4],original_F32_F64_AD_body_preserved:true,original_axis_and_shape_body_preserved:true,original_shape_alias_body_preserved:true,no_Python_fallback:true,no_new_function:true,no_new_external_callee:true,additional_calls:2,additional_blocks:2},checker_sources:checkerSources.map(x=>x.pin),function_checks:functionChecks,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,baseline_qualification_transferred:false};
  const componentRaw=enc(component);
  return {schema:"heptatorch.typed-permute.noad.HIA-generation-return.v1",status:"PASS_FINITE_SOURCE_FORWARD_INVERSE",checked:checks.length,checks,component:{path:I.prefix+"complete-component.json",...H.identity(componentRaw),source:componentRaw},candidate_units:outputs,complete_unit_transitions:unitTransitions,whole_public_runtime_unchanged:I.runtime,source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
