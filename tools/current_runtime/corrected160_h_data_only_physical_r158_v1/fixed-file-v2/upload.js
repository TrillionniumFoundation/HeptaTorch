return async function upload(indices) {
 const H=Function(load("g157.hash_source"))();
 const pr=load("c160.physical_h.upload_plan_final_raw");
 if(H.pin(pr).bytes!==874263||H.pin(pr).sha256!=="f2b2a3f0d2895fa139f5badef9f7204be4026774432de6e7b895b8ebb03d9bca")throw Error("frozen complete upload plan");
 const plan=JSON.parse(pr);
 function body(r){if(r.structuredContent!=null)return r.structuredContent;const ts=(r.content||[]).filter(v=>v.type==="text");if(ts.length!==1)throw Error("one original text");return JSON.parse(ts[0].text);}
 let calls=load("c160.physical_h.upload_calls")||[];
 function acknowledged(index){return calls.some(c=>{if(c.plan_index!==index)return false;const r=JSON.parse(load(c.raw_key));if(r.isError)return false;const d=body(r),q=plan.requests[index].request;if(q.action==="chunk")return d.upload_id===q.upload_id&&d.visible===false&&d.next_offset===q.offset+Function(load("g157.base64_source"))()(q.data_base64).length;return false;});}
 const outputs=[];
 for(const index of indices){
  if(!Number.isInteger(index)||index<0||index>=plan.requests.length)throw Error("closed upload index");
  const e=plan.requests[index],q=e.request;
  if(q.action!=="chunk")throw Error("commit is reviewed separately");
  if(q.offset>0&&!acknowledged(index-1))throw Error("previous exact chunk not acknowledged");
  if(acknowledged(index))throw Error("already acknowledged chunk");
  const attempt=1+calls.filter(c=>c.plan_index===index).length;
  const result=await tools.mcp__codex_apps__h_binary_upload(q);
  const raw=JSON.stringify(result,null,2)+"\n",key="c160.physical_h.upload_response."+index+"."+attempt;
  store(key,raw);
  const call={plan_index:index,role:e.role,part:e.part,attempt,plan:"corrected_expected_version_absent",raw_key:key};
  calls.push(call);store("c160.physical_h.upload_calls",calls);
  const c=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:raw,encoding:"utf-8"});
  const b=c.structuredContent?.sha;if(!b)throw Error(JSON.stringify(c));
  const g=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:b});
  if(g.structuredContent?.content!==raw)throw Error("whole upload response GET");
  call.response={blob:b,...H.pin(raw)};
  if(!result.isError){
   const d=body(result),length=Function(load("g157.base64_source"))()(q.data_base64).length;
   if(d.upload_id!==q.upload_id||d.visible!==false||d.next_offset!==q.offset+length)throw Error("exact acknowledged upload chunk");
   call.acknowledged=true;call.next_offset=d.next_offset;
  }else call.acknowledged=false;
  store("c160.physical_h.upload_calls",calls);
  outputs.push({index,attempt,acknowledged:call.acknowledged,next_offset:call.next_offset,response:call.response});
  if(result.isError){outputs[outputs.length-1].original_error=result;break;}
 }
 text(outputs);return outputs;
};