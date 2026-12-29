function replayOriginal374ReportReview(A,B,E){
 const h=eval("("+A.normalize_mcp+")"),m=JSON.parse(A.original_mcp),parsed={};
 for(const[k,r]of Object.entries(m.original_mcp_texts)){if(B.pin(r.text).bytes!==r.bytes||B.pin(r.text).sha256!==r.sha256)throw Error("original MCP text changed");parsed[k]=h(JSON.parse(r.text));}
 const a=eval("("+A.verify_inputs+")")(A.raw,A.index,B,E),b=eval("("+A.verify_records+")")(A.raw,A.index,parsed,B,E,eval("("+A.verify_observation+")"),A.case_source_path);
 if(E(a)!==E(A.expected_inputs)||E(b)!==E(A.expected_records))throw Error("entire independently derived report differs");
 return{schema:"r54.c8fd.original374.independent-report-replay.v1",status:"PASS_COMPLETE_INPUTS_AND_ALL374_RECORDED_EXPECTATIONS",inputs:B.pin(E(a)),records:B.pin(E(b)),total:374,clean:374,frames:30520,original14_unchanged:true,original187_per_role_unchanged:true,full_module_contract_qualified:false,full_pytorch_rewrite_complete:false,new_native_executed:false,raw_wire_read_here:false};
}
