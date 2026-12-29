function verifyQueryFiniteInputClosure(B,E,A){
 const need=(v,s)=>{if(!v)throw Error(s);},eq=(a,b)=>E(a)===E(b),ident=x=>({path:x.path,bytes:x.bytes,sha256:x.sha256});
 const K=s=>JSON.parse(s.match(/K=json.loads\(r'''([\s\S]*?)'''\)/)[1]);
 const oldK=K(A.integration_before),newK=K(A.integration_after);
 need(A.integration_before.split(oldK.unit).length===2&&A.integration_before.replace(oldK.unit,newK.unit)===A.integration_after,"only integration unit");
 need(A.task_before.split(oldK.unit).length===2&&A.task_before.replace(oldK.unit,newK.unit)===A.task_after,"only Task unit");
 need(oldK.unit==="heptatorch-r47-c188-r54-c8fd-source-v1-followupv2.service"&&newK.unit==="heptatorch-r47-c188-r54-c8fd-source-v2-followupv2.service","exact two units");
 function collectRows(value,rows=[]){
  if(value&&typeof value==="object"){if(typeof value.path==="string"&&Number.isInteger(value.bytes)&&typeof value.sha256==="string")rows.push(ident(value));for(const x of Object.values(value))if(x&&typeof x==="object")collectRows(x,rows);}return rows;
 }
 function unique(rows){const m=new Map();for(const row of rows){need(!m.has(row.path)||eq(m.get(row.path),row),"one complete immutable identity");m.set(row.path,row);}return [...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
 const keys=["source_index","original_index","member_path_map","current_parent_index","current_composition"];
 function inputs(k,p){const endpoint=keys.map(x=>ident(k[x])),members=A.map.members.map(x=>ident(x.desktop)),assets=unique(collectRows(p.page_inputs));need(endpoint.length===5&&members.length===110&&assets.length===17,"exact five+110+17 static reads");return unique([...endpoint,...members,...assets]);}
 const before=inputs(oldK,A.packet_before),after=inputs(newK,A.packet_after);need(before.length===132&&after.length===132,"all132 finite paths");
 const oldRows=unique(A.settings_before.current_inputs),newRows=unique(A.declared_after.rows);
 need(oldRows.length===186&&newRows.length===187,"exact declared lists");
 const oldMap=new Map(oldRows.map(x=>[x.path,x])),newMap=new Map(newRows.map(x=>[x.path,x]));
 const missing=before.filter(x=>!oldMap.has(x.path));need(eq(missing,[ident(oldK.current_composition)]),"one observed missing current composition");
 for(const x of before.filter(x=>oldMap.has(x.path)))need(eq(x,oldMap.get(x.path)),"whole previous identity");
 for(const x of after)need(eq(x,newMap.get(x.path)),"whole new finite input is declared");
 need(newRows.reduce((n,x)=>n+x.bytes,0)===119824291,"complete187 bytes");
 const map=new Map(newRows.map(x=>[x.path,x]));for(const x of A.query26)need(eq(x,map.get(x.path)),"all26 final roles declared");
 need(A.query26.length===26&&A.query26.reduce((n,x)=>n+x.bytes,0)===909495,"complete26 total");
 return {schema:"r54.c8fd.query-complete-finite-read-closure-review.v1",integration_before:B.pin(A.integration_before),integration_after:B.pin(A.integration_after),Task_before:B.pin(A.task_before),Task_after:B.pin(A.task_after),old_declared_count:186,new_declared_count:187,new_declared_bytes:119824291,endpoint_roles:keys,complete_input_roles:132,complete_finite_rows:after,only_missing_v1_row:missing[0],all132_v2_rows_have_exact_frozen_IO_identity:true,all26_final_query_rows_preserved:true,all26_bytes:909495,model_executed:false,full_SOURCE_admission:null};
}