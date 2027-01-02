(function checkOriginalIntervalDecoder(C,K,to64,indexRaw,indexPin,raw0,row0,raw479,row479,raw542,row542) {
 const checks=[]; const need=(x,m)=>{if(!x)throw Error(m)};
 const rePin=(raw,row)=>{const p=C.pin(C.bytes(raw));return {...row,sha:p.git_blob_sha,bytes:p.bytes,sha256:p.sha256}};
 const reject=(label,fn)=>{let message=null;try{fn()}catch(e){message=String(e.message||e)}need(message!==null,"accepted mutant: "+label);checks.push({label,rejected:true,message})};
 K.validateIndex(indexRaw,indexPin,C);
 for(const [r,row,i] of [[raw0,row0,0],[raw479,row479,479],[raw542,row542,542]]){const d=K.decodePart(r,row,i,C,to64);need(d.bytes.length===row.chunk.bytes,"positive length");checks.push({label:"actual fixed interval "+i,passed:true,bytes:d.bytes.length});}
 const change=(raw,row,i,label,f)=>{const x=JSON.parse(raw);f(x);const r=JSON.stringify(x);reject(label,()=>K.decodePart(r,rePin(r,row),i,C,to64))};
 change(raw0,row0,0,"same-size changed decoded bytes",x=>{x.data_base64=(x.data_base64[0]==="A"?"B":"A")+x.data_base64.slice(1)});
 change(raw0,row0,0,"part identity changes",x=>x.artifact_id++);
 change(raw0,row0,0,"early EOF",x=>x.EOF=true);
 change(raw0,row0,0,"Boolean role is not integer zero",x=>x.part_index=false);
 change(raw0,row0,0,"first physical mtime changes",x=>x.source_physical.st_mtime_ns="1798873568219860057");
 change(raw0,row0,0,"noncanonical base64",x=>x.data_base64+="\n");
 change(raw479,row479,479,"H entity version changes",x=>x.source_immutable_version+="0");
 change(raw479,row479,479,"H page omitted",x=>x.original_h_binary_read_responses.pop());
 change(raw479,row479,479,"H raw response content changed",x=>x.original_h_binary_read_responses[0]+="\n");
 const pageChange=(label,f)=>change(raw479,row479,479,label,x=>{const z=JSON.parse(x.original_h_binary_read_responses[0]);f(z);const rr=JSON.stringify(z);x.original_h_binary_read_responses[0]=rr;x.pages[0].raw=C.pin(C.bytes(rr))});
 pageChange("H offset changes",z=>z.offset++);
 pageChange("H next_offset changes",z=>z.next_offset++);
 pageChange("H source path changes",z=>z.path+=".other");
 pageChange("H premature EOF",z=>z.eof=true);
 pageChange("H file size changes",z=>z.size++);
 change(raw542,row542,542,"last original EOF false",x=>x.EOF=false);
 reject("out-of-order source row",()=>K.decodePart(raw0,row0,1,C,to64));
 const indexChange=(label,f)=>{const x=JSON.parse(indexRaw);f(x);const r=JSON.stringify(x);const p=C.pin(C.bytes(r));reject(label,()=>K.validateIndex(r,{sha:p.git_blob_sha,bytes:p.bytes,sha256:p.sha256},C))};
 indexChange("INDEX omitted final member",x=>x.parts.pop());
 indexChange("INDEX duplicate part path",x=>x.parts[1].path=x.parts[0].path);
 indexChange("INDEX shifted interval",x=>x.parts[1].offset++);
 indexChange("INDEX wrong aggregate identity",x=>x.archive.bytes++);
 return {status:"PASS_ACTUAL_INTERVAL_DECODER_CONTROLS",checks,positive_actual_intervals:3,actual_rejections:checks.filter(x=>x.rejected).length,CI_rerun:false,native_executed:false,model_executed:false,scope:"Pure text/byte decoder controls; original artifact members are never executed."};
})