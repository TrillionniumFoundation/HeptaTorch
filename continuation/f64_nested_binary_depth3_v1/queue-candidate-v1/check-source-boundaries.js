function checkDepth3Boundaries(I,B,H) {
  const need=(ok,s)=>{if(!ok)throw Error(s);},pinId=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function read(p){const raw=B[p.blob_sha];need(typeof raw==="string"&&same(H.identity(raw),pinId(p)),"fixed whole input");return raw;}
  function parse(raw){const f={},e={},r=/^fn ([A-Za-z_]\w*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) (external\(\)|entry\([^)]+\))\n/gm;let m;while((m=r.exec(raw))){need(!(m[1]in f)&&!(m[1]in e),"unique declaration");if(m[2]==="external()")e[m[1]]=m[0];else{const end=raw.indexOf("\nend\n",r.lastIndex);need(end>=0,"full definition");f[m[1]]=raw.slice(m.index,end+5);r.lastIndex=end+5;}}const x=/^exports\(([^\n]*)\)$/m.exec(raw);need(!!x,"exports");return{f,e,exports:x[1].split(",")};}
  const old=Object.fromEntries(I.parent_units.map(r=>[r.name,read(r.pin)])),cur=Object.fromEntries(I.candidate_units.map(r=>[r.name,read(r.pin)])),base=Object.fromEntries(Object.entries(old).map(([n,r])=>[n,parse(r)]));
  const a="main_callforward_3908_v1_48",b="main_callforward_3908_v1_49",c="main_callforward_3908_v1_52",v="f64binaryad_node_valid",o="f64nestedsub_operand_v1",f="f64binaryad_depth2_node_valid_v1",n="f64binaryad_depth2_operand_v1",flat="f64binaryad_flat_node_valid_v1";
  const frozen=base[a].f[v].replace("fn "+v+"(","fn "+f+"("),operand=base[a].f[o].replace("fn "+o+"(","fn "+n+"(").replace('{"function":"'+flat+'"}','{"function":"'+f+'"}');
  function changed(body){return body.split('{"function":"'+o+'"}').join('{"function":"'+n+'"}');}
  function validate(raws){
    const x=Object.fromEntries(Object.entries(raws).map(([k,r])=>[k,parse(r)]));
    need(raws[b]===old[b],"whole original queue/Saved/preflight/backward unchanged");
    need(x[a].f[f]===frozen,"frozen depth2 body name-only copy");
    need(x[a].f[n]===operand,"exact old leaf/view union with frozen depth2");
    need(x[a].f[v]===changed(base[a].f[v]),"all validator guards preserved except two parent targets");
    need(x[c].f.binary===changed(base[c].f.binary),"all forward guards/numerics preserved except two parent targets");
    for(const u of [a,c]){const added=u===a?[f,n]:[];need(same(Object.keys(x[u].f).sort(),Object.keys(base[u].f).concat(added).sort()),"exact functions");need(same(x[u].exports,base[u].exports.concat(added)),"exact exports");for(const [k,body]of Object.entries(base[u].f))if(k!==v&&k!=="binary")need(x[u].f[k]===body,"unchanged complete body "+k);}
    need(same(x[a].e,base[a].e),"original unit48 imports");
    const ex={};for(const k of Object.keys(base[c].e).filter(k=>k!==o).concat([n]).sort())ex[k]=k===n?operand.slice(0,operand.indexOf("\n")+1).replace(/entry\([^)]+\)/,"external()"):base[c].e[k];need(same(x[c].e,ex),"sorted complete unit52 imports and ABI");
    const calls=(body,target)=>body.split('{"function":"'+target+'"}').length-1;
    need(calls(base[a].f[v],o)===2&&calls(x[a].f[v],n)===2&&calls(x[c].f.binary,n)===2,"four exact parent sites");
    need(calls(frozen,o)===2&&calls(frozen,n)===0&&calls(frozen,v)===0,"frozen layer cannot enter enlarged layer");
    return{complete_preserved_predicates:true,source_derived_layers:{leaf_or_original_view_clone:0,flat_binary:1,old_operand:1,frozen_depth2:2,new_operand:2,current_binary_result:3},forward_parent_depth_max:2,result_binary_depth_max:3,depth4_requires_a_parent_outside_frozen_domain:true};
  }
  const positive=validate(cur),current=Object.fromEntries(Object.entries(cur).map(([k,r])=>[k,parse(r)])),cases=[];
  function negative(u,fn,from,to,label){const body=current[u].f[fn],at=body.indexOf(from);need(at>=0&&body.indexOf(from,at+1)<0,"unique negative literal "+label);const next=body.slice(0,at)+to+body.slice(at+from.length),raws={...cur};raws[u]=raws[u].replace(body,next);const recomputed=H.identity(raws[u]);let error=null;try{validate(raws);}catch(e){error=e.message;}need(error!==null,"negative rejected "+label);cases.push({name:label,unit:u,function:fn,edit:{offset_in_function:at,before:from,after:to},complete_rehashed_unit_identity:recomputed,rejected:true,error});}
  negative(a,f,'call(lt_s,lt_left) {"function":"'+o+'"}','call(lt_s,lt_left) {"function":"'+n+'"}',"recursive frozen parent");
  negative(a,n,'{"function":"'+f+'"}','{"function":"'+v+'"}',"unbounded new operand");
  negative(a,v,'cap:u64 = const() {"value":65535}','cap:u64 = const() {"value":65536}',"root id increased");
  negative(a,v,'v248:bool = compare.lt(v200,fields_node)','v248:bool = compare.le(v200,fields_node)',"parent equals child");
  negative(a,v,'v232:u64 = const() {"value":256}','v232:u64 = const() {"value":257}',"numel cap increased");
  negative(a,v,'both:bool = bool.and(lt,rt)','both:bool = bool.or(lt,rt)',"both-tracked weakened");
  negative(c,"binary",'v46:bool = compare.eq(v44,v45)','v46:bool = compare.ne(v44,v45)',"same-shape weakened");
  negative(b,"mse_f64_v1_backward",'branch v41 seed_make','branch v41 zero() seed_make',"mark-before-seed changed");
  negative(b,"mse_f64_v1_check",'v19:u64 = const() {"value":1}','v19:u64 = const() {"value":2}',"retained flag weakened");
  negative(a,flat,'v232:u64 = const() {"value":256}','v232:u64 = const() {"value":257}',"old flat domain changed");
  function moduleNegative(u,from,to,label){need(cur[u].includes(from),"actual module literal");const raws={...cur};raws[u]=raws[u].replace(from,to);const recomputed=H.identity(raws[u]);let error=null;try{validate(raws);}catch(e){error=e.message;}need(error!==null,"module negative rejects");cases.push({name:label,unit:u,edit:{before:from,after:to},complete_rehashed_unit_identity:recomputed,rejected:true,error});}
  const declaration=current[c].e[n];moduleNegative(c,declaration,declaration.replace("s:mutbuf","s:u64"),"new helper ABI changed");moduleNegative(a,","+f+","+n+")\n",","+f+")\n","new helper export omitted");
  return{schema:"heptatorch.f64.nested-binary-depth3.independent-source-boundary-controls.v1",positive,complete_negative_cases:cases,negative_cases:cases.length,total_cases:1+cases.length,actual_hosted_JS:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,complete_negative_candidates_rehashed:true,no_HIA_memory_or_numeric_execution:true,scope:"Exact complete source relationships establish a finite three-binary-layer domain. These tests reject altered source boundaries and do not claim actual native depth3 success or depth4 refusal."};
}
