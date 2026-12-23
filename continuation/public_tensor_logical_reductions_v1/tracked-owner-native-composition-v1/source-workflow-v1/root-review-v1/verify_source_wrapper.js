async function reviewCanonicalHeldSourceWrapper(H,IO,G,ready,files,head,tree){
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ok=(name,value)=>{if(!value)throw Error(name);checks.push({name,pass:true});};
 const R=ready.object,W=files.workflow.raw,I=files.input.object,C=files.closure.object,SG=files.source_gate.raw,EM=files.post_stop_emitter.raw;
 ok("current exact review snapshot",R.publication.checked_base===head&&R.publication.checked_tree===tree&&same(C.review_snapshot,{head,tree}));
 ok("eleven complete new payloads",R.publication.files.length===11&&R.publication.files.every(x=>x.before===null));
 let payloadBytes=0;for(const row of R.publication.files){const f=files[row.role];ok("whole payload identity "+row.role,same(H.identity(f.raw),{blob_sha:row.after.blob_sha,bytes:row.after.bytes,sha256:row.after.sha256}));payloadBytes+=row.after.bytes;}
 ok("complete payload byte census",payloadBytes===2016942&&R.publication.payload_bytes===payloadBytes);
 const routeReviews=[];
 for(const role of ["workflow_derivation","gate_derivation","emitter_derivation","input_derivation"]){
  const d=files[role].object,before=await IO.read(d.before),after=await IO.read(d.after);let forward=before,reverse=after;
  const events=[];
  for(const e of d.edits){const count=forward.split(e.old).length-1;ok("forward occurrence "+role+" "+e.label,count===e.count&&count>0);forward=forward.split(e.old).join(e.new);events.push({label:e.label,count,old:H.identity(e.old),new:H.identity(e.new)});}
  ok("complete forward "+role,forward===after);
  for(const e of d.edits.slice().reverse()){const count=reverse.split(e.new).length-1;ok("inverse occurrence "+role+" "+e.label,count===e.count&&count>0);reverse=reverse.split(e.new).join(e.old);}
  ok("complete inverse "+role,reverse===before);
  routeReviews.push({before:d.before,after:d.after,events,whole_forward_inverse:true});
 }
 ok("four routes twenty one literal groups",routeReviews.length===4&&routeReviews.reduce((s,r)=>s+r.events.length,0)===21);
 const F=JSON.parse(await IO.read(R.core.fixture));
 const E=JSON.parse(await IO.read(R.core.execution_contract));
 ok("854 source registry exact ordered prefix",F.files.length===854&&I.files.length===858&&same(F.files,I.files.slice(0,854)));
 ok("complete original declared bytes",F.files.reduce((s,p)=>s+p.bytes,0)===106895388);
 ok("322 core Python plus two wrapper bodies",F.files.filter(p=>p.path.endsWith(".py")).length===322&&I.files.filter(p=>p.path.endsWith(".py")).length===324);
 ok("wrapper 107354354 exact declared bytes",I.files.reduce((s,p)=>s+p.bytes,0)===107354354);
 const expected=[...I.files,files.input.pin,files.workflow.pin];const byPath=new Map(expected.map(p=>[p.path,p]));
 ok("860 unique complete checkout paths",byPath.size===860&&expected.length===860&&C.checkout_count===860);
 const sparse=W.match(/          sparse-checkout: \|\n((?:            .*\n)+)/);
 ok("one explicit checkout path block",!!sparse&&(W.match(/          sparse-checkout: \|/g)||[]).length===1);
 const sparsePaths=sparse[1].trimEnd().split("\n").map(l=>l.trim().replace(/^\//,""));
 ok("checkout exact sorted 860 paths",same(sparsePaths,[...byPath.keys()].sort())&&same(C.checkout_paths,sparsePaths));
 ok("860 ordered closure identities including registry and workflow",C.ordered_execution_inputs.length===860&&same(C.ordered_execution_inputs.map(r=>r.pin),expected));
 let currentExisting=0,currentNew=0;const treeRows=[];
 const newPaths=new Set(R.publication.files.map(r=>r.after.path));
 for(let i=0;i<expected.length;i+=32){
  const batch=expected.slice(i,i+32);const rr=await Promise.allSettled(batch.map(async p=>({pin:p,entry:await G.readPath(tree,p.path)})));
  for(let j=0;j<rr.length;j++){const s=rr[j];if(s.status!=="fulfilled")throw s.reason;const {pin,entry}=s.value;
   if(newPaths.has(pin.path)){ok("new execution path absent "+pin.path,entry===null);currentNew++;}
   else {ok("existing execution path exact "+pin.path,entry?.type==="blob"&&entry.mode==="100644"&&entry.sha===pin.blob_sha);currentExisting++;}
   treeRows.push({pin,entry});
  }
 }
 ok("856 existing and4 new execution paths",currentExisting===856&&currentNew===4);
 for(const p of [...R.publication.files.map(r=>r.after),ready.pin])ok("publication target absent "+p.path,(await G.readPath(tree,p.path))===null);
 const boolRows=[
 ["read only permission",W.includes("permissions:\n  contents: read\n")&&!W.includes("contents: write")],
 ["push only explicit branch",W.includes("on:\n  push:\n    branches:\n      - hia/continuation-20261215\n")&&!/workflow_dispatch|schedule:/.test(W)],
 ["immutable event checkout",W.includes("ref: \${{ github.sha }}\n")&&W.includes("persist-credentials: false")&&W.includes("fetch-depth: 1")],
 ["uncancelled20 minute job",W.includes("cancel-in-progress: false")&&W.includes("timeout-minutes: 20")],
 ["isolated original SOURCE600+30",W.includes("timeout --signal=TERM --kill-after=30s 600s /usr/bin/python3.12 -I -B -S")],
 ["isolated gate120+30",W.includes("timeout --signal=TERM --kill-after=30s 120s /usr/bin/python3.12 -I -B -S")],
 ["fresh output before SOURCE",W.indexOf('test ! -e "$task_scope"')<W.indexOf("--fixture-sha256")&&W.includes('task_stdout="$task_scope.source.stdout"')&&W.includes('task_stderr="$task_scope.source.stderr"')],
 ["source stdout moves only after exit",W.indexOf('source_code=$?')<W.indexOf('mv -- "$task_stdout" "$task_scope/source.stdout"')],
 ["source exit is propagated",W.includes('exit "$source_code"')],
 ["gate exit is propagated",W.includes('exit "$gate_code"')],
 ["emitter exit is propagated",W.includes('exit "$post_code"')],
 ["two postprocess and artifact always", (W.match(/        if: always\(\)/g)||[]).length===3],
 ["single complete artifact", (W.match(/uses: actions\/upload-artifact@/g)||[]).length===1&&W.includes("include-hidden-files: true")&&W.includes("if-no-files-found: error")&&W.includes("compression-level: 0")],
 ["complete emitter stdout before console",W.includes('> "$task_scope/source-post.stdout"')&&W.includes('post_bytes=$(wc -c < "$task_scope/source-post.stdout")')&&W.includes('cat -- "$task_scope/source-post.stdout"')],
 ["console keeps original2MiB bound",W.includes('test "$post_bytes" -le 2097152')&&EM.includes("module.LIMIT == 2 * 1024 * 1024")],
 ["wrapper never invokes native compiler",!/\b(?:gcc|clang|rustc|hia-asm)\b/.test(W)],
 ["gate uses strict duplicate JSON parser",SG.includes('need(key not in result, "unique JSON keys")')&&SG.includes("parse_constant=")],
 ["gate verifies original real CPython runtime",SG.includes('sys.version_info[:2] == (3, 12)')&&SG.includes("sys.flags.isolated == 1")&&SG.includes('os.uname().machine == "x86_64"')],
 ["gate full source bytes via original physical",SG.includes('S.physical(scope / "source-report.json", S.MAXIMUM_SOURCE_BYTES)')],
 ["gate full registry custody equality",SG.includes('set(before) == set(after) == set(registry) and before == after')&&SG.includes('fact == report["complete_inputs_after"][pin["path"]]')],
 ["gate original322 exact compilation list",SG.includes('report["whole_program_compilation"] == python')],
 ["gate binds full current component",SG.includes('all(key in proof and proof[key] == value for key, value in component.items())')],
 ["gate all23 original binary files",SG.includes('len(binary) == 23 and sum(pin["bytes"] for pin in binary) == 131192')],
 ["gate preserved216 occurrence-aware declarations",SG.includes('proof["complete_runtime_declarations"] == 216')&&SG.includes('proof["unchanged_runtime_declarations"] == 214')],
 ["gate both whole accessor bodies",SG.includes('identity(actual["complete_source_before"].encode("utf-8")) == expected["identity"]')],
 ["gate source remains distinct from canonical admission",SG.includes("final_canonical_admission_SOURCE_requires_distinct_successor=True")&&SG.includes("current_common_SOURCE_or_native_gate_granted=False")],
 ["gate preserves finite1680/840/600",SG.includes('sum(row["reference"] for row in plans) == 1680')&&SG.includes('sum(row["cold"] for row in plans) == 840')&&SG.includes('row["child_seconds"] == 600')],
 ["gate9 independent refusals",SG.includes('len(rows) == 9')&&SG.includes('value["exit_code"] = 1')&&SG.includes('for name, mutation, fragment in mutations:')],
 ["postprocess gate report written exclusively",SG.includes('with path.open("xb") as stream:')&&SG.includes('os.fsync(stream.fileno())')&&SG.includes('whole(path) == raw')],
 ["emitter fixed original algorithm",EM.includes('exec(compile(source, module.__file__, "exec", dont_inherit=True, optimize=0)')&&EM.includes('module.emit_complete_or_index(scope, roles, sys.stdout.buffer)')],
 ["all program/current source input pins bound",Object.values(I.programs).every(p=>I.files.some(x=>same(x,p)))],
 ["all12 current repaired common operational paths bound",I.common_descriptor_repair.operational_sources.length===12&&I.common_descriptor_repair.operational_sources.every(p=>I.files.some(x=>same(x,p)))],
 ["native activation absent from input",I.admitted_composition===null&&I.native_execution_enabled===false&&I.current_native_qualification_granted===false],
 ["core execution contract keeps original scope",E.expected_guard_and_rejection_controls===34&&E.expected_complete_source_files===854&&E.expected_compiled_Python===322&&E.source_gate_cannot_activate_native===true]
 ];
 for(const [name,value] of boolRows)ok(name,value);
 const checksumRows=[...W.matchAll(/^          ([a-f0-9]{64})  ([^\n]+)$/gm)].map(m=>({sha256:m[1],path:m[2]}));
 ok("14 shell checksum lines bound",checksumRows.length===14&&checksumRows.every(x=>byPath.get(x.path)?.sha256===x.sha256));
 const params=[...W.matchAll(/--(?:input|fixture)-sha256 "([a-f0-9]{64})"/g)].map(m=>m[1]);ok("three actual pinned Python entry parameters",params.length===3&&params[0]===R.core.fixture.sha256&&params.slice(1).every(x=>x===files.input.pin.sha256));
 const controls=["wrong-report-schema","wrong-current-fixture","native-qualification-inflation","missing-source-control","collapsed-declaration-count","missing-grad-setter","missing-input-custody","omitted-compiled-body","nonzero-source-exit"];
 for(const n of controls)ok("distinct postprocess refusal "+n,SG.includes('"'+n+'"'));
 const framedRaw=await IO.read(R.workflow.original_framed);
 ok("whole unchanged original bounded emitter",same(H.identity(framedRaw),{blob_sha:R.workflow.original_framed.blob_sha,bytes:16093,sha256:R.workflow.original_framed.sha256}));
 return {schema:"heptatorch.canonical-held-source-wrapper.root-review.v1",status:"PASS_COMPLETE_SOURCE_WRAPPER_REVIEW_PENDING_ACTUAL_CPYTHON",head,tree,ready:ready.pin,checks:checks.length,complete_checks:checks,routes:routeReviews,execution_tree:treeRows,source_scope:{inputs:854,Python:322,controls:34,postprocess_refusals:9,binaries:23},actual_CPython:false,actual_native:false,native_activation:false,full_PyTorch_qualification:false};
}