async function replayUnified3963NativeProgramDerivations(F,readRaw,capture) {
 const reads=[],raws={};for(const[role,pin]of Object.entries(F.inputs)){const raw=await readRaw(pin);raws[role]=raw;reads.push({role,pin,complete_raw_bytes:raw.length});}
 const U=new Function(raws.identity)(),G=new Function(raws.git+";return gitBlobSha;")(),id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const checks=[];function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 for(const[role,pin]of Object.entries(F.inputs)){const got=id(raws[role]);for(const k of ["blob_sha","bytes","sha256"])if(pin[k]!==undefined)need(got[k]===pin[k],"whole "+role+"/"+k);}
 const D=new Function(raws.utils+";return createUnified3963Derivation;")()(U,G);
 const generated=new Function(raws.native_generator+";return deriveUnified3963NativePrograms;")()(JSON.parse(raws.native_input),U,G,D);
 const generationRaw=JSON.stringify(generated,null,2)+"\n";await capture("complete-native-program-generation",generationRaw);
 need(generationRaw===raws.expected_native,"entire14 native program forward/reverse derivation exact");
 const delta=new Function(raws.delta_generator+";return deriveUnitReconstructionNativeDelta;")()({prior_raw:generationRaw,prior_pin:F.inputs.expected_native,insertions_raw:raws.insertions,insertions_pin:F.inputs.insertions},U,G,D);
 const deltaRaw=JSON.stringify(delta,null,2)+"\n";await capture("complete-unit-native-delta-generation",deltaRaw);
 need(deltaRaw===raws.expected_delta,"complete2-file strict unit-reconstruction delta exact");
 need(generated.programs.length===14&&delta.programs.length===2&&delta.unchanged_other12_programs.length===12,"exact14 roles with only2 storage successor changes");
 const all=generated.programs.map(p=>delta.programs.find(q=>q.path===p.path)||p);
 for(const p of all)need(p.whole_inverse===true,"whole final file inverse "+p.path);
 for(const name of ["cases.json","portable.py","probe.hepta","public.py"]){const p=all.find(p=>p.path.endsWith("/"+name));need(p.complete_before===p.complete_after,"whole immutable original math/tool/probe "+name);}
 const prepare=all.find(p=>p.path.endsWith("/prepare.py")).complete_after,build=all.find(p=>p.path.endsWith("/build.py")).complete_after;
 need(!prepare.includes('source["aggregate_parts"]')&&prepare.includes("checker.reconstruct_current_aggregate(source,plan,B,source_bind)"),"strict single current aggregate path without fallback");
 need(build.includes('current["complete_current_source_reconstruction"]')&&build.includes('source_checker.validate_two_layer_source_report(value,source_contract)'),"both source inverses and exact reconstruction precede native");
 for(const expression of ["== 31933 < 32768","== 31940 < 32768","<= 8384512","<= 8388608","== 4096","actual_cold_processes=130"])need(build.includes(expression),"unchanged strict native bound "+expression);
 return{schema:"heptatorch.unified3963.native-consumer-derivation-replay.v1",status:"PASS_LIMITED_SOURCE_LITERAL_DERIVATIONS_ONLY",checks:checks.length,complete_checks:checks,complete_reads:reads,complete_outputs:[id(generationRaw),id(deltaRaw)],final_native_programs:all.map(p=>({path:p.path,...p.after})),source_contract_and_checker_final_pending:true,actual_CPython:false,actual_native:false,actual_Torch:false,refs_changed:false};
}
