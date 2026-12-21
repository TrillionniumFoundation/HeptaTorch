function inlineOpcode17F64View44Component(parent,U){
 const checks=[];function need(v,label){checks.push({label,pass:!!v});if(!v){const e=Error(label);e.complete_partial_result={checks};throw e;}}
 need(parent.schema==="heptatorch.f64-opcode17-kind44.function-component.v1"&&parent.replacements.length===1&&parent.additions.length===1,"fixed two-body predecessor structure");
 const r=parent.replacements[0],a=parent.additions[0];need(r.name==="view"&&a.name==="f64view44_v1_make","exact predecessor names");
 const expected={blob_sha:"169667bea889f1a624743c3ad831fe6a53100531",bytes:3025,sha256:"f3c3287f045f38a9b1619c8f8b7a18727d00944f988abbdcd5de3b21af6f29ab"};
 need(JSON.stringify(U.identity(a.body))===JSON.stringify(expected),"whole frozen helper identity");
 const call='block f64view44_build(build_s:mutbuf,build_node:u64,build_rank:u64,build_shape:u64)\n  built_view:u64 = call(build_s,build_node,build_rank,build_shape) {"function":"f64view44_v1_make"}\n  ret(built_view)\n';
 need(r.after.split(call).length===2,"one whole private call-return block");
 const header=a.body.slice(0,a.body.indexOf("\n")+1);need(header=== 'fn f64view44_v1_make(s:mutbuf,parent:u64,rank:u64,shape:u64) -> (u64) effects(read,write,trap) entry(start)\n',"exact inline helper ABI");
 const rawBlocks=a.body.slice(header.length,-4),oldEntry="block start(s:mutbuf,parent:u64,rank:u64,shape:u64)\n",newEntry="block f64view44_build(s:mutbuf,parent:u64,rank:u64,shape:u64)\n";
 need(rawBlocks.startsWith(oldEntry)&&a.body.endsWith("end\n"),"whole helper block suffix and EOF");
 const inline=rawBlocks.replace(oldEntry,newEntry),offset=r.after.indexOf(call),after=r.after.slice(0,offset)+inline+r.after.slice(offset+call.length);
 need(after.slice(offset,offset+inline.length)===inline,"complete actual helper blocks inline once");
 need(after.slice(0,offset)+call+after.slice(offset+inline.length)===r.after,"whole two-body predecessor view recovered");
 const originalSuffix=r.before.slice(r.before.indexOf("block b4("));
 need(after.endsWith(originalSuffix),"complete original fallback suffix byte-for-byte");
 const pairs=[
 ["  branch v18 b3(v11) b4(v11,v12,v13,v14)\n","  branch v18 b3(v11) f64view44_select(v11,v12,v13,v14)\n"],
 ["block b4(v23:mutbuf,v24:u64,v25:u64,v26:u64)\n",after.slice(after.indexOf("block f64view44_select("),after.indexOf("block b4("))+"block b4(v23:mutbuf,v24:u64,v25:u64,v26:u64)\n"]
 ];
 let out=r.before;const edits=[];
 for(const [before,replacement]of pairs){const at=out.indexOf(before);need(at>=0&&out.indexOf(before,at+1)<0,"one flattened literal edit");edits.push({offset:at,before,after:replacement,before_identity:U.identity(before),after_identity:U.identity(replacement)});out=out.slice(0,at)+replacement+out.slice(at+before.length);}
 need(out===after,"flattened actual original-to-inline derivation");
 let inverse=after;for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"flattened reverse exact block");inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}need(inverse===r.before,"whole original view inverse");
 const direct=new Set([...after.matchAll(/"function":"([^"]+)"/g)].map(x=>x[1]));
 need(!direct.has(a.name),"no new function call or definition required");
 const headers=Object.fromEntries([...direct].sort().map(n=>{need(!!parent.direct_provider_headers[n],"bound original callee "+n);return[n,parent.direct_provider_headers[n]];}));
 return{
 schema:"heptatorch.f64-opcode17-kind44.function-component.v2",status:"SOURCE_CANDIDATE_NATIVE_AND_COMPLETE_IMAGE_PENDING",namespace:parent.namespace,source_only:true,basis:parent.basis,scope:{...parent.scope,deterministic_inline:true},
 replacements:[{...r,after,after_identity:U.identity(after),edits}],
 additions:[],moves:[],body_map:{view:after},direct_provider_headers:headers,protected_functions:parent.protected_functions,lifecycle:parent.lifecycle,
 inline_derivation:{predecessor_component:{path:"tools/current_runtime/main3908_f64_view44_v1/function-component.json",blob_sha:"df72ea4d89ef59c0c88c0ce7c1e3aa750e47e93d",bytes:41432,sha256:"a18985a314924c71a72c8f8979d2089f2c6e57d5c39bcc63621c6feeec8fff1e"},complete_helper:a.body,helper_identity:a.identity,complete_view_before_inline:r.after,view_before_inline_identity:r.after_identity,offset,before:call,after:inline,complete_inline_entry_rename:{before:oldEntry,after:newEntry},no_arguments_reordered:true,no_primitive_or_callee_changed:true},
 checks:checks.length,complete_checks:checks,native_execution:false,actual_CPython:false,actual_Torch:false,whole_image_graph_ELF_stack:"PENDING_ROOT_COMPOSITION"
 };
}
