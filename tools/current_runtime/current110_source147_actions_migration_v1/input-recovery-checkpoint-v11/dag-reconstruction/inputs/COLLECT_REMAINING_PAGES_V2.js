async function collectDAGGroup(index){
 const initial=load("DAG:initial4:json"), before=JSON.parse(initial.current_before.response.content.find(x=>x.type==="text").text), version=before.version,size=before.size,path=before.path,begin=262144+index*8*65536,end=Math.min(size,begin+8*65536);if(begin>=size)throw new Error("contained group");
 const decode=eval(load("recovery:helpers")+"\ndecodeBase64"),H=eval(load("recovery:hash-utf8")+"\nhashesBytes"),freeze=eval(load("recovery:helpers")+"\nfreezeBody"),responses=[],checks=[];
 for(let offset=begin;offset<end;offset+=2*65536){
  const offsets=[offset,...(offset+65536<end?[offset+65536]:[])],requests=offsets.map(n=>({host:"ai395",path,offset:n,limit:65536,expected_version:version}));
  const rs=await Promise.allSettled(requests.map(r=>tools.mcp__codex_apps__h_binary_read(r)));
  for(let n=0;n<rs.length;n++)store("DAG:raw:"+requests[n].offset,{request:requests[n],response:rs[n].status==="fulfilled"?rs[n].value:null,tool_failure:rs[n].status==="rejected"?String(rs[n].reason):null});
  for(let n=0;n<rs.length;n++){
   if(rs[n].status!=="fulfilled")throw new Error("DAG page tool rejected "+String(rs[n].reason));
   const r=rs[n].value;store("DAG:raw:"+requests[n].offset,{request:requests[n],response:r});if(r.isError)throw new Error(JSON.stringify(r));
   const page=JSON.parse(r.content.find(x=>x.type==="text").text),bytes=decode(page.data_base64),sha=H(bytes),count=Math.min(65536,size-requests[n].offset);
   if(page.path!==path||page.version!==version||page.size!==size||page.offset!==requests[n].offset||page.next_offset!==requests[n].offset+count||bytes.length!==count||page.chunk_sha256!==sha.sha256||page.eof!==(page.next_offset===size))throw new Error("whole immutable page mismatch");
   responses.push({request:requests[n],response:r});checks.push({offset:page.offset,next_offset:page.next_offset,bytes:bytes.length,sha256:sha.sha256,eof:page.eof});
  }
 }
 const pack={schema:"heptatorch.source147.original-dag-current-complete-pages.v1",original_expected:initial.original_expected,current_before:initial.current_before,offset:begin,next_offset:end,all_original_current_responses:responses,current_complete_page_checks:checks,whole_file_complete:false,historical_execution_inferred:false,source_initial_four_pages_Git:"7136b606da7786292b612e04bd190358f2fb1eb4",reader_role:"precision_agent_assigned_remaining_pages",reset_boundary:index===0?{first_read_offset262144_pre_freeze_lost:true,previous_chunk_SHA256:"f2b97dbe1d2f65b4b500302ce1990e10da58ea4fbcda6b1e1d49added9b8fe21",same_version_read_repeated_here:true}:null};
 if(index===0&&checks[0].sha256!=="f2b97dbe1d2f65b4b500302ce1990e10da58ea4fbcda6b1e1d49added9b8fe21")throw new Error("same lost page bytes not equal");
 const row=await freeze(JSON.stringify(pack,null,2)+"\n","tools/current_runtime/source147/physical-DAG-current-custody-v1/pages-"+String(index+1).padStart(2,"0")+".json");row.offset=begin;row.next_offset=end;row.full_pages=responses.length;row.actual_bytes=end-begin;store("DAG:group:"+index,row);return row;
}