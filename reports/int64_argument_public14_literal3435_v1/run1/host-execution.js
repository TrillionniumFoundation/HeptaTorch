async function executeInt64Public14HostedRun(tools,load,store,notify){
 const I=new Function(load("identityCode"))(),freeze=new Function("tools","load","store","return "+load("rootFreezeCode"))(tools,load,store);
 const start=Date.now(),run="run1",base="reports/int64_argument_public14_literal3435_v1/"+run;
 store("i64Public14:"+run+":status",{status:"RUNNING",source:load("i64Public14:input-pins").source,preparation_commit:load("i64Public14:preparation-published").commit});
 async function preserve(report,label){
  const raw=JSON.stringify(report,null,2)+"\n",whole=I.identity(raw),rows=[];
  for(let offset=0,i=0;offset<raw.length;offset+=2500000,i++){
   const part=raw.slice(offset,offset+2500000),row=await freeze(base+"/"+label+"/part-"+String(i).padStart(2,"0")+".jsonpart",part,"freeze:i64Public14:"+run+":"+label);rows.push({...row,offset});
  }
  const index={schema:"heptatorch.int64-public14-literal-owner.complete-report-parts.v1",label,whole,parts:rows,status:report.status,counts:report.counts,first_failure:report.first_failure,elapsed_ms:Date.now()-start,preparation_commit:load("i64Public14:preparation-published").commit,source:report.source,complete_report_frozen:true,native_executed:false,Torch_executed:false};
  const idx=await freeze(base+"/"+label+"/index.json",JSON.stringify(index,null,2)+"\n","freeze:i64Public14:"+run+":"+label);
  store("i64Public14:"+run+":"+label,{index,row:idx,rows});return{index,row:idx,rows};
 }
 const input={...load("i64Public14:small-inputs"),source:load("i64Public14:source"),on_progress:p=>{store("i64Public14:"+run+":progress",{...p,elapsed_ms:Date.now()-start});notify({run,elapsed_ms:Date.now()-start,...p});},on_checkpoint:async report=>{const label="checkpoint-"+report.counts.cases_completed;notify({run,preserving:label,counts:report.counts});await preserve(report,label);}};
 const runner=new Function("return ("+load("i64Public14:runner")+");")();
 const result=await runner(input);store("i64Public14:"+run+":result",result);store("i64Public14:"+run+":status",{status:result.status,counts:result.counts,first_failure:result.first_failure,elapsed_ms:Date.now()-start});
 notify({run,status:result.status,counts:result.counts,first_failure:result.first_failure?.message,elapsed_ms:Date.now()-start});
 const frozen=await preserve(result,"complete");store("i64Public14:"+run+":frozen",frozen);
 return{run,status:result.status,counts:result.counts,first_failure:result.first_failure,elapsed_ms:Date.now()-start,whole:frozen.index.whole,index:frozen.row,parts:frozen.rows.length};
}
