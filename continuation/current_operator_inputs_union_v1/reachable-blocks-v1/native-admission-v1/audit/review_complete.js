(async function reviewUnifiedAdmission(readWholePinnedBlob, identityUTF8) {
const DP={"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-admission-v1/complete-adapter-derivation.json","blob_sha":"ea834d4ee29cd3dad6463ca793bc26c7d0b1c80c","bytes":178052,"sha256":"351e5f1ac75282a24cf5ddf3b921c809323cb2783a985f87924dc6ad2cbd9935"}, checks=[], facts=[], cache=new Map();
const need=(ok,s)=>{if(!ok)throw Error(s);checks.push(s);};
const canon=v=>Array.isArray(v)?"["+v.map(canon).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}":JSON.stringify(v);
const same=(a,b)=>canon(a)===canon(b);
async function accept(p,r){need(typeof r==="string","whole UTF8 "+p.path);const x=await identityUTF8(r);need(x.blob_sha===p.blob_sha&&x.bytes===p.bytes&&x.sha256===p.sha256,"whole3ID "+p.path+"@"+p.blob_sha);cache.set(p.path+"@"+p.blob_sha,r);facts.push(p);return r;}
async function read(p){const k=p.path+"@"+p.blob_sha;return cache.has(k)?cache.get(k):accept(p,await readWholePinnedBlob(p));}
const count=(s,t)=>s.split(t).length-1;
function replay(a,edits,b,label){let s=a;for(let i=0;i<edits.length;i++){const e=edits[i];need(Object.keys(e).sort().join(",")==="count,new,old"&&typeof e.old==="string"&&typeof e.new==="string"&&e.old.length>0&&e.new.length>0&&e.old!==e.new&&Number.isInteger(e.count)&&e.count>0,label+" descriptor "+i);need(count(s,e.old)===e.count,label+" forward "+i);s=s.split(e.old).join(e.new);}need(s===b,label+" whole forward");for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(count(s,e.new)===e.count,label+" inverse "+i);s=s.split(e.new).join(e.old);}need(s===a,label+" whole inverse");}
function section(s,n,kind="def"){const m=new RegExp("^"+kind+" "+n+"(?:\\(|:)","m").exec(s);need(!!m,"whole named "+kind+" "+n);const t=s.slice(m.index+m[0].length),e=/\n(?=def |class |if __name__)/.exec(t);return s.slice(m.index,e?m.index+m[0].length+e.index+1:s.length);}
const D=JSON.parse(await read(DP));
for(let i=0;i<D.program_routes.length;i++){const r=D.program_routes[i];replay(await read(r.before),r.edits,await read(r.after),"program "+i);}
need(D.program_routes.length===7&&D.program_routes.reduce((n,r)=>n+r.edits.length,0)===22,"seven whole routes22 literal groups");
const Q=JSON.parse(await read(D.original_Q_functions)),qr=await read(Q.original_program),initial=await read(Q.current_program);
for(const [a,b] of [["source_state","source_state_bound"],["read_complete","read_cold_bound"]]){need(section(qr,a)===Q.original_functions[a],"original Q "+a);need(section(initial,b)===Q.current_functions[b]+"\n","initial Q "+b);replay(Q.original_functions[a],Q.edits[a],Q.current_functions[b],"Q "+a);}
const P=JSON.parse(await read(D.preflight_functions)),pd=P.complete_functions,ps=await read(pd.original),pf=await read(pd.parent),corrected=await read(P.final_admission);
const names={environment:"syntax_environment_bound",contract:"syntax_contract_bound",read_complete:"syntax_read_complete_bound",read_python:"read_python_child"};
for(const n of Object.keys(names)){need(section(n==="read_python"?pf:ps,n)===pd.sources[n],"original preflight "+n);replay(pd.sources[n],pd.edits[n],pd.after[n],"preflight "+n);need(section(corrected,names[n])===pd.after[n]+"\n","current preflight "+n);}
replay(await read(P.initial_admission),P.whole_program_edits,corrected,"whole preflight correction");
const current=await read(D.current_shared_program);
for(const n of ["source_state_bound","read_cold_bound"])need(section(current,n)===section(initial,n),"final Q unchanged "+n);
for(const n of Object.values(names))need(section(current,n)===section(corrected,n),"final preflight unchanged "+n);
need(section(current,"consume").includes("parent_context=False")&&section(current,"consume_parent").includes("parent_context=True")&&section(current,"read_original_parent").includes("dict(os.environ) == BASE3")&&section(current,"read_original_parent").includes("cold = Q.read_complete(")&&section(current,"read_original_parent").includes("syntax = F.read_python("),"explicit original parent and exact BASE3 child paths");
for(const p of D.protected_functions){const a=await read(p.before),b=await read(p.after);need(p.names.length===14,p.family+"14 whole protected functions");for(const n of p.names)need(section(a,n)===section(b,n),p.family+" whole unchanged "+n);for(const n of p.classes)need(section(a,n,"class")===section(b,n,"class"),p.family+" whole class "+n);}

const oldI=JSON.parse(await read(D.original_workloads.inputs_input)),I=JSON.parse(await read(D.current_workloads.inputs_input));
const oldT=JSON.parse(await read(D.original_workloads.dtype_input)),T=JSON.parse(await read(D.current_workloads.dtype_input));
const K=JSON.parse(await read(D.shared_input));
need(same(K.programs.admission,D.current_shared_program),"shared whole self identity");
for(const [a,b,k] of [[oldI,I,"dependencies"],[oldT,T,"fixed"]]){need(Object.keys(b[k]).length===Object.keys(a[k]).length+2,k+" only shared roles added");for(const n of Object.keys(a[k]))need(same(a[k][n],b[k][n]),k+" retained whole pin "+n);need(same(b[k].shared_admission,D.current_shared_program)&&same(b[k].shared_input,D.shared_input),k+" shared exact pins");}
const ei=JSON.parse(JSON.stringify(oldI));ei.dependencies=I.dependencies;ei.programs=I.programs;ei.public_scope.all_source_outputs=506;ei.public_scope.source_call_sites=22398;need(same(ei,I),"inputs complete JSON only declared fields differ");
const et=JSON.parse(JSON.stringify(oldT));et.fixed=T.fixed;et.programs=T.programs;need(same(et,T),"dtype complete JSON only fixed/program fields differ");
need(I.inputs_cases===35&&I.inputs_all_steps===57&&I.inputs_backward_attempts===48&&I.original_None_cases===28&&I.original_None_backward_attempts===46&&I.original_None_refusals===2,"all35/57/48+28/46+2 retained");
need(same(T.counts,{cases:168,identity_calls:42,cross_dtype_calls:126,portable_numeric_domain_calls:166,unqualified_float_to_i64_calls:2,declared_calls:925,actual_frames:926,owner_observations:1851}),"all168/166/42 and original925/926/1851 retained");
const W=JSON.parse(await read(D.originals.workflow_input)),m=new Map(W.files.map(p=>[p.path,p]));
for(const p of [D.originals.workflow_input,D.current_shared_program]){need(!m.has(p.path)||same(m.get(p.path),p),"shared exact path "+p.path);m.set(p.path,p);}
const sf=[...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
need(same(sf,K.files)&&K.file_count===336&&K.python_count===176&&K.full_file_bytes===sf.reduce((n,p)=>n+p.bytes,0),"all336/176 preserve original334");
const C=JSON.parse(await read(D.closure)),NW=JSON.parse(await read(C.originals.inputs_workflow_input)),DW=JSON.parse(await read(C.originals.dtype_workflow_input)),cm=new Map();
for(const p of [...K.files,...NW.files,...DW.files,D.shared_input,I.programs.native,D.current_workloads.inputs_input,T.programs.worker,D.current_workloads.dtype_input,C.originals.inputs_workflow_input,C.originals.dtype_workflow_input]){need(!cm.has(p.path)||same(cm.get(p.path),p),"complete ancestral path "+p.path);cm.set(p.path,p);}
const cf=[...cm.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
need(same(cf,C.files)&&C.file_count===529&&C.python_count===268&&C.bytes===44242450,"complete529/268/44242450 retained closure");
const wheel=JSON.parse(await read(D.whole_wheel_parts));let wr="";for(const p of wheel.parts)wr+=await read(p);await accept(wheel.logical_original,wr);
for(let i=0;i<C.files.length;i+=4){const batch=C.files.slice(i,i+4),results=await Promise.allSettled(batch.map(p=>cache.has(p.path+"@"+p.blob_sha)?Promise.resolve(cache.get(p.path+"@"+p.blob_sha)):readWholePinnedBlob(p)));for(let j=0;j<batch.length;j++){need(results[j].status==="fulfilled","complete ordered read "+batch[j].path);if(!cache.has(batch[j].path+"@"+batch[j].blob_sha))await accept(batch[j],results[j].value);}}
const UI=JSON.parse(await read(D.client_delta_chain.operator_input)),OI=JSON.parse(await read(D.client_delta_chain.ordered_input)),nd=JSON.parse(await read(D.client_delta_chain.none)),od=JSON.parse(await read(D.client_delta_chain.inputs_ordered));
need(same(nd.after14,UI.final_client14)&&nd.edits.length===2&&od.edits.length===4,"whole dtype/None/ordered chain endpoints");
const bp=C.files.find(p=>p.blob_sha===nd.before14["heptatorch/_tensor.py"].blob_sha),ap=C.files.find(p=>p.blob_sha===OI.expected_client14["heptatorch/_tensor.py"].blob_sha);
need(!!bp&&!!ap,"complete a201 and9bf carriers");
replay(await read(bp),nd.edits.map(r=>({old:r.before,new:r.after,count:r.occurrences})).concat(od.edits),await read(ap),"whole six-literal Tensor");
for(const n of Object.keys(nd.before14).filter(x=>x!=="heptatorch/_tensor.py"))need(same(nd.before14[n],OI.expected_client14[n]),"other13 complete client identity "+n);
return {schema:"heptatorch.unified53.native-admission.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_ADMISSION_INTERFACE_ONLY",complete_checks:checks,check_count:checks.length,whole_files:facts,whole_file_versions:facts.length,whole_bytes:facts.reduce((n,p)=>n+p.bytes,0),current_runtime_file_count:529,original_workloads_preserved:true,original_GC_cleanup_gate_unchanged:true,final_caller_and_workflow_not_part_of_this_package:true,actual_CPython:false,actual_HIA:false,actual_Torch:false,numeric_qualification:false,full_PyTorch_qualification:false};
})