(function(U,files,descriptors){
 const need=(v,m)=>{if(!v)throw Error(m)},alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function base64(a){let s="";for(let i=0;i<a.length;i+=3){const n=(a[i]<<16)|((a[i+1]||0)<<8)|(a[i+2]||0);s+=alphabet[(n>>>18)&63]+alphabet[(n>>>12)&63]+(i+1<a.length?alphabet[(n>>>6)&63]:"=")+(i+2<a.length?alphabet[n&63]:"=");}return s;}
 need(descriptors.length===4&&new Set(descriptors.map(r=>r.kind)).size===4,"four distinct frozen C bodies");
 const plan=[];
 for(const row of descriptors){
  const text=files[row.kind],pin=U.pin(text);need(U.canon(pin)===U.canon({bytes:row.bytes,sha256:row.sha256,git_blob_sha1:row.git_blob_sha1})&&row.expected_version==="absent"&&row.mode===384&&row.nlink===1,"whole exact absent C "+row.kind);
  const raw=U.utf8(text),base={host:"ai395",path:row.path,upload_id:"scope1565-source-v2-"+row.kind+"-"+row.sha256.slice(0,32),size:row.bytes,sha256:row.sha256,expected_version:"absent"};
  const chunks=[];
  for(let offset=0;offset<raw.length;offset+=65536){
   const part=raw.slice(offset,Math.min(offset+65536,raw.length));
   chunks.push({chunk_bytes:part.length,chunk_sha256:U.sha256(part),request:{...base,action:"chunk",offset,data_base64:base64(part)}});
  }
  plan.push({kind:row.kind,expected_identity:row,chunks,commit:{...base,action:"commit"},independent_info:{host:"ai395",path:row.path},readback:{tool:"binary_read",first_request:{host:"ai395",path:row.path,offset:0,limit:65536},subsequent_expected_version:"exact independent positive file_info version",whole_bytes:row.bytes,whole_sha256:row.sha256,whole_git_blob_sha1:row.git_blob_sha1},required_mode:384,required_nlink:1});
 }
 return {schema:"scope.overlap1565.four-C-exact-materialization-plan.v2",plan,dispatch:false,write_count:0,commit_count:0,mode_is_independent_acceptance_requirement_not_unsupported_tool_parameter:true};
})