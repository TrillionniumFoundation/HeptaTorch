const root="/dev/shm/heptatorch-original131-transport-c10d-v5";
for(let round=0;round<20;round++){
 const progress=await tools.exec_command({cmd:"python3.12 -I -S -B - <<'PY'\nimport json\nfrom pathlib import Path\nr=Path('"+root+"')\nprint(json.dumps({tag:{'index':len((d:=json.loads((r/(tag+'-ledger.json')).read_bytes()))['text_shards']),'bytes':d['durable_prefix_bytes'],'complete':d['complete']} for tag in ['original96','remaining35']}))\nPY",yield_time_ms:1000,max_output_tokens:300});
 if(progress.exit_code!==0)throw Error(progress.output);
 const state=JSON.parse(progress.output),preferred=round%2?"remaining35":"original96";
 const tag=state[preferred].complete?(preferred==="original96"?"remaining35":"original96"):preferred;
 if(state[tag].complete){notify({complete:true,state});break;}
 const index=state[tag].index,limit=tag==="original96"?348:519;
 const indices=Array.from({length:Math.min(2,limit-index)},(_,i)=>index+i);
 let paths=indices.map(i=>"/tmp/heptatorch-original131-xz-text-transport-c10d-v1/"+tag+"/shard-"+String(i).padStart(6,"0")+".b64");
 let result=await tools.mcp__codex_apps__h_read_multiple_files({host:"desktop",paths,max_file_bytes:65536,max_response_bytes:262144});
 store("archive-text-most-recent-h-result-v5",{tag,index,result});
 if(result.isError){const errorPath=root+"/errors/"+tag+"-"+String(index).padStart(6,"0")+"-"+Date.now()+".json";await tools.apply_patch("*** Begin Patch\n*** Add File: "+errorPath+"\n+"+JSON.stringify(result)+"\n*** End Patch");notify({tag,index,failed_batch_files:paths.length,error:result});if(paths.length===2&&JSON.stringify(result).includes("multi-file read could not complete")){paths=paths.slice(0,1);result=await tools.mcp__codex_apps__h_read_multiple_files({host:"desktop",paths,max_file_bytes:65536,max_response_bytes:131072});store("archive-text-last-smaller-read-v6",{tag,index,result});if(result.isError){const small=root+"/errors/"+tag+"-"+String(index).padStart(6,"0")+"-smaller-"+Date.now()+".json";await tools.apply_patch("*** Begin Patch\n*** Add File: "+small+"\n+"+JSON.stringify(result)+"\n*** End Patch");notify({tag,index,failed_smaller_read:result});break;}}else break;}
 const textResult=result.content.find(c=>c.type==="text").text;
 const parsed=JSON.parse(textResult);
 if(parsed.truncated||parsed.files.length!==paths.length||parsed.files.some((f,i)=>f.path!==paths[i]))throw Error("full ordered H file population");
 const response=root+"/responses/"+tag+"-"+String(index).padStart(6,"0")+".json";
 await tools.apply_patch("*** Begin Patch\n*** Add File: "+response+"\n+"+textResult+"\n*** End Patch");
 const accepted=await tools.exec_command({cmd:"python3.12 -I -S -B "+root+"/accept_text_batch.py --root "+root+" --response "+response,yield_time_ms:1000,max_output_tokens:500});
 if(accepted.exit_code!==0)throw Error(accepted.output);
 const current=JSON.parse(accepted.output);store("archive-text-latest-accepted-v5-"+tag,current);notify(current);
}

