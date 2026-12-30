async function transferPart(index){
 const q=load("r54Original32V2PageReport"),part=q.parts[index],read=eval("("+load("r54Original32V2ReadPageBatchV2Code")+")"),publish=eval("("+load("r54Original32V2PublishPartV3Code")+")");
 if(load("r54Original32V2PartCustodyRow:"+index))return {part:index,already_durable:true,custody:load("r54Original32V2PartCustodyRow:"+index)};
 const todo=[];for(let start=part.first_page;start<part.first_page+part.page_count;start+=4){const pages=q.pages.slice(start,Math.min(start+4,part.first_page+part.page_count));if(pages.every(p=>load("r54Original32V2Page:"+p.page_index)))continue;todo.push(start);}
 for(let i=0;i<todo.length;i+=2){const results=await Promise.allSettled(todo.slice(i,i+2).map(read));let failure=false;for(const r of results){if(r.status==="fulfilled")notify({received:r.value.first_page,pages:r.value.page_count,original_MCP:r.value.receipt.git_blob});else{failure=true;notify({error:String(r.reason)});}}if(failure)throw Error("page batch incomplete");}
 const row=await publish(index);notify({completed_part:index,envelope:row.envelope,custody:load("r54Original32V2PartCustodyRow:"+index)});
 return {part:index,envelope:row.envelope,custody:load("r54Original32V2PartCustodyRow:"+index)};
}