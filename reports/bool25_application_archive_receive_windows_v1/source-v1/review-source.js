function reviewBool25CompleteWindowSource(input, candidate, identity){
 "use strict";
 function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
 let checks=0;const log=[],need=(v,s)=>{if(!v)throw Error(s);checks++;},same=(a,b,s)=>need(canonical(a)===canonical(b),s),pin=r=>({bytes:r.bytes,sha256:r.sha256});
 const before=Object.fromEntries(input.complete_original_files.map(r=>[r.key,r.content])),files=candidate.files,ns=input.new_namespace,wfpath=input.new_workflow;
 const C=JSON.parse(files[ns+"/source-contract.json"]),oldC=JSON.parse(before["source-contract.json"]),lock=JSON.parse(files[ns+"/source-lock.json"]);
 for(const r of input.complete_original_files)same(identity(r.content),pin(r),"whole original source "+r.key);
 for(const k of Object.keys(oldC))if(k!=="current_workflow")same(C[k],oldC[k],"original contract field retained "+k);
 same(C.current_workflow,wfpath,"unique workflow path");
 same(Object.keys(C).filter(k=>!Object.hasOwn(oldC,k)),["two_window_export"],"one added explicit window contract");
 same(C.limits,{maximum_outer_member_bytes:719141168,maximum_manifest_bytes:30113850,maximum_original_file_count:58420,maximum_tar_bytes:8589934592,maximum_selected_file_count:2048,maximum_original_member_bytes:67108864,maximum_selected_original_bytes:268435456,maximum_total_export_bytes:402653184,maximum_encoded_characters:33554432,maximum_part_bytes:900000,maximum_original_stream_bytes:1048576,chunk_characters:16384},"all12 original resource and transport limits");
 const driver=files[ns+"/receive.py"],D=candidate.complete_driver_derivation,W=candidate.complete_window_derivation;
 same(D.original,before["receive.py"],"original driver complete");same(D.current,driver,"new driver complete");
 function inverse(original,current,edits,name){let x=original;for(const e of edits){need(x.split(e.before).length===2,name+" unique original "+e.label);same(identity(x),e.original,name+" full before identity "+e.label);x=x.replace(e.before,()=>e.after);same(identity(x),e.current,name+" full after identity "+e.label);}same(x,current,name+" whole forward");for(const e of edits.slice().reverse()){need(x.split(e.after).length===2,name+" unique reverse "+e.label);x=x.replace(e.after,()=>e.before);}same(x,original,name+" whole inverse");}
 inverse(D.original,D.current,D.edits,"driver");inverse(W.original,W.current,W.edits,"window");
 function definitions(raw){const ms=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],out={};for(let i=0;i<ms.length;i++){need(!out[ms[i][1]],"unique complete Python definition "+ms[i][1]);out[ms[i][1]]=raw.slice(ms[i].index,i+1<ms.length?ms[i+1].index:raw.indexOf('if __name__=="__main__":',ms[i].index)>=0?raw.indexOf('if __name__=="__main__":',ms[i].index):raw.length);}return out;}
 const bdefs=definitions(before["receive.py"]),defs=definitions(driver);
 same(Object.keys(bdefs).length,17,"all17 original definitions");same(Object.keys(defs).length,19,"exact two new definitions");
 for(const name of Object.keys(bdefs))if(name!=="main"){same(defs[name],bdefs[name],"complete original function retained "+name);log.push({original_function:name,identity:identity(bdefs[name]),unchanged:true});}
 same(defs.export,W.original,"old whole global export preserved");same(defs.export_window,W.current,"new full window export");
 same(defs.choose_export_window,W.helper,"whole window selection helper");
 need(defs.main.includes('transferred=export_window(D,contract,selected,output,args.window)')&&!defs.main.includes('transferred=export(D,'),"only new window execution selected");
 need(defs.main.includes('parser.add_argument("--window",type=int,choices=(0,1),required=True)')&&['--source-lock-sha256','--output','--cache'].every(k=>defs.main.includes('parser.add_argument("'+k+'"')),"exact four CLI arguments");
 need(defs.main.includes('status="FAIL_COMPLETE_ORIGINAL_BOOL25_WINDOW_RECEIPT"')&&defs.main.includes('status="PASS_COMPLETE_ORIGINAL_BOOL25_WINDOW_BYTES_ONLY"'),"new scope does not promote old global export");
 const originalGuard='    need(total+len(inventory_raw)<=limits["maximum_total_export_bytes"]\n         and encoded<=limits["maximum_encoded_characters"],\n         "complete separately bounded transport plan before emitting any partial original payload")';
 need(defs.export.includes(originalGuard)&&defs.export_window.includes(originalGuard),"unchanged exact raw/encoded guard in both entries");
 need(defs.export_window.indexOf(originalGuard)<defs.export_window.indexOf('    for record in records:'),"whole bounds before any window file payload");
 need(defs.export_window.includes('encoded += sum(len(x["encoded"]) for x in initial)')&&defs.export_window.includes('need(observed==encoded'),"actual whole inventory contributes to planned and emitted encoded totals");
 need(defs.export_window.includes('records,window=choose_export_window(contract,paths,records,selected,window_index)')&&defs.export_window.includes('prefix=PREFIX+"window-"+str(window_index)+"/"'),"fixed complete slice and unique transport namespace");
 for(const s of ['current["identity"]==previous["identity"]','paths==[row["path"] for row in old]','basis["limits"]==contract["limits"]','original_global_failure_reclassified','all187_original_files_revalidated=True'])need((defs.choose_export_window+defs.export_window).includes(s),"current complete window invariant "+s);
 need(driver.includes("CONTRACT_PIN = "+JSON.stringify(identity(files[ns+"/source-contract.json"])))&&driver.includes('NAMESPACE = "'+ns+'"'),"noncircular current driver/contract/namespace pins");
 const expectedPaths=Object.keys(lock.files).sort();same(expectedPaths.length,15,"exact15 whole source inputs");
 for(const path of expectedPaths){need(path.startsWith(ns+"/")&&Object.hasOwn(files,path),"new namespace file present "+path);same(identity(files[path]),lock.files[path],"every whole locked source "+path);}
 const unchanged=[];for(const [path,p]of Object.entries(JSON.parse(before["source-lock.json"]).files)){const name=path.split("/").at(-1);if(!["receive.py","source-contract.json","README.md"].includes(name)){same(files[ns+"/"+name],before[name],"unchanged copied original "+name);same(identity(files[ns+"/"+name]),p,"fixed original input identity "+name);unchanged.push({name,...p});}}
 same(unchanged.length,10,"ten complete unchanged source/official inputs");
 same(identity(files[ns+"/original-failed-export-inventory.json"]),C.two_window_export.complete_original_failed_inventory,"entire original failed inventory input");
 same(identity(files[ns+"/original-transport-bound-diagnostic.json"]),C.two_window_export.complete_original_failed_diagnostic,"entire original bound diagnostic input");
 const I=JSON.parse(input.complete_actual_failed_inventory.content),B=JSON.parse(files[ns+"/original-transport-bound-diagnostic.json"]);
 same(I.file_count,206,"complete206 existing reports");same(I.files.length,206,"all existing report rows");
 same(I.limits,C.limits,"actual original limits unchanged");same(B.original_limits,C.limits,"original failed transport limits unchanged");
 let total=0,encoded=0,parts=0;const names=new Set;
 for(let i=0;i<I.files.length;i++){
  const r=I.files[i];same(r.ordinal,i,"actual original ordinal "+i);need(!names.has(r.path),"no original path duplicate");names.add(r.path);
  need(r.byte_encoding==="raw"&&r.complete_original_bytes_preserved===true,"binary-safe original whole byte format "+i);
  same(r.parts.length,r.part_count,"complete original part population "+i);
  let cursor=0;for(let j=0;j<r.parts.length;j++){const p=r.parts[j];same(p.index,j,"part sequence");same(p.start,cursor,"contiguous original part");same(p.end-p.start,p.identity.bytes,"whole original part extent");need(p.identity.bytes>=0&&p.identity.bytes<=900000&&p.encoded_characters>0&&p.encoded_characters%4===0&&p.chunk_count===Math.ceil(p.encoded_characters/16384),"actual bounded complete stream");same(p.member,"bool25-application-report-receive/files/"+String(i).padStart(4,"0")+"/part-"+String(j).padStart(4,"0")+".bin","whole original member name");cursor=p.end;encoded+=p.encoded_characters;parts++;}
  same(cursor,r.identity.bytes,"all original file bytes through EOF");total+=r.identity.bytes;
 }
 same([total,encoded,parts],[225516217,41168068,448],"actual full original census");
 same(B.total_encoded_characters,encoded+B.inventory_encoded_characters,"real original inventory encoded contribution");
 need(B.total_encoded_characters===41244248&&B.total_encoded_characters>C.limits.maximum_encoded_characters&&B.complete_bounds.encoded_characters===false&&B.complete_bounds.total_export_bytes===true,"the real single global bound failure remains false");
 const windows=C.two_window_export.windows;same(windows,[{index:0,start:0,end:188},{index:1,start:188,end:206}],"exact contiguous exhaustive windows");
 const observed=windows.map(w=>{const rows=I.files.slice(w.start,w.end);return{window:w.index,start:w.start,end_exclusive:w.end,file_count:rows.length,complete_file_bytes:rows.reduce((s,r)=>s+r.identity.bytes,0),observed_original_file_encoded_characters:rows.reduce((s,r)=>s+r.parts.reduce((a,p)=>a+p.encoded_characters,0),0),original_global_ordinals:rows.map(r=>r.ordinal)};});
 same(observed.map(x=>x.file_count),[188,18],"each fixed whole-file window count");same(observed.map(x=>x.complete_file_bytes),[78823196,146693021],"existing window raw byte totals");same(observed.map(x=>x.observed_original_file_encoded_characters),[16435600,24732468],"existing window file encoded totals");
 same(observed.flatMap(x=>x.original_global_ordinals),Array.from({length:206},(_,i)=>i),"206 original files exactly once");
 need(I.files.some(r=>r.path==="selected/application/processes/reference/supervisor-python.bin"&&r.identity.bytes===8020928),"entire supervised Python binary retained");
 const workflow=JSON.parse(files[wfpath]),oldWF=JSON.parse(before["workflow.yml"]),job=workflow.jobs.receive,oldJob=oldWF.jobs.receive;
 same(workflow.permissions,oldWF.permissions,"original read-only workflow permissions");same(job["runs-on"],oldJob["runs-on"],"original runner");same(job["timeout-minutes"],30,"unchanged30-minute job bound");same(job.steps.length,6,"all six original steps");
 same(job.strategy,{"fail-fast":false,"max-parallel":1,matrix:{window:[0,1]}},"two explicit independent complete windows");
 need(!Object.hasOwn(job,"env"),"no runner context at job env");
 same(workflow.on.push.paths,[ns+"/**",wfpath],"new independent trigger namespace");
 same(job.steps[0].uses,oldJob.steps[0].uses,"exact original checkout action");same(job.steps[4].uses,oldJob.steps[4].uses,"exact original artifact action");same(job.steps[0].with.ref,oldJob.steps[0].with.ref,"exact current immutable checkout");
 same(job.steps[0].with["sparse-checkout"],"/"+ns+"/\n","complete new receiving namespace");
 const script=job.steps[1].run,s=script.indexOf("expected = "),e=script.indexOf("\nfields=",s);need(s>=0&&e>s,"complete original source-check literal");
 const expect=JSON.parse(script.slice(s+"expected = ".length,e)),expected={...lock.files,[ns+"/source-lock.json"]:identity(files[ns+"/source-lock.json"])};
 same(expect,expected,"all16 actual workflow source pins");
 const strip=x=>x.replace(/^expected = .+$/m,"expected = <PIN_MAP>");same(strip(script),strip(oldJob.steps[1].run),"entire original physical/source compile preflight except pins");
 need(job.steps[2].run.includes(ns+'/receive.py --source-lock-sha256 '+identity(files[ns+"/source-lock.json"]).sha256)&&job.steps[2].run.includes('--window "$BOOL25_RECEIVE_WINDOW"'),"four-argument concrete receiving CLI");
 for(const i of [2,3]){const env=job.steps[i].env;need(env.BOOL25_RECEIVE_OUTPUT.includes("matrix.window")&&env.BOOL25_RECEIVE_CACHE!==env.BOOL25_RECEIVE_OUTPUT&&env.BOOL25_RECEIVE_CACHE.includes("matrix.window")&&env.BOOL25_RECEIVE_WINDOW==="$"+"{{ matrix.window }}","independent fresh window directories and CLI context");}
 for(const i of [3,4,5])same(job.steps[i].if,oldJob.steps[i].if,"all original unconditional failure custody steps "+i);
 need(job.steps[4].with.name.includes("matrix.window")&&job.steps[4].with.path.includes("matrix.window"),"independent complete window artifacts");
 for(const key of ["if-no-files-found","include-hidden-files","retention-days","compression-level"])same(job.steps[4].with[key],oldJob.steps[4].with[key],"original upload bound "+key);
 same(job.steps[5],oldJob.steps[5],"original full artifact identity recorder");
 same(Object.keys(files).length,17,"exact complete17-file production");
 return{schema:"heptatorch.bool25.complete-two-window-source-review.v1",status:"PASS_SOURCE_ONLY_COMPLETE_TWO_WINDOW_RECEIVER",checks,complete_original_functions_retained:log,complete_unchanged_source_inputs:unchanged,complete_production_files:Object.keys(files).sort().map(path=>({path,...identity(files[path])})),historical_actual_inventory:identity(input.complete_actual_failed_inventory.content),historical_global_failure:{run_id:50462432238,job_id:155704846824,total_raw_bytes:225916621,total_encoded_characters:41244248,maximum_encoded_characters:33554432,conclusion:"failure",reclassified:false},historical_window_file_predictions:observed,actual_new_window_inventory_encoded_characters:null,new_window_status:"UNEXECUTED_HOLD",complete_old_export_preserved:true,whole_driver_and_window_forward_inverse:true,all12_old_limits_unchanged:true,all206_original_files_exhaustive:true,all187_original_selected_identities_required:true,raw_binary_files_retained:true,Python_executed:false,archives_received_here:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}