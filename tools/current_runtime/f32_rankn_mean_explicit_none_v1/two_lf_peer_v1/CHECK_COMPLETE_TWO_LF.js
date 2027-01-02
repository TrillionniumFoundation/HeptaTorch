(function reviewTwoLF(C,compiler,oldUnit,newUnit,oldPatchRaw,newPatchRaw,relationRaw){
const need=C.need, pin=s=>C.pin(C.bytes(s)), samePin=(x,y)=>["bytes","sha256","git_blob_sha"].every(k=>x[k]===y[k]);
const D=JSON.parse(relationRaw),H=D.changed_helper;
need(samePin(pin(compiler),D.fixed_compiler_authoring),"whole frozen compiler");
need(samePin(pin(oldUnit),D.unit.before)&&samePin(pin(newUnit),D.unit.after),"whole old/new unit");
need(samePin(pin(oldPatchRaw),D.patch.before)&&samePin(pin(newPatchRaw),D.patch.after),"whole old/new patch");
const starts=[...compiler.matchAll(/^def ([A-Za-z_0-9]+)\([^\n]*\n/gm)], funcs={};
for(let i=0;i<starts.length;i++)funcs[starts[i][1]]=compiler.slice(starts[i].index,i+1<starts.length?starts[i+1].index:compiler.length).trimEnd()+"\n";
for(const [n,x] of Object.entries(D.compiler_complete_functions)){
 need(funcs[n]===x.body&&samePin(pin(x.body),x.content),"independent full compiler extraction "+n);
}
need(funcs.next_token.includes("while pos < n and byte(s, pos) == 32:")&&funcs.next_token.includes("if c == 10 or c == 40"),"lexer only spaces and explicit LF");
need(funcs.parse_block.endsWith("    expect(s, w, 10)\n    return 0\n"),"exact single LF after ret block");
need(funcs.parse_function.includes("while state_get32(w, 8) == 309 and state_get32(w, 40) == 0:\n        parse_block(s, o, w)\n    expect(s, w, 310)\n"),"block/end boundary");
need(funcs.expect.includes("if state_get32(w, 8) != kind:\n        fail(w, 45)"),"fixed mismatch45");
need(funcs.discover_blocks.includes("state_put32(w, 0, pos)")&&funcs.discover_blocks.includes("state_put32(w, 8, token)"),"discovery restores parse position");
function replaceOnce(raw,b,a,label){need(raw.split(b).length===2,"unique "+label);return raw.replace(b,a)}
let h=H.complete_before,u=oldUnit;
for(const e of H.edits){h=replaceOnce(h,e.before,e.after,"helper forward");u=replaceOnce(u,e.before,e.after,"unit forward")}
need(h===H.complete_after&&u===newUnit,"full helper/unit forward");
for(const e of [...H.edits].reverse()){h=replaceOnce(h,e.after,e.before,"helper inverse");u=replaceOnce(u,e.after,e.before,"unit inverse")}
need(h===H.complete_before&&u===oldUnit,"full helper/unit inverse");
need(H.complete_before.length-H.complete_after.length===2&&oldUnit.length-newUnit.length===2,"exact two LF bytes");
const noEmpty=s=>s.split("\n").filter(x=>x!=="").join("\n");
need(noEmpty(oldUnit)===noEmpty(newUnit),"all complete nonempty source lines unchanged");
const P=JSON.parse(oldPatchRaw),Q=JSON.parse(newPatchRaw);
need(P.added.mean32_rankn_saved_reply_v1===H.complete_before&&Q.added.mean32_rankn_saved_reply_v1===H.complete_after,"exact helper patch objects");
P.added.mean32_rankn_saved_reply_v1=H.complete_after;
need(JSON.stringify(P)===JSON.stringify(Q),"only full helper JSON path changed");
const beforeEmpty=oldUnit.split("\n").slice(0,-1).flatMap((s,i)=>s===""?[i+1]:[]);
const afterEmpty=newUnit.split("\n").slice(0,-1).flatMap((s,i)=>s===""?[i+1]:[]);
need(JSON.stringify(beforeEmpty)==="[6981,6987]"&&afterEmpty.length===0,"whole unit exact empty lines");
const boundaries=H.edits.map(e=>{
 const target=e.after.includes("\nblock ")?309:310;
 // Model only the already-read newline boundary; no HIA operation executes.
 const original_tokens=[10,10,target], repaired_tokens=[10,target];
 const after_consuming_one=original_tokens[1], after_repair=repaired_tokens[1];
 need(after_consuming_one===10&&after_repair===target,"boundary token");
 return {before:e.before,after:e.after,original_tokens,repaired_tokens,required_next:target,derived_parser_error:45};
});
function names(s){return [...new Set([...s.matchAll(/(?<![A-Za-z_0-9])([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_][A-Za-z_0-9]*/g)].map(m=>m[1]))]}
need(JSON.stringify(names(H.complete_before))===JSON.stringify(names(H.complete_after)),"all helper interned names unchanged");
need((H.complete_before.match(/^block /gm)||[]).length===8,"eight complete blocks");
const reinserted=newUnit.replace(H.edits[0].after,H.edits[0].before);
need(reinserted!==newUnit&&reinserted.includes("\n\nblock gradfn_capacity_error"),"LF reinsert negative witness");
return {schema:"heptatorch.source-independent-two-LF-static-review.v1",status:"PASS_EXACT_TWO_LF_REMOVAL_STATIC",
 fixed_compiler:pin(compiler),before_unit:pin(oldUnit),after_unit:pin(newUnit),
 before_patch:pin(oldPatchRaw),after_patch:pin(newPatchRaw),full_relation:pin(relationRaw),
 helper_before:pin(H.complete_before),helper_after:pin(H.complete_after),
 full_forward_inverse:true,all_nonempty_lines_equal:true,original_blank_lines:beforeEmpty,new_blank_lines:afterEmpty,
 helper_distinct_names:names(H.complete_after).length,helper_blocks:8,token_boundaries:boundaries,
 complete_compiler_functions:Object.fromEntries(["next_token","parse_function","parse_block","return_results","expect","fail","discover_blocks"].map(n=>[n,{body:funcs[n],content:pin(funcs[n])}])),
 compiler_error45_derived_not_observed:true,
 original_native_failure:D.historical_native_failure,new_compiler_execution:false,new_VM_execution:false,
 source_name_limit_unchanged:2048,native_qualification:false,
 limitation:"Removing these exact LF tokens closes the demonstrated lexical rejection only. Original native stderr/stdout did not expose diagnostic45; no fresh compiler success is inferred."};
})
