function makeNllUnitComposer(H){
 "use strict";
 const helper="capacity_f32_nll_dimensions_r46_v1",target="classnll3410_forward_reduced";
 let checks=0;
 function need(x,m){checks++;if(!x)throw Error("NLL unit component: "+m);}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const ident=x=>H.identity(x);
 function one(s,a,b){need(a!==b&&a&&s.split(a).length===2&&!s.includes(b),"unique complete replacement");return s.replace(a,b);}
 function calls(s){return [...s.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}/g)].map(m=>m[1]);}
 function parse(s,L){
  const h=/^hia-asm.v1 hepta.hia.program.v8 ([A-Za-z_][A-Za-z0-9_]*)\nexports\(([^)\n]+)\)\n/.exec(s);need(h,"unit header");
  const records=[...s.slice(h[0].length).matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* (?:external\(\)\n|entry\([A-Za-z_][A-Za-z0-9_]*\)\n[\s\S]*?\nend\n)/gm)];
  need(h[0]+records.map(m=>m[0]).join("")===s,"whole unit envelope");
  const defs={},imports={},sigs={},sequence=[],blocks=[];
  for(const m of records){
   need(!Object.hasOwn(sigs,m[1]),"unique signature");sequence.push(m[1]);
   const header=m[0].split("\n")[0],q=/^fn \w+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\)/.exec(header);need(q,"ABI syntax");
   const p=q[1]?q[1].split(","):[],r=q[2]?q[2].split(","):[],e=q[3]?q[3].split(","):[];
   need(p.every(v=>/^[A-Za-z_]\w*:[A-Za-z_]\w*$/.test(v))&&p.length<=L.parameters&&r.length<=L.results&&new Set(e).size===e.length,"ABI limits");
   sigs[m[1]]=[p.map(v=>v.split(":")[1]),r,e.slice().sort()];
   if(header.endsWith("external()"))imports[m[1]]=m[0];else{
    defs[m[1]]=m[0];const b=[...m[0].matchAll(/^block [A-Za-z_]\w*\(([^\n]*)\)$/gm)];
    need(b.length>0&&b.length<=L.blocks_per_function&&b.every(v=>!v[1]||v[1].split(",").length<=L.parameters),"block limits");blocks.push(...b);
    need(calls(m[0]).length===m[0].split(" = call(").length-1,"complete call parsing");
   }
  }
  const exports=h[2].split(",");need(new Set(exports).size===exports.length&&eq(exports.slice().sort(),Object.keys(defs).sort()),"every definition exported");
  for(const body of Object.values(defs))need(calls(body).every(n=>Object.hasOwn(sigs,n)),"all local callees declared");
  const count={functions:Object.keys(defs).length,imports:Object.keys(imports).length,signatures:sequence.length,blocks:blocks.length,instructions:s.split(" = ").length-1,bytes:H.utf8(s).length};
  need(count.bytes<=L.source_bytes&&count.signatures<=L.functions&&count.blocks<=L.blocks&&count.instructions<=L.instructions,"four complete unit capacity gates");
  return {name:h[1],head:h[0],exports,defs,imports,sigs,sequence,count};
 }
 function run(X){
  checks=0;const O=X.originals,V=X.index.variants["nll-forward-dimensions"],L=X.index.limits;
  const names=Object.keys(V.changed);need(names.length===6&&eq(Object.keys(V.added),[helper])&&Object.keys(L).length===14,"fixed original domain");
  const before={scan3920v1_19:X.unit19,alpha_view_partition_r40_v1_extra_1:X.alpha},old={},after={...before},rows=[];
  for(const n of Object.keys(before)){old[n]=parse(before[n],L);need(old[n].name===n,"original owner");}
  need(old.scan3920v1_19.defs.batchnorm_eval===X.bnFunction,"BN before preservation");
  for(const n of names){
   const r=V.changed[n],b=O[r.before.path],a=O[r.after.path],c=O[r.cfg_after.path];
   need(r.owner===(n==="classweight3471_forward_none"?"alpha_view_partition_r40_v1_extra_1":"scan3920v1_19"),"fixed target owner");
   for(const [raw,p]of [[b,r.before],[a,r.after],[c,r.cfg_after]]){const id=ident(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"whole original function");}
   need(old[r.owner].defs[n]===b&&b.split("\n")[0]===a.split("\n")[0]&&b.split("\n")[0]===c.split("\n")[0],"complete current preimage and ABI");
   need(eq(calls(b),calls(c)),"original CFG full call order");
   const proof=X.parseExact(O[r.effect.path]).value,stages=["forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2"];let z=b;
   for(const k of stages){need(proof[k].whole_before===z,"complete CFG before");z=proof[k].whole_after;}need(z===c,"complete CFG final");
   for(const k of stages.slice().reverse()){need(proof[k].whole_after===z,"complete CFG inverse");z=proof[k].whole_before;}need(z===b,"complete CFG original");
   after[r.owner]=one(after[r.owner],b,a);rows.push({name:n,owner:r.owner,before:ident(b),cfg_after:ident(c),after:ident(a),header:b.split("\n")[0],CFG_call_order:calls(b)});
  }
  const hb=O[V.added[helper].function.path],DE=X.parseExact(O[V.dimension_effect.path]).value;
  need(DE.complete_helper===hb&&DE.whole_before===O[V.changed[target].cfg_after.path]&&DE.whole_after===O[V.changed[target].after.path],"complete original dimension proof");
  need(DE.edits.length===10&&DE.new_imports===0&&DE.new_module_edges===0,"original ten region domain");
  let z=DE.whole_before;
  for(const e of DE.edits.slice().sort((a,b)=>b.old_offset-a.old_offset)){
   need(z.slice(e.old_offset,e.old_offset+e.before.length)===e.before&&e.mode===(e.block==="selected"?1:0),"exact region and mode");
   need(eq(calls(e.before),["dptr","r43_local_getw_scan3920v1_19","r43_local_getw_scan3920v1_19","r43_local_getw_scan3920v1_19","r43_local_getw_scan3920v1_19"])&&eq(calls(e.after),[helper]),"ordered five-event extraction");
   z=z.slice(0,e.old_offset)+e.after+z.slice(e.old_offset+e.before.length);
  }
  need(z===DE.whole_after,"ten whole forward");
  for(const e of DE.edits.slice().sort((a,b)=>b.new_offset-a.new_offset)){need(z.slice(e.new_offset,e.new_offset+e.after.length)===e.after,"exact inverse region");z=z.slice(0,e.new_offset)+e.before+z.slice(e.new_offset+e.after.length);}
  need(z===DE.whole_before&&hb===X.dimensionHelper,"ten whole inverse and complete helper");
  const ex="exports("+old.scan3920v1_19.exports.join(",")+")\n",nx="exports("+old.scan3920v1_19.exports.concat(helper).join(",")+")\n";
  need(!X.unit19.includes(helper)&&!X.alpha.includes(helper),"local name absent");
  need(X.parentGraph.unit_order.length===64&&Object.keys(X.parentGraph.nodes).length===8143&&Object.values(X.parentGraph.nodes).every(r=>r[0]!==helper),"global name absent in complete fixed parent symbols");
  after.scan3920v1_19=one(after.scan3920v1_19,ex,nx)+hb;
  const next={},preserved=[];
  for(const n of Object.keys(after)){
   next[n]=parse(after[n],L);need(eq(next[n].imports,old[n].imports),"all imports byte equal");
   need(eq(next[n].exports,n==="scan3920v1_19"?old[n].exports.concat(helper):old[n].exports),"all old exports relative order");
   for(const [f,b]of Object.entries(old[n].defs)){
    need(eq(next[n].sigs[f],old[n].sigs[f]),"all old ABIs");
    if(!names.includes(f)){need(next[n].defs[f]===b,"all other complete definitions");preserved.push({owner:n,name:f,identity:ident(b)});}
   }
  }
  need(preserved.length===125&&next.scan3920v1_19.defs.batchnorm_eval===X.bnFunction,"125 complete non-target functions including BN");
  const inv={...after};need(inv.scan3920v1_19.endsWith(hb),"whole helper append");inv.scan3920v1_19=one(inv.scan3920v1_19.slice(0,-hb.length),nx,ex);
  for(const n of names.slice().reverse()){const r=V.changed[n];inv[r.owner]=one(inv[r.owner],O[r.after.path],O[r.before.path]);}
  need(eq(inv,before),"both whole unit inverses");
  const scope=X.parseExact(O[V.full_scope_bodies.path]).value;need(Object.keys(scope.fixed3e).length===62&&Object.keys(scope.common).length===62,"whole scope two parents");
  const sr=[];for(const [n,r]of Object.entries(scope.fixed3e)){const f=X.scopeFunctions[n];need(f&&f.owner===r.before_owner&&r.before_owner===r.after_owner&&f.raw===r.whole_body,"current62 complete body");sr.push({name:n,owner:f.owner,identity:ident(f.raw)});}
  const caller=X.parseExact(O[V.callers.path]).value.fixed3e,actual={};
  for(const n of names.concat(helper)){
   const found={};
   for(const [owner,u]of Object.entries(next))for(const [f,b]of Object.entries(u.defs)){const count=calls(b).filter(t=>t===n).length;if(count){const sig=u.sigs[f],tuple=a=>"("+a.map(t=>"b'"+t+"'").join(", ")+(a.length===1?",":"")+")";found[owner+"::"+f]={ABI:"("+sig.map(tuple).join(", ")+")",count,whole:{bytes:H.utf8(b).length,sha256:ident(b).sha256}};}}
   need(eq(found,caller.unit_qualified[n]),"exact original unit-qualified caller record "+n);actual[n]=found;
   if(n!==helper){
    const graph=X.parentGraph,seen=[];
    for(const [id,r]of Object.entries(graph.nodes))if(!r[1]&&r[2].some(t=>graph.nodes[t][0]===n)){seen.push(graph.unit_order[Number(id.split(":")[0])]+"::"+r[0]);}
    need(eq([...new Set(seen)].sort(),Object.keys(found).sort()),"all64 current caller domain "+n);
   }
  }
  const delta={};for(const k of ["functions","blocks","instructions","bytes"])delta[k]=Object.keys(before).reduce((s,n)=>s+next[n].count[k]-old[n].count[k],0);
  const ec=us=>Object.values(us).reduce((s,u)=>s+Object.values(u.defs).reduce((q,b)=>q+calls(b).filter(n=>Object.hasOwn(u.imports,n)).length,0),0);delta.external_call_sites=ec(next)-ec(old);
  return {after_units:after,finding:{schema:"heptatorch.nll-forward-dimensions-two-unit-component.v1",status:"PASS_TWO_COMPLETE_UNITS_STATIC_COMPOSITION_ONLY",checks,before_units:Object.fromEntries(Object.entries(before).map(([n,b])=>[n,ident(b)])),after_units:Object.fromEntries(Object.entries(after).map(([n,b])=>[n,ident(b)])),routes:rows,helper:ident(hb),other125_complete_functions:preserved,before_unit_counts:Object.fromEntries(Object.entries(old).map(([n,u])=>[n,u.count])),after_unit_counts:Object.fromEntries(Object.entries(next).map(([n,u])=>[n,u.count])),delta,scope62:sr,callers:actual,all64_parent_symbol_graph_nodes:8143,global_new_name_collision:false,BN_after_preserved:true,all14_limits_unchanged:true,new_SOURCE_identity:null,new_manifest_identity:null,full_SOURCE_rebuilt:false,original_Python_transform_or_verifier_run:false,native_or_Torch_run:false,historical_object_image_gain_transferred:false}};
 }
 return {run,parse};
}