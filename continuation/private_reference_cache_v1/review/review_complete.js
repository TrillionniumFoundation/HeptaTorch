"use strict";
function reviewPrivateCache(I,F,identity){
 const findings=[];let checks=0;
 function need(ok,label,evidence=null){checks++;if(!ok)throw Error("private-cache review: "+label);findings.push({label,status:"PASS",evidence});}
 function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));}return a===b;}
 function clone(v){return JSON.parse(JSON.stringify(v));}
 function id(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
 function validPin(p){return p&&Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256"&&typeof p.path==="string"&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[a-f0-9]{64}$/.test(p.sha256);}
 const readSeen=new Set();
 function read(p){need(validPin(p),"valid complete pin: "+p.path);const raw=F[p.blob_sha];need(typeof raw==="string","whole body available: "+p.path);if(!readSeen.has(p.blob_sha)){need(same(identity(raw),id(p)),"whole three identities: "+p.path,id(p));readSeen.add(p.blob_sha);}return raw;}
 function parsed(p){return JSON.parse(read(p));}
 function literalCount(s,part){return part.length?s.split(part).length-1:0;}
 function getAt(obj,path){if(path==="$")return obj;const tokens=path.slice(2).split(".");let v=obj;for(const k of tokens){if(!v||!Object.prototype.hasOwnProperty.call(v,k))return {missing:true};v=v[k];}return v;}
 function setAt(obj,path,value,present=true){const tokens=path.slice(2).split(".");let v=obj;for(const k of tokens.slice(0,-1)){if(!Object.prototype.hasOwnProperty.call(v,k))throw Error("missing JSON parent "+path);v=v[k];}if(present)v[tokens.at(-1)]=clone(value);else delete v[tokens.at(-1)];}
 function funcs(raw){const starts=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};for(let i=0;i<starts.length;i++){const start=starts[i].index;let end=i+1<starts.length?starts[i+1].index:raw.length;const rest=raw.slice(start,end);const cut=rest.search(/\n(?:class |if __name__)/);if(cut>=0)end=start+cut+1;out[starts[i][1]]=raw.slice(start,end);}return out;}
 function constant(raw,name){const re=new RegExp("^"+name+"\\s*=\\s*","m"),m=re.exec(raw);if(!m)throw Error("missing constant "+name);let at=m.index+m[0].length;const begin=at;if(raw.slice(at).startsWith("json.loads(")){const encoded=/^json\.loads\(("(?:\\.|[^"\\])*")\)/.exec(raw.slice(at));if(!encoded)throw Error("non-JSON loads literal "+name);return JSON.parse(JSON.parse(encoded[1]));}if(raw[at]!=="{")throw Error("non-object "+name);let depth=0,q=null,esc=false;for(;at<raw.length;at++){const c=raw[at];if(q){if(esc)esc=false;else if(c==="\\")esc=true;else if(c===q)q=null;continue;}if(c==='"'||c==="'"){q=c;continue;}if(c==="{")depth++;if(c==="}"&&--depth===0)return JSON.parse(raw.slice(begin,at+1));}throw Error("unterminated constant "+name);}
 function pinWalk(v,path="$",out=[]){if(v&&typeof v==="object"){if(validPin(v)){out.push({path,pin:v});return out;}if(Array.isArray(v))v.forEach((x,n)=>pinWalk(x,path+"["+n+"]",out));else Object.keys(v).forEach(k=>pinWalk(v[k],path+"."+k,out));}return out;}
 function census(files,count,py,bytes,label){need(Array.isArray(files)&&files.length===count,label+" complete file count",count);need(new Set(files.map(x=>x.path)).size===files.length,label+" unique paths");need(files.filter(x=>x.path.endsWith(".py")).length===py,label+" Python count",py);need(files.reduce((s,x)=>s+x.bytes,0)===bytes,label+" complete byte census",bytes);for(const pin of files)read(pin);}
 need(I.schema==="heptatorch.private-reference.output-cache.review-input.v1","review input schema");
 for(const pin of I.whole_inputs)read(pin);
 for(const join of I.logical_inputs){const combined=join.parts.map(read).join("");need(same(identity(combined),id(join.logical_original)),"exact no-separator logical input reconstruction",join.logical_original);need(F[join.logical_original.blob_sha]===combined,"reviewer sees exact reconstructed logical original");}
 const D=parsed(I.derivation),W=parsed(I.workflow_input),oldW=parsed(I.original_workflow_input);
 need(D.routes.length===23,"all twenty-three complete derivation routes");
 const routeResults=[];let literals=0,occurrences=0,jsonOperations=0;const functionResults=[];
 for(const route of D.routes){
  const before=read(route.before),after=read(route.after);
  if(route.kind==="complete-source-literals"){
   let s=before;
   for(const edit of route.edits){need(typeof edit.before==="string"&&edit.before.length>0&&typeof edit.after==="string"&&Number.isSafeInteger(edit.count)&&edit.count>0,"literal format "+edit.label);need(literalCount(s,edit.before)===edit.count,"literal forward count "+edit.label,edit.count);s=s.split(edit.before).join(edit.after);literals++;occurrences+=edit.count;}
   need(s===after,"complete source forward equality: "+route.after.path);
   for(const edit of [...route.edits].reverse()){need(literalCount(s,edit.after)===edit.count,"literal inverse count "+edit.label,edit.count);s=s.split(edit.after).join(edit.before);}
   need(s===before,"complete source inverse equality: "+route.after.path);
   if(route.after.path.endsWith(".py")){
    const a=funcs(before),z=funcs(after),changed=Object.keys(a).filter(n=>a[n]!==z[n]),added=Object.keys(z).filter(n=>!Object.prototype.hasOwnProperty.call(a,n)),removed=Object.keys(a).filter(n=>!Object.prototype.hasOwnProperty.call(z,n));
    need(removed.length===0,"no original top-level function removed: "+route.after.path);
    let allowed=[],allowedAdded=[];
    if(route.after.path===I.private_boundary.path){allowed=["begin","finish","read"];allowedAdded=["cache_same","environment_updates","canonical_output","cache_identity","prepare_cache","verify_cache_declaration"];}
    else if(route.after.path===I.workflow_programs.runner.path)allowed=["main"];
    else if(route.after.path===I.workflow_programs.read_outputs.path)allowed=["read_source"];
    else if(route.after.path===I.workflow_programs.emit.path)allowed=["main"];
    else if(route.after.path===I.families.comparison.worker.path)allowed=["load_inputs"];
    need(changed.every(n=>allowed.includes(n))&&added.every(n=>allowedAdded.includes(n)),"only explicit function changes: "+route.after.path,{changed,added});
    const retained=Object.keys(a).filter(n=>a[n]===z[n]).map(name=>({name,identity:identity(a[name])}));
    functionResults.push({before:route.before,after:route.after,changed,added,complete_unchanged_functions:retained});
   }
  }else{
   need(route.kind==="complete-JSON-binding","known complete JSON derivation");
   let obj=JSON.parse(before);
   for(const c of route.changes){const current=getAt(obj,c.at);need(c.before_present===false?current?.missing===true:same(current,c.before),"JSON before value "+route.after.path+c.at);setAt(obj,c.at,c.after,c.after_present!==false);jsonOperations++;}
   need(same(obj,JSON.parse(after)),"complete JSON forward equality: "+route.after.path);
   for(const c of [...route.changes].reverse()){const current=getAt(obj,c.at);need(c.after_present===false?current?.missing===true:same(current,c.after),"JSON inverse value "+route.after.path+c.at);setAt(obj,c.at,c.before,c.before_present!==false);}
   need(same(obj,JSON.parse(before)),"complete JSON inverse equality: "+route.after.path);
  }
  routeResults.push({kind:route.kind,before:route.before,after:route.after,groups:route.edits?.length??route.changes.length,whole_forward_equal:true,whole_inverse_equal:true});
 }
 need(routeResults.filter(x=>x.kind==="complete-source-literals").length===14&&routeResults.filter(x=>x.kind==="complete-JSON-binding").length===9,"fourteen source and nine JSON complete routes");
 const privateRaw=read(I.private_boundary),parentRaw=read(I.reference_parent),sourceRaw=read(I.cache_source);
 const parent=constant(parentRaw,"FIXED"),oldParent=constant(read(I.original_reference_parent),"FIXED");
 need(Object.keys(parent).length===19&&same(Object.keys(parent).sort(),Object.keys(oldParent).sort()),"original nineteen fixed parent dependency roles");
 for(const key of Object.keys(parent))need(same(parent[key],key==="private_boundary"?I.private_boundary:oldParent[key]),"parent fixed dependency binding: "+key);
 need(Object.keys(W.reference_fixed_dependencies).length===20,"workflow twenty dependency roles including original layout custody");
 for(const key of Object.keys(parent))need(same(W.reference_fixed_dependencies[key],parent[key]),"workflow/parent shared whole dependency: "+key);
 need(same(W.reference_fixed_dependencies.layout_custody,oldW.reference_fixed_dependencies.layout_custody),"original extra layout-custody role unchanged");
 need(same(W.programs.private_cache_source,I.cache_source)&&same(W.private_cache_source.private_boundary,I.private_boundary),"same shared private module in actual SOURCE and every reference");
 const privateFunctions=funcs(privateRaw);
 need(privateFunctions.begin.includes('initial["environment"]==custody.BASE_ENVIRONMENT')&&privateFunctions.begin.includes('initial["flags"]==dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,')&&privateFunctions.begin.includes('dont_write_bytecode=1,optimize=0)'),"original initial complete BASE3 and isolated child flags remain");
 need(privateFunctions.begin.indexOf("prepare_cache(output,initial)")<privateFunctions.begin.indexOf("os.environ.update(environment_updates(output))")&&privateFunctions.begin.indexOf("os.environ.update(environment_updates(output))")<privateFunctions.begin.indexOf("runpy.run_path"),"declare private cache and exact updates before Torch import");
 need(privateRaw.includes('receipt["actual_process"]==actual')&&privateRaw.includes('actual==dict(initial,environment=dict(initial["environment"],**environment_updates(output)))'),"full process and receipt comparisons retained with exact five declared updates");
 need(!privateRaw.includes("os.environ.pop")&&!privateRaw.includes("del os.environ")&&!privateRaw.includes("os.environ.clear"),"private successor never removes or filters environment");
 need(!privateFunctions.environment_updates.includes("os.environ")&&privateFunctions.environment_updates.includes("TORCHINDUCTOR_CACHE_DIR"),"pure deterministic updates derived from explicit output only");
 need(privateFunctions.prepare_cache.includes("not path.exists() and not path.is_symlink()")&&privateFunctions.prepare_cache.includes("path.mkdir(mode=0o700)")&&privateFunctions.prepare_cache.includes("created_before_Torch_import=True"),"fresh private directory and complete pre-import declaration");
 need(privateFunctions.cache_identity.includes('("st_dev","st_ino","st_mode","st_uid","st_gid")')&&!privateFunctions.cache_identity.includes("st_mtime")&&!privateFunctions.cache_identity.includes("st_nlink"),"stable directory identity allows ordinary cache content changes");
 for(const fn of ["finish","read"])need(privateFunctions[fn].includes("verify_cache_declaration")&&privateFunctions[fn].includes("private_cache_directory"),"complete declared-cache validation in "+fn);
 need(privateRaw.includes('len(prov["checks"])==11')&&privateRaw.includes('all(type(v) is bool and v for v in prov["checks"].values())'),"all original eleven provenance checks retained");
 need(sourceRaw.includes("def run_source(A,custody,repository,output):")&&sourceRaw.includes("def read_source(A,custody,repository,output):"),"fixed actual SOURCE and pure stopped reader APIs");
 need(sourceRaw.includes('control_count=24')&&sourceRaw.includes('positive_count=4,rejection_count=20,same_value_type_variants=5')&&sourceRaw.includes('synthetic_process_fixtures_only=True'),"complete 24 control population and truthful synthetic process scope");
 for(const label of ["preexisting-cache-directory-refused","preexisting-cache-file-refused","preexisting-cache-symlink-refused","same-value-declaration-types-refused","wrong-output-refused","undeclared-environment-refused","wrong-actual-cache-path-refused","changed-process-identity-refused","different-receipt-process-refused"])need(sourceRaw.includes('"'+label+'"'),"required real refusal control: "+label);
 need(sourceRaw.includes("ast.Expression(matches[0].args[0])")&&sourceRaw.includes('n.args[1].value=="complete process identity and only explicit environment updates"'),"SOURCE extracts the one actual final original process predicate");
 need(sourceRaw.includes("after==before")&&sourceRaw.includes('"torch" not in sys.modules')&&sourceRaw.includes('finally:cache.unlink();moved.rename(cache)'),"SOURCE preserves environment, imports no Torch, and restores test symlinks");
 need(sourceRaw.includes('inventory(A,output),value["complete_output_inventory"]')&&sourceRaw.includes('path==output/"report.json":continue'),"stopped reader checks the complete output inventory without self-including report");
 const byPath=new Map(W.files.map(p=>[p.path,p]));
 census(W.files,172,108,8759132,"workflow runtime");
 need(same(W.files.map(p=>p.path),[...W.files.map(p=>p.path)].sort()),"workflow runtime exact Python/codepoint path order");
 const changedShas=new Set(D.routes.filter(r=>r.before.path!==I.workflow.path).map(r=>r.before.blob_sha));
 for(const x of pinWalk({programs:W.programs,families:W.families,reference_fixed_dependencies:W.reference_fixed_dependencies,private_cache_source:W.private_cache_source})){
  need(same(byPath.get(x.pin.path),x.pin),"active complete pin is present in runtime closure: "+x.path,x.pin);
  need(!changedShas.has(x.pin.blob_sha),"no old changed endpoint in active binding: "+x.path);
 }
 const counts={arithmetic:33,unary:76,scalar:462,comparison:504};
 for(const family of ["arithmetic","unary","scalar","comparison"]){
  const f=I.families[family],w=W.families[family],R=parsed(f.reference_input),N=parsed(f.native_input);
  need(same(w.reference.program,f.reference)&&same(w.reference.input,f.reference_input)&&same(w.native.worker,f.worker)&&same(w.native_input,f.native_input),"four explicit workflow endpoints for "+family);
  need(same(constant(read(f.reference),"PARENT_REFERENCE"),I.reference_parent)&&same(R.parent_reference,I.reference_parent)&&same(R.dependencies,parent),"complete shared parent/private dependencies for "+family);
  need(same(R.programs.reference,f.reference),"reference self pin for "+family);
  need(w.reference.complete_Torch_observations===counts[family]&&w.reference.private_children===1&&w.reference.private_child_deadline_seconds===600,"unchanged actual reference population/deadline for "+family,counts[family]);
  const oldRoute=D.routes.find(r=>r.after.path===f.native_input.path),oldN=parsed(oldRoute.before);
  const rows=N.files||N.fixed_checkout_files,originalRows=oldN.files||oldN.fixed_checkout_files;
  const count=N.file_count??N.fixed_checkout_file_count,py=N.python_count??N.python_files??N.fixed_checkout_Python_count,bytes=N.whole_file_bytes??N.full_file_bytes??N.fixed_checkout_bytes;
  census(rows,count,py,bytes,family+" native fixed closure");
  need(rows.length===originalRows.length,"native closure population preserved for "+family,rows.length);
  for(const pin of rows)need(same(byPath.get(pin.path),pin),"native closure is exact workflow subset: "+family+":"+pin.path);
  const refpin=N.reference_program||N.programs?.reference;
  need(same(refpin,f.reference)&&same(N.reference_input,f.reference_input),"native complete reference binding for "+family);
  need(same(N.worker||N.programs.native_worker,f.worker),"native whole self binding for "+family);
  if(N.parent_reference)need(same(N.parent_reference,I.reference_parent),"native parent pin for "+family);
  if(N.reference_parent)need(same(N.reference_parent,I.reference_parent),"native parent pin for "+family);
  if(N.private_reference_dependencies)need(same(N.private_reference_dependencies.private_boundary,I.private_boundary),"unary private dependency exact");
 }
 need(same(parsed(I.families.arithmetic.native_input).complete_client_admission_program,I.families.scalar.worker),"arithmetic loads exact updated scalar admission worker");
 const cworker=read(I.families.comparison.worker);
 need(cworker.includes("Path(__file__).absolute().parents[3]")&&I.families.comparison.worker.path.split("/").length===4,"comparison unchanged depth-three SOURCE repository boundary remains valid");
 for(const family of ["arithmetic","unary","scalar"])need(read(I.families[family].worker).includes("repository"),"explicit repository SOURCE contract retained: "+family);
 for(const key of ["repair_input","repair_programs","repair_fixed_dependencies","recovery_input","recovery_programs","recovery_program_files","retained_commit","retained_tree","retained_files","public_context_fields","source_semantics_commit","actual_oracle_build_commit","client_source","family_order","execution_modes","deadlines_seconds","execution_scope","canonical_import_source","import_successor"])need(same(W[key],oldW[key]),"unchanged workflow contract: "+key);
 need(same(W.programs.native_bridge,oldW.programs.native_bridge)&&same(W.programs.prepare_reference,oldW.programs.prepare_reference)&&same(W.programs.outer,oldW.programs.outer)&&same(W.programs.original_emitter,oldW.programs.original_emitter),"original bridge/preparation/supervisor/emitter exact");
 need(W.console.one_shared_budget_bytes===2097152&&same(W.console.original_complete_or_index_emitter,oldW.console.original_complete_or_index_emitter),"single original two-MiB complete-or-index budget");
 for(const [mode,total]of [["source",46],["native",151]]){need(W.console.roles[mode].length===total&&same(W.console.roles[mode].slice(0,oldW.console.roles[mode].length),oldW.console.roles[mode]),"all original console roles retained in order: "+mode,total);need(new Set(W.console.roles[mode].map(r=>r[0])).size===total,"unique complete console roles: "+mode);}
 const runner=read(I.workflow_programs.runner),reader=read(I.workflow_programs.read_outputs);
 need(runner.indexOf("cache_source.run_source")<runner.indexOf('import_source = W["canonical_import_source"]'),"actual shared SOURCE executes before canonical/client/reference work");
 need(reader.includes('cache_source.read_source(A, custody, root, scope / "private-cache-source")')&&reader.includes('A.same(A.decode(custody.read(scope / "complete-private-cache-source.json")), cache)'),"whole stopped shared SOURCE result matched to original saved return");
 const wf=read(I.workflow),oldwf=read(I.original_workflow);
 const blocks=[...wf.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]+\n)+)/gm)].map(m=>m[1].trim().split("\n").map(s=>s.trim().replace(/^\//,"")));
 need(blocks.length===4,"both jobs retain separate current/retained checkouts");
 const expectedCurrent=[...W.files.map(p=>p.path),I.workflow_input.path,I.workflow.path].sort();
 need(new Set(expectedCurrent).size===174&&blocks.filter(x=>same(x,expectedCurrent)).length===2,"two exact 174-path current checkouts");
 const oldblocks=[...oldwf.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]+\n)+)/gm)].map(m=>m[1].trim().split("\n").map(s=>s.trim().replace(/^\//,"")));
 const retained=oldblocks.filter(x=>x.length===68);
 need(retained.length===2&&blocks.filter(x=>x.length===68).every((x,n)=>same(x,retained[n])),"both complete original 68-path retained checkouts unchanged");
 need(literalCount(wf,I.workflow_input.sha256)===4,"four CLI complete-input SHA bindings");
 const stepNames=s=>[...s.matchAll(/^      - name: (.*)$/gm)].map(m=>m[1]);
 need(same(stepNames(wf),stepNames(oldwf)),"original ordered workflow step names unchanged");
 const timeLines=s=>s.split("\n").filter(l=>/timeout-minutes:|timeout --|--kill-after|cancel-in-progress:|runs-on:/.test(l));
 need(same(timeLines(wf),timeLines(oldwf)),"original job/platform/timeout/cancellation guards unchanged");
 const diag=parsed(I.original_failure.diagnostic),receipt=parsed(I.original_failure.receipt);
 need(diag.status==="ORIGINAL_COMPLETE_PROCESS_IDENTITY_GUARD_REJECTED"&&diag.actual_matches_expected===false&&diag.receipt_matches_actual===true,"original failure retained as failure");
 need(diag.actual_vs_expected.length===1&&same(diag.actual_vs_expected[0].path,["environment","TORCHINDUCTOR_CACHE_DIR"])&&diag.actual_vs_expected[0].left==="/tmp/torchinductor_runner"&&diag.actual_vs_expected[0].left_present===true&&diag.actual_vs_expected[0].right_present===false,"actual unique original process mismatch is undeclared cache");
 need(same(diag.receipt_actual_process,diag.actual_process)&&same(receipt.actual_process,diag.actual_process),"complete independent actual receipt and diagnostic process identity");
 need(Object.keys(receipt.checks).length===11&&Object.values(receipt.checks).every(v=>v===true),"original diagnostic reached all eleven true provenance checks");
 need(same(diag.initial_process.environment,{PATH:"/bin:/usr/bin",LANG:"C.UTF-8",LC_ALL:"C.UTF-8"}),"actual original initial environment was exact BASE3");
 need(diag.original_guard_relaxed===false&&diag.numerical_reference_started===false&&diag.original_begin_returned===false,"historical numeric/reference success never inferred");
 return {schema:"heptatorch.private-reference.output-cache.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_DERIVATION_ONLY",
  candidate_execution:{actual_CPython:false,actual_Torch:false,actual_HIA:false,native_numeric_qualification:false,full_PyTorch_qualification:false},
  check_count:checks,whole_unique_inputs:readSeen.size,whole_unique_input_bytes:[...readSeen].reduce((s,k)=>s+identity(F[k]).bytes,0),
  complete_routes:routeResults,literal_groups:literals,literal_occurrences:occurrences,JSON_operations:jsonOperations,
  unchanged_function_evidence:functionResults,complete_runtime_input:I.workflow_input,complete_workflow:I.workflow,
  original_failure:I.original_failure,findings};
}
