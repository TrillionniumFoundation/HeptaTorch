function createTrainingCustodyFinitePeer(U){
"use strict";
const block=function block(s,n,indent){const a=s.split("\n"),h=" ".repeat(indent)+"def "+n+"(";const k=a.findIndex(x=>x.startsWith(h));if(k<0)throw Error(n);let j=k+1;for(;j<a.length;j++){if(a[j].trim()&&!a[j].trimStart().startsWith("#")&&a[j].search(/\S/)<=indent)break;}return a.slice(k,j).join("\n")+"\n";};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pin=(x)=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
function jsonEqual(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return eq(ak,bk)&&ak.every(k=>jsonEqual(a[k],b[k]));}
async function review(I,read,capture){
 const checks=[],reads=[],cache=new Map();
 const need=(v,n)=>{checks.push({name:n,passed:!!v,domain:"SOURCE"});if(!v)throw Error(n);};
 for(const p of I.sources){const raw=await read(pin(p));need(eq(U.identity(raw),pin(p)),"whole source "+p.blob_sha);cache.set(p.blob_sha,raw);reads.push({...pin(p),whole:true});}
 const rows=I.changes;
 const row=(path)=>{const r=rows.find(r=>r.path===path);need(!!r,"fixed changed path "+path);return r;};
 const raw=(path,side)=>cache.get(row(path)[side].blob_sha);
 const native="tools/current_runtime/main3908_unified_training_native_v1/";
 const pub="tools/public_tensor_training_main3908_v1/";
 const tests="tests/public_tensor_training_main3908_v1/";
 const helper=cache.get(I.custody.blob_sha);
 const old=block(helper,"read",0),runner=raw(tests+"run.py","after"),adapter=block(runner,"read_reference_custody",0);
 const marker="    repo,out,execution=map(Path,(repository,directory,execution));capsule=out/'reference-custody'\n";
 need(old.split(marker).length===2&&adapter.split(marker).length===2,"complete original reader header boundary");
 let rebuilt=old.slice(0,old.indexOf(marker))+adapter.slice(adapter.indexOf(marker));
 const small=[];
 function edit(before,after,name){need(rebuilt.split(before).length===2,"unique adaptation inverse "+name);small.push({name,before,after});rebuilt=rebuilt.replace(before,after);}
 edit("    require(script_relative==\"tests/public_tensor_training_main3908_v1/worker.py\",\n            'fixed unified reference worker role')",
 "    require(script_relative.startswith('tests/') and script_relative.endswith('/reference.py')\n            and '..' not in PurePosixPath(script_relative).parts,'fixed reference script role')","worker role");
 const start=rebuilt.indexOf("    expected=[str(reference_python)"),end=rebuilt.indexOf("    require(argv==expected");
 const os=old.indexOf("    signbit="),oe=old.indexOf("    require(argv==expected");
 need(start>0&&end>start&&os>0&&oe>os,"independent complete argv regions");
 edit(rebuilt.slice(start,end),old.slice(os,oe),"complete21 argv");
 edit("intent['timeout_seconds']==600","intent['timeout_seconds']==300","exact600 timeout");
 edit("helper=bind(Path(H.__file__))","helper=bind(Path(__file__))","complete original helper path");
 edit("stat.S_IMODE(Path(H.__file__).stat().st_mode)","stat.S_IMODE(Path(__file__).stat().st_mode)","complete original helper mode");
 edit("\n    return result\n\n","\n    return result\n\n\n","exact enclosing top-level separator");
 need(rebuilt===old,"entire original custody reader recovered; all other predicates and delegates unchanged");
 for(const token of ["require=H.require;normalized_absolute=H.normalized_absolute;sha=H.sha",
 "read_reference=H.read_reference;read_wheel_entities=H.read_wheel_entities",
 'population in ("optimizer","linear","cumsum","training")',
 'sha(bind(Path(repository)/"tools/public_tensor_training_main3908_v1/contract.json"))',
 '==contract_sha256','allow=False']){
  need(adapter.slice(0,adapter.indexOf(marker)).includes(token),"explicit typed adapter header "+token);
 }
 const oldMain=block(raw(tests+"run.py","before"),"main",0),newMain=block(runner,"main",0);
 const callA=String.raw`custody=H.read(ROOT,child,process_root,value,bound,
                        "tests/public_tensor_training_main3908_v1/worker.py",False)`;
 const callB=String.raw`custody=read_reference_custody(H,ROOT,child,process_root,value,bound,
                        reference_python=str(a.reference_python.resolve(strict=True)),
                        contract_sha256=a.contract_sha256,installation=a.installation,
                        build=a.build,dtype_runtime=a.dtype_runtime,
                        native_repository=a.repository,population=population)`;
 need(newMain.split(callB).length===2&&newMain.replace(callB,callA)===oldMain,
      "entire original public main differs only at the explicit custody call");
 need(!runner.includes("H.read("),"no surviving incompatible old envelope call");
 const worker=cache.get(I.worker.blob_sha);
 for(const token of ['helper.begin(ROOT,out,Path(__file__),False)','--population','--backend','--side'])
  need(worker.includes(token),"unchanged actual worker boundary "+token);
 const controls=raw(tests+"protocol_controls.py","after");
 const oldControl=raw(tests+"protocol_controls.py","before");
 const oldRun=block(oldControl,"run",0),newRun=block(controls,"run",0);
 need(newRun.replace('    custody=reference_custody_controls(C,inputs,spec)\n',"")
  .replace('        complete_reference_custody_controls=custody,\n',"")===oldRun+"\n",
  "entire original protocol control run and original controls retained");
 const model=block(controls,"reference_custody_controls",0);
 for(const token of ['ast.parse(runner).body','node.name=="read_reference_custody"',
 'exec(compile(ast.Module(body=selected,type_ignores=[])',
 '"NON_NATIVE_EXACT_CUSTODY_ENVELOPE"',
 'for population in ("optimizer","linear","cumsum","training"):positive(population)',
 'read_reference=core,read_wheel_entities=wheel',
 'original_core_functions_executed=False','actual_process_started=False',
 'original.read(repo,child,execution,report,bind,worker_path,False)',
 'def bind(path,expected=None):','def core(read_raw,core_report,core_context,observed):',
 'def wheel(local_repo,local_capsule,callback,observed):'])
  need(model.includes(token),"future real-AST explicit NON_NATIVE control "+token);
 const common=cache.get(I.common.blob_sha);
 need(eq(U.identity(common),pin(I.common)),"complete native common identity");
 const beforeElf=raw(native+"elf.py","before"),elf=raw(native+"elf.py","after");
 const oldGuard=I.old_common_guard;
 need(beforeElf.split(oldGuard).length===2&&beforeElf.replace(oldGuard,I.common.sha256)===elf,
      "ELF source differs only in one complete common fingerprint");
 need(block(beforeElf,"audit_object",0)===block(elf,"audit_object",0),
      "whole ELF machine-code ranges, all source-call relocation multiset and EOF predicates unchanged");
 const N0=JSON.parse(raw(native+"contract.json","before")),N=JSON.parse(raw(native+"contract.json","after"));
 const restoredN=JSON.parse(JSON.stringify(N));restoredN.local_inputs["elf.py"]=N0.local_inputs["elf.py"];
 need(jsonEqual(restoredN,N0),"native template only follows exact ELF source pin");
 need(eq(pin(N.local_inputs["common.py"]),pin(I.common))&&eq(pin(N.local_inputs["elf.py"]),pin(row(native+"elf.py").after)),
      "actual imported common and ELF contract full pin join");
 const P=JSON.parse(raw(pub+"contract.json","after")),S=JSON.parse(raw(pub+"package/heptatorch/profiles/training-source-spec.json","after"));
 need(P.native_execution_enabled===false&&P.actual_native_qualification===null&&P.actual_Torch_qualification===null
  &&P.old_image_qualification_transferred===false,"SOURCE declarations do not grant native or Torch qualification");
 need(eq(pin(P.native_contract),pin(row(native+"contract.json").after)),"public native contract exact full pin");
 need(raw(pub+"package/heptatorch/profiles/training-native-source-contract.json","after")===raw(native+"contract.json","after"),
      "installed native template is byte-identical to corrected native source");
 for(const [path,p] of Object.entries(P.production_files)){const r=rows.find(x=>x.path===path);if(r)need(eq(pin(p),pin(r.after)),"active production full pin "+path);}
 for(const [name,p] of Object.entries(P.installed_package)){const r=rows.find(x=>x.path===p.path);if(r)need(eq(pin(p),pin(r.after)),"active installed full pin "+name);}
 const sourceSpecPath=pub+"package/heptatorch/profiles/training-source-spec.json";
 const rt=pub+"package/heptatorch/tensors.py",sp=row(sourceSpecPath);
 need(raw(rt,"before").split(sp.before.sha256).length===2&&raw(rt,"before").replace(sp.before.sha256,sp.after.sha256)===raw(rt,"after"),
      "whole Runtime only its one _SPEC literal changes; every Owner and Tensor method is unchanged");
 const profile=JSON.parse(raw(pub+"package/heptatorch/profiles/training-runtime.json","after"));
 need(profile.native===null&&profile.activation===null,"installed runtime profile stays unactivated");
 const wf=I.workflow,bw=raw(wf,"before"),aw=raw(wf,"after");let converted=bw;
 for(const r of rows){if(r.path===wf)continue;for(const k of ["blob_sha","sha256"]){if(r.before[k]!==r.after[k])converted=converted.split(r.before[k]).join(r.after[k]);}}
 need(converted===aw,"whole workflow changes only exact current identity literals");
 const runScalars=(text)=>{const lines=text.split("\n"),a=[];for(let i=0;i<lines.length;i++){const m=/^(\s*)run:\s*\|/.exec(lines[i]);if(m){const d=m[1].length,b=[];for(i++;i<lines.length;i++){const l=lines[i];if(l.trim()&&l.length-l.trimStart().length<=d){i--;break;}b.push(l);}const nonempty=b.filter(x=>x.trim());const indent=Math.min(...nonempty.map(x=>x.length-x.trimStart().length));while(b.length&&!b[b.length-1].trim())b.pop();a.push(b.map(x=>x.slice(Math.min(indent,x.length))).join("\n")+"\n");}}return a;};
 const runs=runScalars(aw);need(runs.every(x=>x.length<=21000),"every complete workflow run scalar under21000");
 const sameSkeleton=s=>s.replace(/[0-9a-f]{64}/g,"SHA256").replace(/[0-9a-f]{40}/g,"GIT");
 need(sameSkeleton(aw)===sameSkeleton(bw),"all workflow steps, process limits, scripts and predicates remain byte-identical apart from pins");
 const result={schema:"heptatorch.training-custody-finite-independent-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW",
 scope:"Complete adapter inverse, actual caller and future CPython control interfaces, ELF unchanged semantics and active pin cascade; no author-suite replay",
 checks,check_count:checks.length,complete_source_reads:reads,
 complete_custody_adapter:adapter,complete_original_reader:old,complete_adapter_inverse_regions:small,
 complete_runtime_after:pin(row(rt).after),complete_workflow_after:pin(row(wf).after),
 workflow_run_count:runs.length,maximum_decoded_literal_run_scalar:Math.max(...runs.map(x=>x.length)),
 qualifications:{actual_CPython:false,actual_native:false,actual_Torch:false,original_custody_core_executed:false,
 future_CPython34_controls_executed:false,old_scope_restarted:false,refs_written:false},
 finding:null};
 const output=JSON.stringify(result,null,2)+"\n";await capture(output);return output;
}
return{review};
}