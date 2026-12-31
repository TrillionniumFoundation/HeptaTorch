async function freezeModelPartV2(index){
 const plan=load("cpp:hia:v2:transport-plan"),offset=index*plan.part_bytes,freeze=eval(load("cpp:hia:v2:tracked-helper")+"\nfreezeBodyV2Tracked"),decode=eval(load("recovery:helpers")+"\ndecodeBase64"),hashBytes=eval(load("recovery:hash-utf8")+"\nhashesBytes");
 let r=await tools.exec_command({cmd:"python3 /tmp/heptatorch-precision-typemeta-projection-v2/READ_COMPLETE_MODEL_EXTENT.py "+offset+" "+plan.part_bytes,workdir:"/tmp",login:false,yield_time_ms:1000,max_output_tokens:140000}),output=r.output;
 store("cpp:hia:v2:part-local-process:"+index,{session_id:r.session_id||null,exit_code:r.exit_code,output_characters:output.length});
 while(r.session_id){r=await tools.write_stdin({session_id:r.session_id,chars:"",yield_time_ms:1000,max_output_tokens:140000});output+=r.output;}
 if(r.exit_code!==0)throw Error("proof part reader exit "+r.exit_code);
 const d=JSON.parse(output),bytes=decode(d.data_base64),p=hashBytes(bytes);
 if(p.bytes!==d.bytes||p.sha256!==d.sha256||d.offset!==offset||d.whole_bytes!==plan.total||d.whole_sha256!==plan.sha256||d.EOF!==(offset+d.bytes===plan.total))throw Error("complete binary part identity");
 const known=load("cpp:hia:v2:proof-version");if(known&&JSON.stringify(known)!==JSON.stringify(d.physical_before))throw Error("proof physical version changed");store("cpp:hia:v2:proof-version",d.physical_before);
 const target="tools/current_runtime/scalar_result_contract_v1/valid_scalar_frontend_v1/typemeta-default-projection-v2/actual/complete-model-parts/"+String(index).padStart(3,"0")+".json";
 const row=await freeze(output,target);store("blob:"+row.git_blob_sha,null);const final={...row,index,offset,decoded_bytes:d.bytes,decoded_sha256:d.sha256,decoded_git_blob_sha:p.git_blob_sha,EOF:d.EOF};store("cpp:hia:v2:transport-part:"+index,final);return final;
}