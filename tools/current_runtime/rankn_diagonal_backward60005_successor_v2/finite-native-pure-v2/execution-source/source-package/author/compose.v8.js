function composeSuccessor(parent,deps){
 const NS="rankn_diagonal_backward60005_",PNS="rankn_slice_backward60004_";
 const split=s=>{const starts=[...s.matchAll(/^fn ([A-Za-z0-9_]+)\(/gm)];if(!starts.length)throw Error("no functions");const bodies={};for(let i=0;i<starts.length;i++){if(bodies[starts[i][1]])throw Error("duplicate");bodies[starts[i][1]]=s.slice(starts[i].index,i+1<starts.length?starts[i+1].index:s.length);}return {header:s.slice(0,starts[0].index),order:starts.map(m=>m[1]),bodies};};
 const p=split(parent);if(p.order.length!==2364||parent.includes("60005")||parent.includes(NS))throw Error("parent/opcode collision");
 const authored={...deps.geometry1(deps.writer),...deps.geometry2(deps.writer),...deps.compute(deps.writer),...deps.allocation(deps.writer)};
 for(const tail of ["wire_count","copy_shape","emit_response"]){authored[NS+tail]=p.bodies[PNS+tail].split(PNS).join(NS);if(tail==="emit_response"){if(authored[NS+tail].split('{"value":60004}').length!==2)throw Error("response opcode");authored[NS+tail]=authored[NS+tail].replace('{"value":60004}','{"value":60005}');}}
 let command=p.bodies[PNS+"command"].split(PNS).join(NS);
 const a='  v32:bool = bool.and(v26,v31)\n',b='  v71:bool = bool.and(v26,v31)\n  v72:bool = compare.eq(v15,v29)\n  v32:bool = bool.and(v71,v72)\n';
 if(command.split(a).length!==2)throw Error("reserved wire word exact gate");
 command=command.replace(a,b);authored[NS+"command"]=command;
 let router=p.bodies.command.split(PNS).join(NS);
 if(router.split('{"value":60004}').length!==2)throw Error("router opcode");
 router=router.replace('{"value":60004}','{"value":60005}');authored.command=router;
 if(Object.keys(authored).length!==15)throw Error("15 authored bodies");
 const previous=p.bodies.command.replace(/^fn command\(/,"fn "+NS+"previous_command(");
 const additions=Object.entries(authored).filter(([n])=>n!=="command");
 const candidate=p.header+p.order.map(n=>n==="command"?router:p.bodies[n]).join("")+additions.map(([,b])=>b).join("")+previous;
 const c=split(candidate);if(c.order.length!==2379)throw Error("new function count");
 let unchanged=0;for(const n of p.order){if(n!=="command"){if(c.bodies[n]!==p.bodies[n])throw Error("parent modified:"+n);unchanged++;}}
 const restored=p.header+p.order.map(n=>n==="command"?c.bodies[NS+"previous_command"].replace(/^fn rankn_diagonal_backward60005_previous_command\(/,"fn command("):c.bodies[n]).join("");
 if(restored!==parent||unchanged!==2363)throw Error("whole inverse");
 return {candidate,authored,previous,order:c.order,inverse:{schema:"heptatorch.diagonal60005.successor-parent-inverse.v1",parent_functions:2364,candidate_functions:2379,unchanged_noncommand_bodies:2363,parent_command:p.bodies.command,candidate_command:router,renamed_previous_command:previous,added_names:[...additions.map(([n])=>n),NS+"previous_command"],restored_parent_exact:true,prior_local2379_identity_inherited:false,prior_local2379_source_evidence_inherited:false}};
}
