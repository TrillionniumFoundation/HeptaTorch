const id=new Function(load("ascii_identity"))(),split=new Function(load("union2483:split_helper"))();
const root="tools/current_runtime/",get=(d,f)=>load("union2483:source:"+root+d+"/"+f);
const baseRaw=load("union2483:source:reports/f32_factory_explicit_modes_v1/original2440.hepta"),base=split(baseRaw),header=base.header;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),proofs=[],stages={};
function requireId(raw,fact){const actual=id(raw);if(!same(actual,fact))throw Error("identity "+JSON.stringify({actual,fact}));}
function edit(raw,rows,reverse=false){let out=raw;for(const e of reverse?[...rows].reverse():rows){const a=reverse?e.after:e.before,b=reverse?e.before:e.after;if(out.split(a).length-1!==e.count)throw Error("literal multiplicity");out=out.split(a).join(b);}return out;}
const parts=(d,f)=>split(header+get(d,f)),empty={order:[],functions:{}},render=functions=>header+Object.values(functions).join("");
function assemble(before,c,a){const out={...before};for(const n of c.order){if(!Object.hasOwn(out,n))throw Error("change absent "+n);out[n]=c.functions[n];}for(const n of a.order){if(Object.hasOwn(out,n))throw Error("append collision "+n);out[n]=a.functions[n];}return out;}
const dl=JSON.parse(get("typed_triangle60011_direct_layout_v1","source-edits.json")),dc=parts("typed_triangle60011_direct_layout_v1","changes.hepta"),da=parts("typed_triangle60011_direct_layout_v1","kernels.hepta");
if(!same(dc.order,dl.changed_functions)||!same(da.order,dl.added_functions))throw Error("direct order");
for(const r of dl.complete_function_inverses){requireId(base.functions[r.name],r.before);requireId(dc.functions[r.name],r.after);if(edit(base.functions[r.name],r.edits)!==dc.functions[r.name]||edit(dc.functions[r.name],r.edits,true)!==base.functions[r.name])throw Error("direct inverse");proofs.push({group:"direct",name:r.name,before:r.before,after:r.after,whole_inverse:true});}
for(const r of dl.complete_parent_clones){if(edit(base.functions[r.original],r.edits)!==da.functions[r.destination]||edit(da.functions[r.destination],r.edits,true)!==base.functions[r.original])throw Error("clone inverse");}
const direct=assemble(base.functions,dc,da);stages.direct2461=id(render(direct));if(stages.direct2461.bytes!==7613085||stages.direct2461.sha256!=="78e70d3f0b61012d60907f804f0eb89edf9e35b926eebc6f83dd085bf947399f")throw Error("fixed2461");
function operator(dir){const ledger=JSON.parse(get(dir,"source-edits.json")),changes=parts(dir,"command.hepta"),added=parts(dir,"kernels.hepta");const rows=Array.isArray(ledger.whole_original_derivations)?ledger.whole_original_derivations:Object.entries(ledger.whole_original_derivations).map(([new_name,r])=>({new_name,...r}));for(const r of rows){const original=base.functions[r.original_name],actual=changes.functions[r.new_name]||added.functions[r.new_name];requireId(original,r.original_function||r.original);requireId(actual,r.derived);if(edit(original,r.edits)!==actual||edit(actual,r.edits,true)!==original)throw Error("operator inverse "+r.new_name);proofs.push({group:dir,name:r.new_name,original:r.original_name,before:id(original),after:id(actual),whole_inverse:true});}return{changes,added};}
const cmp=operator("rankn_int32_compare_v1"),bit=operator("rankn_int32_bitwise_v1");
stages.compare2444=id(render(assemble(base.functions,cmp.changes,cmp.added)));
stages.bitwise2443=id(render(assemble(base.functions,bit.changes,bit.added)));
const u2465=assemble(direct,cmp.changes,cmp.added);stages.union2465=id(render(u2465));
const u2468=assemble(u2465,bit.changes,bit.added);stages.intermediate2468=id(render(u2468));
const cl=JSON.parse(get("typed_triangle60011_direct_cfg_v1","source-edits.json")),cc=parts("typed_triangle60011_direct_cfg_v1","changes.hepta");
for(const r of cl.complete_function_inverses){requireId(u2468[r.name],r.before);requireId(cc.functions[r.name],r.after);if(edit(u2468[r.name],[r.edit])!==cc.functions[r.name]||edit(cc.functions[r.name],[r.edit],true)!==u2468[r.name])throw Error("CFG inverse");proofs.push({group:"CFG",name:r.name,before:r.before,after:r.after,whole_inverse:true});}
const left=assemble(u2468,cc,empty);stages.final2468=id(render(left));if(stages.final2468.sha256!=="952daf8d87f1dda5dd3ed0e587ab5e94ddc42cd1df3f58122817bea571052236")throw Error("actual2468 hash");
const ml=JSON.parse(get("typed_triangle60011_direct_ieee_v1","source-edits.json")),mc=parts("typed_triangle60011_direct_ieee_v1","changes.hepta"),ma=parts("typed_triangle60011_direct_ieee_v1","kernels.hepta");
for(const r of ml.complete_function_inverses){requireId(direct[r.name],r.before);requireId(mc.functions[r.name],r.after);if(edit(direct[r.name],r.edits)!==mc.functions[r.name]||edit(mc.functions[r.name],r.edits,true)!==direct[r.name])throw Error("math inverse");proofs.push({group:"math",name:r.name,before:r.before,after:r.after,whole_inverse:true});}
const clone=ml.complete_inherited_pass_inverse;if(edit(base.functions[clone.original],clone.edits)!==ma.functions[clone.destination]||edit(ma.functions[clone.destination],clone.edits,true)!==base.functions[clone.original])throw Error("complete IEEE clone");
const mapped=assemble(direct,mc,ma);stages.mapped2462=id(render(mapped));stages.final2462=id(render(assemble(mapped,cc,empty)));
const final=assemble(left,mc,ma),finalRaw=render(final);stages.final2469=id(finalRaw);if(Object.keys(final).length!==2469)throw Error("2469 count");
const donorRaw=load("union2483:source:reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta"),donor=split(donorRaw);
const changed=base.order.filter(n=>base.functions[n]!==final[n]),added=Object.keys(final).filter(n=>!Object.hasOwn(base.functions,n)),dchanged=base.order.filter(n=>base.functions[n]!==donor.functions[n]),dadded=donor.order.filter(n=>!Object.hasOwn(base.functions,n));
if(changed.some(n=>dchanged.includes(n))||added.some(n=>dadded.includes(n)))throw Error("whole symbol overlap");
const merged=assemble(final,{order:dchanged,functions:donor.functions},{order:dadded,functions:donor.functions}),mergedRaw=render(merged);
if(Object.keys(merged).length!==2483)throw Error("2483 count");
const restoredLeft={...merged};for(const n of dchanged)restoredLeft[n]=final[n];for(const n of dadded)delete restoredLeft[n];if(render(restoredLeft)!==finalRaw)throw Error("entire2469 inverse");
const restoredDonor=Object.fromEntries(donor.order.map(n=>[n,base.functions[n]&&changed.includes(n)?base.functions[n]:merged[n]]));if(render(restoredDonor)!==donorRaw)throw Error("entire2454 inverse");
store("union2483:parent2469_raw",finalRaw);store("union2483:final2483_raw",mergedRaw);
store("union2483:JSreconstruction",{stages,complete_function_inverses:proofs,complete12_parent_clone_inverses:true,complete_mapped_pass_inverse:true,old_parent_changed:changed,old_parent_added:added,mode_changed:dchanged,mode_added:dadded,changed_intersection:[],added_intersection:[],final:id(mergedRaw),function_count:Object.keys(merged).length,complete2469_inverse:true,complete2454_inverse:true,Python_executed:false});
return load("union2483:JSreconstruction");