function checkSaved2090(raw,h,lossless){
 const need=(v,m)=>{if(!v)throw Error(m)},can=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(can):Object.fromEntries(Object.keys(v).sort().map(k=>[k,can(v[k])]))):v,same=(a,b)=>JSON.stringify(can(a))===JSON.stringify(can(b));
 const pin=t=>{const b=h.utf8(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)}},three=r=>Object.fromEntries(["bytes","sha256","git_blob_sha1"].map(k=>[k,r[k]]));
 need(same(pin(raw),{bytes:25325242,sha256:"25b1771f05d256523b824ff8a95e33b74593449ead3abd0f31275fcaccd81fb0",git_blob_sha1:"6f1b54323300f49dc224505eebd6028a573b3731"}),"whole capsule");
 const c=lossless(raw),o=c.complete_objects,P={},repo=n=>o[c.repository_files[n]],out=n=>o[c.original_SOURCE_files[n]],rev=n=>o[c.review_files[n]],N="tools/ci/typed_saved2090_cold_v1",O="tools/ci/typed_chain2077_add_layout_cold_v1",WF=".github/workflows/typed-saved2090-source-cold.yml";
 for(const[k,t]of Object.entries(o)){P[k]=pin(t);need(P[k].git_blob_sha1===k,"whole object");}need(Object.keys(o).length===84,"84");
 for(const[path,r]of Object.entries(c.original_full_physical_records)){const p=r.physical;need(r.path===path&&same(three(r),P[r.git_blob_sha1])&&p.length===7&&p[2]===r.bytes&&(p[3]&61440)===32768&&(p[3]&4095)===r.mode&&p[6]===1,"original physical and body");for(const i of[4,5])need(Number.isSafeInteger(p[i])||/^\d+$/.test(p[i].__hepta_exact_integer_v1__),"lossless ns");}
 const im=JSON.parse(rev("source-input-manifest.json")),pm=JSON.parse(rev("publication-manifest.json")),di=JSON.parse(rev("complete-module-inverse.json"));
 need(Object.keys(im.inputs).length===30&&pm.length===9&&same(pm,c.production_manifest),"complete manifests");
 for(const[n,p]of Object.entries(im.inputs))need(same(n.endsWith(".tar.xz")?c.external_binary_inputs[0].identity:pin(repo(n)),p),"input "+n);
 for(const r of pm)need(r.mode==="100644"&&same(pin(repo(r.path)),three(r)),"new leaf");
 const lines=t=>t.match(/[^\n]*\n|[^\n]+$/g)||[];
 for(const m of di.modules){need(same(pin(m.before),m.before_pin)&&same(pin(m.after),m.after_pin)&&repo(m.path)===m.after,"module endpoints");let a=lines(m.after);for(const e of [...m.edits].reverse()){need(a.slice(e.after_start,e.after_end).join("")===e.after,"inverse slice");a.splice(e.after_start,e.after_end-e.after_start,...lines(e.before));}need(a.join("")===m.before,"whole inverse");a=lines(m.before);for(const e of [...m.edits].reverse()){need(a.slice(e.before_start,e.before_end).join("")===e.before,"forward slice");a.splice(e.before_start,e.before_end-e.before_start,...lines(e.after));}need(a.join("")===m.after,"whole forward");}need(di.modules.length===6,"six inverses");
 function fn(t,n){const a=lines(t),i=a.findIndex(x=>x.startsWith("def "+n+"("));need(i>=0,"function");let j=i+1;while(j<a.length&&(!a[j].trim()||/^[ \t]/.test(a[j])))j++;while(j>i+1&&!a[j-1].trim())j--;return a.slice(i,j).join("");}
 let helpers=0;for(const[g,hs]of Object.entries(di.unchanged_helpers)){const f={build:"build.py",source:"source.py",pair:"pair.py",artifacts38:"artifacts38.py"}[g];for(const[n,p]of Object.entries(hs)){const b=fn(di.original_parent_package_full_files[O+"/"+f],n),a=fn(repo(N+"/"+f),n);need(a===b&&same(pin(a),p),"whole helper "+n);helpers++;}}need(helpers===37,"all37");
 function split(t){const i=t.indexOf("fn "),header=t.slice(0,i),order=[],b={};for(const m of t.slice(i).matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\n[\s\S]*?^end\n/gm)){need(!(m[1]in b),"unique");order.push(m[1]);b[m[1]]=m[0];}need(header+order.map(n=>b[n]).join("")===t,"full source coverage");return{header,order,b};}
 const pt=repo("tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta"),nt=repo("tools/current_runtime/typed_saved219_v1/aggregate.hepta"),p=split(pt),n=split(nt),ct=JSON.parse(repo(N+"/source-contract.json")),iv=JSON.parse(repo(N+"/whole-inverse.json"));
 need(p.order.length===2077&&n.order.length===2090&&p.header===n.header&&same(pin(pt),ct.parent)&&same(pin(nt),ct.candidate),"complete source endpoints");
 const changed=p.order.filter(k=>p.b[k]!==n.b[k]),added=n.order.filter(k=>!(k in p.b));
 need(same(changed,["command","so_audit_records"])&&same(changed,ct.changed_function_names)&&same(added,ct.added_function_names)&&added.length===13&&same(n.order,p.order.flatMap(k=>k==="command"?[...added,k]:[k])),"physical order and exact delta");
 for(const k of p.order){need(p.b[k].split("\n")[0]===n.b[k].split("\n")[0],"old signature");if(!changed.includes(k))need(p.b[k]===n.b[k],"retained body");}
 need(iv.unchanged_full_functions.length===2075,"2075");
 for(const r of iv.unchanged_full_functions)need(same({name:r.name,...pin(p.b[r.name])},r),"unchanged whole pin");
 for(const r of iv.replacements)need(r.before===p.b[r.name]&&r.after===n.b[r.name],"replace whole");
 for(const r of iv.additions)need(r.body===n.b[r.name],"add whole");
 for(const k of [...changed,...added])need(same(pin(n.b[k]),ct.functions_full_identity[k]),"15 pins");
 need(iv.header+p.order.map(k=>changed.includes(k)?iv.replacements.find(r=>r.name===k).before:n.b[k]).join("")===pt,"whole source inverse");
 need(iv.header+n.order.map(k=>added.includes(k)?iv.additions.find(r=>r.name===k).body:changed.includes(k)?iv.replacements.find(r=>r.name===k).after:p.b[k]).join("")===nt,"whole source forward");
 need(n.b.typed_saved219_previous_command.replace("fn typed_saved219_previous_command(","fn command(")===p.b.command,"retained command");
 const si=JSON.parse(repo("tools/current_runtime/typed_saved219_v1/whole-inverse.json"));
 need(same(si.original_order,p.order)&&si.replaced.length===2&&si.added.length===13&&si.full_derivations.length===4,"original scope inverse");
 for(const r of si.replaced)need(r.before===p.b[r.name]&&r.after===n.b[r.name],"scope replacement");for(const r of si.added)need(r.body===n.b[r.name],"scope added");for(const r of si.full_derivations)need(r.before===p.b[r.parent||r.name]&&r.after===n.b[r.name],"four full derivations");
 const r=lossless(out("report.json")),records=c.original_full_physical_records;
 need(r.status==="PASS_FORMAL_SOURCE_ONLY"&&r.functions===2090&&r.blocks===22845&&r.instructions===90104&&r.units===38&&r.unchanged_functions===2075,"actual SOURCE");
 need(Object.keys(r.bound_input_inventory).length===25&&Object.keys(r.generated_input_inventory).length===44&&Object.keys(r.complete_output_inventory).length===47&&Object.keys(c.original_SOURCE_files).length===48,"all SOURCE populations");
 for(const field of["bound_input_inventory","generated_input_inventory"])for(const[k,v]of Object.entries(r[field]))need(same(v,records[k]),"recorded physical identity");
 for(const[k,v]of Object.entries(r.complete_output_inventory))need(same(v,records[c.original_source_output+"/"+k])&&same(pin(out(k)),three(v)),"original output");
 need(out("source.hepta")===nt&&out("partition/runtime.hepta")===nt,"actual source copies");
 const pr=JSON.parse(repo(N+"/expected-partition.json")),mf=JSON.parse(out("partition/manifest.json"));need(same(pr.manifest,mf)&&pr.units.length===38,"whole manifest");
 for(let i=0;i<38;i++){let a=mf.units[i],b=pr.units[i];need(a.name===b.name&&a.sha256===b.sha256&&same(pin(out("partition/"+a.path)),three(b)),"complete partition");}
 const s=r.stages[0],q=lossless(out("processes/partition/runner.json"));need(r.stages.length===1&&s.label==="partition"&&s.timeout_seconds===60&&same(s.actual.original,q)&&same(s.command,q.argv)&&q.started&&q.exit_code===0&&q.stdout_EOF&&q.stderr_EOF&&!q.forced_cleanup&&!q.cleanup_errors.length&&!q.running_descendants_after_cleanup.length,"original complete partition receipt");
 for(const k of["stdout","stderr"]){const b=pin(out("processes/partition/runner."+k));need(b.bytes===q[k+"_bytes"]&&b.sha256===q[k+"_sha256"],"whole original EOF stream");}
 for(const k of["compiler_executed","linker_executed","result_executable_executed","Torch_executed","runtime_qualified","historical_qualification_transferred"])need(r[k]===false,"scope");
 need(Object.values(ct.actual).every(x=>x===null),"no future qualification");
 const wf=repo(WF),lock=JSON.parse(wf.match(/^          expected = (.*)$/m)[1]),trigger=wf.match(/    paths:\n([\s\S]*?)\npermissions:/)[1].split("\n").filter(Boolean).map(x=>x.slice(8));
 need(same(lock,Object.fromEntries(Object.entries(im.inputs).map(([k,v])=>[k,[v.bytes,v.sha256]])))&&same(trigger.sort(),[WF,...Object.keys(im.inputs)].sort()),"entire workflow lock and31 trigger paths");
 need(wf.includes("branches: [codex/hia-native-20261210-closure]")&&wf.includes("contents: read")&&!wf.includes("workflow_dispatch"),"read-only branch push");
 return{schema:"heptatorch.saved2090.independent-v8-source-and-capsule-check.v1",status:"PASS_FULL_BYTES_INVERSES_ORIGINAL_SOURCE",baseline:c.baseline_commit,objects:84,production:9,workflow_inputs:30,trigger_paths:31,original_SOURCE_inputs:25,original_SOURCE_outputs:48,original_physical_records:91,whole_module_inverses:6,unchanged_helpers:37,source:ct.candidate,parent:ct.parent,functions:2090,blocks:22845,instructions:90104,unchanged_functions:2075,changed_functions:changed,added_functions:added,unit_count:38,original_local_SOURCE_exit:0,original_SOURCE_report:pin(out("report.json")),original_SOURCE_policy:pin(out("source-policy.json")),final_python_checker:"OPEN_OFFLINE_BEFORE_WRITE",cold_executed:false,native_executed:false,numerical_qualification:null};
}
