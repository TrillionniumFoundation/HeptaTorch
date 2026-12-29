function reviewHighRankMutation(specs,makeEvaluator,pin){
 const need=(v,m)=>{if(!v)throw Error(m);}, E=makeEvaluator({});
 const P=specs.map(s=>({name:s.function,old:E.parse(s.before.text),now:E.parse(s.after.text)}));
 const whole=[];
 for(const s of specs){
  for(const side of ["before","after"]){const p=pin(s[side].text);need(p.bytes===s[side].bytes&&p.sha256===s[side].sha256,"whole identity "+s.function);}
  let raw=s.before.text;const steps=[];
  for(const e of s.edits){need(raw.split(e.before).length===2,"unique before");const offset=raw.indexOf(e.before);raw=raw.slice(0,offset)+e.after+raw.slice(offset+e.before.length);steps.push({offset,before:pin(e.before),after:pin(e.after),intermediate:pin(raw)});}
  need(raw===s.after.text,"whole forward");for(const e of [...s.edits].reverse()){need(raw.split(e.after).length===2,"unique after");raw=raw.replace(e.after,e.before);}need(raw===s.before.text,"whole reverse");
  const calls=t=>t.split("\n").filter(x=>/^  \w+:\w+ = call\(/.test(x));
  const blocks=t=>t.match(/^block /gm)||[], assignments=t=>t.match(/^  \w+:\w+ = /gm)||[];
  need(JSON.stringify(calls(s.before.text))===JSON.stringify(calls(s.after.text)),"all complete call statements identical");
  need(s.before.text.split("\n")[0]===s.after.text.split("\n")[0],"signature/ABI/effects identical");
  const delta={assignments:assignments(s.after.text).length-assignments(s.before.text).length,blocks:blocks(s.after.text).length-blocks(s.before.text).length};
  need(delta.assignments===s.assignments_delta&&delta.blocks===s.blocks_delta,"declared delta");
  const changed=new Set(),beforeBlocks={},afterBlocks={};
  function bodies(text){const lines=text.split("\n"),out={};let name=null;for(const line of lines){const m=/^block ([A-Za-z0-9_]+)\(/.exec(line);if(m){name=m[1];out[name]=[];}if(name)out[name].push(line);}return Object.fromEntries(Object.entries(out).map(([k,a])=>[k,a.join("\n")]));}
  const oldB=bodies(s.before.text),newB=bodies(s.after.text);need(JSON.stringify(Object.keys(oldB))===JSON.stringify(Object.keys(newB)),"all block labels/order unchanged");
  for(const n of Object.keys(oldB))if(oldB[n]!==newB[n])changed.add(n);
  whole.push({function:s.function,before:{bytes:s.before.bytes,sha256:s.before.sha256},after:{bytes:s.after.bytes,sha256:s.after.sha256},complete_forward:true,complete_reverse:true,signature_abi_effects_identical:true,call_occurrences:calls(s.before.text).length,all_call_statements_identical:true,steps,delta,changed_blocks:[...changed],unchanged_blocks:Object.keys(oldB).filter(n=>!changed.has(n))});
 }
 function slice(block,outputs,boundary){
  const by=new Map(block.instructions.map(x=>[x.name,x])),needed=new Set(),active=new Set();
  function visit(n){if(boundary.includes(n)||needed.has(n))return;need(!active.has(n),"acyclic scalar slice");const x=by.get(n);need(x&&x.op!=="call","no call in scalar dependency "+n);active.add(n);for(const a of x.args)visit(a);active.delete(n);needed.add(n);}
  outputs.forEach(visit);return block.instructions.filter(x=>needed.has(x.name));
 }
 const F=P[0],A=P[1],N=P[2],S={};
 function add(key,parsed,block,outputs,boundary){S[key]={block,outputs,boundary,instructions:slice(parsed.blocks[block],outputs,boundary)};}
 for(const [label,f] of [["old",F.old],["new",F.now]])add("fill_"+label,f,"cast_scope",["cc_selected"],["cc_rank","cc_dtype","cc_req","cc_kind","cc_view"]);
 add("audit_domain",A.now,"high_scope",["h_domain"],["hr","hd"]);
 add("audit_untracked",A.now,"high_state",["hs_untracked_leaf"],["hsq","hsk","hsv"]);
 for(const [label,f] of [["old",A.old],["new",A.now]])add("audit_"+label,f,"high_tracked",["ht_selected","ht_expected"],["htd","htq","htk","htv"]);
 for(const [label,f] of [["old",N.old],["new",N.now]])add("nograd_"+label,f,"high_half_fill_select",["hf_selected","hf_cast"],["hfr","hfd","hfq","hfk","hfv"]);
 add("fill_start",F.now,"start",["accepted","old_route"],["admitted"]);
 add("fill_mode",F.now,"cast_mode",["cm_disabled"],["cm_mode"]);
 add("fill_live",F.now,"cast_live",["cv_present"],["cv_live"]);
 add("fill_graph",F.now,"cast_graph",["cg_valid"],["cg_graph"]);
 add("fill_owner",F.now,"cast_owner",["co_valid"],["co_status"]);
 add("fill_clean",F.now,"cast_clean",["cz_clean"],["cz_status"]);
 add("fill_version",F.now,"version",["version_good"],["possible"]);
 add("fill_address",F.now,"checked_address",["address_good"],["address"]);
 add("fill_width",F.now,"dtype",["narrow_high","lane_width"],["dtype_code","dr","di"]);
 add("audit_live",A.now,"start",["live"],["valid"]);
 add("audit_graph",A.now,"graph",["accepted"],["complete","expected"]);
 add("nograd_mode",N.now,"start",["disabled"],["no_grad"]);
 add("nograd_live",N.now,"live",["present"],["valid"]);
 add("nograd_graph",N.now,"high_half_fill_graph",["hfg_expected","hfg_valid"],["hfg_complete","hfg_cast"]);
 add("nograd_owner",N.now,"r41_audit",["r41_clean"],["r41_status"]);
 add("nograd_clean",N.now,"clean",["accepted"],["state_status"]);
 function calc(key,env){const e={...env},s=S[key];for(const x of s.instructions)E.instruction(x,e,0);return s.outputs.map(n=>e[n]);}
 const max=(1n<<64n)-1n,types=[...Array.from({length:18},(_,i)=>BigInt(i)),max],ranks=[0n,1n,4n,5n,6n,63n,64n,65n,max],qs=[0n,1n,2n,max],kinds=[0n,1n,3n,7n,43n,44n,64162n,max],flags=[0n,1n,2n,max];
 const table=[],changes=[],counts={rows:0,fill_before:0,fill_after:0,fill_added:0,audit_before:0,audit_after:0,audit_added:0,nograd_before:0,nograd_after:0,nograd_added:0,old_admission_removed:0};
 for(const d of types)for(const rank of ranks)for(const q of qs)for(const k of kinds)for(const v of flags){
  const oldF=calc("fill_old",{cc_dtype:d,cc_rank:rank,cc_req:q,cc_kind:k,cc_view:v})[0],newF=calc("fill_new",{cc_dtype:d,cc_rank:rank,cc_req:q,cc_kind:k,cc_view:v})[0];
  const hi=rank>4n&&rank<=64n,low=rank<=4n,tracked=q===1n,plain=v===0n,half=d===5n||d===6n;
  const wantOldF=(d===7n||d===8n)&&low&&tracked&&k===64162n&&plain;
  const wantNewF=(d===7n||d===8n)&&tracked&&plain&&((low&&k===64162n)||(hi&&k===43n));
  need(oldF===wantOldF&&newF===wantNewF,"fill exact finite domain");
  const domain=calc("audit_domain",{hr:rank,hd:d})[0],untracked=calc("audit_untracked",{hsq:q,hsk:k,hsv:v})[0];
  const rawA0=calc("audit_old",{htd:d,htq:q,htk:k,htv:v}),rawA1=calc("audit_new",{htd:d,htq:q,htk:k,htv:v});
  const oldA=domain&&!untracked&&rawA0[0],newA=domain&&!untracked&&rawA1[0],typeA=(d>=5n&&d<=8n)||(d>=13n&&d<=17n);
  const halfGeometry=half&&((k===0n&&v===0n)||(k===44n&&v===1n)),castGeometry=k===43n&&plain;
  const wantOldA=hi&&typeA&&tracked&&(halfGeometry||castGeometry),wantNewA=wantOldA||(hi&&d===13n&&tracked&&k===0n&&plain);
  need(domain===(hi&&typeA)&&untracked===(q===0n&&k===0n&&plain),"unchanged earlier audit predicates");
  need(oldA===wantOldA&&newA===wantNewA,"audit exact finite domain");
  need(rawA0[1]===(k===43n?2n:1n)&&rawA1[1]===rawA0[1],"audit graph expectation");
  const rawN0=calc("nograd_old",{hfr:rank,hfd:d,hfq:q,hfk:k,hfv:v}),rawN1=calc("nograd_new",{hfr:rank,hfd:d,hfq:q,hfk:k,hfv:v});
  const oldN=rawN0[0],newN=rawN1[0],typedN=half||d===13n;
  const wantOldN=hi&&tracked&&plain&&((half&&k===0n)||(typedN&&k===43n)),wantNewN=hi&&tracked&&plain&&typedN&&(k===0n||k===43n);
  need(oldN===wantOldN&&newN===wantNewN,"nograd exact finite domain");need(rawN0[1]===(k===43n)&&rawN1[1]===rawN0[1],"nograd cast marker unchanged");
  const vals=[oldF,newF,oldA,newA,oldN,newN];need(!(oldF&&!newF)&&!(oldA&&!newA)&&!(oldN&&!newN),"zero old selector regression");
  counts.rows++;counts.fill_before+=Number(oldF);counts.fill_after+=Number(newF);counts.fill_added+=Number(newF&&!oldF);counts.audit_before+=Number(oldA);counts.audit_after+=Number(newA);counts.audit_added+=Number(newA&&!oldA);counts.nograd_before+=Number(oldN);counts.nograd_after+=Number(newN);counts.nograd_added+=Number(newN&&!oldN);
  const row=[String(d),String(rank),String(q),String(k),String(v),...vals,oldA?String(rawA0[1]):null,newA?String(rawA1[1]):null];
  table.push(row);if(oldF!==newF||oldA!==newA||oldN!==newN)changes.push(row);
 }
 const modes=[0n,1n,2n,max],lives=[0n,1n,2n,max],graphs=[0n,1n,2n,3n,max],audits=[0n,1n,5n,7n,9n,max],statuses=[0n,1n,7n,max],gateTable=[];
 for(const mode of modes)for(const live of lives)for(const graph of graphs)for(const owner of audits)for(const status of statuses){
  const f=calc("fill_mode",{cm_mode:mode})[0]&&calc("fill_live",{cv_live:live})[0]&&calc("fill_graph",{cg_graph:graph})[0]&&calc("fill_owner",{co_status:owner})[0]&&calc("fill_clean",{cz_status:status})[0];
  const n=calc("nograd_mode",{no_grad:mode})[0]&&calc("nograd_live",{valid:live})[0]&&calc("nograd_graph",{hfg_complete:graph,hfg_cast:false})[1]&&calc("nograd_owner",{r41_status:owner})[0]&&calc("nograd_clean",{state_status:status})[0]===1n;
  need(f===(mode===1n&&live===1n&&graph===2n&&owner===0n&&status===0n),"fill unchanged gate conjunction");
  need(n===(mode===1n&&live!==0n&&graph===1n&&owner===0n&&status===0n),"nograd unchanged gate conjunction");
  gateTable.push([String(mode),String(live),String(graph),String(owner),String(status),f,n]);
 }
 const simple=[];
 for(const x of [0n,1n,2n,7n,max]){
  const start=calc("fill_start",{admitted:x}),ver=calc("fill_version",{possible:x})[0],addr=calc("fill_address",{address:x})[0];
  need(start[0]===(x===1n)&&start[1]===false&&ver===(x===1n)&&addr===(x!==0n),"unchanged start/version/address gates");
  simple.push({value:String(x),old_start_route:start[0],old_route_marker:start[1],version_accepted:ver,address_nonzero:addr});
 }
 const auditGraph=[];
 for(const live of lives)for(const graph of graphs)for(const expected of [1n,2n]){
  const a=calc("audit_live",{valid:live})[0]&&calc("audit_graph",{complete:graph,expected})[0]===1n;
  need(a===(live===1n&&graph===expected),"audit exact graph marker");
  auditGraph.push([String(live),String(graph),String(expected),a]);
 }
 const widths=[];
 for(const d of [7n,8n])for(const real of [0n,4294967295n,4294967296n,max])for(const imag of [0n,4294967295n,4294967296n,max]){
  const a=calc("fill_width",{dtype_code:d,dr:real,di:imag});
  need(a[0]===(d===7n&&(real>4294967295n||imag>4294967295n))&&a[1]===(d===7n?4n:8n),"preserved lane-format width checks");
  widths.push([String(d),String(real),String(imag),a[0],String(a[1])]);
 }
 const domains={dtypes:types.map(String),ranks:ranks.map(String),requires:qs.map(String),kinds:kinds.map(String),view_flags:flags.map(String),no_grad:modes.map(String),live_returns:lives.map(String),graph_returns:graphs.map(String),owner_returns:audits.map(String),state_status:statuses.map(String)};
 const tables={selector:table,new_selections:changes,gate_conjunctions:gateTable,graph_markers:auditGraph,lane_format:widths};
 return{schema:"r47.highrank-mutation.static-scalar-review.v1",status:"PASS_COMPLETE_INVERSES_AND_FINITE_SCALAR_DOMAINS",whole,counts,domains,gate_rows:gateTable.length,fill_gate_positive:gateTable.filter(x=>x[5]).length,nograd_gate_positive:gateTable.filter(x=>x[6]).length,graph_marker_rows:auditGraph.length,lane_format_rows:widths.length,simple_guards:simple,slices:JSON.parse(JSON.stringify(S,(_,v)=>typeof v==="bigint"?String(v):v)),tables,table_pins:Object.fromEntries(Object.entries(tables).map(([k,v])=>[k,pin(JSON.stringify(v)+"\n")])),scope:{whole_functions_read:true,scalar_expressions_executed:true,callable_graphs_executed:false,owner_executed:false,address_helpers_executed:false,raw_memory_fixtures:false,host_processes:false,whole_function_execution:false,native:false},qualifications:{SOURCE:null,cold:null,native:null,Owner:null,whole_graph:null}};
}