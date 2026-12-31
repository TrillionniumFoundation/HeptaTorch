function hashesASCII(s) {
  if ([...s].some(c => c.charCodeAt(0) > 127)) throw new Error("ASCII identity input required");
  const b = Array.from(s,c=>c.charCodeAt(0));
  function words(a) {
    const n=a.length, out=a.slice(); out.push(128);
    while(out.length%64!==56) out.push(0);
    const bits=BigInt(n)*8n;
    for(let i=7;i>=0;i--) out.push(Number((bits>>BigInt(i*8))&255n));
    const w=[]; for(let i=0;i<out.length;i+=4) w.push(((out[i]<<24)|(out[i+1]<<16)|(out[i+2]<<8)|out[i+3])>>>0);
    return w;
  }
  const hex=a=>a.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
  const rol=(x,n)=>(x<<n)|(x>>>(32-n)), ror=(x,n)=>(x>>>n)|(x<<(32-n));
  function sha1(a) {
    const data=words(a),h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16); for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
      let [a,b,c,d,e]=h;
      for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999;}else if(i<40){f=b^c^d;k=0x6ed9eba1;}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}else{f=b^c^d;k=0xca62c1d6;}
        const t=(rol(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rol(b,30);b=a;a=t;
      }
      [a,b,c,d,e].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    } return hex(h);
  }
  function sha256(a) {
    const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
    const data=words(a),h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16);
      for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+w[i-7]+(ror(y,17)^ror(y,19)^(y>>>10)))>>>0;}
      let [a,b,c,d,e,f,g,z]=h;
      for(let i=0;i<64;i++){const t1=(z+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,t2=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))>>>0;z=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}
      [a,b,c,d,e,f,g,z].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    }return hex(h);
  }
  const header=Array.from("blob "+b.length+"\0",c=>c.charCodeAt(0));
  return {bytes:b.length,sha256:sha256(b),sha1:sha1(b),git_blob_sha:sha1(header.concat(b))};
}
function checkSharedStackSourceBoundary(beforeSource,afterSource,inspectorSource,machineSource,builderSource){
"use strict";
const need=(v,m)=>{if(!v)throw new Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const inputs=[
 ["before_unit28",beforeSource,"f8e08036255634c033063abb69e8d981f007fb2b"],
 ["after_unit28",afterSource,"eb5107797b17e0a1dca88ec4f58fe56226a5d22c"],
 ["original_stack_inspector",inspectorSource,"1212da145674c3dd3f2afcd319d02a38b5cf9bc6"],
 ["original_formal_machine64",machineSource,"e6bd553e01f23ba57d699fb210d83f374190ef42"],
 ["actual_original_builder",builderSource,"bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"]
 ].map(([role,raw,git])=>{const h=hashesASCII(raw);need(h.git_blob_sha===git,"whole source identity "+role);return{role,...h};});
function parseUnit(raw){
 const first=/^hia-asm.v1 hepta.hia.program.v8 \w+\nexports\(([^\n]*)\)\n/.exec(raw);need(first,"whole unit envelope");
 let cursor=first[0].length;const order=[],definitions={},imports={},parameters={};
 while(cursor<raw.length){
  const m=/^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(\w+\))\n/.exec(raw.slice(cursor));need(m,"complete declaration at "+cursor);
  const name=m[1];need(!order.includes(name),"unique declaration");order.push(name);parameters[name]=m[2]?m[2].split(",").length:0;
  if(m[5]==="external()"){imports[name]=m[0];cursor+=m[0].length;continue;}
  const end=raw.indexOf("\nend\n",cursor+m[0].length);need(end>=0,"complete definition");definitions[name]=raw.slice(cursor,end+5);cursor=end+5;
 }
 const rows=Object.entries(definitions).map(([name,body])=>{
  const occurrences=[...body.matchAll(/\{"function"\s*:\s*"(\w+)"\}/g)].map(m=>m[1]);
  need(occurrences.length===(body.match(/ = call\(/g)||[]).length,"every exact call recognized");
  need(occurrences.every(n=>order.includes(n)),"every callee declared");
  const blockParameters=[...body.matchAll(/^block \w+\(([^\n]*)\)$/gm)].map(m=>m[1]?m[1].split(",").length:0);
  need(blockParameters.length>0,"all blocks read");
  return{name,ordinal:order.indexOf(name),body_identity:hashesASCII(body),calls:occurrences,unique_callees:[...new Set(occurrences)].sort(),self_calls:occurrences.filter(n=>n===name).length,imported_call_occurrences:occurrences.filter(n=>imports[n]).length,blocks:blockParameters.length,maximum_block_parameters:Math.max(...blockParameters),parameters:parameters[name]};
 });
 return{definitions,imports,order,rows,exports:first[1].split(",")};
}
const A=parseUnit(beforeSource),B=parseUnit(afterSource),helper="adam_scalar65_66_67_shared_ua_entry_v1",publicNames=[65,66,67].map(n=>"adam_scalar"+n+"_ua_entry");
const index=u=>Object.fromEntries(u.rows.map(x=>[x.name,x])),a=index(A),b=index(B);
need(A.rows.length===95&&B.rows.length===96&&A.order.length===256&&B.order.length===256,"whole original and candidate signature populations");
need(B.exports.includes(helper),"helper is a physical export");
for(const n of publicNames)need(b[n].self_calls===0&&eq(b[n].calls,[helper]),"each public wrapper makes exactly one direct helper call");
need(b[helper].self_calls===0&&!b[helper].calls.some(n=>publicNames.includes(n)),"new helper does not self-call or call a wrapper");
const union=[...new Set(publicNames.flatMap(n=>a[n].calls))].sort();
need(eq(union,b[helper].unique_callees),"complete shared static callee set equals all three original sets");
const maximumMultiplicity={};
for(const n of publicNames){
 const counts={};for(const c of a[n].calls)counts[c]=(counts[c]||0)+1;
 for(const [c,k] of Object.entries(counts))maximumMultiplicity[c]=Math.max(maximumMultiplicity[c]||0,k);
}
const actualMultiplicity={};for(const c of b[helper].calls)actualMultiplicity[c]=(actualMultiplicity[c]||0)+1;
const sorted=o=>Object.entries(o).sort((x,y)=>x[0].localeCompare(y[0]));
need(eq(sorted(maximumMultiplicity),sorted(actualMultiplicity)),"all common and mode-specific static call multiplicities");
need(a.so_state_migrate.calls.filter(n=>n==="so_data_base").length===2&&eq(a.so_state_migrate.calls.filter(n=>n!=="so_data_base"),b.so_state_migrate.calls),"only two pure calls removed from migration");
const localEdges=B.rows.map(r=>({name:r.name,local_targets:r.unique_callees.filter(n=>B.definitions[n]),external_targets:r.unique_callees.filter(n=>B.imports[n])}));
const remaining=new Set(B.rows.map(r=>r.name)),topological=[];
while(remaining.size){
 const ready=localEdges.filter(e=>remaining.has(e.name)&&e.local_targets.every(n=>!remaining.has(n))).map(e=>e.name).sort();
 need(ready.length>0,"complete candidate local graph is acyclic including self calls");
 for(const n of ready){remaining.delete(n);topological.push(n);}
}
function matrix(u){
 const map=index(u),width=Math.ceil(u.order.length/8),rows=u.order.map((name,i)=>{
  const targets=map[name]?map[name].unique_callees.filter(n=>n!==name).map(n=>u.order.indexOf(n)).sort((x,y)=>x-y):[];
  const bytes=Array(width).fill(0);for(const j of targets)bytes[Math.floor(j/8)]|=1<<(j%8);
  return{ordinal:i,name,imported:!!u.imports[name],targets,hex:bytes.map(v=>v.toString(16).padStart(2,"0")).join("")};
 });
 return{function_count:u.order.length,row_bytes:width,rows};
}
const beforeMatrix=matrix(A),afterMatrix=matrix(B);
const count=u=>({defined_functions:u.rows.length,imported_functions:Object.keys(u.imports).length,signature_count:u.order.length,call_occurrences:u.rows.reduce((n,r)=>n+r.calls.length,0),imported_call_occurrences:u.rows.reduce((n,r)=>n+r.imported_call_occurrences,0),maximum_parameters:Math.max(...u.rows.map(r=>r.parameters)),maximum_block_parameters:Math.max(...u.rows.map(r=>r.maximum_block_parameters))});
const inspectorObligations=[
 ["complete_source_matrix","assert actual==called,(name,actual,called)"],
 ["frame_prologue","assert code[:4]==bytes.fromhex('55 48 89 e5')"],
 ["every_page_probe","assert 1<=amount<=4096 and code[cursor+7:cursor+11]==bytes.fromhex('48 8b 04 24')"],
 ["decoded_slot_frame","assert frame==declared_frame==(slots+2)*16+576"],
 ["cross_unit_import_resolution","edges[key]=({exports[record['name']]} if record['imported'] else"],
 ["call_frame_weight","weights[key]=0 if record['imported'] else record['decoded_frame']+16"],
 ["all_edges_longest","results[key]=weights[key]+max((results[target] for target in edges[key]),default=0)"],
 ["cycle_refusal","assert len(results)==len(edges),'source call graph cycle'"],
 ["startup_reserve","'required_stack_bytes':maximum+4096"]
];
const machineObligations=[
 ["all_objects_redecoded","view = inspector.inspect(source, obj)"],
 ["whole_source_object_pair",'and view["object_sha256"] == object_row["sha256"]'],
 ["all64_longest","budget = inspector.longest(views)"],
 ["unchanged_path_limit",'stack["maximum_path_bytes"] <= M.LIMITS["stack_path_bytes"]'],
 ["unchanged_total_stack",'stack["required_stack_bytes"] <= M.LIMITS["stack_bytes"]'],
 ["original_stack_report_match",'need(stack == J["stack"]'],
 ["actual_image_startup","startup = H.fresh_image_stack(read, Q, image, stack["],
 ["all65_link_payload",'link = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"']
];
for(const [name,fragment] of inspectorObligations)need(inspectorSource.includes(fragment),"original inspector obligation "+name);
for(const [name,fragment] of machineObligations)need(machineSource.includes(fragment),"original formal reader obligation "+name);
need(builderSource.includes('"stack_path_bytes": 8384512')&&builderSource.includes('"stack_bytes": 8388608, "stack_reserve_bytes": 4096'),"unchanged original stack limits");
const originalCounts=count(A),candidateCounts=count(B);
need(candidateCounts.maximum_parameters<=16&&candidateCounts.maximum_block_parameters<=16,"original parameter caps");
return{schema:"heptatorch.adam-shared.independent-stack-source-boundary.v1",status:"PASS_SOURCE_BOUNDARY_ONLY",inputs,original_unit_counts:originalCounts,candidate_unit_counts:candidateCounts,unit_imported_call_occurrence_delta:candidateCounts.imported_call_occurrences-originalCounts.imported_call_occurrences,public_before:publicNames.map(n=>a[n]),public_after:publicNames.map(n=>b[n]),shared:b[helper],all_static_mode_callees:union,local_edges:localEdges,complete_local_topological_order:topological,complete_before_source_call_matrix:beforeMatrix,complete_after_source_call_matrix:afterMatrix,original_inspector_obligations:inspectorObligations,original_formal_machine_obligations:machineObligations,required_machine_relation:{fixed_frame:"F(f) = 16 * (observed_slots(f) + 2) + 576",non_import_path_weight:"W(f) = F(f) + 16 = 16 * observed_slots(f) + 624",new_public_path:"P(wrapper_m) = W(wrapper_m) + W(shared) + max(P(c) for c in union of all three original static callee sets)",helper_root_path:"P(shared) = W(shared) + max(P(c) for c in the same union)",mode_pruning_permitted:false,imports:"Zero-weight aliases resolve to the unique actual defining function across all 64 objects.",maximum_path_bytes_limit:8384512,startup_reserve_bytes:4096,required_stack_bytes_limit:8388608},limits:{machine_frames_or_slots_observed:false,actual_new_call_matrix_read:false,new_stack_numeric_bound:false,original_formal_controller_envelope_valid_for_new_profile:false,whole_runtime_global_graph_read:false,native_executed:false,qualification_changed:false},next_actual_admission:"The final same-source fresh65 and original full machine64 must decode the exact new object frames and matrices, include both new call frames, reject cycles, reconstruct all64 longest paths, and bind the resulting required stack to the actual new image startup."};
}
if(typeof module!=="undefined")module.exports={hashesASCII,checkSharedStackSourceBoundary};
