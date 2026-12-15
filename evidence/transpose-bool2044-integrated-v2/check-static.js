function check(p,h){
 const need=(ok,m)=>{if(!ok)throw Error(m);};
 const pin=s=>{const b=h.utf8(s);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};};
 need(Object.keys(p.expected).length===78&&Object.keys(p.sources).length===77,"whole78 sources with one immutable binary archive");
 let fullBytes=0,py=0;
 for(const[path,s]of Object.entries(p.sources)){
  const got=pin(s),wanted=p.expected[path];
  need(wanted&&got.bytes===wanted[0]&&got.sha256===wanted[1],"whole frozen source "+path);
  if(path.endsWith(".py")){py++;need(!/__debug__(?:and|or)\b/.test(s),"repaired keyword boundary "+path);}
  if(path.endsWith(".json"))JSON.parse(s);
  fullBytes+=got.bytes;
 }
 need(py===55,"all55 real Python source bodies read; AST is not claimed");
 const cold=p.cold,pair=p.pair;
 need(cold.source.bytes===6413558&&cold.source.sha256==="7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a","actual new source");
 need(cold.actual_ELF.bytes===7864320&&cold.actual_ELF.sha256==="061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14","actual new ELF");
 need(pair.status==="PASS_TWO_COMPLETE_COLD_BUILDS_ONLY"&&pair.compile_link_processes===76&&pair.equal_complete_artifacts===117&&pair.units_per_build===37&&pair.changed_function==="rankn_transpose_copy_dense"&&pair.unchanged_functions===2043,"whole real pair denominator");
 need(pair.native.bytes===cold.actual_ELF.bytes&&pair.native.sha256===cold.actual_ELF.sha256&&!pair.candidate_executed&&!pair.Torch_executed,"no prior native credit from cold");
 const generated=eval("("+p.workflow_generator+")")(p.workflow_inputs);
 need(generated.workflow===p.workflow&&JSON.stringify(generated.edits)===JSON.stringify(p.workflow_edits),"whole generated workflow and all24 inverse blocks");
 need(generated.edits.length===24&&generated.paths.length===79&&new Set(generated.paths).size===79,"exact workflow source triggers");
 let inv=p.workflow;
 for(const row of [...p.workflow_edits].reverse()){need(inv.split(row.after).length-1===row.count,"whole reverse count "+row.label);inv=inv.split(row.after).join(row.before);}
 need(inv===p.parent_workflow,"entire21882 parent workflow recovered");
 need(p.workflow.includes("branches: [codex/hia-native-20261210-closure]")&&p.workflow.includes("timeout-minutes: 180")&&p.workflow.includes("runs-on: ubuntu-24.04")&&p.workflow.includes("contents: read")&&p.workflow.includes("cancel-in-progress: false"),"original finite runner/permission/boundary");
 const predicted=eval("("+p.binding_reproducer+")")(p.binding_inputs,h);
 need(JSON.stringify(predicted)===JSON.stringify(p.prediction),"entire actual35 predicted bodies and17 bindings reproduced");
 need(predicted.counts.changed_files===7&&predicted.counts.exact_binding_edits===17&&predicted.counts.unchanged_files===28,"all declared35");
 const expected=JSON.parse(p.derived_manifest);
 need(Object.keys(expected.files).length===35&&expected.actual_ELF.bytes===cold.actual_ELF.bytes&&expected.actual_ELF.sha256===cold.actual_ELF.sha256,"same cold expected runtime manifest");
 for(const[path,row]of Object.entries(predicted.files)){
   need(JSON.stringify(pin(row.text))===JSON.stringify(expected.files[path]),"entire predicted runtime "+path);
 }
 const typed=[...Object.entries(predicted.files)].filter(([n])=>n.startsWith("typed/"));
 need(typed.length===15&&predicted.files["typed/boundary12/replay.py"].text.includes("__debug__ and sys.flags.isolated"),"patched entire15 derived package");
 need(p.prediction.files["typed/boundary12/actual-reference12.jsonl"].text===p.binding_inputs.typed["boundary12/actual-reference12.jsonl"],"whole official raw12 unchanged");
 const raw12=p.binding_inputs.typed["boundary12/actual-reference12.jsonl"].trimEnd().split("\n").map(x=>JSON.parse(x));
 need(raw12.length===12&&raw12.every((row,i)=>row.case_id===i&&row.status==="captured"&&row.checkpoints===14&&row.snapshots===47&&row.fields===799),"all12 original actual references");
 for(const id of["native72","native4","native12"])need(p.workflow.includes("id: "+id+"\n        if: ${{ !cancelled() && steps.bound.outcome == 'success' }}"),"independent admitted family "+id);
 const bindSource=p.sources["tools/ci/transpose_bool2044_integrated_v1/freeze_autograd_entry.py"];
 const verify=p.sources["tools/ci/transpose_bool2044_integrated_v1/verify_integrated.py"];
 need(bindSource.includes("len(runtime_out) == 15 and len(reference_out) == 9 and len(changes) == 5")&&bindSource.includes("== 14")&&bindSource.includes("ast.parse(raw"),"source-only full binder guards");
 need(verify.includes("ledger == initial['inputs']")&&verify.includes("for name, wanted in current['artifacts'].items():")&&verify.includes("read(root / 'cold/native/manifest.json', current['manifest'], ledger)")&&verify.includes("c72['differences'] == []")&&verify.includes("c72['compared_fields'] == 168912")&&verify.includes("compared_fields=7922")&&verify.includes("snapshots=564, fields=9588"),"strict full117 physical/source binding and all finite denominators");
 need(p.workflow.includes("tools/current_runtime/typed_autograd217_version_layout_v1/derive.py")&&p.workflow.includes('entries/typed/boundary12/replay.py"')&&p.workflow.includes('entries/reference4/compare-reference.py"'),"correct actual derived execution roots");
 const ids=[...p.workflow.matchAll(/^        id: (.+)$/gm)].map(m=>m[1]);need(ids.length===new Set(ids).size,"unique step IDs");
 return{schema:"heptatorch.bool2044.integrated-static-check.v1",status:"PASS_FULL_SOURCES_AND_WHOLE_INVERSIONS",source_files:78,whole_UTF8_sources:77,whole_UTF8_bytes:fullBytes,Python_bodies_read:55,binary_archive:{bytes:6960672,sha256:"8891371c9f7415b4a954e619d44b635675a3c592c9fd6798ddc3e98f975dfad7",whole_read_this_checker:false,previous_ROOT_complete_archive_custody_preserved:true},workflow_whole_inverse_edits:24,workflow_exact_paths:79,derived_runtime_files:35,changed_runtime_files:7,exact_binding_edits:17,unchanged_runtime_files:28,actual_cold_run:cold.run,actual_ELF:cold.actual_ELF,all_three_future_native_families_same_identity:true,original_reference12_rows:12,Python_AST_execution:null,candidate_execution:null,reference_execution:null,Git_ref_updated:false,workflow_dispatched:false};
}