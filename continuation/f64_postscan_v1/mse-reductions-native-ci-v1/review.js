function create3997NativeCIReview(U) {
 const eq=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const sort=v=>Array.isArray(v)?v.map(sort):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
 const enc=v=>JSON.stringify(sort(v),null,2)+"\n";
 function apply(s,es,back=false){for(const e of back?[...es].reverse():es){let a=back?e.after:e.before,b=back?e.before:e.after,i=s.indexOf(a);if(i<0||s.indexOf(a,i+1)>=0)throw Error("unique full edit");s=s.slice(0,i)+b+s.slice(i+a.length);}return s;}
 function fn(s,n){let i=s.indexOf("\ndef "+n+"(");if(i<0)throw Error(n);let j=s.indexOf("\ndef ",i+2);if(j<0)j=s.indexOf("\nif __name__",i+2);return s.slice(i+1,j<0?s.length:j).trimEnd()+"\n";}
 return {async run(I,read){
  const B={},checks=[],reads=[];function need(x,label){if(!x)throw Error(label);checks.push(label);}
  for(const [role,pin]of Object.entries(I.roles)){const raw=await read(pin,role);need(typeof raw==="string"&&eq(U.identity(raw),pin),"full input "+role);B[role]=raw;reads.push({role,pin});}
  const R=JSON.parse(B.roster),D=JSON.parse(B.parent_reference_inverse),TD=JSON.parse(B.toolchain_inverse),N=JSON.parse(B.native_contract),N0=JSON.parse(B.old_native),M=JSON.parse(B.consumer_map),M0=JSON.parse(B.old_map),T=JSON.parse(B.toolchain_contract),T0=JSON.parse(B.old_config);
  need(R.rows.length===12&&new Set(R.rows.map(r=>r.path)).size===12,"12 exact production paths");
  for(const p of R.rows)need(eq(U.identity(B[p.role]),p),"complete production "+p.role);
  need(B.reference_helper.split(D.adapter.complete_before).length===2 && D.adapter.complete_before.startsWith("def read("),"whole original reader before");
  for(const key of ["adapter","join"])need(apply(D[key].complete_before,D[key].exact_edits)===D[key].complete_after&&apply(D[key].complete_after,D[key].exact_edits,true)===D[key].complete_before,"entire parent inverse "+key);
  need(D.join.complete_after===B.parent_reference,"exact full adapter parent");
  need(apply(B.parent_reference,I.join_edits)===B.join&&apply(B.join,I.join_edits,true)===B.parent_reference,"three own3997 profile edits both ways");
  need(apply(D.join.complete_before,[I.join_edits[0],I.join_edits[2]])===B.old_join,"whole original3997 join");
  need(fn(B.join,"join")===fn(B.old_join,"join"),"whole41/82 numeric join unchanged");
  let n=JSON.parse(B.native_contract);n.local_inputs["state_copy_join.py"]=N0.local_inputs["state_copy_join.py"];need(enc(n)===B.old_native,"entire nativeC inverse one local pin");
  need(eq(N.local_inputs["state_copy_join.py"],I.roles.join)&&N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null,"new reader and disabled own-image template");
  let m=JSON.parse(B.consumer_map);for(const path of [["native_contract"],["native_files","state_copy_join.py"],["interfaces","prepare","argv",1],["interfaces","consumer_SOURCE","argv",1],["interfaces","activation","immutable_template"]]){let a=m,b=M0;for(const k of path.slice(0,-1)){a=a[k];b=b[k];}a[path.at(-1)]=b[path.at(-1)];}
  need(JSON.stringify(m,null,2)+"\n"===B.old_map,"entire map five replacements inverse");
  let sw=B.old_source_workflow;for(const [a,b]of [[I.roles.old_native.sha256,I.roles.native_contract.sha256],[I.roles.old_map.sha256,I.roles.consumer_map.sha256],["len(raw) == "+I.roles.old_map.bytes,"len(raw) == "+I.roles.consumer_map.bytes]]){need(sw.includes(a),"SOURCE workflow old pin");sw=sw.replaceAll(a,b);}need(sw===B.source_workflow,"whole SOURCE workflow exact cascade");
  need(TD.complete_before===B.old_toolchain&&TD.complete_after===B.toolchain&&apply(B.old_toolchain,TD.edits)===B.toolchain&&apply(B.toolchain,TD.edits,true)===B.old_toolchain,"entire original toolchain four edits inverse");
  for(const f of ["expected","successful","input_rows","inspect_bootstrap","inspect_session","runtime_inputs","inspect_runtime"])need(fn(B.old_toolchain,f)===fn(B.toolchain,f),"original whole toolchain "+f);
  for(const k of ["native_tools","upstream_commit","upstream_support_contract_sha256","repository_sources","runtime_stack_inputs","fresh_phases","upstream_support_sources","fresh_runtime_input_copies","outer_supervisor_seconds","original_bootstrap_phase_seconds","original_tool_process_seconds","no_archived_runtime_inputs","native_image_qualification_transferred"])need(JSON.stringify(T[k])===JSON.stringify(T0[k]),"unchanged actual toolchain "+k);
  for(const [k,p]of Object.entries(T.runtime_builder_sources))need(eq(p,T0.runtime_builder_sources[k])&&eq(p,I.roles["runtime_builder:"+k]),"whole original builder "+k);
  for(const [k,r]of [["controller","toolchain"],["activation_controller","activation"],["activation_controls","activation_controls"],["native_template","native_contract"],["source_checker","source_checker"],["source_contract","source_contract"],["consumer_checker","consumer_checker"],["consumer_map","consumer_map"]])need(eq(T[k],I.roles[r]),"complete config binding "+k);
  const W=B.native_workflow,commands=[...W.matchAll(/^        run: \|\n((?:          .*\n|\n)+)/gm)].map(m=>m[1].split("\n").slice(0,-1).map(s=>s.startsWith("          ")?s.slice(10):s).join("\n").trimEnd()+"\n");
  need(commands.length===9&&(W.match(/^      - name:/gm)||[]).length===12,"12 steps9 complete run blocks");
  commands.forEach((s,i)=>need(s.length<=21000,"run scalar limit "+i));
  let last=-1;for(const token of ["activate_source.py --phase activate","/prepare.py","activate_source.py --phase prepared","--prepare-installed","toolchain.py --phase bootstrap","toolchain.py --phase session","toolchain.py --phase runtime","/native_gate.py"]){let p=W.indexOf(token,last+1);need(p>last,"real call order "+token);last=p;}
  const L=B.old_native_workflow.split("\n"),at=L.findIndex(s=>s.includes("- name: Prepare and verify every private Python support file"));let end=at+1;while(end<L.length&&!/^      - name:/.test(L[end]))end++;const part=L.slice(at,end).join("\n"),tag="        run: |\n",p=part.indexOf(tag),oldcmd=part.slice(p+tag.length).split("\n").map(s=>s.startsWith("          ")?s.slice(10):s).join("\n").trimEnd()+"\n";
  need(at>=0&&p>=0&&commands[3].replace('test ! -e "$RUNNER_TEMP/hia-dtype-properties-runtime"\n',"")===oldcmd,"whole original private preparation plus fresh guard");
  need(commands[4].includes('("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")')&&!commands[4].includes("source.stat() == before"),"stable physical fields excluding atime");
  need(commands[4].includes("tests/pinned_reference_custody.py --prepare-installed")&&commands[4].includes("destination.read_bytes() == raw"),"unchanged helper actual whole snapshot and original pip bytes");
  need(B.activation.includes('ACTIVE_FIELDS = ("native_execution_enabled", "actual_source_qualification", "status")')&&B.activation.includes('returned = build.source_admission(spec, scope / "prepared-source", inputs)')&&B.activation.includes('type(returned) is dict and returned == qualification'),"exact three fields and original source-admission return");
  need((B.activation_controls.match(/^    rejected\(/gm)||[]).length===18&&(B.activation_controls.match(/^    check\(/gm)||[]).length===7,"25 pending actual-function CPython controls");
  for(const path of ["build/unified3997-native/","build/unified3997-native-prerequisites/","hia-dtype-properties-runtime/","build/pytorch-reference-wheel.whl","build/pytorch-reference-installed/","build/pytorch-install.json","build/pytorch-reference-support-install.json"])need(W.includes(path),"all output roles "+path);
  need(W.includes("if: always()")&&W.includes("if-no-files-found: error")&&W.includes("cancel-in-progress: false")&&W.includes("timeout-minutes: 360"),"all failures archived and original job gate");
  return {schema:"heptatorch.unified3997.native-ci.finite-source-review.v1",status:"PASS_FINITE_SOURCE_ONLY",complete_inputs:reads,complete_checks:checks,checks:checks.length,production:R.rows,complete_run_scalar_census:commands.map((s,i)=>({ordinal:i,characters:s.length,identity:U.identity(s)})),actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,old_image_qualification_transferred:false,old_reference_child_FAILURE_unchanged:true,full_graph_or_SSA_rerun:false,ref_writes:0};
 }};
}
