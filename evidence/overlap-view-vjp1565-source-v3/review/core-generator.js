function buildClosureRepairCore(V,P,M){
 const need=(b,m)=>{if(!b)throw Error(m)},clone=x=>JSON.parse(JSON.stringify(x)),old=P.inline_files["project.py"].text,comp=JSON.parse(P.inline_files["composition.json"].text);
 const Q="/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v3",O="/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-overlap-view-vjp1565-draft-v1/source-v3";
 const lc=old.match(/^CONFIG=json\.loads\((.+)\)$/m);need(lc&&V.canonical(JSON.parse(JSON.parse(lc[1])))===V.canonical(comp),"old CONFIG");
 comp.planned_namespace=Q;comp.planned_output=O;comp.schema="heptatorch.overlap-view-vjp1565.source-composition.v3";comp.closure_manifest=clone(M);
 const nc="CONFIG=json.loads("+JSON.stringify(V.canonical(comp))+")";
 const b=' operation,operation_external=closure(final,["rankn_overlap_view_vjp_tensor"])\n delegation,delegation_external=closure(final,CONFIG["overlap_added"])\n need(len(operation)==141 and len(operation_external)==2,"exact operation data path closure")';
 const a=[
 ' operation,operation_external=closure(final,["rankn_overlap_view_vjp_tensor"])',
 ' command_path,command_external=closure(final,["rankn_overlap_view_vjp_command"])',
 ' delegation,delegation_external=closure(final,CONFIG["overlap_added"])',
 ' expected_closures=CONFIG["closure_manifest"]',
 ' need(delegation==expected_closures["delegation"]["defined"]and delegation_external==expected_closures["delegation"]["external"]and {name:identity(final[name])for name in delegation}==expected_closures["delegation"]["bodies"],"entire1312 delegated function set/body identities and exact3 external helpers")',
 ' need(identity(candidate)==expected_closures["source"]and expected_closures["tensor"]["root"]=="rankn_overlap_view_vjp_tensor"and expected_closures["command"]["root"]=="rankn_overlap_view_vjp_command","exact unchanged source and both declared closure roots")',
 ' exact_closures={}',
 ' for label,names,external in (("tensor",operation,operation_external),("command",command_path,command_external)):',
 '  expected=expected_closures[label]',
 '  body_ids={name:identity(final[name])for name in names};edge_counts={}',
 '  for name in names:',
 '   calls=[x.decode()for x in re.findall(rb\'\\{"function"\\s*:\\s*"([^"]+)"\\}\',final[name])]',
 '   edge_counts[name]={callee:calls.count(callee)for callee in sorted(set(calls))}',
 '  need(names==expected["defined"]and external==expected["external"]and body_ids==expected["bodies"]and edge_counts==expected["direct_edge_counts"],"entire "+label+" closure membership/body identities/all direct-call multiplicities")',
 '  need(sum(sum(row.values())for row in edge_counts.values())==expected["total_direct_call_occurrences"],"complete "+label+" direct-call denominator")',
 '  exact_closures[label]=dict(root=expected["root"],defined=names,external=external,bodies=body_ids,direct_edge_counts=edge_counts,total_direct_call_occurrences=expected["total_direct_call_occurrences"])',
 ' need(len(operation)==92 and operation_external==["round_bf16","round_f16"],"exact92 tensor data path and exact2 external dependencies")',
 ' need(len(command_path)==141 and command_external==["round_bf16","round_f16"]and set(operation)<=set(command_path)and [name for name in command_path if name not in operation]==expected_closures["command_minus_tensor"],"exact141 public command path and all49 additional Owner/parser/release dependencies")'
 ].join("\n");
 need(old.split(b).length===2,"unique failed closure block");
 let next=old.replace(lc[0],nc).replace(b,a);
 const ob='operation_data_path_defined_functions=len(operation),operation_data_path_external=operation_external,complete_delegation_defined_functions=len(delegation)';
 const nb='operation_data_path_root="rankn_overlap_view_vjp_tensor",operation_data_path_defined_functions=len(operation),operation_data_path_external=operation_external,command_path_root="rankn_overlap_view_vjp_command",command_path_defined_functions=len(command_path),command_path_external=command_external,exact_operation_closures=exact_closures,complete_delegation_body_identities={name:identity(final[name])for name in delegation},complete_delegation_function_names=delegation,complete_delegation_defined_functions=len(delegation)';
 need(next.split(ob).length===2,"unique proof fields");next=next.replace(ob,nb).replace('schema="heptatorch.overlap-view-vjp1565.whole-source-proof.v2"','schema="heptatorch.overlap-view-vjp1565.whole-source-proof.v3"');
 const fs=s=>{const a=[...s.matchAll(/^def (\w+)\(/gm)];return Object.fromEntries(a.map((x,i)=>[x[1],s.slice(x.index,i+1<a.length?a[i+1].index:s.length)]));},oldf=fs(old),newf=fs(next);
 need(V.canonical(Object.keys(oldf))===V.canonical(Object.keys(newf))&&V.canonical(Object.keys(oldf).filter(n=>oldf[n]!==newf[n]))==='["compose_static"]',"only complete compose_static changes");
 const edits=[{name:"CONFIG namespace and exact graph",before:lc[0],after:nc},{name:"complete compose_static",before:oldf.compose_static,after:newf.compose_static}];
 let s=old;for(const e of edits){need(s.split(e.before).length===2,"unique forward");s=s.replace(e.before,e.after);}need(s===next,"whole forward");
 for(const e of [...edits].reverse()){need(s.split(e.after).length===2,"unique inverse");s=s.replace(e.after,e.before);}need(s===old,"whole inverse");
 const d=clone(JSON.parse(P.inline_files["project-derivation.json"].text));
 d.schema="heptatorch.overlap1565.complete-project-module-derivation.v3";d.after_text=next;d.candidate=V.pin(next);d.edits.push(...edits);
 d.retained_failed19c10={project:V.pin(old),derivation:V.pin(P.inline_files["project-derivation.json"].text),failure_H:{bytes:125656,sha256:"f0343ebc5f95899e693b043b5788695f0950f567c4d66913540e67a88a23df02",git_blob_sha1:"1a281c8ab3628728d823c13de7490edbb06aee55"},no_overwrite:true};
 d.functions_execution="new module not executed; V8 whole forward/inverse and exact source graph reconstruction only";
 return {Q,O,composition:comp,project:next,project_increment:{schema:"scope.own1565.project19c10-to-exact92and141.v1",before:V.pin(old),after:V.pin(next),before_text:old,after_text:next,edits,unchanged_helpers:Object.keys(oldf).filter(n=>n!=="compose_static"),changed_functions:["compose_static"],HIA_source_unchanged:M.source,old19c10_failure_preserved:true},project_full_derivation:d,closure_manifest:clone(M),execution:null};
}
