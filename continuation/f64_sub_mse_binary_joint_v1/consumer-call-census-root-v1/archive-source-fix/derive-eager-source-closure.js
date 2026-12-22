function eagerArchive(I,R,H){
 const J=x=>JSON.stringify(x,null,2)+"\n",copy=x=>JSON.parse(JSON.stringify(x)),checks=[];
 const need=(v,s)=>{if(!v)throw Error(s);checks.push(s);};
 for(const role of ["workflow","downstream","proof"])for(const k of ["blob_sha","bytes","sha256"])need(H.identity(R[role])[k]===I[role][k],"whole "+role+" "+k);
 const D=JSON.parse(R.downstream),P=JSON.parse(R.proof);
 need(J(D)===R.downstream,"exact map encoding");
 need(P.commit==="670904d2fa16aa29a18d986ae4f2b7d1a0842bf4"&&D.repository_roles.fixed_legacy_commit===P.commit&&P.paths.length===24,"same fixed legacy commit and24 paths");
 const begin=R.workflow.indexOf("      - name: Check out the original fixed dtype sources at the canonical workspace\n"),end=R.workflow.indexOf("      - name: ",begin+1),step=R.workflow.slice(begin,end);
 need(begin>=0&&end>begin&&step.includes("ref: "+P.commit+"\n"),"original checkout");
 const paths=P.paths.map(p=>"/"+p.path+(p.type==="tree"?"/":""));
 need(new Set(paths).size===24&&paths.every(p=>!step.includes("            "+p+"\n")),"24 unique initially absent paths");
 const anchor="            /reports/public_dtype_reference_success_v1/\n";
 need(step.split(anchor).length===2,"unique sparse anchor");
 const added=paths.map(p=>"            "+p+"\n").join("");
 let W=R.workflow.slice(0,begin)+step.replace(anchor,anchor+added)+R.workflow.slice(end);
 need(D.workflow.canonical_dtype_checkout_unchanged===true,"old checkout claim");
 D.workflow.canonical_dtype_checkout_unchanged=false;
 D.workflow.canonical_dtype_checkout_same_commit_and_root=true;
 D.eager_original_archive_sources={schema:"heptatorch.fixed-legacy.eager-archive-source-closure.v1",reason:"Run50964356165 job157337794605 step59 missed24 source paths because their later sparse checkout was skipped after a native SOURCE failure.",fixed_commit:P.commit,fixed_tree:P.tree,complete_Git_tree_existence_proof:I.proof,added_initial_sparse_paths:paths,original_later_checkout_and_all_checks_unchanged:true,original_archive_missing_input_assertion_unchanged:true,qualification_granted:false,actual_native:false};
 const raw=J(D),dp={path:I.downstream.path,...H.identity(raw)};
 const edits=[{before:I.downstream.sha256,after:dp.sha256,count:3},{before:"len(config_raw) == "+I.downstream.bytes,after:"len(config_raw) == "+dp.bytes,count:2}];
 for(const e of edits){need(W.split(e.before).length-1===e.count,"exact map binding count");W=W.split(e.before).join(e.after);}
 let back=W;for(const e of [...edits].reverse()){need(back.split(e.after).length-1===e.count,"inverse map binding count");back=back.split(e.after).join(e.before);}
 need(back.replace(added,"")===R.workflow,"whole workflow inverse");
 const inverse=copy(D);delete inverse.eager_original_archive_sources;delete inverse.workflow.canonical_dtype_checkout_same_commit_and_root;inverse.workflow.canonical_dtype_checkout_unchanged=true;
 need(J(inverse)===R.downstream,"whole map inverse");
 const names=w=>[...w.matchAll(/^      - name: (.*)$/gm)].map(x=>x[1]);
 need(J(names(W))===J(names(R.workflow))&&names(W).length===64,"all64 named steps retained");
 const runs=w=>[...w.matchAll(/^        run: \|\n((?:          [^\n]*\n|\n)+)/gm)].map(x=>x[1]);
 const oldRuns=runs(R.workflow),newRuns=runs(W);need(oldRuns.length===newRuns.length,"same complete run blocks");
 for(let i=0;i<oldRuns.length;i++){let a=newRuns[i];for(const e of [...edits].reverse())a=a.split(e.after).join(e.before);need(a===oldRuns[i],"whole original run block "+i);}
 const yamlScalar=x=>x.split("\n").map(l=>l.startsWith("          ")?l.slice(10):l).join("\n").replace(/\n+$/,"\n");
 const max=Math.max(...newRuns.map(x=>H.utf8(yamlScalar(x)).length));
 need(max===20886&&max<21000,"unchanged maximum run scalar with YAML clip chomping");
 need(D.source_files_count===377&&D.source_files.length===377&&D.archive_requested_roots===387,"377SOURCE and387archive");
 need(W.includes('assert not manifest["missing_inputs"], manifest["missing_inputs"]'),"strict archive predicate");
 return {schema:"heptatorch.eager-archive-source-successor.v1",status:"SOURCE_ONLY_ACTUAL_CI_PENDING",inputs:I,workflow:{path:I.workflow.path,...H.identity(W)},downstream:dp,complete_workflow_utf8:W,complete_downstream_utf8:raw,complete_before:R,addition:added,map_edits:edits,checks:checks.length,complete_checks:checks,maximum_run_scalar_bytes:max,actual_CPython:false,actual_Actions:false,actual_native:false,actual_Torch:false};
}