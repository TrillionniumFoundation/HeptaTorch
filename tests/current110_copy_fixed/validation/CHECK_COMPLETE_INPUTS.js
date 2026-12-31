function checkCompleteProbeAdapter(assets,C){
 const need=(x,m)=>{if(!x)throw Error(m);};
 const P=function parseMetadataWithExactIntegerLexemes(raw){
 let out="",inside=false,escape=false,unsafe=0;
 for(let i=0;i<raw.length;){const c=raw[i];if(inside){out+=c;i++;if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')inside=false;continue;}if(c==='"'){inside=true;out+=c;i++;continue;}if(c==="-"||(c>="0"&&c<="9")){const m=raw.slice(i).match(/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/);if(!m)throw Error("invalid number");const n=m[0];if(/^-?[0-9]+$/.test(n)&&!Number.isSafeInteger(Number(n))){out+='{"$exact_integer_lexeme":'+JSON.stringify(n)+'}';unsafe++;}else out+=n;i+=n.length;continue;}out+=c;i++;}if(inside||escape)throw Error("unfinished string");return{value:JSON.parse(out),unsafe_integer_lexemes_preserved:unsafe};
};
 const eq=(a,b)=>{if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;
  if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>eq(x,b[i]));
  if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return eq(ak,bk)&&ak.every(k=>eq(a[k],b[k]));}return false;};
 const parse=raw=>P(raw).value,ident=r=>({bytes:r.bytes,sha256:r.sha256}),pin=s=>ident(C.pin(s));
 const F=parse(assets.manifest),results=[];
 function fixed(raw,row,label){need(eq(pin(raw),ident(row))&&C.pin(raw).git_blob_sha1===row.git_blob_sha1,"whole fixed "+label);}
 for(const[n,row]of Object.entries(F.original))fixed(assets.original[n],row,n);
 fixed(assets.common,F.common_admission,"common CI admission");
 fixed(assets.entry,F.canonical_entry,"canonical entry");fixed(assets.profile,F.canonical_profile,"canonical PROFILE");
 need(assets.candidate.includes("FROZEN_IDENTITY = "+JSON.stringify(pin(assets.manifest))),"whole frozen manifest literal");
 const kpart=assets.original["RUN_PROBE.original.py"].match(/^K=json\.loads\((.*)\)$/m);
 need(kpart,"exact original K literal");
 function pythonLiteral(literal){
  const quote=literal[0];need((quote==="'"||quote==='"')&&literal.at(-1)===quote,"literal Python string");
  const escapes={"n":"\n","r":"\r","t":"\t","b":"\b","f":"\f","v":"\v","a":"\x07","\\":"\\","'":"'",'"':'"'};
  let out="";
  for(let i=1;i<literal.length-1;i++){let ch=literal[i];if(ch!=="\\"){out+=ch;continue;}ch=literal[++i];
   if(ch in escapes)out+=escapes[ch];else if(ch==="x"||ch==="u"||ch==="U"){const n=ch==="x"?2:ch==="u"?4:8,h=literal.slice(i+1,i+1+n);need(new RegExp("^[0-9a-fA-F]{"+n+"}$").test(h),"literal hex escape");out+=String.fromCodePoint(parseInt(h,16));i+=n;}else throw Error("unsupported literal escape");}
  return out;
 }
 const K=parse(pythonLiteral(kpart[1]));
 function end(raw,i){
  while(/\s/.test(raw[i]))i++;
  const c=raw[i];
  if(c==='"'){let e=false;for(let j=i+1;j<raw.length;j++){if(e)e=false;else if(raw[j]==="\\")e=true;else if(raw[j]==='"')return j+1;}throw Error("unterminated string");}
  if(c==="{"||c==="["){const close=c==="{"?"}":"]";let j=i+1;while(true){while(/\s/.test(raw[j])||raw[j]===","||raw[j]===":")j++;if(raw[j]===close)return j+1;j=end(raw,j);}}
  const m=raw.slice(i).match(/^(?:true|false|null|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)/);
  need(m,"JSON primitive");return i+m[0].length;
 }
 function member(raw,wanted){
  let p=raw.indexOf("{")+1;
  while(true){while(/\s/.test(raw[p])||raw[p]===",")p++;if(raw[p]==="}")throw Error("missing "+wanted);
   const q=end(raw,p),key=JSON.parse(raw.slice(p,q));p=q;while(/\s/.test(raw[p]))p++;need(raw[p++]===":","JSON colon");while(/\s/.test(raw[p]))p++;
   const z=end(raw,p);if(key===wanted)return[p,z];p=z;}
 }
 function cases(raw){const[s,e]=member(raw,"cases");need(raw[s]==="[","case list");const out=[];let p=s+1;
  while(p<e){while(/\s/.test(raw[p])||raw[p]===",")p++;if(raw[p]==="]")break;const z=end(raw,p);out.push(raw.slice(p,z));p=z;}return out;}
 function worker(K,role){
  const base=K.roles[role],cold=K.endpoints.current.cold,payload=K.root+"/payload";
  let a=[K.python.path,"-I","-B",payload+"/"+base.family.toUpperCase()+"_WORKER.py","--backend","torch",
    "--output",base.output+"/actual","--image",cold.native.path,"--client",cold.candidate+"/client14",
    "--expected",cold.native.sha256,"--repository",K.original_repository,"--installation",payload+"/installation.py",
    "--wheel",K.wheel.path,"--pip_install",K.pip_install.path];
  if(base.family==="copy112")a.push("--entry-policy",base.entry_policy);return a;
 }
 for(const family of ["copy112","fixed208"]){
  const info=F.historical[family],raws=assets.historical[family],D={};
  for(const[n,row]of Object.entries(info.files)){fixed(raws[n],row,family+"/"+n);D[n]=parse(raws[n]);}
  const R=D.wrapper,A=D.actual,I=D.inputs,J=D.inventory,proc=D.process,status=D["H_STATUS.original.json"],streams=D["H_STREAMS.original.json"],review=D["ROOT_REVIEW.json"],start=D["H_START.original.json"],launch=D["LAUNCH.executed.json"];
  const plan=parse(assets.original[family.toUpperCase()+"_PLAN.json"]),count=info.count,base=K.roles[info.role].output;
  need(info.role===family+"-torch"&&R.status==="PASS_GENUINE_REFERENCE_OBSERVATION"&&R.backend==="torch"&&R.case_count===count&&R.comparison===null&&R.reference===null,"whole original reference status");
  need(R.original_worker_timeout_seconds===330&&R.original_comparator_timeout_seconds===30&&R.original_native_and_replay_timeout_seconds===10&&R.new_outer_timeout_seconds===420&&R.new_outer_memory_bytes===4294967296&&R.new_outer_nice===19,"same original bounds");
  need(eq(R.controls,{path:K.root+"/CONTROLS.json",...pin(assets.original["CONTROLS.original.json"])}),"same original controls");
  for(const[field,key,name]of [["actual","actual","actual/REPORT.json"],["process","process","PROCESS.json"],["inputs","inputs","ALL_INPUTS.json"],["output_inventory","inventory","COMPLETE_OUTPUT_INVENTORY.json"]])
   need(eq(R[field],{path:base+"/"+name,...pin(raws[key])}),"whole wrapper row "+field);
  need(eq(proc.argv,worker(K,info.role))&&eq(proc.env,{PATH:"",OMP_NUM_THREADS:"1",MKL_NUM_THREADS:"1",PYTHONDONTWRITEBYTECODE:"1"})&&proc.exit_code===0&&proc.stdout_EOF&&proc.stderr_EOF&&!proc.timed_out&&proc.stderr.bytes===0,"original genuine reference process");
  need(A.backend==="torch"&&A.torch_version==="2.15.0+cpu"&&A.torch_git==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&A.torch_cpu==="AVX512"&&A.threads===1&&A.observed===count&&A.cases.length===count,"original reference profile");
  need(eq(A.cases.map(c=>c.id),plan.cases.map(c=>c.id))&&A.cases.every(c=>c.status==="PASS_OBSERVATION"&&c.outcome.kind==="observed"),"all original reference cases");
  const installation=A.immutable_installation,B=R.installation.complete_original_predicates;
  need(installation.status==="PASS_FULL_IMMUTABLE_INSTALLATION_BEFORE_AFTER"&&installation.complete_immutable_files===12567&&installation.complete_immutable_bytes===751277549
   &&installation.actual_installed_RECORD_all_immutable_rows_verified&&installation.all_physical_entities_before_after_equal&&installation.mapped_Torch_entities_verified_by_complete_original_reader&&installation.full_eleven_predicate_snapshot_pool_custody===false,"historical installation exact scope");
  need(eq(R.installation.explicit_field_projection,{complete_immutable_installation:installation,full_wheel_and_installation_custody:false})&&R.installation.strict_single_gzip_EOF&&B.status==="PASS_COMPLETE_IMMUTABLE_INSTALLATION_READBACK"&&B.immutable_files===12567&&B.immutable_bytes===751277549&&B.before_after_equal&&B.full_gzip_EOF&&B.original_mapping_reader_unchanged,"entire historical readback relationship");
  for(const[n,r]of Object.entries(F.original)){
   const old=({"RUN_PROBE.original.py":"RUN_PROBE.py","CONTROLS.original.json":"CONTROLS.json"})[n]||n;
   const p=K.root+(n==="CONTROLS.original.json"?"/":"/payload/")+old;need(I[p]&&eq(ident(I[p]),ident(r)),"all historical original inputs "+n);
  }
  for(const n of ["python","wheel","pip_install"])need(I[K[n].path]&&eq(ident(I[K[n].path]),ident(K[n])),"actual historical environment "+n);
  need(R.environment.complete_original_derive_executed&&Object.keys(R.environment.all_eight_products_equal).length===8&&R.environment.Torch_executed_by_binding===false,"historical full environment derive");
  const wholeCases=cases(raws.actual),rows=[];
  need(wholeCases.length===count,"complete raw case ranges");
  for(let i=0;i<count;i++){
   const caseRaw=wholeCases[i].replace(/\n {4}/g,"\n")+"\n",r=A.cases[i],path=base+"/actual/"+r.id+"/RESULT.json";
   need(J[path]&&eq(ident(J[path]),pin(caseRaw)),"whole case bytes exactly match original inventory: "+r.id);
   rows.push({id:r.id,...pin(caseRaw),whole_original_case_inventory_equal:true});
  }
  for(const r of [R.actual,R.process,proc.stdout,proc.stderr])need(J[r.path]&&eq(ident(J[r.path]),ident(r)),"original complete inventory result");
  need(launch.executable===K.python.path&&eq(launch.args,["-I","-S","-B",K.root+"/payload/RUN_PROBE.py"])&&eq(launch.env,{})&&launch.timeout_seconds===420&&launch.memory_max_bytes===4294967296&&launch.nice===19&&eq(parse(launch.stdin),R.request),"whole actual historical launch");
  need(start.audit_recorded&&start.reused===false&&start.launch.ok&&start.job.launch_state==="launched"&&start.job.launch_error===null&&start.job.id===status.job_id&&start.job.id===streams.job_id&&start.job.id===review.job_id&&eq(start.job.args,launch.args)&&start.job.executable===launch.executable&&start.job.cwd===launch.cwd&&eq(start.job.env_keys,[])&&start.job.idempotency_key===launch.idempotency_key,"same actual historical start and terminal");
  need(status.state==="succeeded"&&status.exit_code===0&&!status.timed_out&&status.output_complete&&status.output_durable&&status.terminal_publication_confirmed,"whole terminal success");
  const streamBytes=x=>{const a=new Uint8Array(x.bytes_hex.length/2);for(let i=0;i<a.length;i++)a[i]=parseInt(x.bytes_hex.slice(i*2,i*2+2),16);
   need(x.offset===0&&x.eof&&x.next_offset===x.size&&x.size===a.length&&eq(Array.from(C.bytes(x.text)),Array.from(a)),"whole stream bytes");return a;};
  const so=streamBytes(streams.stdout),se=streamBytes(streams.stderr);
  need(se.length===0&&status.log_bytes.stdout.stored===so.length&&status.log_bytes.stderr.stored===0&&eq(status.log_truncated,{stdout:false,stderr:false}),"whole terminal EOF");
  need(eq(parse(streams.stdout.text),{actual:R.actual,cases:count,comparison:null,report:{path:base+"/REPORT.json",...pin(raws.wrapper)},status:"PASS_GENUINE_REFERENCE_OBSERVATION"}),"exact real outer success result");
  need(eq(review.whole_wrapper,pin(raws.wrapper))&&eq(review.whole_actual_report,pin(raws.actual))&&eq(review.whole_process,pin(raws.process))&&review.cases===count&&review.complete_fixed_order,"whole published reference review");
  const before='"owner_path": '+JSON.stringify(plan.owner_path),after='"owner_path": "/__CI_control__/helpers/owner_observer.py"',pr=assets.original[family.toUpperCase()+"_PLAN.json"];
  need(pr.split(before).length===2&&pr.split(after).length===1,"unique owner path preimage");
  const changed=pr.replace(before,after),v=parse(changed),wanted={...plan,owner_path:"/__CI_control__/helpers/owner_observer.py"};
  need(eq(v,wanted)&&changed.replace(after,before)===pr,"complete plan inverse and no integer change");
  results.push({family,count,case_records:rows,unsafe_integer_tokens_preserved:P(raws.actual).unsafe_integer_lexemes_preserved,complete_original_reference_and_inventory_equal:true,plan_one_exact_locator_inverse:true,original_job:status.job_id});
 }
 need(assets.candidate.includes("admission_module.ci_locks(observe,package,native_report,machine_report,a.head)")&&assets.candidate.includes("admission_module.api_verify_ci_endpoint(pinned,source_lock,actual_lock)"),"exact shared admission call boundary");
 return {schema:"heptatorch.current110.copy-fixed-ci.complete-static-readback.v1",status:"PASS_COMPLETE_GIT_BYTES_AND_ORIGINAL_REFERENCE_RELATIONS",candidate:pin(assets.candidate),manifest:pin(assets.manifest),original_files:Object.keys(F.original).length,historical_files:results.length*10,original_case_records:320,results,Python_AST_executed:false,Python_tests_executed:false,native_executed:false,Torch_executed:false,H_operations:0,numerical_qualification:null};
}