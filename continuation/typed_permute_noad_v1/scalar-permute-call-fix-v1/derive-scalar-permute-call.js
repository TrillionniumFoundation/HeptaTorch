async function deriveTypedScalarPermuteCall(I,readWhole,H){
 const checks=[];function ck(name,condition,evidence){if(!condition)throw Error("Typed scalar call fix: "+name);checks.push({name,status:"PASS",...(evidence===undefined?{}:{evidence})});}
 const is=(r,p)=>{const q=H.identity(r);return q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256;};
 const before=await readWhole(I.before),runtime=await readWhole(I.runtime),planRaw=await readWhole(I.plan),plan=JSON.parse(planRaw);
 ck("whole fixed original suite",is(before,I.before),H.identity(before));
 ck("whole fixed actual candidate Runtime",is(runtime,I.runtime),H.identity(runtime));
 ck("whole fixed original70/15 plan",is(planRaw,I.plan),H.identity(planRaw));
 ck("actual fixed original failing line",before.split("\n")[304]===I.literal_before);
 ck("exactly one original complete line",before.split(I.literal_before).length===2);
 ck("ASCII suite byte offsets",H.utf8(before).length===before.length);
 ck("original plan70 paired and15 native controls",plan.paired_case_count===70&&plan.paired_cases.length===70&&plan.native_only_control_count===15&&plan.native_only_controls.length===15);
 ck("original16 empty proofs and140 planned comparisons",plan.native_empty_owner_proofs_per_cold_execution===16&&plan.planned_cross_execution_case_comparisons===140);
 const offset=before.indexOf(I.literal_before),after=before.slice(0,offset)+I.literal_after+before.slice(offset+I.literal_before.length);
 ck("single forward literal exact",after.slice(offset,offset+I.literal_after.length)===I.literal_after);
 ck("whole unedited prefix remains identical",after.slice(0,offset)===before.slice(0,offset));
 ck("whole unedited suffix remains identical",after.slice(offset+I.literal_after.length)===before.slice(offset+I.literal_before.length));
 const restored=after.slice(0,offset)+I.literal_before+after.slice(offset+I.literal_after.length);
 ck("whole inverse precisely restores original suite",restored===before&&is(restored,I.before),H.identity(restored));
 function method(name){const start=runtime.indexOf("    def "+name+"(");if(start<0)throw Error(name);const m=runtime.slice(start+1).search(/\n(?:    def |class )/);return m<0?runtime.slice(start):runtime.slice(start,start+1+m+1);}
 const permute=method("permute"),runtimePermute=method("_permute");
 ck("actual Tensor.permute accepts an explicit list or tuple",permute.includes('if len(dims) == 1 and type(dims[0]) in (list, tuple):\n            dims = dims[0]')&&permute.includes("return self._live()._permute(self, dims)"));
 ck("actual Runtime accepts empty sequence and keeps original116 packet",runtimePermute.includes('type(dims) not in (tuple, list)')&&runtimePermute.includes("dims = tuple(dims)")&&runtimePermute.includes("if dims else 0")&&runtimePermute.includes("[(116, value._handle, len(dims), axes)]"));
 ck("nonempty variadic call retained verbatim",I.literal_after===I.literal_before+" if axes else parent.permute(axes)");
 const affected=[];
 for(const c of plan.paired_cases)for(let ordinal=0;ordinal<(c.permutations||[]).length;ordinal++)if(c.permutations[ordinal].length===0)affected.push({name:c.name,dtype:c.dtype,shape:c.shape,permutation_ordinal:ordinal,actual_fixed_axes:c.permutations[ordinal]});
 ck("all affected original calls are rank0 scalar cases",affected.length===5&&affected.every(c=>Array.isArray(c.shape)&&c.shape.length===0&&c.actual_fixed_axes.length===0),affected);
 ck("first original Torch failure is an affected unchanged case",affected[0].name==="float32/scalar");
 ck("all original suite defs and names remain present",before.match(/^(?:def|class) [A-Za-z_]\w*/gm).join("\n")===after.match(/^(?:def|class) [A-Za-z_]\w*/gm).join("\n"));
 return {schema:"heptatorch.typed-permute.scalar-permute-call-fix.v1",status:"PASS_EXACT_SINGLE_CALL_SOURCE_DERIVATION_ONLY",before:{pin:I.before,source:before},after:{pin:{path:I.after_path,...H.identity(after)},source:after},complete_inverse:{pin:I.before,source:restored},complete_ordered_edits:[{offset_bytes:offset,before:I.literal_before,after:I.literal_after}],original_plan:I.plan,original_plan_changed:false,original_paired_case_count:70,original_native_control_count:15,original_empty_proof_requirement:16,original_comparison_requirement:140,affected_existing_cases:affected,complete_actual_native_method_basis:{runtime:I.runtime,Tensor_permute:{identity:H.identity(permute),source:permute},Runtime_permute:{identity:H.identity(runtimePermute),source:runtimePermute}},actual_failure_evidence:I.actual_failure_evidence,scope:"Only an empty axes list is passed explicitly to the existing permute method; every nonempty call keeps its original variadic form. No tensor arithmetic, expected value, comparator, cleanup, status guard or control population is changed.",actual_Hosted_JavaScript_forward_inverse:true,actual_CPython:false,actual_Torch:false,actual_native:false,original_failure_reclassified:false,qualification_granted:false,check_count:checks.length,complete_checks:checks};
}
