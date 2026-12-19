function reviewSaved6ReplayEnvelope(authorRaw,rootRaw,U) {
 const a=JSON.parse(authorRaw),r=JSON.parse(rootRaw),checks=[];
 const need=(x,label)=>{checks.push({label,ok:!!x});if(!x)throw Error("Saved6 replay envelope: "+label);};
 const field="complete_received_unique_inputs";
 need(Object.keys(a).join("\n")===Object.keys(r).join("\n"),"whole envelope key order and population");
 need(a.status==="PASS_SOURCE_ONLY"&&r.status===a.status,"finite source status");
 const clean=x=>{const y={...x};delete y[field];return y;};
 need(JSON.stringify(clean(a))===JSON.stringify(clean(r)),"every field except parallel readback completion order byte-equivalent");
 const canon=(x,side)=>{
  need(Array.isArray(x[field])&&x[field].length===x.unique_inputs&&x.unique_inputs===50,side+" exactly50 complete audit inputs");
  const seen=new Set();
  for(const row of x[field]){
   need(Object.keys(row).join(",")==="blob_sha,bytes,sha256",side+" exact input row fields");
   need(/^[0-9a-f]{40}$/.test(row.blob_sha)&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),side+" whole identity fields");
   need(!seen.has(row.blob_sha),side+" no duplicated input");seen.add(row.blob_sha);
  }
  return x[field].slice().sort((p,q)=>p.blob_sha<q.blob_sha?-1:p.blob_sha>q.blob_sha?1:0);
 };
 const ac=canon(a,"author"),rc=canon(r,"root");
 need(JSON.stringify(ac)===JSON.stringify(rc),"all50 whole input identity rows exact after sorting by blob");
 need(r.construction_checks===5308&&r.interface_checks===164,"all original source checks preserved");
 need(r.complete_production_roster.files.length===34&&r.complete_production_roster.file_count===34,"all34 generated production files preserved");
 need(r.original_reports_received===false&&r.Python_executed===false&&r.archive_received===false&&r.native_executed===false&&r.Torch_executed===false&&r.qualification==="HOLD","source-only boundaries preserved");
 return {schema:"heptatorch.saved6-native22.root-replay-envelope-review.v1",status:"PASS_WHOLE_SOURCE_REPLAY_DIFFERENCE_ONLY_PARALLEL_COMPLETION_ORDER",
 checks:checks.length,complete_checks:checks,author_complete_envelope:U.identity(authorRaw),root_complete_envelope:U.identity(rootRaw),
 complete_input_rows:rc,only_ignored_difference:"Ordering of the 50 unique whole-input audit rows, emitted by asynchronous get() completion; every row identity and every other complete envelope field is exact.",
 source_construction_checks:5308,source_interface_checks:164,all34_complete_production_sources_exact:true,
 Python_executed:false,archive_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}