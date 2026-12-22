function analyzePublic11SourceActual(I,B,H){
 const checks=[];
 function need(ok,name){if(!ok)throw Error(name);checks.push({name,status:"PASS"});}
 function identity(raw,p,name){const got=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(got[k]===p[k],name+": "+k);return got;}
 function whole(p){const raw=B[p.blob_sha];need(typeof raw==="string","whole "+p.path);identity(raw,p,p.path);return raw;}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b), pinOnly=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const bodies={};for(const [role,p]of Object.entries(I.inputs))bodies[role]=whole(p);
 const log=bodies.log,tool=JSON.parse(bodies.tool_response),run=JSON.parse(bodies.run),jobs=JSON.parse(bodies.jobs),artifacts=JSON.parse(bodies.artifacts);
 need(I.schema==="heptatorch.public11.actual-source-analysis-input.v1","fixed analysis input");
 need(tool.isError===false&&tool.structuredContent.content===log,"original tool response retains exact complete decoded job log");
 need(run.id===I.run_id&&run.head_sha===I.head_sha&&run.path===I.workflow_path,"original run identity");
 need(run.status==="completed"&&run.conclusion==="success"&&run.run_attempt===1&&run.event==="push","original run terminal success");
 need(jobs.total_count===1&&jobs.jobs.length===1,"exact one job");const job=jobs.jobs[0];
 need(job.id===I.job_id&&job.run_id===I.run_id&&job.head_sha===I.head_sha,"original job identity");
 need(job.status==="completed"&&job.conclusion==="success"&&job.steps.length===10,"all original job steps complete");
 for(const step of job.steps)need(step.status==="completed"&&step.conclusion==="success","job step "+step.number+": "+step.name);
 need(artifacts.total_count===1&&artifacts.artifacts.length===1,"one original artifact metadata record");
 const a=artifacts.artifacts[0];need(a.id===I.artifact.id&&a.name===I.artifact.name&&a.size_in_bytes===I.artifact.bytes&&a.digest===I.artifact.digest,"original artifact identity metadata");
 const records=log.split("\n").flatMap(line=>{const m=/^\d{4}-\d{2}-\d{2}T\S+ HEPTATORCH_PUBLIC11_PROGRESS_SOURCE_V1 (.*)$/.exec(line);return m?[JSON.parse(m[1])]:[];});
 need(records.length===64&&records.filter(r=>r.kind==="part").length===52,"exact 64 original transport rows and 52 parts");
 function base64(s){if(typeof s!=="string"||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("invalid complete base64");const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let at=0;for(let i=0;i<s.length;i+=4){const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);if(i===s.length-4&&((pad===2&&(b&15)!==0)||(pad===1&&(c&3)!==0)))throw Error("noncanonical base64 padding");const n=a*262144+b*4096+c*64+d;for(const shift of [16,8,0])if(at<out.length)out[at++]=(n>>>shift)&255;}return out;}
 const recovered=[],byName=Object.fromEntries(I.original_files.map(p=>[p.logical_path,p]));let active=null;
 for(const r of records){
  if(r.kind==="begin"){need(active===null&&!recovered.some(x=>x.logical_path===r.path),"unique nonoverlapping begin "+r.path);const p=byName[r.path];need(Boolean(p)&&r.part_bytes_bound===12288&&r.part_count===Math.ceil(p.bytes/12288),"whole bounded begin "+r.path);need(same(pinOnly(r.complete_identity),pinOnly(p)),"begin identity "+r.path);active={path:r.path,p,begin:r,parts:[],bytes:0};}
  else if(r.kind==="part"){need(active!==null&&r.path===active.path&&r.ordinal===active.parts.length&&r.offset_bytes===active.bytes,"contiguous ordered original part "+r.path+" "+r.ordinal);const bytes=base64(r.base64);need(bytes.length>0&&bytes.length<=12288,"bounded part "+r.path+" "+r.ordinal);identity(bytes,r,"original part "+r.path+" "+r.ordinal);active.parts.push(bytes);active.bytes+=bytes.length;}
  else if(r.kind==="end"){need(active!==null&&r.path===active.path&&r.part_count===active.parts.length&&r.part_count===active.begin.part_count&&r.complete_bytes===active.bytes,"complete end "+r.path);const all=new Uint8Array(active.bytes);let at=0;for(const b of active.parts){all.set(b,at);at+=b.length;}identity(all,r.complete_identity,"complete transport "+r.path);need(same(pinOnly(r.complete_identity),pinOnly(active.p)),"published original identity "+r.path);const original=H.utf8(bodies[active.p.role]);need(original.length===all.length&&original.every((v,i)=>v===all[i]),"whole exact original bytes "+r.path);recovered.push({logical_path:r.path,publication:active.p,parts:active.parts.length,identity:H.identity(all)});active=null;}
  else throw Error("unexpected transport kind");
 }
 need(active===null&&recovered.length===6&&same(recovered.map(x=>x.logical_path),I.original_files.map(x=>x.logical_path)),"all six original files completed in order");
 const pre=JSON.parse(bodies.preflight),report=JSON.parse(bodies.source_report),rb=JSON.parse(bodies.readback);
 need(pre.status==="PASS_COMPLETE_SOURCE_INPUTS"&&pre.inputs.length===11&&pre.compiled_python.length===7,"actual eleven input identities and seven compiled CPython sources");
 need(new Set(pre.inputs.map(p=>p.path)).size===11,"eleven distinct inputs");
 for(const p of pre.compiled_python)need(pre.inputs.some(q=>same(p,q)),"compiled source belongs to complete fixed input "+p.path);
 need(same(report.input,pre.complete_control_input)&&same(report.input_identity,pinOnly(pre.input_declaration)),"original source controls bind complete declaration");
 need(report.status==="PASS_PUBLIC11_PROGRESS_SOURCE_CONTROLS"&&report.complete_checks===13&&report.passed_checks===13&&report.failure===null,"actual thirteen SOURCE controls pass");
 need(same(report.checks.map(c=>c.name),pre.complete_control_input.expected_check_names),"all thirteen original control names retained");
 for(const c of report.checks)need(c.status==="PASS"&&c.complete_observed!==undefined&&c.complete_console!==undefined,"original control "+c.name);
 need(report.actual_CPython===true&&report.actual_file_IO===true&&report.actual_original_supervisor_short_processes===2,"actual CPython file IO and two original supervisor processes");
 need(report.actual_Torch===false&&report.actual_native===false&&report.HIA_compiler_executed===false&&report.numerical_tensor_math_performed===false,"original SOURCE execution scope");
 function tokens(s){let quoted=false,escape=false,out="";for(const ch of s){if(quoted){out+=ch;if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')quoted=false;}else if(ch==='"'){quoted=true;out+=ch;}else if(!/\s/.test(ch))out+=ch;}if(quoted)throw Error("unterminated string");return out;}
 function member(s,key){let i=0;while(/\s/.test(s[i]||""))i++;if(s[i++]!=="{")throw Error("object required");let found=null;while(i<s.length){while(/\s/.test(s[i]))i++;if(s[i]==="}")break;if(s[i]!=='"')throw Error("key expected");const begin=i++;for(;i<s.length;i++){if(s[i]==="\\"){i++;continue;}if(s[i]==='"'){i++;break;}}const name=JSON.parse(s.slice(begin,i));while(/\s/.test(s[i]))i++;if(s[i++]!==":")throw Error("colon");while(/\s/.test(s[i]))i++;const start=i;let depth=0,quoted=false,escaped=false;for(;i<s.length;i++){const ch=s[i];if(quoted){if(escaped)escaped=false;else if(ch==="\\")escaped=true;else if(ch==='"')quoted=false;continue;}if(ch==='"')quoted=true;else if(ch==="{"||ch==="[")depth++;else if(ch==="}"||ch==="]"){if(depth===0)break;depth--;}else if(ch===","&&depth===0)break;}if(name===key){if(found!==null)throw Error("duplicate selected key");found=s.slice(start,i).trim();}if(s[i]===","){i++;continue;}if(s[i]==="}")break;throw Error("object boundary");}if(found===null)throw Error("missing selected member "+key);return found;}
 const embedded=member(member(bodies.readback,"complete_original_reports"),"progress-controls");
 need(tokens(embedded)===tokens(bodies.source_report),"all original report tokens including exact integer literals equal retained nested report");
 need(rb.status==="PASS_PUBLIC11_PROGRESS_ACTUAL_CPYTHON_SOURCE_CONTROLS_ONLY"&&rb.public11_progress_source_controls===13,"actual readback success");
 need(rb.complete_primary===null&&rb.complete_validation_failures.length===0&&rb.missing_or_unreadable_files.length===0,"no original validation or retention failure");
 need(same(rb.complete_original_exit_codes,{"progress-controls":0})&&same(rb.actual_workflow_step_outcomes,{SOURCE_INPUTS_OUTCOME:"success",SOURCE_PROGRESS_OUTCOME:"success"}),"actual process exit and step outcomes");
 need(bodies.exit==="0\n"&&bodies.stderr==="","original empty stderr and successful process exit");
 need(rb.files.length===5,"all five original artifact entries");for(let i=0;i<5;i++){const p=I.original_files[i],r=rb.files[i];need(r.path===p.logical_path&&same(pinOnly(r),pinOnly(p)),"readback complete file binding "+p.logical_path);}
 for(const key of ["actual_HIA_compiler","actual_Torch","actual_native","candidate_installation_admitted","full_PyTorch_qualification","numerical_tensor_math_performed","original_reports_modified"])need(rb[key]===false,"actual readback scope "+key);
 need(rb.actual_CPython===true&&rb.original_adapter_unchanged===true&&rb.original_suite_unchanged===true,"actual CPython and retained original suite/adapter");
 const supervisor=report.checks.find(c=>c.name==="actual-original-supervisor-and-interrupted-progress").complete_observed;
 need(Array.isArray(supervisor)&&same(supervisor.map(v=>v.mode),["return","timeout"]),"two actual supervisor modes");
 for(const item of supervisor){const r=item.complete_original_receipt;need(r.started===true&&r.stdout_EOF===true&&r.stderr_EOF===true&&r.cleanup_errors.length===0&&r.running_descendants_after_cleanup.length===0&&r.timeout_seconds===3,"original supervisor clean EOF "+item.mode);need(item.complete_existing_evidence.partial_progress_grants_qualification===false,"partial progress cannot grant qualification "+item.mode);}
 need(supervisor[0].complete_original_receipt.exit_code===0&&supervisor[0].complete_original_receipt.forced_cleanup===false,"normal original supervisor return");
 need(supervisor[1].complete_original_receipt.exit_code===-9&&supervisor[1].complete_original_receipt.forced_cleanup===true&&supervisor[1].complete_original_receipt.timed_out===true,"actual interrupted process preserved");
 return {schema:"heptatorch.public11.actual-source-analysis-return.v1",status:"ACTUAL_CPYTHON_SOURCE13_PASS_FULL_ORIGINAL_EVIDENCE_RETAINED",run_id:I.run_id,job_id:I.job_id,head_sha:I.head_sha,workflow_path:I.workflow_path,complete_input:I,complete_recovered_files:recovered,complete_control_results:report.checks.map((c,i)=>({name:c.name,status:c.status,complete_original_evidence:{file:I.inputs.source_report,json_path:"/checks/"+i}})),checks,check_count:checks.length,scope:{actual_CPython:true,actual_original_supervisor_short_processes:2,actual_file_IO:true,actual_Torch:false,actual_native:false,HIA_compiler_executed:false,numerical_tensor_math_performed:false,full_PyTorch_qualification:false,source_reports_modified:false}};
}
