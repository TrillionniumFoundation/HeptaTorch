function preparePublicExpectedOutputs(I,B,H){
 const J=x=>JSON.stringify(x,null,2)+"\n",need=(v,s)=>{if(!v)throw Error("public preparation: "+s);};
 const P={};for(const x of I.inputs){need(!P[x.role]&&typeof B[x.role]==="string","unique complete role");const g=H.identity(B[x.role]);need(["blob_sha","bytes","sha256"].every(k=>g[k]===x[k]),"full role "+x.role);P[x.role]=x;}
 need(P.core_generator.blob_sha==="51ed97f01738798f2fb5a5a961878a0b086e4392"&&P.contract_generator.blob_sha==="dddb849795374cbb5f2e5f796a2f48cd173e1385","two original unchanged generators");
 const files=JSON.parse(B.before_core).complete_files;
 const order=["parent_public","parent_runtime","parent_spec","parent_pending","parent_admit","parent_backend","parent_installer","parent_native_template","new_native","new_source","consumer_map"];
 const inputs=order.map(role=>{let raw,path;if(role==="parent_public"){raw=B.parent_public;path=P.parent_public.path;}else if(role==="new_native"||role==="new_source"){raw=B[role];path=P[role].path;}else if(role==="consumer_map"){raw=B.new_map;path=P.new_map.path;}else{const row=files.find(x=>x.role===role.slice(7));need(!!row,"entire original scalar envelope");raw=row.before.complete_utf8;path=row.before.path;const g=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>g[k]===row.before[k]),"original envelope identity");}return{role,path,...H.identity(raw),complete_utf8:raw};});
 const G=(raw,U)=>U.identity(raw).blob_sha,core=Function("return ("+B.core_generator+")")(),contract=Function("return ("+B.contract_generator+")")();
 const C=core({schema:"heptatorch.mse-scalar-view44.public-core-input.v1",inputs},H,G),cr=J(C);
 const ci={schema:"heptatorch.mse-scalar-view44.public-contract-input.v1",inputs:["parent_public","core_component","checker_component","consumer_map","source_contract"].map(role=>{const raw=role==="core_component"?cr:role==="consumer_map"?B.new_map:role==="source_contract"?B.new_source:B[role],path=role==="core_component"?P.before_core.path:role==="consumer_map"?P.new_map.path:role==="source_contract"?P.new_source.path:P[role].path;return{role,path,...H.identity(raw),complete_utf8:raw};})};
 const R=contract(ci,H,G),expected=C.complete_files.map(x=>({role:x.role,path:x.after.path,...H.identity(x.after.complete_utf8)}));
 expected.push({role:"core_component",path:P.before_core.path,...H.identity(cr)});
 for(const role of ["identity_successor","public_contract"]){const f=R.complete_output_files.find(x=>x.role===role);need(!!f,"complete public output");expected.push({role,path:f.path,...H.identity(f.complete_utf8)});}
 need(expected.length===10&&new Set(expected.map(x=>x.path)).size===10,"ten complete expected outputs");
 return{expected_production:expected,original_core_checks:C.checks,original_contract_checks:R.checks,complete_core_raw:cr,complete_contract_return_raw:J(R),actual_CPython:false,actual_native:false,actual_Torch:false};
}
